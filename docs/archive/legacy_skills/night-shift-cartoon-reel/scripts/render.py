#!/usr/bin/env python3
"""Render illustrated vertical stories from a shot atlas and timed narration."""
import argparse
from bisect import bisect_right
import json
import math
import os
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from character_motion import CharacterMotion, sample_poses

WIDTH, HEIGHT, FPS = 540, 960, 30
LIME = (205, 249, 82)
IVORY = (241, 242, 225)


def probe_audio(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True)
    return float(result)


def text_image(value, color, size, bold, directory, width=445):
    path = Path(directory) / "text.png"
    font = f"Noto Sans Thai {'Bold ' if bold else ''}{size}"
    subprocess.run([
        "pango-view", "--no-display", "--pixels", "--margin=0",
        "--background=transparent", "--align=center", "--wrap=word-char",
        "--foreground", "#%02x%02x%02x" % color, "--width", str(width),
        "--font", font, "--markup", "--text", escape(value), "--output", str(path),
    ], check=True)
    with Image.open(path) as file:
        image = file.convert("RGBA")
    box = image.getbbox()
    if box is None or box[3] - box[1] > size * 2.85:
        raise ValueError(f"Text should occupy at most two lines: {value}")
    return image.crop(box)


def masked_art(panel):
    cloud = panel.resize((WIDTH, HEIGHT)).filter(ImageFilter.GaussianBlur(49))
    backdrop = Image.blend(Image.new("RGB", cloud.size, "#071310"), cloud, .48)
    falloff = np.ones((HEIGHT, WIDTH), dtype=np.float32)
    y, x = np.ogrid[0:HEIGHT, 0:WIDTH]
    radius = ((x - 270) / 429) ** 2 + ((y - 370) / 828) ** 2
    falloff -= np.minimum(radius, 1.05) * .46
    strip_y = np.arange(640)
    strip_edge = np.minimum(np.minimum(strip_y, 639-strip_y) / 135, 1)
    strip = Image.fromarray(np.repeat((255 * strip_edge).astype(np.uint8)[:, None], WIDTH, axis=1))
    return backdrop, falloff, strip


def place_center(image, layer, x, y):
    image.paste(layer, (round(x - layer.width / 2), round(y)), layer)


