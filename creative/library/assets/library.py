"""Search from the terminal, check cast collisions, or browse a read-only loopback gallery."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = (HERE / 'assets.jsonl').read_bytes()
ROWS = [json.loads(line) for line in DATA.splitlines()]
ROWS_BY_ID = {r['id']: r for r in ROWS}
PREVIEWS = {r['previewBlob']: r['preview'] for r in ROWS if r['preview']}
ORDER = ['READY', 'ADAPT', 'MISSING']

COLOR_ALIASES = {
    'ฟ้า': 'blue', 'น้ำเงิน': 'blue', 'กรมท่า': 'blue', 'navy': 'blue', 'cyan': 'blue',
    'เหลือง': 'yellow', 'ทอง': 'yellow', 'gold': 'yellow', 'amber': 'yellow',
    'ชมพู': 'pink', 'magenta': 'pink',
    'แดง': 'red', 'maroon': 'red', 'crimson': 'red',
    'เขียว': 'green', 'olive': 'green',
    'เขียวน้ำทะเล': 'teal', 'อมเขียว': 'teal',
    'ครีม': 'cream', 'งาช้าง': 'cream', 'ขาว': 'cream', 'เบจ': 'cream', 'ivory': 'cream', 'white': 'cream', 'beige': 'cream',
    'เทา': 'grey', 'เงิน': 'grey', 'gray': 'grey', 'silver': 'grey',
    'ดำ': 'dark', 'เข้ม': 'dark', 'black': 'dark',
    'ส้ม': 'orange',
    'น้ำตาล': 'brown', 'ไม้': 'brown',
    'ม่วง': 'purple',
}


def load_optional(name):
    p = HERE / name
    return json.loads(p.read_text(encoding='utf8')) if p.exists() else None


def preview(oid):
    path = (ROOT / PREVIEWS[oid]).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('outside repo')
    data = path.read_bytes()
    if hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest() != oid:
        raise ValueError('source changed')
    return data, mimetypes.guess_type(path.name)[0] or 'application/octet-stream'


class Gallery(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            data, mime = (HERE / 'gallery.html').read_bytes(), 'text/html; charset=utf-8'
        elif self.path == '/data':
            data, mime = DATA, 'application/x-ndjson'
        elif self.path.startswith('/image/') and self.path[7:] in PREVIEWS:
            try:
                data, mime = preview(self.path[7:])
            except (OSError, ValueError):
                self.send_error(404)
                return
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        if self.path.startswith('/image/'):
            self.send_header('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; sandbox")
            self.send_header('Cache-Control', 'private, max-age=3600')
        self.end_headers()
        self.wfile.write(data)


def normalize_color_query(val):
    q = val.strip().casefold()
    return COLOR_ALIASES.get(q, q)


def check_cast_selection(pair, role=None, episode=None):
    rules = load_optional('cast_collision_rules.json')
    assert rules, 'Missing cast_collision_rules.json (run build_phase2.py)'
    pair = pair.strip()
    role_u = role.strip().upper() if role else None
    ep_u = episode.strip().upper() if episode else None

    findings = []
    valid_actor_id = 'actor:' + pair
    if valid_actor_id not in ROWS_BY_ID:
        findings.append({
            'ruleId': 'CAST-03',
            'severity': 'P0_BLOCK',
            'collisionScope': 'INVALID_P9_PAIR',
            'message': f'Pair {pair} ไม่อยู่ในทะเบียน P9 290 คู่ (wardrobe.js ไม่รองรับ)',
        })
        return {
            'pair': pair,
            'role': role_u,
            'episode': ep_u,
            'verdict': 'BLOCK',
            'sameEpisodeCollision': False,
            'crossEpisodeReservation': False,
            'internalOnly': True,
            'castCsvModified': False,
            'findings': findings,
        }

    outfit, head = pair.split('/', 1)
    reserved = rules['reservedPairs']

    def actor_episodes(rp, actor_code):
        by_actor = rp.get('episodesByActor') or {}
        if actor_code in by_actor:
            return list(by_actor[actor_code])
        return list(rp.get('episodes') or [])

    # CAST-01: Duplicate pair across distinct roles — evaluate STRICTLY per other actor_code's own episodes!
    for rp in reserved:
        if rp['pair'] != pair:
            continue
        other_roles = [a for a in rp['actors'] if a != role_u]
        for other_actor in other_roles:
            other_eps = actor_episodes(rp, other_actor)
            other_src = (rp.get('sourceByActor') or {}).get(other_actor, 'CAST_CSV')
            same_ep = bool(ep_u and ep_u in other_eps)
            scope = 'SAME_EPISODE_COLLISION' if same_ep else 'CROSS_EPISODE_RESERVATION'
            if same_ep:
                msg = (
                    f'ชนกันภายในตอนเดียว ({ep_u}): Pair {pair} ถูกใช้โดยบทบาท {other_actor} '
                    f'ในตอนเดียวกัน (ตอนของ {other_actor}: {other_eps})'
                )
            elif ep_u:
                msg = (
                    f'การจองคู่ข้ามตอน (ไม่ชนใน {ep_u}): Pair {pair} ถูกจองโดยบทบาท {other_actor} '
                    f'ในตอนอื่น {other_eps} (บทบาท {other_actor} ไม่ปรากฏใน {ep_u})'
                )
            else:
                msg = (
                    f'การจองคู่ข้ามตอน: Pair {pair} ถูกจองโดยบทบาท {other_actor} '
                    f'ในตอน {other_eps}'
                )
            findings.append({
                'ruleId': 'CAST-01',
                'severity': 'P0_BLOCK',
                'collisionScope': scope,
                'conflictingActor': other_actor,
                'conflictingActorSource': other_src,
                'conflictingActorEpisodes': other_eps,
                'sameEpisodeOverlap': [ep_u] if same_ep else [],
                'message': msg,
                'note': rp['note'],
            })

    # CAST-02: Duplicate head identity across distinct roles (per-actor episodes)
    for rp in reserved:
        if rp['head'] == head and rp['pair'] != pair:
            other_roles = [a for a in rp['actors'] if a != role_u]
            for other_actor in other_roles:
                other_eps = actor_episodes(rp, other_actor)
                same_ep = bool(ep_u and ep_u in other_eps)
                scope = 'SAME_EPISODE_COLLISION' if same_ep else 'CROSS_EPISODE_RESERVATION'
                findings.append({
                    'ruleId': 'CAST-02',
                    'severity': 'P0_BLOCK',
                    'collisionScope': scope,
                    'conflictingActor': other_actor,
                    'conflictingActorEpisodes': other_eps,
                    'sameEpisodeOverlap': [ep_u] if same_ep else [],
                    'message': f'Head {head} ถูกใช้แล้วโดยบทบาท {other_actor} ในคู่ {rp["pair"]} (ตอนของ {other_actor}: {other_eps})',
                })

    # CAST-04 & CAST-05: Same-episode outfit collision & zombie base collision (strictly per actor_code)
    if ep_u:
        for rp in reserved:
            if rp['outfit'] == outfit and rp['pair'] != pair:
                for other_actor in rp['actors']:
                    if other_actor == role_u:
                        continue
                    other_eps = actor_episodes(rp, other_actor)
                    if ep_u in other_eps:
                        is_z = head.startswith('Z') or rp['head'].startswith('Z')
                        findings.append({
                            'ruleId': 'CAST-05' if is_z else 'CAST-04',
                            'severity': 'P1_WARN',
                            'collisionScope': 'SAME_EPISODE_OUTFIT',
                            'conflictingActor': other_actor,
                            'conflictingActorEpisodes': other_eps,
                            'sameEpisodeOverlap': [ep_u],
                            'message': f'ตอน {ep_u}: ชุด {outfit} ซ้ำกับบทบาท {other_actor} ({rp["pair"]})',
                        })

    # CAST-06: Visual clue & color guard for EP001 G03 frames
    if ep_u == 'EP001' and role_u != 'G03':
        if outfit in ('W01', 'W10', 'W14', '29'):
            findings.append({
                'ruleId': 'CAST-06',
                'severity': 'P1_WARN',
                'collisionScope': 'COLOR_CLUE_COLLISION',
                'message': f'ชุด {outfit} โทนเหลือง อาจกลืนเบาะแสเทปเหลือง #F2C92E ของ G03 ในเฟรมเดียวกัน',
            })
        elif outfit == 'W05':
            findings.append({
                'ruleId': 'CAST-06',
                'severity': 'P1_WARN',
                'collisionScope': 'COLOR_CLUE_COLLISION',
                'message': 'ชุด W05 สีเสื้อฟ้าเดียวกับ G03 ห้ามใช้กับตัวประกอบในเฟรมเดียวกับ G03',
            })

    verdict = 'BLOCK' if any(f['severity'] == 'P0_BLOCK' for f in findings) else (
        'WARN' if findings else 'PASS'
    )
    return {
        'pair': pair,
        'role': role_u,
        'episode': ep_u,
        'verdict': verdict,
        'sameEpisodeCollision': any(f.get('collisionScope') == 'SAME_EPISODE_COLLISION' for f in findings),
        'crossEpisodeReservation': any(f.get('collisionScope') == 'CROSS_EPISODE_RESERVATION' for f in findings),
        'internalOnly': True,
        'castCsvModified': False,
        'findings': findings,
    }


def run_check():
    summary = json.loads((HERE / 'summary.json').read_text(encoding='utf8'))
    assert len(ROWS) == len({r['id'] for r in ROWS}) == summary['records']
    assert len(PREVIEWS) == summary['uniqueBlobs']
    groups = json.loads((HERE / 'duplicates.json').read_text(encoding='utf8'))
    assert len(groups) == summary['duplicateGroups']
    assert sum(len(v) - 1 for v in groups.values()) + len(PREVIEWS) == summary['files']
    for oid in PREVIEWS:
        preview(oid)
    for r in ROWS:
        assert r['status'] in ORDER
        assert (r['path'] is None) == (r['status'] == 'MISSING')
        if r['status'] != 'MISSING':
            assert r['preview'] or r.get('swatch'), r['id']
        if r.get('duplicateGroup'):
            assert r['path'] in groups[r['duplicateGroup']]
        if r['id'].startswith('actor:'):
            k, h = r['use']['pair'].split('/')
            assert h in next(o for o in ROWS if o['id'] == 'outfit:' + k)['heads']
        if r.get('crop'):
            x, y, w, h = r['crop']
            assert x >= 0 and y >= 0 and w > 0 and h > 0

    # Phase 2 & Hardening 01 (INT-GAP-03) integrity verification
    si = load_optional('search_index.json')
    top20 = load_optional('adapt_top20.json')
    canon = load_optional('canonical_duplicates.json')
    cast = load_optional('cast_collision_rules.json')
    assert si and top20 and canon and cast, 'Missing Phase 2 JSON artifacts (run build_phase2.py)'

    assert si['internalOnly'] is True and si['recordCount'] == len(ROWS)
    assert set(si['entries'].keys()) == set(ROWS_BY_ID.keys())
    assert all(e['internalOnly'] is True for e in si['entries'].values())

    assert top20['internalOnly'] is True and top20['topCount'] == 20 and len(top20['items']) == 20
    for item in top20['items']:
        assert item['id'] in ROWS_BY_ID and ROWS_BY_ID[item['id']]['status'] == 'ADAPT'
        assert item['internalOnly'] is True

    assert canon['internalOnly'] is True and canon['originalsDeleted'] is False
    assert canon['summary']['totalDuplicateGroups'] == len(groups) == 129
    assert len(canon['groups']) == 129
    for g in canon['groups']:
        assert g['originalsDeleted'] is False
        assert g['canonicalId'] in ROWS_BY_ID
        assert (ROOT / g['canonicalPath']).is_file(), f'Missing original file {g["canonicalPath"]}'
        for a in g['aliases']:
            assert (ROOT / a['path']).is_file(), f'Original duplicate must not be deleted: {a["path"]}'

    assert cast['internalOnly'] is True and cast['castCsvModified'] is False
    assert all('episodesByActor' in rp for rp in cast['reservedPairs'])
    assert any(c['collisionId'] == 'COL-G03-YUM-W05-T05' for c in cast['activeCollisions'])

    # Hardening 01 (INT-GAP-03) core assertions
    res_g03_ep001 = check_cast_selection('W05/T05', role='G03', episode='EP001')
    assert res_g03_ep001['verdict'] == 'BLOCK'
    assert res_g03_ep001['sameEpisodeCollision'] is False
    assert res_g03_ep001['crossEpisodeReservation'] is True
    yum_f = next(f for f in res_g03_ep001['findings'] if f['ruleId'] == 'CAST-01' and f['conflictingActor'] == 'YUM')
    assert 'EP001' not in yum_f['conflictingActorEpisodes']
    assert yum_f['sameEpisodeOverlap'] == []

    res_ep027 = check_cast_selection('W05/T05', role='YUM', episode='EP027')
    assert res_ep027['verdict'] == 'BLOCK' and res_ep027['sameEpisodeCollision'] is True
    assert any(f['sameEpisodeOverlap'] == ['EP027'] for f in res_ep027['findings'])

    res_same_role = check_cast_selection('02/02A', role='TON', episode='EP001')
    assert res_same_role['verdict'] == 'PASS' and res_same_role['findings'] == []

    res_pass = check_cast_selection('W18/T18', role='YUM', episode='EP027')
    assert res_pass['verdict'] == 'PASS'

    print(
        len(ROWS), 'IDs,', len(PREVIEWS), 'original previews verified | Phase 2 + Hardening 01 (INT-GAP-03) OK:',
        'search_index(5 facets), adapt_top20(20), canonical_duplicates(129 groups, 0 deleted), cast_guard(per-actor episodes verified)'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('words', nargs='*')
    parser.add_argument('--id')
    parser.add_argument('--kind')
    parser.add_argument('--status', choices=ORDER)
    parser.add_argument('--category', help='Filter by Phase 2 category (character, prop_3d, environment_3d, material_texture, scene_plate, prop_2d, lookdev, gap, reference_file)')
    parser.add_argument('--event', help='Filter by event/episode/shot (e.g. asok_bts, factory_night, evidence_clue, EP001, S45)')
    parser.add_argument('--color', help='Filter by color name (Thai/English) or hex (e.g. ฟ้า, เหลือง, blue, #46749d)')
    parser.add_argument('--character', help='Filter by character ID, role code, or profile (e.g. G03, W05/T05, R02, ST01)')
    parser.add_argument('--rights', help='Filter by rights flag/tier (e.g. ORIGINAL_PENDING_REVIEW, RIGHTS_PENDING, VERIFY_BEFORE_RELEASE, blocked, safe-internal)')
    parser.add_argument('--canonical-only', action='store_true', help='Hide duplicate alias paths and show canonical IDs only')
    parser.add_argument('--canonical-of', metavar='ID_OR_PATH', help='Look up proposed Canonical ID and all duplicate paths for an ID or repo path')
    parser.add_argument('--top-adapt', nargs='?', const=20, type=int, metavar='N', help='List top N most reused ADAPT items (default 20)')
    parser.add_argument('--check-cast', metavar='OUTFIT/HEAD', help='Validate character pair against S01 cast collision rules (e.g. W05/T05)')
    parser.add_argument('--role', help='Actor role code used with --check-cast (e.g. G03, YUM)')
    parser.add_argument('--episode', help='Episode code used with --check-cast (e.g. EP001, EP027)')
    parser.add_argument('--json', action='store_true', dest='as_json', help='Output JSON instead of compact text lines')
    parser.add_argument('--limit', type=int, default=12)
    parser.add_argument('--serve', type=int, metavar='PORT')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()

    if args.serve:
        with ThreadingHTTPServer(('127.0.0.1', args.serve), Gallery) as server:
            print(f'http://127.0.0.1:{args.serve}/', flush=True)
            server.serve_forever()
        return

    if args.check:
        run_check()
        return

    if args.top_adapt is not None:
        top20 = load_optional('adapt_top20.json')
        assert top20, 'Missing adapt_top20.json'
        items = top20['items'][:args.top_adapt]
        if args.as_json:
            print(json.dumps(items, ensure_ascii=False, indent=2))
        else:
            print(f'Top {len(items)} ADAPT (internalOnly=true):')
            for it in items:
                ev = it['evidence']
                print(f"{it['rank']:2d}. {it['id']} | score={it['reuseScore']} | ep={ev['episodesCount']} sh={ev['p3gShotsCount']} bind={ev['materialBindingsCount']} | {it['rights']} | {it['adaptAction']}")
        return

    if args.canonical_of:
        canon = load_optional('canonical_duplicates.json')
        assert canon, 'Missing canonical_duplicates.json'
        q = args.canonical_of.strip()
        match_group = None
        for g in canon['groups']:
            if q == g['canonicalId'] or q == g['canonicalPath'] or any(q in (a['id'], a['path']) for a in g['aliases']):
                match_group = g
                break
        if match_group:
            print(json.dumps(match_group, ensure_ascii=False, indent=2))
        elif q in ROWS_BY_ID:
            print(json.dumps({'id': q, 'canonicalId': q, 'duplicateGroup': None, 'originalsDeleted': False}, ensure_ascii=False, indent=2))
        else:
            parser.error('unknown ID or path')
        return

    if args.check_cast:
        res = check_cast_selection(args.check_cast, role=args.role, episode=args.episode)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            scope_tag = (
                f"sameEp={res['sameEpisodeCollision']} crossEp={res['crossEpisodeReservation']}"
            )
            print(
                f"[{res['verdict']}] {res['pair']} (role={res['role'] or '-'}, ep={res['episode'] or '-'}) | "
                f"{scope_tag} | internalOnly=true | castCsvModified=false"
            )
            for f in res['findings']:
                sc = f.get('collisionScope')
                sc_str = f"/{sc}" if sc else ''
                print(f"  - {f['ruleId']} [{f['severity']}{sc_str}]: {f['message']}")
            if not res['findings']:
                print('  - ผ่านกฎป้องกันตัวละคร ID ชนกันทั้งหมด (CAST-01..CAST-06)')
        return

    if args.id:
        item = ROWS_BY_ID.get(args.id)
        if not item:
            parser.error('unknown ID')
        out = dict(item)
        if out.get('duplicateGroup'):
            out['sameBytes'] = json.loads((HERE / 'duplicates.json').read_text(encoding='utf8'))[out['duplicateGroup']]
        si = load_optional('search_index.json')
        if si and args.id in si['entries']:
            out['phase2'] = si['entries'][args.id]
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    si = load_optional('search_index.json')
    entries = si['entries'] if si else {}
    color_q = normalize_color_query(args.color) if args.color else None
    cat_q = args.category.strip().casefold() if args.category else None
    event_q = args.event.strip().casefold() if args.event else None
    char_q = args.character.strip().casefold() if args.character else None
    rights_q = args.rights.strip().casefold() if args.rights else None

    results = []
    for r in ROWS:
        rid = r['id']
        if args.kind and not rid.startswith(args.kind + ':'):
            continue
        if args.status and args.status != r['status']:
            continue
        meta = entries.get(rid, {})
        if args.canonical_only and meta and not meta.get('isCanonical', True):
            continue
        if cat_q and meta.get('category', '').casefold() != cat_q:
            continue
        if event_q:
            evs = [e.casefold() for e in meta.get('events', [])]
            if not any(event_q in e for e in evs):
                continue
        if color_q:
            cols = [c.casefold() for c in meta.get('colors', [])]
            hxs = [h.casefold() for h in meta.get('hexes', [])]
            if color_q not in cols and color_q not in hxs:
                continue
        if char_q:
            chars = [c.casefold() for c in meta.get('characters', [])]
            if not any(char_q == c or char_q in c for c in chars):
                continue
        if rights_q:
            if rights_q == 'blocked':
                if not meta.get('blocked', False):
                    continue
            elif rights_q == 'safe-internal':
                if meta.get('blocked', False) or r['rights'] == 'UNRESOLVED':
                    continue
            elif rights_q == 'internal':
                if not meta.get('internalOnly', True):
                    continue
            else:
                if rights_q not in r['rights'].casefold() and rights_q not in meta.get('rightsTier', '').casefold():
                    continue
        if args.words:
            blob = (json.dumps(r, ensure_ascii=False) + ' ' + json.dumps(meta, ensure_ascii=False)).casefold()
            if not all(w.casefold() in blob for w in args.words):
                continue
        results.append(r)

    results.sort(key=lambda r: (ORDER.index(r['status']), r['id'].startswith('file:'), r['id']))
    if args.as_json:
        payload = [
            {
                'id': r['id'],
                'status': r['status'],
                'name': r['name'],
                'path': r['path'],
                'rights': r['rights'],
                'phase2': entries.get(r['id']),
            }
            for r in results[:args.limit]
        ]
        print(json.dumps({'total': len(results), 'internalOnly': True, 'items': payload}, ensure_ascii=False, indent=2))
        return

    print(len(results), 'matches')
    for r in results[:args.limit]:
        m = entries.get(r['id'], {})
        tag = ' [BLOCKED_REF_ONLY]' if m.get('blocked') else ''
        dup = f" -> canon:{m['canonicalId']}" if m and not m.get('isCanonical', True) else ''
        print(r['status'], r['id'], r['name'], r['rights'] + tag + dup)


if __name__ == '__main__':
    main()
