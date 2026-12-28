"""Unified WIT episode composer & parallel P8-compatible renderer. Run with --help."""
import argparse, base64, concurrent.futures as cf, hashlib, json, mimetypes, os, re, shutil, subprocess as sp, tempfile, time
from pathlib import Path
import stage_25d as diorama
from bundle import S, scenes, g4, rig, catalog, resolve_env, resolve_prop

A = S / 'assets'


def required(ok, msg):
    if not ok:
        raise ValueError(msg)


def probe(path):
    return json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path]))['streams']


def verify(path, n, w, h=None, final=False):
    h = h or (w * 16 // 9)
    streams = probe(path)
    v, = [q for q in streams if q['codec_type'] == 'video']
    required((v['width'], v['height'], v['avg_frame_rate'], int(v['nb_frames'])) == (w, h, '24/1', n), f'{path}: video stream mismatch')
    if final:
        a, = [q for q in streams if q['codec_type'] == 'audio']
        required(a['channels'] == 2 and abs(float(a['duration']) - n / 24) < .06, 'audio duration or channels')
    sp.run(['ffmpeg', '-v', 'error', '-xerror', '-i', path, '-f', 'null', '-'], check=True)


def stamp(f):
    t = round(f * 1000 / 24)
    return f'{t // 3600000:02}:{t // 60000 % 60:02}:{t // 1000 % 60:02},{t % 1000:03}'


def local(D, name):
    p = (D / name).resolve()
    required(p.is_relative_to(D) and p.is_file(), f'Missing local file: {name}')
    return p


def picture(D, k):
    if k in scenes:
        return A / (k + '.webp') if A.exists() else g4 / (scenes[k] + '.webp')
    return local(D, k)


def write_atomic(target_dir, name, text):
    target_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=target_dir, prefix='.tmp_')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(text)
        Path(tmp_name).replace(target_dir / name)
    except Exception:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def check_dispatch(doc):
    mode = doc.get('mode')
    if mode == 'onescene_hd2d' or 'source_scene' in doc or ('beats' in doc and 'totalFrames' in doc):
        raise ValueError('OneScene manifest unsupported in Studio. Use a stage_25d shot.')
    if mode is not None and mode not in ('stage_25d', '2d'):
        raise ValueError(f'Unsupported Studio mode: {mode}')


def load_episode(D):
    if not (D / 'episode.json').exists() and (D / 'wit_shot_manifest.json').exists():
        raise ValueError('OneScene wit_shot_manifest.json unsupported in Studio')
    ep = json.loads((D / 'episode.json').read_text(encoding='utf-8-sig'))
    check_dispatch(ep)
    series = {}
    if isinstance(ep.get('series'), str):
        series = json.loads(local(D, ep['series']).read_text(encoding='utf-8-sig'))
    elif isinstance(ep.get('series'), dict):
        series = ep['series']
    templates = {**series.get('templates', {}), **ep.get('templates', {})}
    char_map = series.get('characters', {})
    expanded = []
    for raw in ep.get('shots', []):
        q = dict(raw)
        if 'template' in q:
            tpl_name = q['template']
            required(tpl_name in templates, f'Unknown template: {tpl_name}')
            merged = json.loads(json.dumps(templates[tpl_name]))
            merged.update(q)
            q = merged
        check_dispatch(q)
        if diorama.enabled(q):
            q.pop("template", None)
        actors = []
        for a in q.get('actors', []):
            ac = dict(a)
            if ac.get('pair') in char_map:
                ac['pair'] = char_map[ac['pair']]
            if ac.get('pair2') in char_map:
                ac['pair2'] = char_map[ac['pair2']]
            actors.append(ac)
        q['actors'] = actors
        expanded.append(q)
    return ep, series, expanded


