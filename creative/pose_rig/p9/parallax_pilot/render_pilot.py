"""03 Move — F3 Parallax + P9 Pilot (5s @ 24fps, 540x960 preview).

Uses existing F3Rig / P9 cast (01A) and 02's B02_EP02_SHOPS_ALLEY_DAY FAR/MID/NEAR
without modifying any Rig, Engine, or EP001 files.
"""

import base64
import hashlib
import json
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
SCENE_DIR = ROOT / "creative/environments/handoff/B02_EP02_SHOPS_ALLEY_DAY"
RIG_JS = ROOT / "creative/pose_rig/output/f3-rig.js"
OUT_DIR = Path(__file__).resolve().parent

W, H = 540, 960
FPS = 24
FRAMES = 120  # 5.0 seconds
MP4_OUT = OUT_DIR / "B02_EP02_SHOPS_ALLEY_DAY_P9_pilot_540x960.mp4"
STILL_OUT = OUT_DIR / "B02_EP02_SHOPS_ALLEY_DAY_P9_pilot_still.png"
META_OUT = OUT_DIR / "pilot_meta.json"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _b64_png(p: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def main():
    for req in (SCENE_DIR / "far.png", SCENE_DIR / "mid.png", SCENE_DIR / "near.png", RIG_JS):
        assert req.is_file(), f"Missing required input: {req}"

    far_url = _b64_png(SCENE_DIR / "far.png")
    mid_url = _b64_png(SCENE_DIR / "mid.png")
    near_url = _b64_png(SCENE_DIR / "near.png")

    html = """<!doctype html>
<html><head><meta charset="utf-8"></head>
<body style="margin:0;background:#000">
<canvas id="c" width="540" height="960"></canvas>
<script>
window.initPilot = async ({farUrl, midUrl, nearUrl}) => {
  const load = (u) => new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = rej;
    im.src = u;
  });
  const [far, mid, near] = await Promise.all([load(farUrl), load(midUrl), load(nearUrl), F3Rig.ready]);
  window._pilot = {far, mid, near};
  return true;
};

window.renderPilotFrame = (frameIdx) => {
  const {far, mid, near} = window._pilot;
  const c = document.getElementById('c');
  const ctx = c.getContext('2d');
  const u = frameIdx / 119; // 0..1 across 120 frames (5s @ 24fps)
  const smooth = u * u * (3 - 2 * u);

  // Subtle camera pan in 1080x1920 master coordinates (-110px -> +110px, zero gap within +/-180px)
  const camDx = -110 + 220 * smooth;

  ctx.save();
  ctx.clearRect(0, 0, 540, 960);
  ctx.scale(0.5, 0.5); // Author in exact 1080x1920 master coordinates, output crisp 540x960

  // 1) FAR (1.00x parallax)
  const farOx = Math.round(-260 - camDx * 1.00);
  ctx.drawImage(far, farOx, 0);

  // 2) MID (1.05x parallax: utility box + BMA trash bins on left curb)
  const midOx = Math.round(-260 - camDx * 1.05);
  ctx.drawImage(mid, midOx, 0);

  // 3) Actor walks naturally along alley ground plane (perspective-matched worldX, floorY, scale)
  const tSec = frameIdx / 24;
  const worldX = 480 + 560 * u;       // crosses open alley road cleanly from left-mid to right-mid
  const floorY = 1635 - 155 * u;      // follows alley perspective slope
  const actorScale = 1.62 - 0.24 * u; // natural perspective shrink as she walks down the alley
  const actorScreenX = worldX - 260 - camDx * 1.08;

  // Ground contact shadow angled bottom-right matching upper-left midday daylight
  ctx.save();
  ctx.translate(actorScreenX + 26 * actorScale, floorY + 8);
  ctx.scale(1.0, 0.26);
  const shGrad = ctx.createRadialGradient(0, 0, 12, 0, 0, 96 * actorScale);
  shGrad.addColorStop(0, 'rgba(34, 48, 62, 0.42)');
  shGrad.addColorStop(0.65, 'rgba(34, 48, 62, 0.20)');
  shGrad.addColorStop(1, 'rgba(34, 48, 62, 0)');
  ctx.fillStyle = shGrad;
  ctx.beginPath();
  ctx.arc(0, 0, 96 * actorScale, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Render live P9 character (01A Office Worker, nativeProfile R02, natural walk)
  const pose = F3Rig.atTime('walk', tSec, {profile: 'R02'});
  F3Rig.draw(ctx, pose, {
    x: actorScreenX,
    y: floorY,
    scale: actorScale,
    flip: false,
    character: '01',
    variant: 'A',
    expression: 'neutral',
    shadow: false,
    props: true,
  });

  // 4) NEAR (1.25x parallax: foreground streetlight pole + overhead Thai cables pass in front)
  const nearOx = Math.round(-260 - camDx * 1.25);
  ctx.drawImage(near, nearOx, 0);

  ctx.restore();
  return c.toDataURL('image/png').split(',')[1];
};
</script>
</body></html>"""

    ff = subprocess.Popen(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "-framerate",
            str(FPS),
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(MP4_OUT),
        ],
        stdin=subprocess.PIPE,
    )

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        page.set_content(html)
        page.add_script_tag(path=str(RIG_JS))
        page.evaluate("window.initPilot", {"farUrl": far_url, "midUrl": mid_url, "nearUrl": near_url})

        for i in range(FRAMES):
            b64 = page.evaluate("window.renderPilotFrame", i)
            png_bytes = base64.b64decode(b64)
            if i == 54:  # Mid-stride sample still
                STILL_OUT.write_bytes(png_bytes)
            ff.stdin.write(png_bytes)
        browser.close()

    ff.stdin.close()
    rc = ff.wait()
    assert rc == 0, f"ffmpeg exited with {rc}"

    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,nb_frames,r_frame_rate,duration",
                "-of",
                "json",
                str(MP4_OUT),
            ],
            text=True,
        )
    )["streams"][0]

    meta = {
        "pilot": "B02_EP02_SHOPS_ALLEY_DAY_P9_parallax",
        "source_02_commit": "cd2b7af092bab23d98f3b370f3ad82e32b1ec57c",
        "scene_id": "B02_EP02_SHOPS_ALLEY_DAY",
        "character": {"id": "01", "variant": "A", "profile": "R02", "action": "walk"},
        "parallax_factors": {"far": 1.0, "mid": 1.05, "actor": 1.08, "near": 1.25},
        "camera_pan_x_px_master": [-110, 110],
        "render": {"width": W, "height": H, "fps": FPS, "frames": FRAMES, "duration_s": FRAMES / FPS},
        "layer_sha256": {
            "far": _sha(SCENE_DIR / "far.png"),
            "mid": _sha(SCENE_DIR / "mid.png"),
            "near": _sha(SCENE_DIR / "near.png"),
        },
        "outputs": {
            "mp4": MP4_OUT.name,
            "mp4_sha256": _sha(MP4_OUT),
            "mp4_bytes": MP4_OUT.stat().st_size,
            "still": STILL_OUT.name,
            "still_sha256": _sha(STILL_OUT),
        },
        "ffprobe": probe,
    }
    META_OUT.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"RENDER OK: {MP4_OUT.name} ({probe['width']}x{probe['height']}, {probe['nb_frames']} frames, {probe['r_frame_rate']} fps, {MP4_OUT.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
