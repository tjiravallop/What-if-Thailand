"""Prepare generated F3 orthographic texture plates for Three.js mapping.

- bangkok_street_raw.jpg -> bangkok_street.png (RGBA, flood-fill keys connected white sky from top edge + 1px soft feather)
- steamer_raw.jpg -> steamer.png (RGB cropped cleanly to the cabinet border, no white corner margins)
- cooler_raw.jpg -> cooler.png (PNG, keeps full 4-door glass beverage cooler body cleanly framed)
- snacks_raw.jpg -> snacks.png (PNG)
- counter_wall_raw.jpg -> counter_wall.png (PNG)
"""
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

TEX_DIR = Path(__file__).resolve().parent / 'textures'


def key_top_sky(src_path: Path, dst_path: Path, preview_path: Path):
    im = Image.open(src_path).convert('RGBA')
    arr = np.array(im, dtype=np.uint8)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.int16)
    # Near-white pure sky pixels
    is_white = (rgb[:, :, 0] > 235) & (rgb[:, :, 1] > 235) & (rgb[:, :, 2] > 235) & (
        (rgb.max(axis=2) - rgb.min(axis=2)) < 22
    )
    # BFS flood fill strictly from top row (y=0) so white building details/ACs/windows stay solid!
    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_white[0, x]:
            visited[0, x] = True
            q.append((0, x))
    # Also seed side borders in the top 30% where sky connects around poles/wires
    for y in range(int(h * 0.36)):
        for x in (0, w - 1):
            if is_white[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_white[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0, 255).astype(np.float32)
    # Soft 1px feather only along the sky-building boundary to eliminate white halo
    pad = np.pad(visited, 1, mode='edge')
    touches_sky = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    near_edge = (~visited) & touches_sky & (rgb.min(axis=2) > 195)
    alpha[near_edge] *= 0.35

    arr[:, :, 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr, mode='RGBA')
    out.save(dst_path, optimize=True)

    # Generate sunset-composited verification preview
    bg = Image.new('RGBA', (w, h))
    draw = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(81 + (255 - 81) * t)
        g = int(45 + (123 - 45) * t)
        b = int(109 + (59 - 109) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b, 255))
    bg.alpha_composite(out)
    bg.convert('RGB').save(preview_path, quality=90)
    sky_pct = float(visited.mean() * 100)
    print(f'keyed {dst_path.name}: {w}x{h}, sky={sky_pct:.1f}%')


def prepare_steamer(src_path: Path, dst_path: Path):
    im = Image.open(src_path).convert('RGB')
    w, h = im.size
    # Trim the tiny outer white margin around the rounded red metallic frame
    crop_box = (int(w * 0.042), int(h * 0.045), int(w * 0.958), int(h * 0.975))
    out = im.crop(crop_box)
    out.save(dst_path, optimize=True)
    print(f'cropped {dst_path.name}: {out.size[0]}x{out.size[1]}')


def prepare_cooler(src_path: Path, dst_path: Path):
    im = Image.open(src_path).convert('RGB')
    w, h = im.size
    # Crop just below the abstract lightbox graphics so the 4 brushed-steel doors fill 100% cleanly!
    crop_box = (0, int(h * 0.145), w, h)
    out = im.crop(crop_box)
    out.save(dst_path, optimize=True)
    print(f'cropped {dst_path.name}: {out.size[0]}x{out.size[1]}')


def copy_as_png(src_path: Path, dst_path: Path):
    im = Image.open(src_path).convert('RGB')
    im.save(dst_path, optimize=True)
    print(f'saved {dst_path.name}: {im.size[0]}x{im.size[1]}')


def main():
    key_top_sky(
        TEX_DIR / 'bangkok_street_raw.jpg',
        TEX_DIR / 'bangkok_street.png',
        TEX_DIR / 'bangkok_street_preview.jpg',
    )
    prepare_steamer(TEX_DIR / 'steamer_raw.jpg', TEX_DIR / 'steamer.png')
    prepare_cooler(TEX_DIR / 'cooler_raw.jpg', TEX_DIR / 'cooler.png')
    copy_as_png(TEX_DIR / 'snacks_raw.jpg', TEX_DIR / 'snacks.png')
    copy_as_png(TEX_DIR / 'counter_wall_raw.jpg', TEX_DIR / 'counter_wall.png')


if __name__ == '__main__':
    main()