def resolve_shot_assets(D, q):
    """Resolve background layers (T14-T48 / Asset Factory / legacy / local), props, front, and hook JS."""
    images = {}
    layer_specs = []
    asset_files = []
    scene_meta = None

    bg = q.get('bg')
    if bg:
        env = resolve_env(bg) if isinstance(bg, str) else None
        if env:
            scene_meta = env['meta']
            if env.get('meta_file'):
                asset_files.append(env['meta_file'])
            for idx, layer in enumerate(env['layers']):
                key = f'bg_{bg}_{layer["role"]}_{idx}'
                p = layer['abs_path']
                images[key] = _encode_data_uri(p)
                asset_files.append(p)
                default_px = {'sky': 0.15, 'far': 0.35, 'mid': 0.65, 'near': 1.0}.get(layer['role'], 0.5)
                factor = layer['pan_factor'] if 'pan_factor' in layer else layer.get('parallax', default_px)
                layer_specs.append({
                    '_key': key,
                    'role': layer['role'],
                    'parallax': factor,
                    'pan_factor': factor,
                })
        else:
            p = picture(D, bg)
            images[bg] = _encode_data_uri(p)
            asset_files.append(p)

    if 'front' in q and q['front']:
        p = picture(D, q['front'])
        images[q['front']] = _encode_data_uri(p)
        asset_files.append(p)

    for idx, prop in enumerate(q.get('props', [])):
        ref = prop.get('prop') or prop.get('file')
        p = resolve_prop(ref) or local(D, ref)
        required(p is not None and p.is_file(), f'Missing prop asset: {ref}')
        images[f'prop_{idx}'] = _encode_data_uri(p)
        asset_files.append(p)

    hook_code = None
    if q.get('hook'):
        hp = local(D, q['hook'])
        hook_code = hp.read_text(encoding='utf-8')
        asset_files.append(hp)

    return images, layer_specs, hook_code, asset_files, scene_meta


def _encode_data_uri(path):
    mime = mimetypes.guess_type(path)[0] or 'image/png'
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def _scene_vis_payload(layer_specs, scene_meta):
    meta_vis = None
    if scene_meta:
        meta_vis = {
            k: scene_meta[k]
            for k in ('color_preset', 'overscan_x_px', 'plate_size', 'canvas_target')
            if k in scene_meta
        }
    return {
        'layers': [{k: v for k, v in ls.items() if k != '_key'} for ls in layer_specs],
        'scene_meta': meta_vis,
    }


VISUAL_SHOT_KEYS = (
    'id', 'frames', 'actors', 'bg', 'front', 'props', 'zoom', 'focus', 'pan',
    'colorPreset', 'rimStrength', 'rimColor', 'silhouettePalette', 'hook',
)


def _visual_shot(q):
    return {k: q[k] for k in VISUAL_SHOT_KEYS if k in q}


