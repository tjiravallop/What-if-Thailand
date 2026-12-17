"""Verify Master Rig P2/P3 (R01-R08 x walk, V2 run, brake, turn, 3 stair sizes + 25 prior actions)
and export all P2/P3 visual audit boards."""
import base64
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import shutil
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
out = root / 'output'
exe = os.getenv('CHROME') or shutil.which('chromium') or shutil.which('google-chrome')

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=exe, args=['--disable-gpu', '--no-sandbox'])
    page = browser.new_page(viewport={'width': 1280, 'height': 980})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    page.set_content((out / 'F3_Cast_Rig_Review.html').read_text())
    page.evaluate('Promise.all([document.fonts.ready, R.ready])')

    # Verify all 6 cast cards, A/B variants, 11 expr modes, and all R01-R08 profiles
    all_exprs = ['auto', 'neutral', 'shock', 'fear', 'anger', 'worry', 'cry', 'smirk', 'happy', 'laugh', 'strain']
    all_profiles = ['auto', 'R01', 'R02', 'R03', 'R04', 'R05', 'R06', 'R07', 'R08']
    for cid in ('01', '02', '03', '04', '05', 'hero'):
        page.click(f'.cast-card[data-char="{cid}"]')
        assert page.evaluate('charId') == cid
        if cid != 'hero':
            for v in ('B', 'A'):
                page.click(f'#var{v}')
                assert page.evaluate('variant') == v
            for ex in all_exprs:
                page.select_option('#exprSelect', ex)
                assert page.evaluate('expr') == ex
            page.select_option('#exprSelect', 'auto')
    page.click('.cast-card[data-char="04"]')
    for pid in all_profiles:
        page.select_option('#profileSelect', pid)
        assert page.evaluate('profileMode') == pid
    page.select_option('#profileSelect', 'auto')

    # Verify all inspection toggles including P2 #profilesMode
    page.click('.cast-card[data-char="03"]')
    for tid in ('#idleCompare', '#lineupMode', '#profilesMode', '#headZoom', '#hands', '#legZoom', '#bones', '#flip'):
        page.check(tid)
        page.uncheck(tid)

    # Verify P3 locomotion group, stair presets, and capture P3 desktop UI screenshots
    page.get_by_text('การก้าว', exact=True).click()
    page.click('#run')
    page.click('.cast-card[data-char="02"]')
    page.evaluate('u = 0.42; paint()')
    page.screenshot(path='/tmp/ui_p3_desktop.png')

    page.click('#stairUp')
    page.click('.cast-card[data-char="04"]')
    assert not page.locator('#stairSettings').is_hidden()
    for pid in ('shallow', 'steep', 'standard'):
        page.click(f'#stairPreset_{pid}')
        assert page.evaluate('stairPresetId') == pid
    page.click('#stairPreset_steep')
    page.evaluate('u = 0.48; paint()')
    page.screenshot(path='/tmp/ui_p3_stairs.png')
    page.click('#stairPreset_standard')

    # Capture P2 lineup + 8profiles UI check screenshots cleanly as well
    page.get_by_text('ชุดเดิม', exact=True).click()
    page.click('#chair')
    page.evaluate('u = 0; paint()')
    page.check('#lineupMode')
    page.screenshot(path='/tmp/ui_p2_desktop.png')
    page.screenshot(path='/tmp/ui_p2_lineup.png')
    page.uncheck('#lineupMode')

    page.click('.cast-card[data-char="04"]')
    page.get_by_text('กีฬา', exact=True).click()
    page.click('#kick')
    page.check('#profilesMode')
    page.screenshot(path='/tmp/ui_p2_8profiles.png')
    page.uncheck('#profilesMode')

    # Verify scooter helmet & JSON/PNG export with profile metadata
    page.click('.cast-card[data-char="04"]')
    page.get_by_text('ชุดเดิม', exact=True).click()
    page.click('#ride')
    assert not page.locator('#helmetWrap').is_hidden()
    page.uncheck('#helmet')
    page.check('#helmet')
    page.click('#play')
    page.wait_for_function('u > 0.03')
    page.click('#play')
    assert not page.evaluate('live')
    with page.expect_download(timeout=5000) as ev:
        page.click('#png')
    png_path = out / 'F3_04A_ride_test.png'
    ev.value.save_as(png_path)
    assert png_path.read_bytes().startswith(b'\x89PNG')
    with page.expect_download(timeout=5000) as ev:
        page.click('#json')
    json_path = out / 'F3_04A_ride_test.json'
    ev.value.save_as(json_path)
    exported = json.loads(json_path.read_text())
    assert exported['character'] == '04' and exported['profile'] == 'R04'

    # Check mobile viewport fit (375px wide, zero horizontal overflow across ALL tabs incl. การก้าว)
    page.set_viewport_size({'width': 375, 'height': 810})
    page.get_by_text('การก้าว', exact=True).click()
    page.click('#walk')
    page.wait_for_timeout(80)
    page.screenshot(path='/tmp/ui_p3_mobile.png')
    for tab in page.locator('#groups button').all():
        tab.click()
        sw = page.evaluate('document.body.scrollWidth')
        assert sw <= 375, f'Mobile overflow on tab {tab.inner_text()}: scrollWidth={sw}'
    page.set_viewport_size({'width': 1280, 'height': 980})

    # Verify camera framing across ALL 5 cast characters on native profiles x A/B x 2 dirs x ALL actions
    bounds_count = page.evaluate('''() => {
      const test = document.createElement('canvas')
      test.width = 800; test.height = 560
      const g = test.getContext('2d', {willReadFrequently: true})
      const ink = (x, y, w, h) => g.getImageData(x, y, w, h).data.some(n => n > 0)
      let checked = 0
      for (const cid of ['01', '02', '03', '04', '05']) {
        const pid = R.characters[cid].nativeProfile
        for (const variant of ['A', 'B']) {
          for (const flip of [false, true]) {
            for (const [aid, a] of Object.entries(R.actions)) {
              if (!a.group) continue
              for (const u of [0, a.mark ?? 0.5, 1]) {
                const m = R.sample(aid, u, {profile: pid})
                const view = m.camera || a, scale = view.scale
                g.clearRect(0, 0, 800, 560)
                const cx = 400 + scale * (flip ? view.center : -view.center)
                R.draw(g, m, {x: cx, y: view.ground ?? 524, scale, flip, shadow: false, character: cid, variant, expression: 'auto'})
                if (ink(0, 0, 800, 2) || ink(0, 0, 2, 560) || ink(798, 0, 2, 560)) {
                  throw Error(`Out of frame: ${cid}${variant}(${pid}) flip=${flip} ${aid} u=${u}`)
                }
                checked++
              }
            }
          }
        }
      }
      return checked
    }''')

    # Board 1: 8-Profile Master Rig Comparison (R01-R08 across Idle, Dash, Chair, Ride, Kick)
    b_prof = page.evaluate('''() => {
      const pids = Object.keys(R.profiles)
      const cols = [['chair', 0, 'ยืน Idle'], ['dash', 0.45, 'พุ่งตัว'], ['chair', 1, 'นั่งเก้าอี้'], ['ride', 0.25, 'ขี่รถ'], ['kick', 0.56, 'เตะสูง']]
      const cw = 300, ch = 225, lw = 170, header = 64
      const cv = document.createElement('canvas')
      cv.width = lw + cw * cols.length; cv.height = header + ch * pids.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 12, 46, 40)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P2', 20, 40)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('MASTER RIG P2 • เทียบ 8 โครงสัดส่วน (R01–R08) บนความสูง-ความหนา-พื้น y=0 เดียวกัน', 74, 40)

      const charFor = {R01:'02', R02:'01', R03:'hero', R04:'04', R05:'03', R06:'05', R07:'hero', R08:'03'}
      pids.forEach((pid, r) => {
        const y0 = header + r * ch, spec = R.resolveProfile(pid, {baseProfile: 'R01'})
        g.fillStyle = '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = '#86e4d4'; g.font = 'bold 16px monospace'; g.fillText(pid, 16, y0 + 36)
        g.fillStyle = '#fff7e6'; g.font = 'bold 15px Thai'; g.fillText(spec.name, 16, y0 + 62)
        g.fillStyle = '#9fc2c2'; g.font = '12px monospace'
        g.fillText(`leg:${spec.bones.thigh}+${spec.bones.shin} f:${spec.foot.height}`, 16, y0 + 88)
        g.fillText(`col:${spec.bones.collar} arm:${spec.bones.upper}+${spec.bones.fore}`, 16, y0 + 108)
        g.fillText(`w:${spec.limbWidth} h:${spec.headScale}`, 16, y0 + 128)
        const cid = charFor[pid] || 'hero'
        cols.forEach(([aid, u, label], c) => {
          const x0 = lw + c * cw
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          const gy = y0 + ch - 22
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 20)
          g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const m = R.sample(aid, u, {profile: pid, baseProfile: R.characters[cid]?.nativeProfile || 'R01'})
          const view = m.camera || R.actions[aid], sc = (view.scale || 1) * 0.36
          R.draw(g, m, {x: x0 + cw/2 - view.center * sc, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 12px Thai'
          g.fillText(`${label} (${cid})`, x0 + 8, y0 + 18)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P2_8Profiles_Compare.png').write_bytes(base64.b64decode(b_prof))

    # Board 2: 5-Cast (01-05) 1:1 Idle vs Live Rig + Chair/Squat on Shared Floor
    b_idle = page.evaluate('''() => {
      const cw = 360, ch = 420, header = 56
      const chars = [
        ['01', 'R02', 0.985, '01A สาวออฟฟิศ (R02)'],
        ['02', 'R01', 1.000, '02A ชายวัยทำงาน (R01)'],
        ['03', 'R05', 0.937, '03A ชายสูงวัย (R05)'],
        ['04', 'R04', 0.761, '04A เด็กนักเรียน (R04)'],
        ['05', 'R06', 1.015, '05A เจ้าหน้าที่ รปภ. (R06)'],
      ]
      const cv = document.createElement('canvas')
      cv.width = cw * chars.length; cv.height = header + ch * 2
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 44, 36)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P2', 20, 36)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('เทียบสัดส่วนจริง 1:1 ต้นฉบับ Idle vs Rig (01–05) บนพื้น y=0 เดียวกัน + นั่งเก้าอี้ & นั่งยอง', 72, 35)

      chars.forEach(([cid, pid, refRatio, label], col) => {
        const x0 = col * cw
        const stand = R.sample('chair', 0, {profile: pid})
        const chair = R.sample('chair', 1, {profile: pid})
        const squat = R.sample('squat', 1, {profile: pid})
        // Row 1: Original Idle vs Native Profile Rig (shared ground)
        g.save(); g.beginPath(); g.rect(x0 + 2, header + 2, cw - 4, ch - 4); g.clip()
        g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, header + 2, cw - 4, ch - 4)
        const gy = header + ch - 28
        g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 26)
        g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
        const sc = 0.72, refH = 496 * sc * refRatio
        R.drawCastRef(g, cid, x0 + 20, gy - refH, 145, refH)
        R.draw(g, stand, {x: x0 + 265 - stand.hip.x * sc, y: gy, scale: sc, shadow: true, props: false, character: cid, variant: 'A', expression: 'neutral'})
        g.fillStyle = '#14343a'; g.font = 'bold 13px Thai'; g.fillText(label, x0 + 10, header + 22)
        g.restore()

        // Row 2: Chair (left) + Deep Squat (right)
        const y1 = header + ch
        g.save(); g.beginPath(); g.rect(x0 + 2, y1 + 2, cw - 4, ch - 4); g.clip()
        g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y1 + 2, cw - 4, ch - 4)
        const gy2 = y1 + ch - 28
        g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy2, cw - 4, 26)
        g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy2 - 1, cw - 4, 1)
        const sc2 = 0.60
        R.draw(g, chair, {x: x0 + 84 - chair.hip.x * sc2, y: gy2, scale: sc2, shadow: true, props: true, character: cid, variant: 'A', expression: 'neutral'})
        R.draw(g, squat, {x: x0 + 236 - squat.hip.x * sc2, y: gy2, scale: sc2, shadow: true, props: false, character: cid, variant: 'A', expression: 'neutral'})
        g.fillStyle = '#14343a'; g.font = 'bold 13px Thai'; g.fillText(`${cid}: นั่งเก้าอี้ (ซ้าย) • นั่งยองลึก (ขวา)`, x0 + 10, y1 + 22)
        g.restore()
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P2_5Cast_Idle_Compare.png').write_bytes(base64.b64decode(b_idle))

    # Board 3: Close-up Anatomical Joints Audit on 03 (R05) & 04 (R04) + regression check on 01/05
    b_joints = page.evaluate('''() => {
      const cw = 265, ch = 260, header = 62
      const cols = [
        '1. คอ–ไหล่ (A • ขวา)',
        '2. คอ–ไหล่ (B • ซ้าย flip)',
        '3. ศอก–ข้อมือ',
        '4. เข่า–ชุด (นั่งยอง)',
        '5. รองเท้า–ข้อเท้า (y=0)',
        '6. สกูตเตอร์+หมวก (Ride)',
      ]
      const rows = [['03', 'R05'], ['04', 'R04'], ['01', 'R02'], ['05', 'R06']]
      const cv = document.createElement('canvas')
      cv.width = cw * cols.length; cv.height = header + ch * rows.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 12, 44, 38)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P2', 20, 39)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('ตรวจซูม 6 จุดกายวิภาค P2: ชายสูงวัย (03/R05) • เด็กนักเรียน (04/R04) • 01/R02 • 05/R06', 70, 38)

      rows.forEach(([cid, pid], r) => {
        const y0 = header + r * ch
        const opts = {profile: pid}
        const pChair0 = R.sample('chair', 0, opts)
        const pGuard = R.sample('guard', 0.68, opts)
        const pSquat = R.sample('squat', 1.0, opts)
        const pChair1 = R.sample('chair', 1.0, opts)
        const pRide = R.sample('ride', 0.25, opts)
        const z = cid === '04' ? 1.25 : 1.0

        const cell = (c, fn) => {
          const x0 = c * cw
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          fn(x0, y0)
          g.fillStyle = '#0c272eee'; g.fillRect(x0 + 2, y0 + 2, cw - 4, 24)
          g.fillStyle = '#86e4d4'; g.font = 'bold 12px Thai'
          g.fillText(`${cid}(${pid}) • ${cols[c]}`, x0 + 8, y0 + 18)
          g.restore()
        }
        cell(0, (x0, y0) => {
          const sc = 1.28 * z, cx = pChair0.neck.x, cy = pChair0.neck.y + 26
          R.draw(g, pChair0, {x: x0 + cw/2 - cx*sc, y: y0 + ch/2 + 12 - cy*sc, scale: sc, shadow: false, props: false, character: cid, variant: 'A', expression: 'neutral'})
        })
        cell(1, (x0, y0) => {
          const sc = 1.28 * z, cx = pGuard.neck.x, cy = pGuard.neck.y + 26
          R.draw(g, pGuard, {x: x0 + cw/2 + cx*sc, y: y0 + ch/2 + 12 - cy*sc, scale: sc, flip: true, shadow: false, props: false, character: cid, variant: 'B', expression: 'strain'})
        })
        cell(2, (x0, y0) => {
          const sc = 1.65 * z, a = pGuard.arm[0], cx = (a.elbow.x + a.wrist.x)/2 + 4, cy = (a.elbow.y + a.wrist.y)/2
          R.draw(g, pGuard, {x: x0 + cw/2 - cx*sc, y: y0 + ch/2 + 10 - cy*sc, scale: sc, shadow: false, props: false, character: cid, variant: 'A', expression: 'anger'})
        })
        cell(3, (x0, y0) => {
          const sc = 1.15 * z, gy = y0 + ch - 22
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 20); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const cx = (pSquat.hip.x + pSquat.leg[0].knee.x)/2
          R.draw(g, pSquat, {x: x0 + cw/2 - cx*sc, y: gy, scale: sc, shadow: true, props: false, character: cid, variant: 'A', expression: 'strain'})
        })
        cell(4, (x0, y0) => {
          const sc = 1.80 * z, gy = y0 + ch - 30
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 28); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const cx = pChair1.leg[0].ankle.x + 8
          R.draw(g, pChair1, {x: x0 + cw/2 - cx*sc, y: gy, scale: sc, shadow: true, props: true, character: cid, variant: 'A', expression: 'neutral'})
        })
        cell(5, (x0, y0) => {
          const sc = 0.48, gy = y0 + ch - 18
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 16); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          R.draw(g, pRide, {x: x0 + cw/2 - 54*sc, y: gy, scale: sc, shadow: true, props: true, helmet: true, character: cid, variant: 'B', expression: 'neutral'})
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P2_03_04_Joints_Audit.png').write_bytes(base64.b64decode(b_joints))

    # Board 4: 5-Cast Shared Baseline Lineup across Signature Actions
    b_lineup = page.evaluate('''() => {
      const acts = [['chair', 0, 'ยืน Idle'], ['dash', 0.45, 'พุ่งตัว'], ['kick', 0.56, 'เตะสูง'], ['chair', 1.0, 'นั่งเก้าอี้'], ['ride', 0.25, 'ขี่สกูตเตอร์']]
      const slots = [['01','R02','A'], ['02','R01','A'], ['03','R05','A'], ['04','R04','A'], ['05','R06','A']]
      const cw = 1520, ch = 260, header = 58
      const cv = document.createElement('canvas')
      cv.width = cw; cv.height = header + ch * acts.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 44, 36)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P2', 20, 36)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('เรียงเทียบ 5 คาแรคเตอร์ (01–05) บนโครงประจำตัว × พื้น y=0 เดียวกัน (ความสูงเด็ก–สูงวัย–ร่างใหญ่)', 72, 35)

      acts.forEach(([aid, u, label], r) => {
        const y0 = header + r * ch, gy = y0 + ch - 28
        g.save(); g.beginPath(); g.rect(4, y0 + 2, cw - 8, ch - 4); g.clip()
        g.fillStyle = '#f6f2e4'; g.fillRect(4, y0 + 2, cw - 8, ch - 4)
        g.fillStyle = '#dce1d3'; g.fillRect(4, gy, cw - 8, 26)
        g.fillStyle = '#65807a'; g.fillRect(4, gy - 1, cw - 8, 1)
        const sc = 0.45
        slots.forEach(([cid, pid, v], i) => {
          const sx = 160 + i * 300
          const m = R.sample(aid, u, {profile: pid})
          const view = m.camera || R.actions[aid]
          R.draw(g, m, {x: sx - view.center * sc, y: gy, scale: sc, character: cid, variant: v, expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 13px Thai'; g.textAlign = 'center'
          g.fillText(`${cid}${v} ${R.characters[cid].name} (${pid})`, sx, gy + 18)
        })
        g.textAlign = 'left'
        g.fillStyle = '#14343a'; g.font = 'bold 16px Thai'; g.fillText(`${r+1}. ${label}`, 18, y0 + 24)
        g.restore()
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P2_5Cast_Lineup_Actions.png').write_bytes(base64.b64decode(b_lineup))

    # Board 5: All 25 Actions Audit specifically spotlighting 03 (R05) & 04 (R04) A/B both dirs
    b_25 = page.evaluate('''() => {
      const ids = Object.keys(R.actions)
      const cols = 5, rows = Math.ceil(ids.length / cols)
      const cw = 300, ch = 220, header = 60
      const cv = document.createElement('canvas')
      cv.width = cw * cols; cv.height = header + ch * rows
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 44, 38)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('25', 22, 37)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('ตรวจครบทั้ง 25 ท่า บนคาแรคเตอร์ใหม่ P2: 03 ชายสูงวัย (R05) & 04 เด็กนักเรียน (R04) × A/B × ซ้าย/ขวา', 70, 36)

      const roster = [['03','R05','A',false], ['04','R04','A',false], ['03','R05','B',true], ['04','R04','B',true]]
      ids.forEach((aid, i) => {
        const col = i % cols, row = Math.floor(i / cols)
        const x0 = col * cw, y0 = header + row * ch
        const [cid, pid, v, flip] = roster[i % roster.length]
        const def = R.actions[aid], u = def.mark ?? (aid === 'ride' ? 0.25 : 0.72)
        const m = R.sample(aid, u, {profile: pid}), view = m.camera || def, sc = (view.scale || 1) * 0.32, gy = y0 + ch - 20
        g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
        g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
        g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 20); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
        const sx = x0 + cw/2 + sc * (flip ? view.center : -view.center)
        R.draw(g, m, {x: sx, y: gy, scale: sc, flip, character: cid, variant: v, expression: 'auto'})
        g.fillStyle = '#14343a'; g.font = 'bold 12px Thai'
        g.fillText(`${i+1}. ${def.label} (${cid}${v}/${pid}${flip?' ←':' →'})`, x0 + 8, y0 + 18)
        g.restore()
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P2_All25_03_04.png').write_bytes(base64.b64decode(b_25))

    # Closed-eye eyelid audit across all 01A/B - 05A/B in rushFront closed=1
    b_eyes = page.evaluate('''() => {
      const cw = 210, ch = 220, header = 42
      const chars = ['01', '02', '03', '04', '05']
      const cv = document.createElement('canvas')
      cv.width = cw * chars.length; cv.height = header + ch * 2
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fff7e6'; g.font = 'bold 16px Thai'; g.fillText('Closed Eyelids Audit (01A/B – 05A/B on rushFront closed=1)', 16, 27)
      chars.forEach((cid, c) => {
        const pid = R.characters[cid].nativeProfile
        const m = R.sample('rushFront', 1, {profile: pid})
        ;['A', 'B'].forEach((v, r) => {
          const x0 = c * cw, y0 = header + r * ch
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          const sc = 2.0
          R.draw(g, m, {x: x0 + cw/2 - m.ear.x * sc - 24, y: y0 + ch/2 - m.ear.y * sc + 14, scale: sc, shadow: false, props: false, character: cid, variant: v, expression: 'neutral'})
          g.fillStyle = '#14343a'; g.font = 'bold 13px monospace'; g.fillText(`${cid}${v} (${pid})`, x0 + 10, y0 + 20)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    Path('/tmp/closed_eyes_01_05.png').write_bytes(base64.b64decode(b_eyes))

    # Capture original motion_15 V2 Chase Run (commit 4fa9c61) across 8 normalized stride phases
    v2_frames = []
    handler = partial(SimpleHTTPRequestHandler, directory=str(root.parent / 'phase_05'))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        v2p = browser.new_page()
        v2p.set_content('') if False else v2p.goto(f'http://127.0.0.1:{srv.server_port}/motion_15/motion.html')
        v2p.evaluate('ready()')
        v2_frames = v2p.evaluate('''() => {
          const out = []
          const phases = [0, 0.14, 0.28, 0.42, 0.50, 0.64, 0.78, 0.92]
          const cv0 = document.createElement('canvas'); cv0.width = 220; cv0.height = 240
          const ctx0 = cv0.getContext('2d')
          const saved = c
          c = ctx0
          for (const u of phases) {
            const t = 12.67 + u * 0.58
            const m = pose(t, false)
            ctx0.setTransform(1, 0, 0, 1, 0, 0)
            ctx0.clearRect(0, 0, 220, 240)
            ctx0.setTransform(0.42, 0, 0, 0.42, 110 - m.x * 0.42, 218 - m.y * 0.42)
            actor(m)
            out.push(cv0.toDataURL())
          }
          c = saved
          return out
        }''')
        v2p.close()
        srv.shutdown()

    # Board P3-1: Original motion_15 V2 Run (4fa9c61) vs P3 F3Rig Run across hero + 02/04/03/05
    b_v2 = page.evaluate('''async (v2Urls) => {
      const imgs = await Promise.all(v2Urls.map(src => new Promise(res => { const im = new Image(); im.onload = () => res(im); im.src = src })))
      const phases = [0, 0.14, 0.28, 0.42, 0.50, 0.64, 0.78, 0.92]
      const phaseNames = ['Strike R', 'Absorb', 'PushOff', 'Flight1', 'Strike L', 'Absorb L', 'PushOff L', 'Flight2']
      const rows = [
        ['v2', null, 'ต้นฉบับ motion_15 V2 (4fa9c61)'],
        ['hero', 'R01', 'P3 F3Rig • หุ่นต้นแบบ (R01)'],
        ['02', 'R01', 'P3 • 02A ชายวัยทำงาน (R01)'],
        ['04', 'R04', 'P3 • 04A เด็กนักเรียน (R04)'],
        ['03', 'R05', 'P3 • 03A ชายสูงวัย (R05)'],
        ['05', 'R06', 'P3 • 05A เจ้าหน้าที่ รปภ. (R06)'],
      ]
      const cw = 210, ch = 220, lw = 210, header = 62
      const cv = document.createElement('canvas')
      cv.width = lw + cw * phases.length; cv.height = header + ch * rows.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 44, 40)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P3', 20, 38)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('เทียบวิ่ง V2 ต้นฉบับ (motion_15 / 4fa9c61) กับ P3 Master Rig (hero, 02, 04, 03, 05) ครบ 8 จังหวะ', 70, 38)

      rows.forEach(([cid, pid, title], r) => {
        const y0 = header + r * ch
        g.fillStyle = r === 0 ? '#113a43' : '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = r === 0 ? '#ffb982' : '#86e4d4'; g.font = 'bold 14px Thai'; g.fillText(title, 14, y0 + 44)
        if (cid !== 'v2') {
          const smp = R.sample('run', 0, {profile: pid})
          g.fillStyle = '#a8c9c8'; g.font = '12px monospace'
          g.fillText(`${Math.round(smp.rootSpeed)} u/s • fly ${(smp.flightRatio*100)|0}%`, 14, y0 + 72)
          g.fillText(`stride ${Math.round(smp.cycleTravel)}u`, 14, y0 + 92)
        } else {
          g.fillStyle = '#d9ebe9'; g.font = '12px monospace'
          g.fillText('990 u/s • V2 Hermite', 14, y0 + 72)
          g.fillText('toe push-off + flight', 14, y0 + 92)
        }
        phases.forEach((u, c) => {
          const x0 = lw + c * cw, gy = y0 + ch - 22
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = r === 0 ? '#eef0e6' : '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 20); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          if (cid === 'v2') {
            g.drawImage(imgs[c], x0 - 5, y0 - 20)
          } else {
            const m = R.sample('run', u, {profile: pid})
            const sc = 0.42
            R.draw(g, m, {x: x0 + cw/2, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          }
          g.fillStyle = '#14343a'; g.font = 'bold 11px monospace'; g.fillText(`${c+1}. ${phaseNames[c]} (${u.toFixed(2)})`, x0 + 8, y0 + 18)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''', v2_frames)
    (out / 'F3_P3_RunV2_Compare.png').write_bytes(base64.b64decode(b_v2))

    # Board P3-2: 8-frame strips of Walk, Run, Brake, Turn (spotlight head-leads-body on Turn!)
    b_loco = page.evaluate('''() => {
      const specs = [
        ['walk', '02', 'R01', 'A', '1. เดินปกติ (Walk • Double-Support & 0-Slide)', [0, .12, .25, .42, .50, .62, .75, .92], 0.42],
        ['run',  '01', 'R02', 'A', '2. วิ่ง V2 (Run • Push-Off & True Airborne Flight)', [0, .15, .28, .42, .50, .65, .78, .92], 0.42],
        ['brake','05', 'R06', 'A', '3. เบรกวิ่ง (Brake • Heel Dig 0-Slide & Backward Recoil)', [0, .14, .28, .38, .48, .62, .78, 1.0], 0.36],
        ['turn', '04', 'R04', 'A', '4. กลับตัว 180° (Turn • หัวหันนำลำตัว look นำ face)', [0, .20, .35, .44, .52, .62, .76, 1.0], 0.50],
        ['turn', '03', 'R05', 'B', '5. กลับตัว 180° (03B • ตรวจท้ายทอยและจังหวะหันนำ)', [0, .20, .35, .44, .52, .62, .76, 1.0], 0.42],
      ]
      const cw = 210, ch = 225, header = 60
      const cv = document.createElement('canvas')
      cv.width = cw * 8; cv.height = header + ch * specs.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 44, 38)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P3', 20, 37)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('P3 การก้าว 8 จังหวะ: เดิน • วิ่ง V2 • เบรกหยุด • กลับตัว 180° (หัวหันนำลำตัว & เท้าไม่ไถล)', 70, 37)

      specs.forEach(([aid, cid, pid, v, label, us, sc], r) => {
        const y0 = header + r * ch
        us.forEach((u, c) => {
          const x0 = c * cw, gy = y0 + ch - 24
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 24, cw - 4, ch - 26); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 24, cw - 4, ch - 26)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 22); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const m = R.sample(aid, u, {profile: pid})
          const cx = m.id === 'brake' ? 40 : 0
          R.draw(g, m, {x: x0 + cw/2 - cx*sc, y: gy, scale: sc, character: cid, variant: v, expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = '11px monospace'
          const note = m.face !== undefined ? `look:${m.look.toFixed(2)} face:${m.face.toFixed(2)}` : `u=${u.toFixed(2)}`
          g.fillText(note, x0 + 8, gy + 16)
          g.restore()
        })
        g.fillStyle = '#0f2d36'; g.fillRect(2, y0 + 2, cv.width - 4, 22)
        g.fillStyle = '#86e4d4'; g.font = 'bold 13px Thai'; g.fillText(`${label}  •  ${cid}${v} (${pid})`, 12, y0 + 18)
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P3_Locomotion_Sheet.png').write_bytes(base64.b64decode(b_loco))

    # Board P3-3: Multi-Size Stairs (standard 72x44, shallow 94x30, steep 56x54) Up & Down on R01/R04/R05/R06
    b_stairs = page.evaluate('''() => {
      const presets = ['standard', 'shallow', 'steep']
      const chars = [['02','R01','ผู้ใหญ่ชาย (R01)'], ['04','R04','เด็กนักเรียน (R04)'], ['03','R05','ชายสูงวัย (R05)'], ['05','R06','ร่างใหญ่ (R06)']]
      const cw = 300, ch = 225, lw = 175, header = 60
      const cols = [];
      presets.forEach(p => { cols.push([p, 'stairUp', 0.42]); cols.push([p, 'stairDown', 0.46]) })
      const cv = document.createElement('canvas')
      cv.width = lw + cw * cols.length; cv.height = header + ch * chars.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 44, 38)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P3', 20, 37)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('บันไดต่างขนาด 3 แบบ (มาตรฐาน BTS 72×44 • กว้าง-เตี้ย 94×30 • แคบ-ชัน 56×54) ขึ้น & ลง บน R01 / R04 / R05 / R06', 70, 37)

      chars.forEach(([cid, pid, label], r) => {
        const y0 = header + r * ch
        g.fillStyle = '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = '#86e4d4'; g.font = 'bold 14px Thai'; g.fillText(label, 14, y0 + 46)
        g.fillStyle = '#9fc2c2'; g.font = '12px monospace'; g.fillText(`cast ${cid}A • ${pid}`, 14, y0 + 72)
        cols.forEach(([pr, act, u], c) => {
          const x0 = lw + c * cw, gy = y0 + ch - 18
          const st = R.stairPresets[pr]
          const m = R.sample(act, u, {profile: pid, stairs: pr})
          const view = m.camera, sc = (view.scale || 0.6) * 0.37
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 16); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          R.draw(g, m, {x: x0 + cw/2 - view.center*sc, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 11px Thai'
          g.fillText(`${act==='stairUp'?'ขึ้น':'ลง'}: ${st.label} (${st.tread}×${st.rise})`, x0 + 8, y0 + 18)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P3_Stairs_Sizes.png').write_bytes(base64.b64decode(b_stairs))

    # Board P3-4: All 8 Profiles (R01-R08) across Walk, Run V2, Brake, StairUp, StairDown
    b_g8 = page.evaluate('''() => {
      const pids = Object.keys(R.profiles)
      const cols = [['walk', 0.25, 'เดินปกติ'], ['run', 0.42, 'วิ่ง V2 (ลอย)'], ['brake', 0.46, 'เบรกวิ่ง'], ['stairUp', 0.44, 'ขึ้นบันได'], ['stairDown', 0.48, 'ลงบันได']]
      const charFor = {R01:'02', R02:'01', R03:'hero', R04:'04', R05:'03', R06:'05', R07:'hero', R08:'03'}
      const cw = 300, ch = 225, lw = 175, header = 60
      const cv = document.createElement('canvas')
      cv.width = lw + cw * cols.length; cv.height = header + ch * pids.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 44, 38)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P3', 20, 37)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('P3 ครบ 8 โครงสัดส่วน (R01–R08) บนท่าเดิน • วิ่ง V2 • เบรก • ขึ้น–ลงบันได บนพื้น y=0 เดียวกัน', 70, 37)

      pids.forEach((pid, r) => {
        const y0 = header + r * ch, spec = R.resolveProfile(pid, {baseProfile: 'R01'}), cid = charFor[pid] || 'hero'
        const smpRun = R.sample('run', 0.42, {profile: pid, baseProfile: R.characters[cid]?.nativeProfile || 'R01'})
        g.fillStyle = '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = '#86e4d4'; g.font = 'bold 16px monospace'; g.fillText(pid, 14, y0 + 36)
        g.fillStyle = '#fff7e6'; g.font = 'bold 14px Thai'; g.fillText(spec.name, 14, y0 + 62)
        g.fillStyle = '#9fc2c2'; g.font = '12px monospace'
        g.fillText(`run: ${Math.round(smpRun.rootSpeed)} u/s`, 14, y0 + 90)
        g.fillText(`stride: ${Math.round(smpRun.cycleTravel)}u`, 14, y0 + 110)
        cols.forEach(([aid, u, lbl], c) => {
          const x0 = lw + c * cw, gy = y0 + ch - 20
          const m = R.sample(aid, u, {profile: pid, baseProfile: R.characters[cid]?.nativeProfile || 'R01'})
          const view = m.camera || R.actions[aid], sc = (view.scale || 1) * 0.36
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 18); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          R.draw(g, m, {x: x0 + cw/2 - view.center*sc, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 12px Thai'; g.fillText(`${lbl} (${cid})`, x0 + 8, y0 + 18)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P3_8Profiles_Gait.png').write_bytes(base64.b64decode(b_g8))

    # Board P3-5: 8-frame Stairs Sequence (stairUp & stairDown) matching image_6.png & clip 32191981
    b_stseq = page.evaluate('''() => {
      const us = [0.08, 0.20, 0.32, 0.44, 0.56, 0.68, 0.80, 0.92]
      const rows = [
        ['stairUp',   '02', 'R01', '1. ขึ้นบันได • 02A ชายวัยทำงาน (R01)'],
        ['stairUp',   '04', 'R04', '2. ขึ้นบันได • 04A เด็กนักเรียน (R04)'],
        ['stairUp',   '03', 'R05', '3. ขึ้นบันได • 03A ชายสูงวัย (R05)'],
        ['stairDown', '02', 'R01', '4. ลงบันได • 02A ชายวัยทำงาน (R01)'],
        ['stairDown', '01', 'R02', '5. ลงบันได • 01A หญิงออฟฟิศ (R02)'],
      ]
      const cw = 230, ch = 235, lw = 210, header = 60
      const cv = document.createElement('canvas')
      cv.width = lw + cw * us.length; cv.height = header + ch * rows.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 44, 38)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P3', 20, 37)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('P3 ลำดับก้าวขึ้น–ลงบันได 8 จังหวะ (แขนสลับขา Contraposto • ส้นเปิดรับก้าว • ปลายเท้าพ้นสันขั้น)', 70, 37)

      rows.forEach(([act, cid, pid, label], r) => {
        const y0 = header + r * ch
        g.fillStyle = '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = '#86e4d4'; g.font = 'bold 14px Thai'; g.fillText(label, 12, y0 + 48)
        g.fillStyle = '#a8c9c8'; g.font = '12px monospace'
        g.fillText(`${act} • standard 72×44`, 12, y0 + 74)
        g.fillText(`cast ${cid}A (${pid})`, 12, y0 + 94)
        us.forEach((u, c) => {
          const x0 = lw + c * cw, gy = y0 + ch - 18
          const m = R.sample(act, u, {profile: pid, stairs: 'standard'})
          const view = m.camera, sc = (view.scale || 0.6) * 0.40
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 16); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          R.draw(g, m, {x: x0 + cw/2 - view.center*sc, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 11px monospace'; g.fillText(`u=${u.toFixed(2)}`, x0 + 8, y0 + 18)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_P3_Stairs_Sequence.png').write_bytes(base64.b64decode(b_stseq))

    # Capture Extra Motion Pack UI check screenshot on desktop (spotlight Vault Over & Firearms)
    page.get_by_text('ปืน-ระยะไกล', exact=True).click()
    page.click('#rifleFire')
    page.click('.cast-card[data-char="02"]')
    page.evaluate('u = 0.45; paint()')
    page.screenshot(path='/tmp/ui_extra_desktop.png')

    # Board Extra-1: 17 Locomotion Variants & Jump/Vault/Stealth/Crawl/Ladder/Dive (4 key frames each)
    b_ex1 = page.evaluate('''() => {
      const specs = [
        ['idleBreath',  '01', 'R02', [0.00, 0.25, 0.50, 0.75], 0.44],
        ['walkSlow',    '03', 'R05', [0.00, 0.25, 0.50, 0.75], 0.42],
        ['walkBrisk',   '02', 'R01', [0.00, 0.25, 0.50, 0.75], 0.42],
        ['walkHeavy',   '05', 'R06', [0.00, 0.25, 0.50, 0.75], 0.40],
        ['jogLight',    '04', 'R04', [0.00, 0.28, 0.50, 0.78], 0.46],
        ['runPanic',    '02', 'R01', [0.00, 0.26, 0.46, 0.72], 0.40],
        ['runClassic',  'hero','R01',[0.00, 0.28, 0.50, 0.78], 0.40],
        ['slopeWalk',   '03', 'R05', [0.00, 0.25, 0.50, 0.75], 0.34],
        ['jumpHop',     '01', 'R02', [0.16, 0.34, 0.48, 0.78], 0.30],
        ['jumpArc',     'hero','R01',[0.18, 0.34, 0.52, 0.78], 0.27],
        ['leapVault',   '02', 'R01', [0.18, 0.38, 0.48, 0.78], 0.28],
        ['vaultOver',   '05', 'R06', [0.22, 0.40, 0.48, 0.74], 0.30],
        ['stealthWalk', '04', 'R04', [0.00, 0.25, 0.50, 0.75], 0.44],
        ['crawlLow',    '03', 'R05', [0.00, 0.25, 0.50, 0.75], 0.39],
        ['ladderClimb', '02', 'R01', [0.00, 0.25, 0.50, 0.75], 0.33],
        ['bellyCrawl',  '05', 'R06', [0.00, 0.25, 0.50, 0.75], 0.37],
        ['diveDodge',   'hero','R01',[0.14, 0.38, 0.58, 0.85], 0.34],
      ]
      const cw = 215, ch = 178, lw = 235, header = 58
      const cv = document.createElement('canvas')
      cv.width = lw + cw * 4; cv.height = header + ch * specs.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 82, 38)
      g.fillStyle = '#071f26'; g.font = '900 18px Arial'; g.fillText('PRE-P6', 18, 36)
      g.fillStyle = '#fff7e6'; g.font = 'bold 18px Thai'
      g.fillText('Extra Motion Pack (1/3) • เดิน-วิ่ง-ทางลาด + กระโดด-ปีนข้าม-บันได-คลาน (17 ท่า)', 110, 36)
      specs.forEach(([aid, cid, pid, us, sc], r) => {
        const y0 = header + r * ch, a = R.actions[aid]
        g.fillStyle = '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = '#86e4d4'; g.font = 'bold 13px Thai'; g.fillText(a.label, 12, y0 + 44)
        g.fillStyle = '#a8c9c8'; g.font = '11px monospace'
        g.fillText(`${aid} • ${cid}A (${pid})`, 12, y0 + 68)
        g.fillText(`${a.group} • ${a.seconds.toFixed(2)}s`, 12, y0 + 88)
        us.forEach((u, c) => {
          const x0 = lw + c * cw, gy = y0 + ch - 18
          const m = R.sample(aid, u, {profile: pid})
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 16); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const cx = a.center * sc
          R.draw(g, m, {x: x0 + cw/2 - cx, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 10px monospace'; g.fillText(`u=${u.toFixed(2)}`, x0 + 6, y0 + 15)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Extra_Locomotion_Jump.png').write_bytes(base64.b64decode(b_ex1))

    # Board Extra-2: 22 Combat, Melee Weapon, Knockback/KO, GetUp, Slide, PickUp, Pant, Wave (4 frames each)
    b_ex2 = page.evaluate('''() => {
      const specs = [
        ['martialStance','02','R01',[0.00,0.25,0.50,0.75],0.40],
        ['punchCombo',   'hero','R01',[0.00,0.28,0.60,0.92],0.40],
        ['uppercut',     '05','R06',[0.00,0.22,0.48,0.85],0.38],
        ['roundKick',    '01','R02',[0.16,0.34,0.45,0.82],0.36],
        ['lowSweep',     '02','R01',[0.10,0.32,0.46,0.86],0.36],
        ['flyKick',      '04','R04',[0.16,0.36,0.48,0.80],0.35],
        ['flyKnee',      '05','R06',[0.16,0.34,0.46,0.80],0.30],
        ['axeKick',      '01','R02',[0.12,0.38,0.58,0.84],0.32],
        ['heavyCleave',  '05','R06',[0.00,0.26,0.45,0.84],0.26],
        ['spearThrust',  '02','R01',[0.00,0.22,0.44,0.84],0.30],
        ['spearThrow',   '04','R04',[0.28,0.40,0.50,0.84],0.28],
        ['swordSlash',   'hero','R01',[0.16,0.34,0.68,0.94],0.28],
        ['knifeStab',    '02','R01',[0.00,0.22,0.44,0.84],0.36],
        ['pushForce',    '01','R02',[0.00,0.26,0.48,0.86],0.40],
        ['hurtStagger',  '03','R05',[0.00,0.22,0.52,0.88],0.38],
        ['shotKnockback','05','R06',[0.00,0.36,0.64,0.95],0.30],
        ['koCollapse',   '02','R01',[0.00,0.34,0.64,0.95],0.32],
        ['getUp',        '01','R02',[0.00,0.26,0.62,1.00],0.40],
        ['slideDash',    'hero','R01',[0.12,0.36,0.48,0.88],0.35],
        ['pickupLow',    '03','R05',[0.00,0.30,0.48,0.90],0.40],
        ['pantExhaust',  '02','R01',[0.00,0.25,0.50,0.75],0.40],
        ['waveCall',     '04','R04',[0.00,0.25,0.50,0.75],0.32],
      ]
      const cw = 215, ch = 178, lw = 240, header = 58
      const cv = document.createElement('canvas')
      cv.width = lw + cw * 4; cv.height = header + ch * specs.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 82, 38)
      g.fillStyle = '#071f26'; g.font = '900 18px Arial'; g.fillText('PRE-P6', 18, 36)
      g.fillStyle = '#fff7e6'; g.font = 'bold 18px Thai'
      g.fillText('Extra Motion Pack (2/3) • ต่อสู้เสริม + อาวุธระยะประชิด-แอคชัน (22 ท่า)', 110, 36)
      specs.forEach(([aid, cid, pid, us, sc], r) => {
        const y0 = header + r * ch, a = R.actions[aid]
        g.fillStyle = '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = '#86e4d4'; g.font = 'bold 13px Thai'; g.fillText(a.label, 12, y0 + 44)
        g.fillStyle = '#a8c9c8'; g.font = '11px monospace'
        g.fillText(`${aid} • ${cid}A (${pid})`, 12, y0 + 68)
        g.fillText(`${a.group} • ${a.seconds.toFixed(2)}s`, 12, y0 + 88)
        us.forEach((u, c) => {
          const x0 = lw + c * cw, gy = y0 + ch - 18
          const m = R.sample(aid, u, {profile: pid})
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 16); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const cx = a.center * sc
          R.draw(g, m, {x: x0 + cw/2 - cx, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 10px monospace'; g.fillText(`u=${u.toFixed(2)}`, x0 + 6, y0 + 15)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Extra_Combat_Action.png').write_bytes(base64.b64decode(b_ex2))

    # Board Extra-3: 8 Firearms & Ranged Weapons (Pistol, Crouch, Walk, Rifle, Prone Sniper, RPG, Bow, Grenade)
    b_ex3 = page.evaluate('''() => {
      const specs = [
        ['pistolAim',    '02', 'R01', [0.00, 0.34, 0.62, 0.90], 0.38],
        ['pistolCrouch', '01', 'R02', [0.00, 0.25, 0.45, 0.85], 0.38],
        ['pistolWalk',   '05', 'R06', [0.00, 0.25, 0.50, 0.75], 0.37],
        ['rifleFire',    'hero','R01',[0.00, 0.28, 0.45, 0.62], 0.37],
        ['proneSnipe',   '02', 'R01', [0.00, 0.35, 0.48, 0.80], 0.36],
        ['rpgFire',      '05', 'R06', [0.00, 0.42, 0.58, 0.85], 0.31],
        ['bowShoot',     '01', 'R02', [0.00, 0.48, 0.65, 0.90], 0.31],
        ['grenadeThrow', '02', 'R01', [0.32, 0.47, 0.52, 0.72], 0.33],
      ]
      const cw = 380, ch = 248, lw = 240, header = 58
      const cv = document.createElement('canvas')
      cv.width = lw + cw * 4; cv.height = header + ch * specs.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 82, 38)
      g.fillStyle = '#071f26'; g.font = '900 18px Arial'; g.fillText('PRE-P6', 18, 36)
      g.fillStyle = '#fff7e6'; g.font = 'bold 18px Thai'
      g.fillText('Extra Motion Pack (3/3) • ปืนพก-ไรเฟิล-สไนเปอร์-RPG-ธนู-ระเบิด (8 ท่า • รวม 78 ท่า F3Rig)', 110, 36)
      specs.forEach(([aid, cid, pid, us, sc], r) => {
        const y0 = header + r * ch, a = R.actions[aid]
        g.fillStyle = '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = '#86e4d4'; g.font = 'bold 13px Thai'; g.fillText(a.label, 12, y0 + 44)
        g.fillStyle = '#a8c9c8'; g.font = '11px monospace'
        g.fillText(`${aid} • ${cid}A (${pid})`, 12, y0 + 68)
        g.fillText(`${a.group} • ${a.seconds.toFixed(2)}s`, 12, y0 + 88)
        us.forEach((u, c) => {
          const x0 = lw + c * cw, gy = y0 + ch - 18
          const m = R.sample(aid, u, {profile: pid})
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 16); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const cx = a.center * sc
          R.draw(g, m, {x: x0 + cw/2 - cx, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 10px monospace'; g.fillText(`u=${u.toFixed(2)}`, x0 + 6, y0 + 15)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Extra_Firearms_Ranged.png').write_bytes(base64.b64decode(b_ex3))

    # Board Melee-Fix: High-res 5x6 phase strip for the 5 melee weapon motions
    b_melee = page.evaluate('''() => {
      const specs = [
        ['heavyCleave', '05',   'R06', [0.00, 0.26, 0.42, 0.48, 0.62, 0.86], ['เตรียม', 'เงื้อข้ามหัว', 'ฟาดลง + Arc', 'กระแทกเต็มแรง', 'ค้างแรงส่ง', 'คืนท่า'], 0.26],
        ['spearThrust', '02',   'R01', [0.00, 0.22, 0.36, 0.44, 0.60, 0.88], ['คุมหอกสองมือ', 'ดึงอัดพลัง', 'ก้าวส่งตัว', 'แทงพุ่งสุด + FX', 'ค้างปลาย', 'ดึงกลับ'], 0.29],
        ['spearThrow',  '04',   'R04', [0.00, 0.28, 0.40, 0.50, 0.68, 0.88], ['ถือเตรียมพุ่ง', 'ง้างหลังเล็ง', 'เหวี่ยงข้ามหัว', 'ปล่อยพุ่งสูง', 'ตามส่ง + หอกพุ่ง', 'ทรงตัว'], 0.28],
        ['swordSlash',  'hero', 'R01', [0.16, 0.33, 0.50, 0.62, 0.68, 0.90], ['เงื้อบน 1', 'ฟันเฉียงลง', 'ขดต่ำเก็บแรง', 'ก้าวเสริมส่ง', 'งัดเสยขึ้น 2', 'คืนท่า'], 0.28],
        ['knifeStab',   '01',   'R02', [0.00, 0.22, 0.36, 0.44, 0.58, 0.86], ['การ์ดประชิด', 'มือซ้ายเปิด+ง้าง', 'พุ่งเท้าเหยียบ', 'กระทุ้งมีด + FX', 'ค้างระยะ', 'ดึงกลับการ์ด'], 0.38],
      ]
      const cw = 228, ch = 205, lw = 250, header = 60
      const cv = document.createElement('canvas')
      cv.width = lw + cw * 6; cv.height = header + ch * specs.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 104, 40)
      g.fillStyle = '#071f26'; g.font = '900 17px Arial'; g.fillText('MELEE FIX', 18, 36)
      g.fillStyle = '#fff7e6'; g.font = 'bold 18px Thai'
      g.fillText('ตรวจแก้ 5 ท่าอาวุธระยะประชิด (6 จังหวะครบช่วง • ฟาดสองมือ / แทงพุ่ง / ขว้างข้ามหัว / ฟันดาบ 2 จังหวะ / แทงมีด CQC)', 132, 36)
      specs.forEach(([aid, cid, pid, us, tags, sc], r) => {
        const y0 = header + r * ch, a = R.actions[aid]
        g.fillStyle = '#0c2932'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
        g.fillStyle = '#86e4d4'; g.font = 'bold 14px Thai'; g.fillText(a.label, 12, y0 + 48)
        g.fillStyle = '#a8c9c8'; g.font = '12px monospace'
        g.fillText(`${aid} • ${cid==='hero'?'hero':cid+'A'} (${pid})`, 12, y0 + 76)
        g.fillText(`${a.group} • ${a.seconds.toFixed(2)}s`, 12, y0 + 98)
        us.forEach((u, c) => {
          const x0 = lw + c * cw, gy = y0 + ch - 20
          const m = R.sample(aid, u, {profile: pid})
          g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 18); g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const cx = a.center * sc
          R.draw(g, m, {x: x0 + cw/2 - cx, y: gy, scale: sc, character: cid, variant: 'A', expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 11px monospace'; g.fillText(`u=${u.toFixed(2)}`, x0 + 8, y0 + 17)
          g.fillStyle = '#b03721'; g.font = 'bold 11px Thai'; g.fillText(tags[c] || '', x0 + 68, y0 + 17)
          g.restore()
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Melee_Weapons_Fix.png').write_bytes(base64.b64decode(b_melee))

    # Verify baseline F3_Rig.html loads cleanly with 0 JS errors
    p2 = browser.new_page(viewport={'width': 1100, 'height': 840})
    p2.on('pageerror', lambda e: errors.append('F3_Rig: ' + str(e)))
    p2.set_content((out / 'F3_Rig.html').read_text())
    p2.evaluate('Promise.all([document.fonts.ready, F3Rig.ready])')
    p2.close()

    assert not errors, errors
    browser.close()
    print(f'Cast Rig Review P2+P3+Pre-P6 FULL AUDIT OK (5 cast + hero x R01-R08 x 78 actions, {bounds_count} framed renders, 47 Extra Motions, 375px mobile, F3_Rig baseline)')