def label_graphic(value, index, directory):
    text = text_image(value, IVORY, 19, True, directory, 395)
    number = text_image(f"{index+1:02d}", LIME, 16, True, directory)
    plate = Image.new("RGBA", (text.width + 69, max(46, text.height + 18)))
    draw = ImageDraw.Draw(plate)
    draw.rounded_rectangle((0, 0, plate.width-1, plate.height-1), 5, fill=(7, 19, 16, 237))
    draw.rectangle((0, 0, 2, plate.height-1), fill=LIME)
    place_center(plate, number, 25, (plate.height-number.height)/2)
    plate.paste(text, (49, (plate.height-text.height)//2), text)
    return plate


def phone_playback(draw, time):
    """Draw an insert that makes the phone-speaker check visible."""
    center_x = 420
    draw.rounded_rectangle((369, 376, 471, 547), 19,
                           fill=(6, 17, 15, 242), outline=(163, 189, 128, 255), width=2)
    draw.rounded_rectangle((400, 387, 440, 392), 2, fill=(80, 107, 90, 255))
    for radius in (15, 27, 38):
        strength = .5 + .5*math.sin(2*time-radius*.15)
        draw.arc((center_x-radius, 463-radius, center_x+radius, 463+radius), -42, 42,
                 fill=(*LIME, 86+round(162*strength)), width=2)
    draw.polygon(((399, 456), (407, 456), (417, 446), (417, 480), (407, 470), (399, 470)),
                 fill=(*LIME, 255))
    draw.rounded_rectangle((403, 533, 437, 535), 1, fill=(80, 107, 90, 255))


def scene_art(source, focus, time, progress, index, base, cue, cut):
    backdrop, falloff, strip = base
    # Reframe on editorial beats while keeping poses continuous across the cut.
    zoom = (0, 101, 30)[cut % 3]
    size = round(650 + zoom + progress*19)
    framing = (0, .16 if index % 2 else -.14, -.14 if index % 2 else .10)[cut % 3]
    focus = min(1, max(0, focus+framing))
    photo = source.resize((size, size), Image.Resampling.BICUBIC)
    x = round((size-WIDTH) * focus + math.sin(progress*2) * (16 if index % 2 else -16))
    x = min(max(x, 0), size-WIDTH)
    y = min(size-640, round((size-640) * .45))
    art = backdrop.copy()
    art.paste(photo.crop((x, y, x + WIDTH, y + 640)), (0, 58), strip)
    image = (np.asarray(art, dtype=np.float32) * falloff[:, :, None]).astype(np.uint8)
    canvas = Image.fromarray(image)
    draw = ImageDraw.Draw(canvas, "RGBA")
    if index in (0, 4):
        drops = random.Random(10)
        for _ in range(38):
            rx, ry = drops.randrange(0, 215), drops.randrange(0, 170)
            ry = 71 + (ry + time * drops.randrange(66, 100)) % 175
            draw.line((rx, ry, rx-2, ry+9), fill=(133, 204, 185, 39), width=1)
    if index in (2, 3, 4, 5):
        # A live waveform is an editorial overlay, drawn independently of the artwork.
        draw.rounded_rectangle((159, 592, 381, 622), 5, fill=(2, 11, 9, 176))
        for i in range(37):
            x = 173+i*5
            envelope = .35 + .65*math.sin(i*.165)**2
            h = 2 + abs(math.sin(i*.74-time*5))*10*envelope
            draw.line((x, 607-h, x, 607+h), fill=(*LIME, 193), width=2)
    if index == 3 and time > .48:
        blink = (math.sin(time*6) + 1) / 2
        draw.ellipse((420, 126, 432, 138), fill=(246, 103, 63, round(150+95*blink)))
    if cue == "listen" and progress >= .46:
        phone_playback(draw, time)
    return canvas


def add_graphics(canvas, label, thai, english, watermark, time, highlight):
    draw = ImageDraw.Draw(canvas, "RGBA")
    if time > .17:
        offset = 16 * (1-min((time-.17)/.32, 1))**2
        canvas.paste(label, (38-round(offset), 103), label)
    center, top = WIDTH//2, 646
    if highlight:
        draw.rounded_rectangle((center-thai.width//2-15, top-9,
                                center+thai.width//2+15, top+thai.height+10), 5, fill=LIME)
    else:
        draw.rounded_rectangle((center-thai.width//2-14, top-9,
                                center+thai.width//2+14, top+thai.height+10), 5,
                               fill=(3, 10, 9, 154))
    place_center(canvas, thai, center, top)
    place_center(canvas, english, center, top+thai.height+27)
    if watermark is not None:
        place_center(canvas, watermark, center, 866)


def sound_bed(duration, starts, scenes):
    """Generate an original rain-like texture and low-volume tonal bed."""
    times = np.arange(round(duration*48000)) / 48000
    rng = np.random.default_rng(41)
    noise = rng.normal(0, .012, times.size)
    last = np.r_[0, noise[:-1]]
    sound = noise*.42 + last*.38
    for partial, frequency in enumerate((110, 164.81, 220)):
        swell = .5 + .5*np.sin(2*np.pi*(.08+partial*.043)*times)**2
        sound += np.sin(2*np.pi*frequency*times) * swell * (0.020/(partial+1))
    for mark in starts[1:]:
        window = (times >= mark) & (times < mark+.23)
        local = times[window]-mark
        sound[window] += .031*np.sin(2*np.pi*143*local)*np.exp(-18*local)
    for index, scene in enumerate(scenes):
        if scene.get("cue") not in {"record", "listen"}:
            continue
        end = starts[index+1] if index+1 < len(starts) else duration
        latch = starts[index] + .81*(end-starts[index])
        window = (times >= latch) & (times < latch+.15)
        local = times[window]-latch
        grain = rng.normal(0, 1, local.size)
        sound[window] += .055*(np.sin(local*2*np.pi*325) + .45*grain)*np.exp(-38*local)
    sound *= np.minimum(1, times/.35) * np.minimum(1, (duration-times)/.5)
    return (sound.clip(-1, 1)*32767).astype("<i2")


def render(args, directory):
    scenes = json.loads(args.scenes.read_text())
    if not 2 <= len(scenes) <= args.columns * args.rows:
        raise ValueError("Use at least two scenes, with one atlas panel per scene")
    duration = probe_audio(args.voice)
    marks = args.marks or args.voice.with_suffix(".marks.json")
    starts = json.loads(marks.read_text())
    if len(starts) != len(scenes) or starts[0] != 0 or not all(
        a < b for a, b in zip(starts, [*starts[1:], duration])
    ):
        raise ValueError("Provide one increasing speech start for each scene, beginning at zero.")
    frame_starts = [math.ceil(time*FPS) for time in starts]
    frame_ends = [*frame_starts[1:], math.ceil(duration*FPS)]
    ends = [*starts[1:], duration]
    positions = [
        [(frame/FPS-start)/(end-start) for frame in range(first, stop)]
        for start, end, first, stop in zip(starts, ends, frame_starts, frame_ends)
    ]
    poses = sample_poses(scenes, positions)
    atlas = Image.open(args.atlas).convert("RGB")
    subtitles = []
    panels = []
    w, h = atlas.width//args.columns, atlas.height//args.rows
    for index, scene in enumerate(scenes):
        px, py = index % args.columns * w, index // args.columns * h
        panel = atlas.crop((px, py, px+w, py+h))
        panels.append((CharacterMotion(panel, scene.get("motion", []), poses[index]), masked_art(panel)))
        captions = scene.get("captions", [{
            "at": 0, "thai": scene["thai"], "english": scene["english"], "highlight": index % 3 != 0,
        }])
        caption_times = [caption["at"] for caption in captions]
        if not caption_times or caption_times[0] != 0 or not all(
            first < last for first, last in zip(caption_times, [*caption_times[1:], 1])
        ):
            raise ValueError("Caption times must increase from zero and stay below one.")
        titles = [
            (
                text_image(c["thai"], (15, 26, 11) if c["highlight"] else IVORY, 30, True, directory),
                text_image(c["english"], IVORY, 17, False, directory),
                c["highlight"],
            )
            for c in captions
        ]
        subtitles.append((label_graphic(scene["label"], index, directory), caption_times, titles))
    watermark = text_image(args.watermark, (156, 178, 163), 14, True, directory) if args.watermark else None
    bed = Path(directory) / "bed.pcm"
    bed.write_bytes(sound_bed(duration, starts, scenes).tobytes())
    command = [
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{WIDTH}x{HEIGHT}", "-framerate", str(FPS), "-i", "pipe:0",
        "-i", str(args.voice), "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", str(bed),
        "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=.94[a]",
        "-map", "0:v", "-map", "[a]", "-vf", "scale=1080:1920:flags=lanczos",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(args.output),
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for frame in range(math.ceil(duration*FPS)):
            moment = frame/FPS
            index = bisect_right(starts, moment)-1
            length = (starts[index+1] if index+1 < len(starts) else duration) - starts[index]
            local = moment-starts[index]
            motion, base = panels[index]
            panel = motion.frame(frame-frame_starts[index])
            focus = float(scenes[index].get("focus", .5))
            label, caption_times, titles = subtitles[index]
            cut = bisect_right(caption_times, local/length)-1
            thai, english, highlight = titles[cut]
            canvas = scene_art(panel, focus, local, local/length, index, base, scenes[index].get("cue"), cut)
            add_graphics(canvas, label, thai, english, watermark, local, highlight)
            encoder.stdin.write(canvas.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg could not encode the video")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scenes", "atlas", "voice", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--marks", type=Path)
    parser.add_argument("--watermark", default="")
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--rows", type=int, default=2)
    args = parser.parse_args()
    if args.columns < 1 or args.rows < 1:
        parser.error("Atlas grid dimensions must be positive")
    with TemporaryDirectory() as directory:
        fonts = Path(__file__).resolve().parents[1] / "fonts"
        config = Path(directory) / "fonts.conf"
        config.write_text(
            '<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">'
            f'<fontconfig><dir>{escape(str(fonts))}</dir>'
            f'<cachedir>{escape(directory)}</cachedir></fontconfig>'
        )
        os.environ["FONTCONFIG_FILE"] = str(config)
        render(args, directory)


if __name__ == "__main__":
    main()