def validate(D, ep, series, shots):
    fps = series.get('fps', ep.get('fps', 24))
    required(fps == 24 and shots, '24 fps, non-empty shots required')
    cat = json.loads((A / 'catalog.json').read_bytes() if A.exists() else catalog())
    diorama.validate(ep, series, shots, cat)
    valid_scene_shots = set(cat.get('sceneShots', []))
    valid_aliases = set(cat.get('motionAliases', {}).keys())
    alias_presets = cat.get('colorPresetAliases', [])
    valid_presets = set(cat.get('colorPresets', [])) | set(alias_presets.keys() if isinstance(alias_presets, dict) else alias_presets)
    valid_presets_upper = {p.upper() for p in valid_presets}

    def is_valid_preset(name):
        return name in valid_presets or name.upper() in valid_presets_upper

    p9_legacy = set('idle look walk run sprint turn stop lookBack trip fall crawl rise stagger chase lunge'.split())
    if series.get('colorPreset'):
        required(is_valid_preset(series['colorPreset']), f'Unknown series colorPreset: {series["colorPreset"]}')

    ids = set()
    cue_ids = set()
    f = 0
    subs = []
    voices = []
    timeline = []
    for q in shots:
        k = q['id']
        n = q['frames']
        required(re.fullmatch('[A-Za-z0-9_-]+', k) and k not in ids and type(n) == int and n >= 2, k)
        ids.add(k)
        if q.get('colorPreset'):
            required(is_valid_preset(q['colorPreset']), f'{k}: unknown colorPreset {q["colorPreset"]}')
        _, _, _, _, scene_meta = resolve_shot_assets(D, q)
        if scene_meta and scene_meta.get('color_preset'):
            required(is_valid_preset(scene_meta['color_preset']), f'{k}: unknown scene color_preset {scene_meta["color_preset"]}')
        for a in q.get('actors', []):
            if diorama.enabled(q):
                continue  # world-space actors validated separately
            mname = a['motion']
            is_scene = a.get('rig') == 'scenes' or (a.get('rig') is None and (mname in valid_scene_shots or mname in valid_aliases))
            is_p9 = a.get('rig') == 'p9' or (a.get('rig') is None and mname in ('walk', 'walkSlow'))
            if is_scene:
                if a.get('pair'):
                    required(a['pair'] in cat['pairs'], f'{k}: unknown pair {a["pair"]}')
                if a.get('pair2'):
                    required(a['pair2'] in cat['pairs'], f'{k}: unknown pair2 {a["pair2"]}')
                required(mname in valid_scene_shots or mname in valid_aliases, f'{k}: unknown scene motion {mname}')
                required(a.get('depthLayer', 'hero') in ('far', 'mid', 'hero'), f'{k}: invalid depthLayer')
                required(a.get('silhouette', False) in (False, True, 'flat', 'eyes'), f'{k}: invalid silhouette')
            elif is_p9:
                infected = a.get('zombie') or '/Z' in a.get('pair', '') or mname in ('chase', 'stagger', 'lunge')
                if 'face' in a:
                    required(a['face'] in (['infected'] if infected else cat['faces']), a)
                required(mname in p9_legacy or mname == 'walkSlow', a)
            else:
                required(a['pair'] in cat['pairs'] and mname in cat['motions'] and a.get('face', 'worry') in cat['faces'] + ['infected'], a)
            required(a.get('scale', 1) > 0 and all(isinstance(a[key], (float, int)) for key in ['x', 'y']), a)
        text = q.get('text', '')
        lines = q.get('lines')
        if isinstance(lines, list) and len(lines) > 0:
            default_sub_lines = []
            for idx, ln in enumerate(lines, 1):
                required(isinstance(ln, dict), f'{k}: line {idx} must be an object')
                cid = ln.get('id') or f'{k}_L{idx:02d}'
                required(re.fullmatch('[A-Za-z0-9_-]+', cid) and cid not in cue_ids, f'{k}: invalid/duplicate cue id {cid}')
                cue_ids.add(cid)
                if 'delay' in ln and ln['delay'] is not None:
                    required(type(ln['delay']) == int and 0 <= ln['delay'] < n, f'{cid}: invalid delay')
                if 'gain' in ln and ln['gain'] is not None:
                    required(isinstance(ln['gain'], (int, float)) and ln['gain'] >= 0, f'{cid}: invalid gain')
                if 'gap' in ln and ln['gap'] is not None:
                    required(type(ln['gap']) == int and ln['gap'] >= 0, f'{cid}: invalid gap')
                ln_text = ln.get('speech') if ln.get('speech') is not None else (ln.get('tts_text') if ln.get('tts_text') is not None else ln.get('text', ''))
                if ln_text:
                    speaker = ln.get('character') or ln.get('speaker') or q.get('speaker', series.get('speaker', 'Charon'))
                    style = ln.get('style', q.get('style', ''))
                    emotion = ln.get('emotion', q.get('emotion', ''))
                    style_note = f"{style} [{emotion}]".strip() if emotion else style
                    voices.append(f"{cid}.wav / {speaker} / {n / 24:.2f} s\nStyle instructions\n{style_note}\nText\n{ln_text}")
                cap_txt = ln.get('text', '')
                if cap_txt:
                    default_sub_lines.append(cap_txt)
            if not text and default_sub_lines:
                text = '\n'.join(default_sub_lines[:2])
        elif any(q.get(fld) for fld in ('speech', 'tts_text', 'text')):
            cue_ids.add(k)
            vo_text = q.get('speech') if q.get('speech') is not None else (q.get('tts_text') if q.get('tts_text') is not None else text)
            speaker = q.get('character') or q.get('speaker', series.get('speaker', 'Charon'))
            emotion = q.get('emotion', '')
            style = q.get('style', '')
            style_note = f"{style} [{emotion}]".strip() if emotion else style
            voices.append(f"{k}.wav / {speaker} / {n / 24:.2f} s\nStyle instructions\n{style_note}\nText\n{vo_text}")
        cc = q.get('captions', [[0, n, text]] if text else [])
        end = 0
        for start, stop, line in cc:
            required(type(start) == type(stop) == int and end <= start < stop <= n and line.strip() and len(line.splitlines()) <= 2 and '\n\n' not in line and not any(c in line for c in '{}\\'), k + ' subtitle')
            subs.append(f'{len(subs) + 1}\n{stamp(f + start)} --> {stamp(f + stop)}\n{line}\n\n')
            end = stop
        timeline.append(dict(id=k, start=f, end=f + n))
        f += n
    for track in ep.get('tracks', []):
        required(type(track['at']) == int and 0 <= track['at'] < f and sum(k in track for k in ['file', 'beep', 'fx']) == 1, track)
        if 'beep' in track:
            required(type(track['beep']) == int and 0 < track['beep'] <= f - track['at'], track)
    return f, ''.join(subs), '\n\n'.join(voices), json.dumps(timeline, indent=2)


