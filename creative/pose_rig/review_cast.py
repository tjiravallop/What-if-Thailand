"""Verify the 3-character Character Sheet × F3 Rig interactive review page (P1 full audit:
01/02/05 × A/B × 9 expressions × 25 actions × both facing directions) and export visual audit boards."""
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
    page = browser.new_page(viewport={'width': 1240, 'height': 980})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((out / 'F3_Cast_Rig_Review.html').read_text())
    page.evaluate('Promise.all([document.fonts.ready, R.ready])')

    # Verify character cards, A/B variants, all 9 expressions + auto + neutral
    all_exprs = ['auto', 'neutral', 'shock', 'fear', 'anger', 'worry', 'cry', 'smirk', 'happy', 'laugh', 'strain']
    for cid in ('01', '02', '05', 'hero'):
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

    # Verify all P1 inspection toggles (idleCompare, lineupMode, headZoom, hands, legZoom, bones, flip)
    page.click('.cast-card[data-char="01"]')
    for tid in ('#idleCompare', '#lineupMode', '#headZoom', '#hands', '#legZoom', '#bones', '#flip'):
        page.check(tid)
        page.uncheck(tid)

    # Capture live desktop UI screenshots (1:1 Idle compare + 3-char Lineup)
    page.get_by_text('ชุดเดิม', exact=True).click()
    page.click('#chair')
    page.evaluate('u = 0; paint()')
    page.check('#idleCompare')
    page.screenshot(path='/tmp/ui_idle_compare_v5.png')
    page.uncheck('#idleCompare')
    page.get_by_text('กีฬา', exact=True).click()
    page.click('#kick')
    page.check('#lineupMode')
    page.screenshot(path='/tmp/ui_lineup_v5.png')
    page.uncheck('#lineupMode')

    # Verify scooter helmet & playback/export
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
    png_path = out / 'F3_01A_ride_test.png'
    ev.value.save_as(png_path)
    assert png_path.read_bytes().startswith(b'\x89PNG')
    with page.expect_download(timeout=5000) as ev:
        page.click('#json')
    json_path = out / 'F3_01A_ride_test.json'
    ev.value.save_as(json_path)
    exported = json.loads(json_path.read_text())
    assert exported['character'] == '01' and exported['variant'] == 'A'

    # Check mobile viewport fit (375px wide, zero horizontal overflow)
    page.set_viewport_size({'width': 375, 'height': 810})
    page.wait_for_timeout(80)
    for tab in page.locator('#groups button').all():
        tab.click()
        sw = page.evaluate('document.body.scrollWidth')
        assert sw <= 375, f'Mobile overflow on tab {tab.inner_text()}: scrollWidth={sw}'
    page.set_viewport_size({'width': 1240, 'height': 980})

    # Verify camera framing across ALL 3 chars × A/B × BOTH directions (right & flip left) × ALL 25 actions!
    bounds_count = page.evaluate('''() => {
      const test = document.createElement('canvas')
      test.width = 800; test.height = 560
      const g = test.getContext('2d', {willReadFrequently: true})
      const ink = (x, y, w, h) => g.getImageData(x, y, w, h).data.some(n => n > 0)
      let checked = 0
      for (const cid of ['01', '02', '05']) {
        for (const variant of ['A', 'B']) {
          for (const flip of [false, true]) {
            for (const [id, a] of Object.entries(R.actions)) {
              if (!a.group) continue
              for (const u of [0, a.mark ?? 0.5, 1]) {
                const m = R.sample(id, u), view = m.camera || a, scale = view.scale
                g.clearRect(0, 0, 800, 560)
                const cx = 400 + scale * (flip ? view.center : -view.center)
                R.draw(g, m, {x: cx, y: view.ground ?? 524, scale, flip, shadow: false, character: cid, variant, expression: 'auto'})
                if (ink(0, 0, 800, 2) || ink(0, 0, 2, 560) || ink(798, 0, 2, 560)) {
                  throw Error(`Out of frame: ${cid}${variant} flip=${flip} ${id} u=${u}`)
                }
                checked++
              }
            }
          }
        }
      }
      return checked
    }''')

    # 1) Export 1:1 Idle vs Standing Rig + Chair + Squat board (output/F3_Cast_Idle_Compare.png)
    idle_b64 = page.evaluate('''() => {
      const cw = 460, ch = 465, header = 54
      const cv = document.createElement('canvas')
      cv.width = cw * 3; cv.height = header + ch * 2
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 10, 42, 34)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('F3', 21, 35)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('เทียบคุณภาพ Idle ต้นฉบับ 1:1 vs Rig V5 (01 / 02 / 05)  •  Exterior Cyan Rim', 68, 34)

      const chars = [['01', '01A สาวออฟฟิศ'], ['02', '02A ชายวัยทำงาน'], ['05', '05A เจ้าหน้าที่ รปภ.']]
      const standPose = R.sample('chair', 0)
      const chairPose = R.sample('chair', 1)
      const squatPose = R.sample('squat', 1)

      chars.forEach(([cid, label], col) => {
        const x0 = col * cw
        // Row 1: Original Idle (left) vs Standing Rig (right)
        g.save(); g.beginPath(); g.rect(x0 + 2, header + 2, cw - 4, ch - 4); g.clip()
        g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, header + 2, cw - 4, ch - 4)
        const gy = header + ch - 28
        g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 26)
        g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
        const sc = 0.78
        R.drawCastRef(g, cid, x0 + 30, gy - 496 * sc, 180, 496 * sc)
        R.draw(g, standPose, {x: x0 + 340 - standPose.hip.x * sc, y: gy, scale: sc, shadow: true, props: false, character: cid, variant: 'A', expression: 'neutral'})
        g.fillStyle = '#14343a'; g.font = 'bold 14px Thai'
        g.fillText(label + ': Idle ต้นฉบับ (ซ้าย) vs Rig V5 (ขวา)', x0 + 12, header + 24)
        g.restore()

        // Row 2: Chair (left) + Deep Squat (right)
        const y1 = header + ch
        g.save(); g.beginPath(); g.rect(x0 + 2, y1 + 2, cw - 4, ch - 4); g.clip()
        g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y1 + 2, cw - 4, ch - 4)
        const gy2 = y1 + ch - 28
        g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy2, cw - 4, 26)
        g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy2 - 1, cw - 4, 1)
        const sc2 = 0.74
        R.draw(g, chairPose, {x: x0 + 125 - chairPose.hip.x * sc2, y: gy2, scale: sc2, shadow: true, props: true, character: cid, variant: 'A', expression: 'neutral'})
        R.draw(g, squatPose, {x: x0 + 355 - squatPose.hip.x * sc2, y: gy2, scale: sc2, shadow: true, props: false, character: cid, variant: 'A', expression: 'neutral'})
        g.fillStyle = '#14343a'; g.font = 'bold 14px Thai'
        g.fillText(label + ': นั่งเก้าอี้ (ซ้าย) • นั่งยองลึก (ขวา)', x0 + 12, y1 + 24)
        g.restore()
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Cast_Idle_Compare.png').write_bytes(base64.b64decode(idle_b64))

    # 2) Export 3-character × 6 signature actions board (output/F3_Cast_Preview_3.png)
    board_b64 = page.evaluate('''() => {
      const poses = [
        ['guard', 0.68, 'ตั้งการ์ด'],
        ['squat', 1.0, 'นั่งยอง'],
        ['kick', 0.56, 'เตะสูง'],
        ['chair', 1.0, 'นั่งเก้าอี้'],
        ['ride', 0.25, 'ขี่รถ'],
        ['rushFront', 0.61, 'ซอมบี้จู่โจม'],
      ]
      const chars = [
        ['01', 'A', '01A สาวออฟฟิศ'],
        ['02', 'A', '02A ชายวัยทำงาน'],
        ['05', 'A', '05A เจ้าหน้าที่ รปภ.'],
      ]
      const cw = 320, ch = 268, header = 76
      const board = document.createElement('canvas')
      board.width = cw * poses.length
      board.height = header + ch * chars.length + 34
      const g = board.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, board.width, board.height)
      g.fillStyle = '#fd6032'; g.fillRect(20, 16, 54, 44)
      g.fillStyle = '#071f26'; g.font = '900 28px Arial'; g.fillText('F3', 30, 48)
      g.fillStyle = '#fff7e6'; g.font = 'bold 24px Thai'; g.fillText('WHAT IF THAILAND  •  พรีวิว 3 คาแรคเตอร์ × Rig V5 (P1 Revision)', 88, 46)
      g.textAlign = 'right'; g.fillStyle = '#86e4d4'; g.font = 'bold 16px Thai'
      g.fillText('01 สาวออฟฟิศ  •  02 ชายวัยทำงาน  •  05 เจ้าหน้าที่ รปภ.', board.width - 20, 46)
      g.textAlign = 'left'

      chars.forEach(([cid, v, cname], r) => {
        poses.forEach(([pid, u, plabel], col) => {
          const x0 = col * cw, y0 = header + r * ch
          g.save()
          g.beginPath(); g.rect(x0 + 4, y0 + 4, cw - 8, ch - 8); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 4, y0 + 4, cw - 8, ch - 8)
          const ground = y0 + ch - 28
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 4, ground, cw - 8, 24)
          g.fillStyle = '#65807a'; g.fillRect(x0 + 4, ground - 1, cw - 8, 1)
          const m = R.sample(pid, u)
          const view = m.camera || R.actions[pid]
          const sc = (view.scale || 1) * 0.43
          R.draw(g, m, {x: x0 + cw / 2 - view.center * sc, y: ground, scale: sc, character: cid, variant: v, expression: 'auto'})
          g.fillStyle = '#14343a'; g.font = 'bold 14px Thai'
          g.fillText(cname + ' • ' + plabel, x0 + 12, y0 + 24)
          g.restore()
        })
      })
      g.fillStyle = '#86e4d4'; g.font = 'bold 14px Thai'
      g.fillText('เปิดไฟล์ F3_Cast_Rig_Review_v3.html เพื่อตรวจ A/B × 9 สีหน้า × 25 ท่า ทั้งสองทิศ พร้อมซูมคอ–มือ–เข่า–รองเท้า', 20, board.height - 11)
      return board.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Cast_Preview_3.png').write_bytes(base64.b64decode(board_b64))

    # 3) Export P1 Close-Up 6-Checkpoint Anatomical Audit Board (output/F3_Cast_P1_Joints_Audit.png)
    # Columns: [1: คอ+ไหล่ (A ขวา)] [2: คอ+ไหล่ (B ซ้าย flip)] [3: ศอก+ข้อมือ+นาฬิกา] [4: เข่า+เสื้อผ้า (squat)] [5: รองเท้า+ข้อเท้าบนพื้น] [6: ขี่รถ+หมวกกันน็อก]
    joints_b64 = page.evaluate('''() => {
      const cw = 260, ch = 260, header = 66
      const cols = [
        '1. คอ–ไหล่ (A • หันขวา)',
        '2. คอ–ไหล่ (B • หันซ้าย)',
        '3. ศอก–ข้อมือ–นาฬิกา',
        '4. เข่า–เสื้อผ้า (นั่งยอง)',
        '5. รองเท้า–ข้อเท้า (พื้น y=0)',
        '6. หมวกกันน็อก–เบาะ (ขี่รถ)',
      ]
      const chars = ['01', '02', '05']
      const cv = document.createElement('canvas')
      cv.width = cw * cols.length; cv.height = header + ch * chars.length
      const g = cv.getContext('2d')
      g.fillStyle = '#071f26'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#fd6032'; g.fillRect(14, 12, 44, 38)
      g.fillStyle = '#071f26'; g.font = '900 22px Arial'; g.fillText('P1', 21, 39)
      g.fillStyle = '#fff7e6'; g.font = 'bold 20px Thai'
      g.fillText('ตรวจซูม 6 จุดกายวิภาคตาม RIG_ROADMAP.md (คอ • ไหล่ • ศอก/ข้อมือ • เข่า • รองเท้า • ซ้าย/ขวา • A/B)', 70, 38)

      const pChair0 = R.sample('chair', 0)
      const pGuard = R.sample('guard', 0.68)
      const pSquat = R.sample('squat', 1.0)
      const pChair1 = R.sample('chair', 1.0)
      const pRide = R.sample('ride', 0.25)

      chars.forEach((cid, r) => {
        const y0 = header + r * ch
        const drawCell = (col, title, fn) => {
          const x0 = col * cw
          g.save()
          g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
          g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
          fn(x0, y0)
          g.fillStyle = '#0c272eee'; g.fillRect(x0 + 2, y0 + 2, cw - 4, 24)
          g.fillStyle = '#86e4d4'; g.font = 'bold 12px Thai'
          g.fillText(cid + ' • ' + title, x0 + 8, y0 + 18)
          g.restore()
        }
        // 1: Neck & Shoulder (A, Right)
        drawCell(0, cols[0], (x0, y0) => {
          const sc = 1.28, cx = pChair0.neck.x, cy = pChair0.neck.y + 30
          R.draw(g, pChair0, {x: x0 + cw/2 - cx*sc, y: y0 + ch/2 + 12 - cy*sc, scale: sc, shadow: false, props: false, character: cid, variant: 'A', expression: 'neutral'})
        })
        // 2: Neck & Shoulder (B, Left flip=true, strain/anger expression)
        drawCell(1, cols[1], (x0, y0) => {
          const sc = 1.28, cx = pGuard.neck.x, cy = pGuard.neck.y + 30
          R.draw(g, pGuard, {x: x0 + cw/2 + cx*sc, y: y0 + ch/2 + 12 - cy*sc, scale: sc, flip: true, shadow: false, props: false, character: cid, variant: 'B', expression: 'strain'})
        })
        // 3: Elbow, Wrist & Watch (Guard close-up)
        drawCell(2, cols[2], (x0, y0) => {
          const sc = 1.65, a = pGuard.arm[0]
          const cx = (a.elbow.x + a.wrist.x) / 2 + 4, cy = (a.elbow.y + a.wrist.y) / 2
          R.draw(g, pGuard, {x: x0 + cw/2 - cx*sc, y: y0 + ch/2 + 10 - cy*sc, scale: sc, shadow: false, props: false, character: cid, variant: 'A', expression: 'anger'})
        })
        // 4: Deep Squat Knee, Hip & Trouser Folds
        drawCell(3, cols[3], (x0, y0) => {
          const sc = 1.15, gy = y0 + ch - 22
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 20)
          g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const cx = (pSquat.hip.x + pSquat.leg[0].knee.x) / 2
          R.draw(g, pSquat, {x: x0 + cw/2 - cx*sc, y: gy, scale: sc, shadow: true, props: false, character: cid, variant: 'A', expression: 'strain'})
        })
        // 5: Shoes, Ankle & Trouser Cuff on Ground (Chair u=1)
        drawCell(4, cols[4], (x0, y0) => {
          const sc = 1.75, gy = y0 + ch - 30
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 28)
          g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          const cx = pChair1.leg[0].ankle.x + 8
          R.draw(g, pChair1, {x: x0 + cw/2 - cx*sc, y: gy, scale: sc, shadow: true, props: true, character: cid, variant: 'A', expression: 'neutral'})
        })
        // 6: Helmet & Bike Contact (Ride)
        drawCell(5, cols[5], (x0, y0) => {
          const sc = 0.48, gy = y0 + ch - 18
          g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 16)
          g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
          R.draw(g, pRide, {x: x0 + cw/2 - 54*sc, y: gy, scale: sc, shadow: true, props: true, helmet: true, character: cid, variant: 'B', expression: 'neutral'})
        })
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Cast_P1_Joints_Audit.png').write_bytes(base64.b64decode(joints_b64))

    # 4) Export ALL 25 ACTIONS Audit Contact Sheet (5x5 grid across 01/02/05 × A/B × right/left!)
    all25_b64 = page.evaluate('''() => {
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
      g.fillText('ตรวจครบทั้ง 25 ท่า • สลับ 01 / 02 / 05 × A/B × หันขวา/หันซ้าย (P1 Full Coverage)', 70, 36)

      const roster = [['01','A',false], ['02','A',false], ['05','A',false], ['01','B',true], ['02','B',true], ['05','B',true]]
      ids.forEach((aid, i) => {
        const col = i % cols, row = Math.floor(i / cols)
        const x0 = col * cw, y0 = header + row * ch
        const [cid, v, flip] = roster[i % roster.length]
        const def = R.actions[aid]
        const u = def.mark ?? (aid === 'ride' ? 0.25 : 0.72)
        const m = R.sample(aid, u)
        const view = m.camera || def
        const sc = (view.scale || 1) * 0.32
        const gy = y0 + ch - 20
        g.save()
        g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
        g.fillStyle = '#f6f2e4'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
        g.fillStyle = '#dce1d3'; g.fillRect(x0 + 2, gy, cw - 4, 20)
        g.fillStyle = '#65807a'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
        const sx = x0 + cw / 2 + sc * (flip ? view.center : -view.center)
        R.draw(g, m, {x: sx, y: gy, scale: sc, flip, character: cid, variant: v, expression: 'auto'})
        g.fillStyle = '#14343a'; g.font = 'bold 12px Thai'
        g.fillText(`${i+1}. ${def.label} (${cid}${v}${flip?' ←':' →'})`, x0 + 8, y0 + 18)
        g.restore()
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Cast_All25_Audit.png').write_bytes(base64.b64decode(all25_b64))

    # 5) Also verify baseline F3_Rig.html loads cleanly with 0 JS errors
    p2 = browser.new_page(viewport={'width': 1100, 'height': 840})
    p2.on('pageerror', lambda e: errors.append('F3_Rig: ' + str(e)))
    p2.set_content((out / 'F3_Rig.html').read_text())
    p2.evaluate('Promise.all([document.fonts.ready, F3Rig.ready])')
    p2.close()

    assert not errors, errors
    browser.close()
    print(f'Cast Rig Review P1 FULL AUDIT OK (3 chars A/B x 9 expr x 2 dirs x 25 actions, {bounds_count} framed renders, exports, 375px mobile, F3_Rig baseline)')
