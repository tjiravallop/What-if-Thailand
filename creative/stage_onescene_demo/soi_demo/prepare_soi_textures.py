"""Prepare generated outdoor Bangkok soi & BTS F3 texture plates for Three.js.

- shophouse_right_raw.jpg -> shophouse_right.png (RGBA, top-down BFS sky key) + preview
- bts_skywalk_raw.jpg     -> bts_skywalk.png (RGBA, full-border BFS sky/archway key) + preview
- leaf_raw.jpg            -> leaf.png (RGBA, full-border BFS key, trimmed w/ padding)
- taxi_side_raw.jpg       -> taxi_side.png (RGBA, full-border BFS key, trimmed w/ padding)
- wet_asphalt_raw.jpg     -> wet_asphalt.png (RGB)
"""
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

TEX_DIR = Path(__file__).resolve().parent / 'textures'


def _bfs_key(src_path: Path, dst_path: Path, *, mode='full', white_thr=236, sat_thr=20,
             trim=False, pad_px=12, preview_path: Path = None):
    im = Image.open(src_path).convert('RGBA')
    arr = np.array(im, dtype=np.uint8)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.int16)
    is_bg = (
        (rgb[:, :, 0] >= white_thr)
        & (rgb[:, :, 1] >= white_thr)
        & (rgb[:, :, 2] >= white_thr)
        & ((rgb.max(axis=2) - rgb.min(axis=2)) <= sat_thr)
    )
    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    def seed(y, x):
        if is_bg[y, x] and not visited[y, x]:
            visited[y, x] = True
            q.append((y, x))

    if mode == 'top':
        for x in range(w):
            seed(0, x)
        for y in range(int(h * 0.36)):
            seed(y, 0)
            seed(y, w - 1)
    else:
        for x in range(w):
            seed(0, x)
            seed(h - 1, x)
        for y in range(h):
            seed(y, 0)
            seed(y, w - 1)

    while q:
        y, x = q.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0, 255).astype(np.float32)
    # 1px soft feather only on light pixels touching keyed background
    pad = np.pad(visited, 1, mode='edge')
    touches = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    near_edge = (~visited) & touches & (rgb.min(axis=2) > 190) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 32)
    alpha[near_edge] *= 0.35

    arr[:, :, 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr, mode='RGBA')

    if trim:
        bbox = out.getbbox()
        if bbox:
            x0 = max(0, bbox[0] - pad_px)
            y0 = max(0, bbox[1] - pad_px)
            x1 = min(w, bbox[2] + pad_px)
            y1 = min(h, bbox[3] + pad_px)
            out = out.crop((x0, y0, x1, y1))

    out.save(dst_path, optimize=True)
    pct = float(visited.mean() * 100)
    print(f'keyed {dst_path.name}: {out.size[0]}x{out.size[1]}, bg={pct:.1f}%')

    if preview_path is not None:
        pw, ph = out.size
        bg = Image.new('RGBA', (pw, ph))
        draw = ImageDraw.Draw(bg)
        for y in range(ph):
            t = y / max(1, ph - 1)
            r = int(62 + (220 - 62) * t)
            g = int(42 + (115 - 42) * t)
            b = int(96 + (72 - 96) * t)
            draw.line([(0, y), (pw, y)], fill=(r, g, b, 255))
        bg.alpha_composite(out)
        bg.convert('RGB').save(preview_path, quality=90)