def _sub_style(series):
    base = {'FontSize': 12, 'Bold': -1, 'Outline': 1, 'Shadow': 0, 'MarginV': 52, 'MarginL': 12, 'MarginR': 12}
    overrides = series.get('subStyle') or {}
    return {**base, **overrides}


def _render_worker(job):
    """Render one shot range [lo, hi) in an isolated Chromium + FFmpeg process with atomic rename."""
    from playwright.sync_api import sync_playwright
    D_str, O_str, stage_path, lib_paths, q, series, w, h_px, lo, hi, digest_hex = job
    D = Path(D_str)
    O = Path(O_str)
    name = f"{q['id']}-{digest_hex[:20]}.mp4"
    contacts_name = f"{q['id']}-{digest_hex[:20]}.contacts.json"
    qa_name = f"{q['id']}-{digest_hex[:20]}.qa.json"
    cache = O / name
    contacts_cache = O / contacts_name
    qa_cache = O / qa_name
    t0 = time.perf_counter()

    stage_job = diorama.enabled(q)
    if cache.exists() and contacts_cache.exists() and (not stage_job or qa_cache.exists()):
        try:
            verify(cache, hi - lo, w, h_px)
            contacts = json.loads(contacts_cache.read_text(encoding='utf-8'))
            qa_data = json.loads(qa_cache.read_text(encoding='utf-8')) if qa_cache.exists() else []
            if stage_job:
                camera = q['stage']['camera']
                visible = len(q['actors']) - int(isinstance(camera, dict) and camera['preset'] == 'fps')
                required(isinstance(contacts, list) and isinstance(qa_data, list)
                         and len(qa_data) == hi - lo and all(
                             isinstance(rec, dict) and rec.get('localFrame') == i
                             and len(rec.get('heads', [])) == visible
                             and len(rec.get('poses', [])) == visible
                             for i, rec in enumerate(qa_data, lo)), 'stage telemetry')
            return q['id'], name, contacts, qa_data, 0.0, True
        except (ValueError, sp.CalledProcessError, KeyError, json.JSONDecodeError):
            pass

    images, layer_specs, hook_code, _, scene_meta = resolve_shot_assets(D, q)
    chrome = os.getenv('CHROME') or shutil.which('chromium') or shutil.which('google-chrome')
    shot_contacts = []
    shot_qa = []
    with tempfile.TemporaryDirectory(dir=O) as tmp:
        T = Path(tmp)
        with sync_playwright() as pw:
            flags = diorama.FLAGS if stage_job else ['--disable-gpu']
            browser = pw.chromium.launch(headless=True, args=flags, executable_path=chrome)
            page = browser.new_page()
            if stage_job:
                page.route('**/*', lambda route: route.abort())
                page.add_script_tag(path=str(diorama.THREE))
                for planner in diorama.PLANNERS:
                    page.add_script_tag(path=str(planner))
                if diorama.bts(q):
                    diorama.load_bts(page, q)
                stage_path = diorama.SCRIPT
            for lib in lib_paths:
                page.add_script_tag(path=lib)
            page.evaluate(Path(stage_path).read_text(encoding='utf-8'), dict(
                shot=q, images=images, layerSpecs=layer_specs, sceneMeta=scene_meta,
                width=w, series=series, hookCode=hook_code
            ))
            cmd = [
                'ffmpeg', '-v', 'error', '-framerate', '24', '-f', 'image2pipe', '-c:v', 'png', '-i', '-',
                '-an', '-c:v', 'libx264', '-threads', '2', '-crf', '16', '-preset', 'fast',
                '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                str(T / name),
            ]
            with sp.Popen(cmd, stdin=sp.PIPE) as enc:
                for i in range(lo, hi):
                    res = page.evaluate('(n)=>frameAt(n)', i)
                    enc.stdin.write(base64.b64decode(res['png']))
                    for ev in res.get('contacts', []):
                        shot_contacts.append({**ev, 'localFrame': i})
                    if res.get('qa') is not None:
                        shot_qa.append({'localFrame': i, 'heads': res['qa'].get('heads', []), 'poses': res['qa'].get('poses', [])})
                enc.stdin.close()
                required(enc.wait() == 0, name)
            browser.close()
        verify(T / name, hi - lo, w, h_px)
        (T / name).replace(cache)
        write_atomic(O, contacts_name, json.dumps(shot_contacts, indent=2))
        write_atomic(O, qa_name, json.dumps(shot_qa, separators=(',', ':')))
    return q['id'], name, shot_contacts, shot_qa, round(time.perf_counter() - t0, 2), False


