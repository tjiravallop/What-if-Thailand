"""Render one immutable visual artifact, verifying before publication."""
import tempfile
import time
from pathlib import Path

from .cache import check_cache_hit, write_cache_meta
from .safety import exclusive
from ..producers.custom_html import render_custom_html_shot
from ..producers.f3_rig import render_f3_rig_shot
from ..producers.media_asset import render_media_asset_shot


def shot_report(item, meta=None):
    shot = item['shot']
    result = {field: shot[field] for field in
              ('shot_id', 'producer', 'start_frame', 'end_frame', 'duration_frames')}
    result.update(cache_key=item['cache_key'], artifact_path=str(item['media_path']),
                  cache_status='HIT', render_ms=0.0)
    if meta:
        result.update(cache_status='MISS', render_ms=meta['render_ms'],
                      size_bytes=meta['size_bytes'], sha256=meta['sha256'])
    return result


def produce(item, manifest, codec, browser, server):
    shot = item['shot']
    media = item['media_path']
    metadata = item['meta_path']
    key = item['cache_key']
    with exclusive(media):
        def valid(root):
            return check_cache_hit(shot, key, codec, manifest['fps'], manifest['resolution'], root)[0]

        if valid(media.parent.parent):
            return shot_report(item)
        with tempfile.TemporaryDirectory(dir=media.parent, prefix='.worker-') as folder:
            root = Path(folder)
            tmp = root / 'shots' / media.name
            tmp.parent.mkdir()
            start = time.perf_counter()
            args = shot, manifest, tmp, codec
            if shot['producer'] == 'media_asset':
                extra = render_media_asset_shot(*args)
            else:
                render = {'f3_rig': render_f3_rig_shot, 'custom_html': render_custom_html_shot}
                extra = render[shot['producer']](*args, browser, server)
            elapsed = (time.perf_counter() - start) * 1000
            info = tmp.with_name(metadata.name)
            meta = write_cache_meta(tmp, info, shot, key, codec, item['deps'], elapsed, extra)
            if not valid(root):
                raise RuntimeError(f'Invalid intermediate {tmp.name}')
            tmp.replace(media)
            info.replace(metadata)
            return shot_report(item, meta)