def _clean_bts_windows(dst_path: Path, preview_path: Path):
    im = Image.open(dst_path).convert('RGBA')
    arr = np.array(im, dtype=np.uint8)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.int16)
    # Upper skywalk open window bays sit inside y ∈ [0.24h, 0.36h] and are pure neutral white
    band = np.zeros((h, w), dtype=bool)
    band[int(h * 0.24):int(h * 0.36), :] = True
    pure_w = band & (rgb[:, :, 0] >= 244) & (rgb[:, :, 1] >= 244) & (rgb[:, :, 2] >= 244) & (
        (rgb.max(axis=2) - rgb.min(axis=2)) <= 10
    )
    arr[pure_w, 3] = 0
    out = Image.fromarray(arr, mode='RGBA')
    out.save(dst_path, optimize=True)
    bg = Image.new('RGBA', (w, h))
    draw = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / max(1, h - 1)
        draw.line([(0, y), (w, y)], fill=(int(62 + 158 * t), int(42 + 73 * t), int(96 - 24 * t), 255))
    bg.alpha_composite(out)
    bg.convert('RGB').save(preview_path, quality=90)
    print(f'cleaned bts windows: {int(pure_w.sum())} px')


def _clean_taxi_halo(dst_path: Path, preview_path: Path):
    im = Image.open(dst_path).convert('RGBA')
    arr = np.array(im, dtype=np.uint8)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.int16)
    # Key outer diffuse white-cream halo around rooftop TAXI box (keep crisp box itself!)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    top_band = np.zeros((h, w), dtype=bool)
    top_band[:int(h * 0.145), :] = True
    # Flood-fill from top edge through light cream halo pixels (sat<=55, min>=215)
    is_halo = top_band & (rgb.min(axis=2) >= 210) & (sat <= 60)
    # Stop cleanly before the dark TAXI sign border / yellow-amber solid fill
    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if arr[0, x, 3] == 0:
            visited[0, x] = True
            q.append((0, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < int(h * 0.145) and 0 <= nx < w and not visited[ny, nx]:
                if arr[ny, nx, 3] == 0 or is_halo[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
    arr[visited, 3] = 0
    out = Image.fromarray(arr, mode='RGBA')
    out.save(dst_path, optimize=True)
    bg = Image.new('RGBA', (w, h))
    draw = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / max(1, h - 1)
        draw.line([(0, y), (w, y)], fill=(int(62 + 158 * t), int(42 + 73 * t), int(96 - 24 * t), 255))
    bg.alpha_composite(out)
    bg.convert('RGB').save(preview_path, quality=90)
    print(f'cleaned taxi halo: {int(visited.sum())} px')


def main():
    _bfs_key(
        TEX_DIR / 'shophouse_right_raw.jpg',
        TEX_DIR / 'shophouse_right.png',
        mode='top',
        preview_path=TEX_DIR / 'shophouse_right_preview.jpg',
    )
    _bfs_key(
        TEX_DIR / 'bts_skywalk_raw.jpg',
        TEX_DIR / 'bts_skywalk.png',
        mode='full',
        white_thr=240,
        sat_thr=16,
        preview_path=TEX_DIR / 'bts_skywalk_preview.jpg',
    )
    _clean_bts_windows(TEX_DIR / 'bts_skywalk.png', TEX_DIR / 'bts_skywalk_preview.jpg')
    _bfs_key(
        TEX_DIR / 'leaf_raw.jpg',
        TEX_DIR / 'leaf.png',
        mode='full',
        trim=True,
        pad_px=16,
        preview_path=TEX_DIR / 'leaf_preview.jpg',
    )
    _bfs_key(
        TEX_DIR / 'taxi_side_raw.jpg',
        TEX_DIR / 'taxi_side.png',
        mode='full',
        white_thr=240,
        sat_thr=14,
        trim=True,
        pad_px=12,
        preview_path=TEX_DIR / 'taxi_side_preview.jpg',
    )
    _clean_taxi_halo(TEX_DIR / 'taxi_side.png', TEX_DIR / 'taxi_side_preview.jpg')
    asphalt = Image.open(TEX_DIR / 'wet_asphalt_raw.jpg').convert('RGB')
    asphalt.save(TEX_DIR / 'wet_asphalt.png', optimize=True)
    print(f'saved wet_asphalt.png: {asphalt.size[0]}x{asphalt.size[1]}')


if __name__ == '__main__':
    main()