def video(D, O, ep, series, shots, total, w, h_px, args, libs, stage_js, base_hash):
    series_vis = {k: series[k] for k in ('width', 'height', 'fps', 'colorPreset', 'rimStrength', 'rimColor', 'silhouettePalette') if k in series}
    offset = 0
    jobs = []
    shot_offsets = {}
    for q in shots:
        n = q['frames']
        lo = max(0, args.start - offset)
        hi = min(n, args.end - offset)
        shot_offsets[q['id']] = offset
        offset += n
        if hi <= lo:
            continue
        _, layer_specs, _, asset_files, scene_meta = resolve_shot_assets(D, q)
        vis = {k: q[k] for k in ('frames', 'actors', 'bg', 'front', 'props', 'zoom', 'focus', 'pan', 'colorPreset', 'rimStrength', 'rimColor', 'silhouettePalette', 'hook') if k in q}
        if diorama.enabled(q):
            vis.update(diorama.visual(q))
        scene_vis = _scene_vis_payload(layer_specs, scene_meta)
        digest = base_hash.copy()
        digest.update(json.dumps([series_vis, vis, scene_vis, w, h_px, lo, hi], sort_keys=True).encode())
        for af in asset_files:
            digest.update(af.read_bytes())
        jobs.append((str(D), str(O), str(stage_js), [str(x) for x in libs], q, series, w, h_px, lo, hi, digest.hexdigest()))

    t_all = time.perf_counter()
    results = []
    if args.workers > 1 and len(jobs) > 1:
        with cf.ProcessPoolExecutor(max_workers=min(args.workers, len(jobs))) as pool:
            results = list(pool.map(_render_worker, jobs))
    else:
        for job in jobs:
            results.append(_render_worker(job))

    clips = []
    all_contacts = []
    all_qa = []
    for sid, name, shot_contacts, shot_qa, sec, reused in results:
        print(('reuse' if reused else 'render'), name, ('' if reused else f'({sec:.2f}s)'), flush=True)
        clips.append(name)
        base_off = shot_offsets[sid]
        for ev in shot_contacts:
            all_contacts.append({**ev, 'shot': sid, 'frame': base_off + ev['localFrame']})
        for rec in shot_qa:
            all_qa.append({'shot': sid, 'frame': base_off + rec['localFrame'], 'heads': rec.get('heads', []), 'poses': rec.get('poses', [])})

    is_full_range = (args.start == 0 and args.end == total)
    if is_full_range:
        write_atomic(O, 'contacts.json', json.dumps(all_contacts, indent=2))
        write_atomic(O, 'qa.json', json.dumps(all_qa, separators=(',', ':')))
    else:
        write_atomic(O, f'contacts-{args.start}-{args.end}.json', json.dumps(all_contacts, indent=2))
        write_atomic(O, f'qa-{args.start}-{args.end}.json', json.dumps(all_qa, separators=(',', ':')))
        contacts_file = O / 'contacts.json'
        if contacts_file.is_file():
            existing = json.loads(contacts_file.read_text(encoding='utf-8'))
            preserved = [ev for ev in existing if not (args.start <= ev.get('frame', -1) < args.end)]
            merged = sorted(
                preserved + all_contacts,
                key=lambda ev: (ev.get('frame', 0), ev.get('shot', ''), ev.get('actor', ''), ev.get('fx', '')),
            )
            write_atomic(O, 'contacts.json', json.dumps(merged, indent=2))
        qa_file = O / 'qa.json'
        if qa_file.is_file():
            existing_qa = json.loads(qa_file.read_text(encoding='utf-8'))
            preserved_qa = [rec for rec in existing_qa if not (args.start <= rec.get('frame', -1) < args.end)]
            merged_qa = sorted(preserved_qa + all_qa, key=lambda rec: rec.get('frame', 0))
            write_atomic(O, 'qa.json', json.dumps(merged_qa, separators=(',', ':')))
    with tempfile.TemporaryDirectory(dir=O) as tmp:
        T = Path(tmp)
        (T / 'parts').write_text(''.join(f"file '../{c}'\n" for c in clips))
        dest = movie_name(base_hash, series_vis, shots, D, args) if is_full_range else f'part-{args.start}-{args.end}.mp4'
        sp.run(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(T / 'parts'), '-c', 'copy', str(T / dest)], check=True)
        verify(T / dest, args.end - args.start, w, h_px)
        (T / dest).replace(O / dest)
    print(f'total video step: {time.perf_counter() - t_all:.2f}s ({len(results)} shots)')
    return O / dest


