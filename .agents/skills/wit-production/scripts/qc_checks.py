"""Lightweight non-blocking [WARN] QA checks for WIT studio.py (inspired by whatif-flat checks).

Checks run with zero extra browser render passes and zero extra Python dependencies:
  - subtitle style (contrast + TikTok/Reels/Shorts safe margins)
  - Thai subtitles (word-boundary line breaks via Node Intl.Segmenter('th'), reading speed, censor beep sync)
  - head & layout (frame edge clip, active subtitle lane overlap, stacked hero heads)
  - motion (abrupt joint angle jumps within a shot, long static hero holds)
"""
from __future__ import annotations

import json
import math
import re
import shutil
import subprocess as sp
from collections import defaultdict
from pathlib import Path

PLAY_RES_X = 384.0
PLAY_RES_Y = 288.0

_SRT_TIME_RE = re.compile(r'(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})')
_REDACT_RE = re.compile(r'\[(?:ติ๊ด!?|beep|บี๊บ|เซนเซอร์|\.{2,}|[*#]{2,})\]', re.IGNORECASE)


def _to_sec(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def parse_srt(srt_text: str) -> list[dict]:
    """Parse SRT text into [{idx, t0, t1, text, lines}]."""
    cues: list[dict] = []
    if not srt_text or not srt_text.strip():
        return cues
    blocks = re.split(r'\r?\n\r?\n+', srt_text.strip())
    for block in blocks:
        rows = [r for r in block.splitlines() if r.strip()]
        if len(rows) < 2:
            continue
        time_idx = 1 if _SRT_TIME_RE.match(rows[1].strip()) else (0 if _SRT_TIME_RE.match(rows[0].strip()) else -1)
        if time_idx < 0:
            continue
        m = _SRT_TIME_RE.match(rows[time_idx].strip())
        if not m:
            continue
        g = m.groups()
        t0 = _to_sec(g[0], g[1], g[2], g[3])
        t1 = _to_sec(g[4], g[5], g[6], g[7])
        lines = rows[time_idx + 1:]
        cues.append({
            'idx': len(cues) + 1,
            't0': t0,
            't1': t1,
            'lines': lines,
            'text': '\n'.join(lines),
        })
    return cues


def _hex_lum(hex_or_ass: str) -> float | None:
    """Return WCAG relative luminance for #RRGGBB or ASS &HAABBGGRR / &HBBGGRR."""
    s = str(hex_or_ass or '').strip()
    r = g = b = None
    m = re.fullmatch(r'#?([0-9a-fA-F]{6})', s)
    if m:
        v = int(m.group(1), 16)
        r, g, b = (v >> 16) & 255, (v >> 8) & 255, v & 255
    else:
        m2 = re.fullmatch(r'&H(?:[0-9a-fA-F]{2})?([0-9a-fA-F]{6})&?', s, re.IGNORECASE)
        if m2:
            # ASS stores BGR
            v = int(m2.group(1), 16)
            b, g, r = (v >> 16) & 255, (v >> 8) & 255, v & 255
    if r is None:
        return None

    def lin(c: int) -> float:
        x = c / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contrast_ratio(c1: str, c2: str) -> float | None:
    l1, l2 = _hex_lum(c1), _hex_lum(c2)
    if l1 is None or l2 is None:
        return None
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def _check_thai_line_breaks(cues: list[dict]) -> tuple[list[dict], bool]:
    """Use Node Intl.Segmenter('th', word) to detect Thai words split across line breaks."""
    multiline = [c for c in cues if len(c['lines']) >= 2]
    if not multiline:
        return [], True
    node = shutil.which('node')
    if not node:
        return [], False
    script = r"""
const fs = require('fs');
const cues = JSON.parse(fs.readFileSync(0, 'utf8'));
const seg = new Intl.Segmenter('th', { granularity: 'word' });
const issues = [];
for (const c of cues) {
  for (let i = 0; i < c.lines.length - 1; i++) {
    const a = c.lines[i].replace(/\s+$/u, '');
    const b = c.lines[i + 1].replace(/^\s+/u, '');
    if (!a || !b) continue;
    // Skip explicit punctuation/bracket breaks
    if (/[\s.,!?;:\u2026)\]」』"']$/u.test(a) || /^[\s.,!?;:\u2026(\[「『"']/u.test(b)) continue;
    const joined = a + b;
    const splitAt = a.length;
    const bounds = new Set([0, joined.length]);
    for (const s of seg.segment(joined)) {
      bounds.add(s.index);
      bounds.add(s.index + s.segment.length);
    }
    if (!bounds.has(splitAt)) {
      // Find the split word for readable report
      let word = '';
      for (const s of seg.segment(joined)) {
        if (s.index < splitAt && splitAt < s.index + s.segment.length) {
          word = s.segment;
          break;
        }
      }
      issues.push({
        code: 'SUB_WORD_BREAK',
        cue: c.idx,
        t0: c.t0,
        t1: c.t1,
        message: `Cue #${c.idx} (${c.t0.toFixed(2)}s) splits Thai word "${word}" across line break`,
      });
    }
  }
}
process.stdout.write(JSON.stringify(issues));
"""
    proc = sp.run(
        [node, '-e', script],
        input=json.dumps(multiline, ensure_ascii=False),
        text=True,
        encoding='utf-8',
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        return [], False
    return json.loads(proc.stdout or '[]'), True


def subtitle_lane_box(width: int = 1080, height: int = 1920, margin_v: float = 52,
                      margin_l: float = 12, margin_r: float = 12, font_size: float = 12,
                      lines: int = 2) -> tuple[float, float, float, float]:
    """Estimate burned-in libass subtitle box in logical canvas coordinates (PlayRes 384x288)."""
    sx = width / PLAY_RES_X
    sy = height / PLAY_RES_Y
    bottom_y = height - margin_v * sy
    line_h = font_size * 1.45 * sy
    top_y = bottom_y - line_h * max(1, lines)
    return (margin_l * sx, top_y, width - margin_r * sx, bottom_y)


def check_subtitle_style(sub_style: dict, burn: bool, width: int = 1080) -> list[dict]:
    """Check subtitle contrast, outline thickness, and TikTok/Reels/Shorts right safe margin."""
    warnings: list[dict] = []
    if not burn:
        return warnings
    outline = float(sub_style.get('Outline', 1))
    font_size = float(sub_style.get('FontSize', 12))
    margin_r = float(sub_style.get('MarginR', 12))
    fill = sub_style.get('PrimaryColour', '#FFFFFF')
    outline_col = sub_style.get('OutlineColour', '#000000')

    right_px = margin_r * (width / PLAY_RES_X)
    safe_right_px = width * 0.08  # ~86px on 1080px for vertical platform UI icons
    if right_px < safe_right_px:
        warnings.append({
            'code': 'SUB_MARGIN_R',
            'message': (
                f'Subtitle MarginR={margin_r:g} (~{right_px:.0f}px on {width}px) is tighter than '
                f'{safe_right_px:.0f}px vertical Shorts/Reels/TikTok right-side UI safe zone'
            ),
        })
    if outline < 1.0:
        warnings.append({
            'code': 'SUB_OUTLINE_THIN',
            'message': f'Subtitle Outline={outline:g} (< 1.0) may reduce legibility over bright scenes',
        })
    ratio = _contrast_ratio(fill, outline_col)
    if ratio is not None and ratio < 4.5:
        warnings.append({
            'code': 'SUB_CONTRAST_LOW',
            'message': f'Subtitle fill/outline contrast ratio {ratio:.1f}:1 is below 4.5:1 ({fill} vs {outline_col})',
        })
    if font_size < 10:
        warnings.append({
            'code': 'SUB_FONT_SMALL',
            'message': f'Subtitle FontSize={font_size:g} may be hard to read on phone screens',
        })
    return warnings


def check_subtitles(srt_text: str, timeline: list[dict], tracks: list[dict] | None = None,
                    sub_style: dict | None = None, width: int = 1080, fps: int = 24) -> list[dict]:
    """Validate SRT timing, Thai word-boundary breaks, reading speed, safe line length, and beep sync."""
    warnings: list[dict] = []
    cues = parse_srt(srt_text)
    if not cues:
        return warnings

    style = sub_style or {}
    margin_l = float(style.get('MarginL', 12))
    margin_r = float(style.get('MarginR', 12))
    font_size = float(style.get('FontSize', 12))
    avail_px = width - (margin_l + margin_r) * (width / PLAY_RES_X)
    # Approximate Thai glyph advance width (~0.56 * rendered px size)
    px_size = font_size * (width / PLAY_RES_X)
    max_chars_est = max(14, int(avail_px / max(1.0, px_size * 0.56)))

    word_issues, seg_ok = _check_thai_line_breaks(cues)
    warnings.extend(word_issues)
    if not seg_ok and any(len(c['lines']) >= 2 for c in cues):
        warnings.append({
            'code': 'SUB_SEGMENTER_SKIPPED',
            'message': 'Skipped Thai word-boundary check (Node.js Intl.Segmenter unavailable)',
        })

    prev_end = -1.0
    for c in cues:
        dur = c['t1'] - c['t0']
        plain = c['text'].replace('\n', '')
        visible_len = len(re.sub(r'[\u0E31\u0E34-\u0E3A\u0E47-\u0E4E\s]', '', plain))
        if c['t0'] < prev_end - 0.01:
            warnings.append({
                'code': 'SUB_OVERLAP',
                'cue': c['idx'],
                't0': c['t0'],
                't1': c['t1'],
                'message': f'Cue #{c["idx"]} starts at {c["t0"]:.2f}s before previous cue ended ({prev_end:.2f}s)',
            })
        prev_end = max(prev_end, c['t1'])
        if dur > 0 and visible_len >= 8 and (visible_len / dur) > 22.0:
            warnings.append({
                'code': 'SUB_FAST_READ',
                'cue': c['idx'],
                't0': c['t0'],
                't1': c['t1'],
                'message': f'Cue #{c["idx"]} reading speed ~{visible_len / dur:.1f} chars/s (> 22) in {dur:.2f}s',
            })
        for li, line in enumerate(c['lines'], 1):
            vis_line = len(re.sub(r'[\u0E31\u0E34-\u0E3A\u0E47-\u0E4E]', '', line))
            if vis_line > max_chars_est:
                warnings.append({
                    'code': 'SUB_LINE_LONG',
                    'cue': c['idx'],
                    't0': c['t0'],
                    't1': c['t1'],
                    'message': f'Cue #{c["idx"]} line {li} (~{vis_line} base chars) may wrap inside safe width (~{max_chars_est})',
                })

    # Censor beep ↔ subtitle redaction sync
    beeps = [tr for tr in (tracks or []) if 'beep' in tr]
    shot_by_id = {s['id']: s for s in timeline}
    for shot in timeline:
        s0, s1 = shot['start'] / fps, shot['end'] / fps
        shot_cues = [c for c in cues if c['t1'] > s0 + 0.02 and c['t0'] < s1 - 0.02]
        shot_beeps = [b for b in beeps if shot['start'] <= b['at'] < shot['end']]
        has_redact = any(_REDACT_RE.search(c['text']) for c in shot_cues)
        if shot_beeps and not has_redact:
            warnings.append({
                'code': 'CENSOR_SUB_MISSING',
                'shot': shot['id'],
                'message': f'{shot["id"]}: has censor beep ({len(shot_beeps)}) without [ติ๊ด!] / redacted text in captions',
            })
        elif has_redact and not shot_beeps:
            warnings.append({
                'code': 'CENSOR_BEEP_MISSING',
                'shot': shot['id'],
                'message': f'{shot["id"]}: has [ติ๊ด!] / redacted caption without matching censor beep track',
            })

    # Suppress unused variable lint
    _ = shot_by_id
    return warnings


def _iou_area_ratio(a: dict, b: dict) -> float:
    ix0, iy0 = max(a['x0'], b['x0']), max(a['y0'], b['y0'])
    ix1, iy1 = min(a['x1'], b['x1']), min(a['y1'], b['y1'])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    inter = (ix1 - ix0) * (iy1 - iy0)
    area_a = max(1.0, (a['x1'] - a['x0']) * (a['y1'] - a['y0']))
    area_b = max(1.0, (b['x1'] - b['x0']) * (b['y1'] - b['y0']))
    return inter / min(area_a, area_b)


def _overlaps_box(a: dict, box: tuple[float, float, float, float], pad: float = 0.0) -> bool:
    bx0, by0, bx1, by1 = box
    return not (a['x1'] + pad <= bx0 or a['x0'] - pad >= bx1 or a['y1'] + pad <= by0 or a['y0'] - pad >= by1)


def _wrap_angle(d: float) -> float:
    return (d + math.pi) % (2 * math.pi) - math.pi


def _summarize_events(events: list[dict], key_fn, msg_fn) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for ev in events:
        groups[key_fn(ev)].append(ev)
    out = []
    for k, items in groups.items():
        frames = sorted({it['frame'] for it in items})
        out.append(msg_fn(k, items, frames[0], frames[-1], len(frames)))
    return out


def check_layout_and_heads(qa_frames: list[dict], srt_text: str, sub_style: dict | None = None,
                           burn: bool = True, width: int = 1080, height: int = 1920,
                           fps: int = 24, pad: float = 8.0) -> list[dict]:
    """Check hero/mid head boxes against frame edges, active subtitle lane, and stacked heads."""
    if not qa_frames:
        return []
    style = sub_style or {}
    margin_v = float(style.get('MarginV', 52))
    margin_l = float(style.get('MarginL', 12))
    margin_r = float(style.get('MarginR', 12))
    font_size = float(style.get('FontSize', 12))
    cues = parse_srt(srt_text) if burn else []

    edge_events = []
    sub_events = []
    stack_events = []

    for rec in sorted(qa_frames, key=lambda r: r.get('frame', 0)):
        f = rec.get('frame', 0)
        t = f / fps
        sid = rec.get('shot', '')
        heads = rec.get('heads', [])
        active_cues = [c for c in cues if c['t0'] <= t < c['t1']]
        sub_lines = max((len(c['lines']) for c in active_cues), default=0)
        sub_box = subtitle_lane_box(width, height, margin_v, margin_l, margin_r, font_size, sub_lines) if sub_lines else None

        non_far_heads = []
        for h in heads:
            layer = h.get('layer', 'hero')
            sil = bool(h.get('sil', False))
            if layer == 'far' and sil:
                continue
            if layer == 'hero' or (layer == 'mid' and not sil):
                non_far_heads.append(h)
                if h['x0'] < 0 or h['x1'] > width or h['y0'] < 0 or h['y1'] > height:
                    sides = []
                    if h['x0'] < 0:
                        sides.append('left')
                    if h['x1'] > width:
                        sides.append('right')
                    if h['y0'] < 0:
                        sides.append('top')
                    if h['y1'] > height:
                        sides.append('bottom')
                    edge_events.append({
                        'frame': f, 'shot': sid, 'actor': h.get('actor', '?'),
                        'side': '/'.join(sides),
                    })
                if sub_box and _overlaps_box(h, sub_box, pad=pad):
                    sub_events.append({
                        'frame': f, 'shot': sid, 'actor': h.get('actor', '?'),
                    })

        for i in range(len(non_far_heads)):
            for j in range(i + 1, len(non_far_heads)):
                ha, hb = non_far_heads[i], non_far_heads[j]
                id_a, id_b = str(ha.get('actor', '')), str(hb.get('actor', ''))
                if id_a == id_b or id_a.split('#')[0] == id_b.split('#')[0]:
                    continue
                ratio = _iou_area_ratio(ha, hb)
                if ratio > 0.35:
                    stack_events.append({
                        'frame': f, 'shot': sid,
                        'pair': f"{ha.get('actor', '?')}+{hb.get('actor', '?')}",
                        'ratio': ratio,
                    })

    warnings: list[dict] = []
    warnings.extend(_summarize_events(
        edge_events,
        lambda e: (e['shot'], e['actor'], e['side']),
        lambda k, items, f0, f1, cnt: {
            'code': 'HEAD_CLIPPED', 'shot': k[0], 'actor': k[1],
            'message': f'{k[0]} ({k[1]}): head clipped on {k[2]} edge ({cnt}f, f{f0}-{f1})',
        },
    ))
    warnings.extend(_summarize_events(
        sub_events,
        lambda e: (e['shot'], e['actor']),
        lambda k, items, f0, f1, cnt: {
            'code': 'HEAD_SUB_OVERLAP', 'shot': k[0], 'actor': k[1],
            'message': f'{k[0]} ({k[1]}): head overlaps active subtitle lane ({cnt}f, f{f0}-{f1})',
        },
    ))
    warnings.extend(_summarize_events(
        stack_events,
        lambda e: (e['shot'], e['pair']),
        lambda k, items, f0, f1, cnt: {
            'code': 'HEADS_STACKED', 'shot': k[0], 'actor': k[1],
            'message': (
                f'{k[0]} ({k[1]}): heads overlap up to {max(i["ratio"] for i in items)*100:.0f}% '
                f'({cnt}f, f{f0}-{f1})'
            ),
        },
    ))
    return warnings


def check_motion(qa_frames: list[dict], fps: int = 24, pop_rad: float = 0.45,
                 frozen_sec: float = 3.0) -> list[dict]:
    """Check abrupt joint pops and long static hero holds within each shot."""
    if not qa_frames:
        return []
    by_shot: dict[str, list[dict]] = defaultdict(list)
    for rec in qa_frames:
        by_shot[rec.get('shot', '')].append(rec)

    pop_events = []
    frozen_warnings = []
    frozen_frames = max(2, int(round(frozen_sec * fps)))

    for sid, recs in by_shot.items():
        recs.sort(key=lambda r: r.get('frame', 0))
        prev_by_actor: dict[str, dict] = {}
        static_run: dict[str, tuple[int, int]] = {}  # actor -> (start_frame, count)

        for rec in recs:
            f = rec.get('frame', 0)
            seen = set()
            for p in rec.get('poses', []):
                aid = p.get('actor', '?')
                seen.add(aid)
                prev = prev_by_actor.get(aid)
                if prev is not None and f == prev['frame'] + 1:
                    max_d = 0.0
                    joint = ''
                    ang_cur = p.get('angles') or {}
                    ang_prev = prev.get('angles') or {}
                    for k in set(ang_cur.keys()) & set(ang_prev.keys()):
                        vc, vp = ang_cur[k], ang_prev[k]
                        if vc is None or vp is None:
                            continue
                        d = abs(_wrap_angle(float(vc) - float(vp)))
                        if d > max_d:
                            max_d = d
                            joint = k
                    if max_d > pop_rad and not (p.get('layer', 'hero') == 'far' and p.get('sil', False)):
                        pop_events.append({
                            'frame': f, 'shot': sid, 'actor': aid, 'joint': joint, 'delta': max_d,
                        })
                    pos_move = math.hypot(float(p.get('cx', 0)) - float(prev.get('cx', 0)),
                                          float(p.get('cy', 0)) - float(prev.get('cy', 0)))
                    if max_d < 0.008 and pos_move < 0.5 and p.get('layer', 'hero') == 'hero' and not p.get('sil', False):
                        st, cnt = static_run.get(aid, (prev['frame'], 1))
                        static_run[aid] = (st, cnt + 1)
                    else:
                        st, cnt = static_run.pop(aid, (0, 0))
                        if cnt >= frozen_frames:
                            frozen_warnings.append({
                                'code': 'MOTION_FROZEN', 'shot': sid, 'actor': aid,
                                'message': f'{sid} ({aid}): hero static for {cnt / fps:.1f}s ({cnt}f, f{st}-{prev["frame"]})',
                            })
                prev_by_actor[aid] = {**p, 'frame': f}
            for missing in list(static_run.keys()):
                if missing not in seen:
                    st, cnt = static_run.pop(missing)
                    if cnt >= frozen_frames:
                        frozen_warnings.append({
                            'code': 'MOTION_FROZEN', 'shot': sid, 'actor': missing,
                            'message': f'{sid} ({missing}): hero static for {cnt / fps:.1f}s ({cnt}f, f{st}-{f-1})',
                        })

        for aid, (st, cnt) in static_run.items():
            if cnt >= frozen_frames:
                frozen_warnings.append({
                    'code': 'MOTION_FROZEN', 'shot': sid, 'actor': aid,
                    'message': f'{sid} ({aid}): hero static for {cnt / fps:.1f}s ({cnt}f, f{st}-{st + cnt - 1})',
                })

    warnings = _summarize_events(
        pop_events,
        lambda e: (e['shot'], e['actor']),
        lambda k, items, f0, f1, cnt: {
            'code': 'MOTION_POP', 'shot': k[0], 'actor': k[1],
            'message': (
                f'{k[0]} ({k[1]}): joint jump up to {max(i["delta"] for i in items):.2f} rad '
                f'({max(items, key=lambda i: i["delta"])["joint"]}) ({cnt}f, f{f0}-{f1})'
            ),
        },
    )
    warnings.extend(frozen_warnings)
    return warnings


def run_all_qc(srt_text: str, timeline: list[dict], tracks: list[dict] | None,
               qa_frames: list[dict] | None, sub_style: dict, burn: bool,
               width: int = 1080, height: int = 1920, fps: int = 24) -> dict:
    """Run all non-blocking QA checks and return structured report dict."""
    warnings: list[dict] = []
    warnings.extend(check_subtitle_style(sub_style, burn, width=width))
    warnings.extend(check_subtitles(srt_text, timeline, tracks=tracks, sub_style=sub_style, width=width, fps=fps))
    if qa_frames is not None and len(qa_frames) > 0:
        warnings.extend(check_layout_and_heads(
            qa_frames, srt_text, sub_style=sub_style, burn=burn,
            width=width, height=height, fps=fps,
        ))
        warnings.extend(check_motion(qa_frames, fps=fps))

    counts: dict[str, int] = defaultdict(int)
    for w in warnings:
        counts[w['code']] += 1
    return {
        'warningCount': len(warnings),
        'byCode': dict(sorted(counts.items())),
        'qaFrames': len(qa_frames) if qa_frames else 0,
        'warnings': warnings,
    }


def print_report(report: dict, prefix: str = '[WARN]') -> None:
    for w in report.get('warnings', []):
        print(f"{prefix} {w['code']}: {w['message']}")
    cnt = report.get('warningCount', 0)
    qa_n = report.get('qaFrames', 0)
    if cnt:
        print(f'QA summary: {cnt} warning(s) ({report.get("byCode", {})}) across {qa_n} tracked frame(s)')
    else:
        print(f'QA summary: clean (0 warnings) across {qa_n} tracked frame(s)')
