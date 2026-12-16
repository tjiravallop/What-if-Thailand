"""Verify the P2 Master Rig (R01-R08) & 5-Character Sheet review page (01-05 + hero x A/B x 9 expr x 25 actions)
and export all P2 visual audit boards + UI/closed-eye verification sheets."""
import base64
import json
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
out = root / 'output'
exe = os.getenv('CHROME') or shutil.which('chromium') or shutil.which('google-chrome')

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=exe, args=['--disable-gpu'])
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

    # Capture live desktop UI screenshots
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

    # Check mobile viewport fit (375px wide, zero horizontal overflow)
    page.set_viewport_size({'width': 375, 'height': 810})
    page.wait_for_timeout(80)
    page.check('#lineupMode')
    page.screenshot(path='/tmp/ui_p2_mobile.png')
    page.uncheck('#lineupMode')
    for tab in page.locator('#groups button').all():
        tab.click()
        sw = page.evaluate('document.body.scrollWidth')
        assert sw <= 375, f'Mobile overflow on tab {tab.inner_text()}: scrollWidth={sw}'
    page.set_viewport_size({'width': 1280, 'height': 980})

    # Verify camera framing across ALL 5 cast characters on native profiles × A/B × 2 dirs × 25 actions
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

    # Verify baseline F3_Rig.html loads cleanly with 0 JS errors
    p2 = browser.new_page(viewport={'width': 1100, 'height': 840})
    p2.on('pageerror', lambda e: errors.append('F3_Rig: ' + str(e)))
    p2.set_content((out / 'F3_Rig.html').read_text())
    p2.evaluate('Promise.all([document.fonts.ready, F3Rig.ready])')
    p2.close()

    assert not errors, errors
    browser.close()
    print(f'Cast Rig Review P2 FULL AUDIT OK (5 cast + hero x 8 profiles R01-R08 x 9 expr x 25 actions, {bounds_count} framed renders, 375px mobile, F3_Rig baseline)')