def movie_name(base_hash, series_vis, shots, D, args):
    key = base_hash.copy()
    vis_shots = [_visual_shot(q) | (diorama.visual(q) if diorama.enabled(q) else {}) for q in shots]
    key.update(json.dumps([series_vis, vis_shots], sort_keys=True).encode())
    for q in shots:
        _, layer_specs, _, files, scene_meta = resolve_shot_assets(D, q)
        key.update(json.dumps(_scene_vis_payload(layer_specs, scene_meta), sort_keys=True).encode())
        for af in files:
            key.update(af.read_bytes())
    return 'silent-' + key.hexdigest()[:16] + '.mp4'


def finish(D, O, ep, series, shots, total, w, h_px, args, movie):
    from sound import assemble
    verify(O / movie, total, w, h_px)
    contacts_file = O / 'contacts.json'
    contacts = json.loads(contacts_file.read_text(encoding='utf-8')) if contacts_file.is_file() else []
    burn = series.get('burnSubs', True) if args.burn_subs is None else args.burn_subs
    font_name = series.get('font', 'Noto Sans Thai')
    sub_style = _sub_style(series)
    with tempfile.TemporaryDirectory(dir=O) as tmp:
        T = Path(tmp)
        assemble(D, ep, lambda name: local(D, name), T / 'mix.wav', total, args.guide, contacts=contacts, shots=shots)
        vf = []
        encode_dir = O
        if burn and (O / 'captions.srt').stat().st_size:
            required(font_name in sp.check_output(['fc-list', ':lang=th', 'family'], text=True), f'Install {font_name}')
            style_parts = [f'FontName={font_name}'] + [
                f'{k}={sub_style[k]}' for k in ('FontSize', 'Bold', 'Outline', 'Shadow', 'MarginV', 'MarginL', 'MarginR')
            ]
            for ck in ('PrimaryColour', 'OutlineColour'):
                if ck in sub_style and str(sub_style[ck]).startswith('&H'):
                    style_parts.append(f'{ck}={sub_style[ck]}')
            vf = ['-vf', f"subtitles=captions.srt:force_style='{','.join(style_parts)}'"]
            if any(map(diorama.enabled, shots)):
                vf[1] = diorama.subtitle_filter(O, T, shots, font_name, vf[1], w)
                encode_dir = T
                movie = str((O / movie).resolve())
        review = 'guide.mp4' if args.guide else 'review.mp4'
        sp.run([
            'ffmpeg', '-v', 'error', '-i', movie, '-i', str(T / 'mix.wav'), *vf,
            '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', str(T / review),
        ], cwd=encode_dir, check=True)
        verify(T / review, total, w, h_px, True)
        (T / 'mix.wav').replace(O / ('guide.wav' if args.guide else 'mix.wav'))
        (T / review).replace(O / review)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('command', choices=['init', 'plan', 'tts', 'video', 'finish', 'qc'])
    p.add_argument('directory', type=Path)
    p.add_argument('--template', default='episode.json', help='Template filename in templates/')
    p.add_argument('--guide', action='store_true', help='Skip speech for a guide mix')
    p.add_argument('--full', action='store_true', help='Render full 1080x1920 instead of 540x960')
    p.add_argument('--workers', type=int, default=1, help='Parallel shot workers')
    p.add_argument('--burn-subs', dest='burn_subs', action='store_true', default=None)
    p.add_argument('--no-burn-subs', dest='burn_subs', action='store_false')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--end', type=int)
    # Gemini 3.8 Flash TTS options (default offline dry-run; --execute required to call API)
    p.add_argument('--execute', action='store_true', help='Actually call Gemini TTS API (default is offline dry-run)')
    p.add_argument('--dry-run', action='store_true', help='Force offline dry-run without calling API')
    p.add_argument('--profiles', type=Path, help='Override voice_profiles.json path')
    p.add_argument('--cache-dir', type=Path, help='Override external TTS cache directory')
    p.add_argument('--cue', action='append', dest='cues', help='Generate/check only specific cue ID (repeatable)')
    p.add_argument('--shot', action='append', dest='only_shots', help='Generate/check only cues in specific shot ID (repeatable)')
    p.add_argument('--model', help='TTS model override (gemini-3.8-flash-tts only)')
    p.add_argument('--rpm', type=float, default=20.0, help='Max requests per minute pacer')
    p.add_argument('--concurrency', type=int, default=1, help='Concurrent API requests (1..2, default 1)')
    p.add_argument('--max-requests', type=int, help='Hard cap on API requests in this run')
    p.add_argument('--max-cost-usd', type=float, help='Hard cap on estimated USD spend in this run')
    p.add_argument('--max-retries', type=int, default=2, help='Bounded retries for transient 5xx/network errors (0..2)')
    p.add_argument('--timeout', type=float, default=45.0, help='HTTP timeout per TTS request in seconds')
    p.add_argument('--force', action='store_true', help='Bypass TTS cache and regenerate selected non-manual cues')
    p.add_argument('--overwrite-manual', action='store_true', help='Allow regenerating untracked/modified WAVs (never overwrites voice/manual/ or manual_audio)')
    args = p.parse_args()

    D = args.directory.resolve()
    if args.command == 'init':
        D.mkdir(parents=True, exist_ok=False)
        shutil.copy(S / 'templates' / args.template, D / 'episode.json')
        (D / 'voice').mkdir()
        print('initialized', D)
        raise SystemExit(0)

    ep, series, shots = load_episode(D)
    base_w = series.get('width', 1080)
    base_h = series.get('height', 1920)
    w = base_w if args.full else base_w // 2
    h_px = base_h if args.full else base_h // 2
    O = D / 'output' / str(w)
    O.mkdir(exist_ok=True, parents=True)

    total, srt_text, voices_text, timeline_text = validate(D, ep, series, shots)
    write_atomic(O, 'captions.srt', srt_text)
    write_atomic(O, 'voices.txt', voices_text)
    write_atomic(O, 'timeline.json', timeline_text)
    print(len(shots), 'shots', total, 'frames', total / 24, 'seconds')

    args.end = total if args.end is None else args.end
    required(0 <= args.start < args.end <= total, 'invalid frame range')

    if args.command == 'tts':
        import tts as tts_mod
        try:
            profiles = tts_mod.load_profiles(args.profiles, series_cfg=series, episode_dir=D, ep_cfg=ep)
            result, rc = tts_mod.run_tts(
                D, ep, series, shots, profiles,
                execute=args.execute,
                dry_run=args.dry_run,
                cache_dir=args.cache_dir,
                only_cues=set(args.cues) if args.cues else None,
                only_shots=set(args.only_shots) if args.only_shots else None,
                model_override=args.model,
                rpm=args.rpm,
                concurrency=args.concurrency,
                max_requests=args.max_requests,
                max_cost_usd=args.max_cost_usd,
                max_retries=args.max_retries,
                timeout=args.timeout,
                force=args.force,
                overwrite_manual=args.overwrite_manual,
                fps=24,
            )
            tts_mod.print_tts_summary(result)
            print(D / 'voice')
            raise SystemExit(rc)
        except tts_mod.TTSError as exc:
            print(f'[ERROR] {exc}')
            raise SystemExit(1)

    lib_dir = A if A.exists() else rig / 'output'
    libs = [lib_dir / k for k in ('f3-rig.js', 'f3-wardrobe.js', 'f3-scenes.js')]
    stage_js = S / 'scripts/stage.js'
    base_hash = hashlib.sha256()
    for fpath in libs + [stage_js]:
        base_hash.update(fpath.read_bytes())

    series_vis = {k: series[k] for k in ('width', 'height', 'fps', 'colorPreset', 'rimStrength', 'rimColor', 'silhouettePalette') if k in series}
    movie = movie_name(base_hash, series_vis, shots, D, args)
    review = 'guide.mp4' if args.guide else 'review.mp4'
    burn = series.get('burnSubs', True) if args.burn_subs is None else args.burn_subs
    sub_style = _sub_style(series)
    if all(map(diorama.enabled, shots)):
        # Equivalent safety margins in qc_checks' 384x288 logical coordinates.
        # The exact ASS glyph mask is checked during finish.
        sub_style.update(MarginL=43, MarginR=107, MarginV=105, FontSize=10)
    timeline_data = json.loads(timeline_text)

    if args.command == 'plan':
        from qc_checks import run_all_qc, print_report
        report = run_all_qc(srt_text, timeline_data, ep.get('tracks'), None, sub_style, burn, width=base_w, height=base_h, fps=24)
        print_report(report)
    elif args.command == 'video':
        video(D, O, ep, series, shots, total, w, h_px, args, libs, stage_js, base_hash)
    elif args.command == 'finish':
        finish(D, O, ep, series, shots, total, w, h_px, args, movie)
    elif args.command == 'qc':
        from qc_checks import run_all_qc, print_report
        verify(O / review, total, w, h_px, True)
        with tempfile.TemporaryDirectory(dir=O) as tmp:
            lvl = Path(tmp) / 'levels.txt'
            sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(O / review), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], check=True, stderr=lvl.open('w'))
            summary = lvl.read_text().split('Summary:')[-1]
            print(summary)
            mi = re.search(r'\bI:\s*(-?\d+(?:\.\d+)?)\s*LUFS', summary)
            mp = re.search(r'\bPeak:\s*(-?\d+(?:\.\d+)?)\s*dBFS', summary)
            if mi:
                lufs = float(mi.group(1))
                if lufs < -17.0:
                    print(f'[WARN] Integrated loudness {lufs:.1f} LUFS is below -17.0 LUFS (too quiet for mobile Shorts/Reels/TikTok; target -14 LUFS)')
            if mp:
                peak_db = float(mp.group(1))
                if peak_db > -1.0:
                    print(f'[WARN] True peak {peak_db:.1f} dBFS exceeds -1.0 dBFS target')
        if not args.guide:
            import tts as tts_mod
            profiles = tts_mod.load_profiles(args.profiles, series_cfg=series, episode_dir=D, ep_cfg=ep)
            tts_timing = tts_mod.check_timeline(D, ep, series, shots, profiles, fps=24, model_override=args.model)
            for tw in tts_timing.get('warnings', []):
                print(f"[WARN] {tw['code']}: {tw['message']}")
        qa_file = O / 'qa.json'
        qa_frames = json.loads(qa_file.read_text(encoding='utf-8')) if qa_file.is_file() else None
        if qa_frames is None:
            print('[WARN] QA_TELEMETRY_MISSING: qa.json not found (re-run studio.py video to enable head/layout/motion checks)')
        report = run_all_qc(srt_text, timeline_data, ep.get('tracks'), qa_frames, sub_style, burn, width=base_w, height=base_h, fps=24)
        write_atomic(O, 'qa_report.json', json.dumps(report, ensure_ascii=False, indent=2))
        print_report(report)
    print(O)
