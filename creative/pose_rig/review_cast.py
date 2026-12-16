"""Verify the 3-character Character Sheet × F3 Rig interactive review page and export preview sheet."""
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

    # Verify character cards, A/B variants, expressions, and inspection modes
    for cid in ('01', '02', '05', 'hero'):
        page.click(f'.cast-card[data-char="{cid}"]')
        assert page.evaluate('charId') == cid
        if cid != 'hero':
            page.click('#varB')
            assert page.evaluate('variant') == 'B'
            page.select_option('#exprSelect', 'shock')
            assert page.evaluate('expr') == 'shock'
            page.select_option('#exprSelect', 'auto')
            page.click('#varA')

    # Verify lineup compare, head zoom, hand zoom, bones, and scooter helmet
    page.click('.cast-card[data-char="01"]')
    page.check('#lineupMode')
    page.uncheck('#lineupMode')
    page.check('#headZoom')
    page.uncheck('#headZoom')
    page.check('#hands')
    page.uncheck('#hands')
    page.check('#bones')
    page.uncheck('#bones')

    page.get_by_text('ชุดเดิม', exact=True).click()
    page.click('#ride')
    assert not page.locator('#helmetWrap').is_hidden()
    page.uncheck('#helmet')
    page.check('#helmet')

    # Verify playback and PNG/JSON export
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

    # Verify camera framing and contact across all 3 preview characters (01, 02, 05) and all 25 actions
    page.evaluate('''() => {
      const test = document.createElement('canvas')
      test.width = 800; test.height = 560
      const g = test.getContext('2d', {willReadFrequently: true})
      const ink = (x, y, w, h) => g.getImageData(x, y, w, h).data.some(n => n > 0)
      for (const cid of ['01', '02', '05']) {
        for (const [id, a] of Object.entries(R.actions)) {
          if (!a.group) continue
          for (const u of [0, a.mark ?? 0.5, 1]) {
            const m = R.sample(id, u), view = m.camera || a, scale = view.scale
            g.clearRect(0, 0, 800, 560)
            R.draw(g, m, {x: 400 - scale * view.center, y: view.ground ?? 524, scale, shadow: false, character: cid, variant: 'A', expression: 'auto'})
            if (ink(0, 0, 800, 2) || ink(0, 0, 2, 560) || ink(798, 0, 2, 560)) {
              throw Error('Out of frame: ' + cid + ' ' + id + ' u=' + u)
            }
          }
        }
      }
    }''')

    # Export clean 3-character quality review sheet (output/F3_Cast_Preview_3.png)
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
      g.fillStyle = '#fff7e6'; g.font = 'bold 24px Thai'; g.fillText('WHAT IF THAILAND  •  พรีวิว 3 คาแรคเตอร์ × Rig การเคลื่อนไหว', 88, 46)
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
      g.fillText('เปิดไฟล์ F3_Cast_Rig_Review.html เพื่อสลับ A/B, สีหน้า, ขยายหัว–คอ, เปิดข้อต่อ และดูทั้ง 25 ท่าแบบอินเทอร์แอกทีฟ', 20, board.height - 11)
      return board.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Cast_Preview_3.png').write_bytes(base64.b64decode(board_b64))

    # Also save closed-eyes & neck verification strip to /tmp for quick inspection
    eyes_b64 = page.evaluate('''() => {
      const cv = document.createElement('canvas'); cv.width = 780; cv.height = 240
      const g = cv.getContext('2d')
      g.fillStyle = '#f6f2e4'; g.fillRect(0, 0, 780, 240)
      const cases = [['01','A'],['01','B'],['02','A'],['02','B'],['05','A'],['05','B']]
      cases.forEach(([cid, v], i) => {
        const x0 = i * 130
        g.save(); g.beginPath(); g.rect(x0, 0, 130, 240); g.clip()
        const p = {...R.sample('guard', 0), closed: 1, shock: 0}
        const sc = 1.45
        R.draw(g, p, {x: x0 + 60 - p.ear.x * sc, y: 120 - p.ear.y * sc, scale: sc, shadow: false, character: cid, variant: v, expression: 'neutral'})
        g.fillStyle = '#14343a'; g.font = 'bold 13px Arial'; g.fillText(cid + v, x0 + 6, 18)
        g.restore()
      })
      return cv.toDataURL().split(',')[1]
    }''')
    Path('/tmp/closed_eyes_v3.png').write_bytes(base64.b64decode(eyes_b64))

    assert not errors, errors
    browser.close()
    print('Cast Rig Review checks (3 chars A/B, 25 actions, exports, 375px mobile, camera bounds) OK')
