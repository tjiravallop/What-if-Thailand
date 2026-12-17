"""Playwright verification & visual board generator for the strictly separated F3 Zombie Motion Rig:
- Tests creative/pose_rig/output/F3_Zombie_Rig_Review.html (ZERO console/page errors)
- Verifies strict separation (R.actions has 78 human actions, R.zombieActions has 18 zombie actions, 0 overlap)
- Clicks all 6 zombie characters (Z01-Z05 + zbase) & all 18 zombie motions, exports JSON & 24fps tracks
- Checks 375px mobile viewport zero horizontal overflow across all 4 zombie category tabs
- Checks 800x560 camera framing across 6 zombie characters x 2 flip dirs x 18 actions x 3 phases = 648 renders
- Captures /tmp/ui_zombie_desktop.png, /tmp/ui_zombie_mobile.png, and generates 3 zombie audit PNG boards:
  * creative/pose_rig/output/F3_Zombie_5Cast_Compare.png
  * creative/pose_rig/output/F3_Zombie_Idle_Loco_Sheet.png
  * creative/pose_rig/output/F3_Zombie_Combat_Death_Sheet.png
"""
import base64
import json
import pathlib
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent
out = root / 'output'
html_path = (out / 'F3_Zombie_Rig_Review.html').resolve()
assert html_path.exists(), f'Missing packed HTML: {html_path} (run node build.mjs first)'

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1280, 'height': 980})
    errors = []
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('requestfailed', lambda r: errors.append(f'HTTP FAILED: {r.url}'))

    page.goto(html_path.as_uri())
    page.wait_for_function('window.F3Rig && document.fonts.status === "loaded"')
    page.evaluate('() => window.F3Rig.ready')
    page.wait_for_timeout(120)

    info = page.evaluate('''() => {
      const h = Object.keys(F3Rig.actions), z = Object.keys(F3Rig.zombieActions)
      const overlap = z.filter(id => h.includes(id))
      const tabs = [...document.querySelectorAll('#groups button')].map(b => b.textContent.trim())
      const cards = [...document.querySelectorAll('#castBar .cast-card')].map(b => b.dataset.char)
      return {humanCount: h.length, zombieCount: z.length, overlap, tabs, cards}
    }''')
    assert info['humanCount'] == 78, f"Human actions altered: {info['humanCount']}"
    assert info['zombieCount'] == 18, f"Expected 18 zombie actions, got {info['zombieCount']}"
    assert not info['overlap'], f"Overlap between human and zombie actions: {info['overlap']}"
    assert info['tabs'] == ['ซอมบี้นิ่ง-กระตุก', 'ซอมบี้เดิน-วิ่ง', 'ซอมบี้โจมตี', 'ซอมบี้เจ็บ-ล้ม-ลุก'], f"Unexpected tabs: {info['tabs']}"
    assert info['cards'] == ['Z01', 'Z02', 'Z03', 'Z04', 'Z05', 'zbase'], f"Unexpected cards: {info['cards']}"

    # Click every zombie actor and every zombie action to ensure 0 errors and non-blank renders
    for cid in info['cards']:
        page.click(f'.cast-card[data-char="{cid}"]')
        page.wait_for_timeout(20)
    for grp in info['tabs']:
        page.locator('#groups button', has_text=grp).click()
    for zid in page.evaluate('Object.keys(F3Rig.zombieActions)'):
        grp = page.evaluate('(id) => F3Rig.zombieActions[id].group', zid)
        page.locator('#groups button', has_text=grp).click()
        page.click(f'#{zid}')
        drawn = page.evaluate('document.querySelector("#stage canvas").toDataURL().length')
        assert drawn > 1500, f'Blank canvas on {zid}'

    # Capture desktop UI spotlight on Z02 zBiteLunge or zAttackClaw
    page.click('.cast-card[data-char="Z02"]')
    page.locator('#groups button', has_text='ซอมบี้โจมตี').click()
    page.click('#zAttackClaw')
    page.evaluate('u = 0.48; paint()')
    page.wait_for_timeout(60)
    page.screenshot(path='/tmp/ui_zombie_desktop.png')

    # Verify JSON & 24fps track exports
    with page.expect_download(timeout=5000) as ev:
        page.click('#json')
    jp = pathlib.Path('/tmp/z_pose.json')
    ev.value.save_as(jp)
    jdata = json.loads(jp.read_text())
    assert jdata['domain'] == 'zombie' and jdata['zombieId'] == 'Z02' and jdata['pose']['id'] == 'zAttackClaw'

    with page.expect_download(timeout=5000) as ev:
        page.click('#track')
    tp = pathlib.Path('/tmp/z_track.json')
    ev.value.save_as(tp)
    tdata = json.loads(tp.read_text())
    assert tdata['domain'] == 'zombie' and tdata['fps'] == 24 and len(tdata['frames']) >= 10

    # Mobile 375px check across all 4 zombie group tabs
    page.set_viewport_size({'width': 375, 'height': 810})
    page.locator('#groups button', has_text='ซอมบี้เดิน-วิ่ง').click()
    page.click('#zWalkReach')
    page.wait_for_timeout(80)
    page.screenshot(path='/tmp/ui_zombie_mobile.png')
    for tab in page.locator('#groups button').all():
        tab.click()
        sw = page.evaluate('document.body.scrollWidth')
        assert sw <= 375, f'Mobile overflow on zombie tab {tab.inner_text()}: scrollWidth={sw}'
    page.set_viewport_size({'width': 1280, 'height': 980})

    # Verify 800x560 canvas camera framing across ALL 6 actors x 2 flip dirs x 18 actions x [0, mark, 1]
    framed = page.evaluate('''() => {
      const test = document.createElement('canvas')
      test.width = 800; test.height = 560
      const g = test.getContext('2d', {willReadFrequently: true})
      const ink = (x, y, w, h) => g.getImageData(x, y, w, h).data.some(n => n > 0)
      let count = 0
      for (const cid of ['Z01', 'Z02', 'Z03', 'Z04', 'Z05', 'zbase']) {
        const bp = F3Rig.zombieCharacters[cid].baseProfile
        for (const flip of [false, true]) {
          for (const [zid, a] of Object.entries(F3Rig.zombieActions)) {
            for (const u of [0, a.mark ?? 0.5, 1]) {
              const m = F3Rig.sampleZombie(zid, u, {profile: 'R08', baseProfile: bp})
              const sc = a.scale
              g.clearRect(0, 0, 800, 560)
              R.draw(g, m, {x: 400 + sc * (flip ? a.center : -a.center), y: 524, scale: sc, flip, shadow: false, character: cid})
              if (ink(0, 0, 800, 2) || ink(0, 0, 2, 560) || ink(798, 0, 2, 560)) {
                throw Error(`Out of frame: ${cid}(R08/${bp}) flip=${flip} ${zid} u=${u}`)
              }
              count++
            }
          }
        }
      }
      return count
    }''')

    # Board 1: 5-Cast Infected Reference vs Rigged Zombie Lineup + zbase
    b_compare = page.evaluate('''() => {
      const actors = ['Z01', 'Z02', 'Z03', 'Z04', 'Z05']
      const cw = 360, ch = 500, header = 64
      const cv = document.createElement('canvas')
      cv.width = cw * 5; cv.height = header + ch
      const g = cv.getContext('2d')
      g.fillStyle = '#0f1714'; g.fillRect(0, 0, cv.width, cv.height)
      g.fillStyle = '#d94f2b'; g.fillRect(14, 12, 130, 40)
      g.fillStyle = '#fff7e6'; g.font = '900 16px Arial'; g.fillText('ZOMBIE ONLY', 26, 38)
      g.fillStyle = '#f4f0e2'; g.font = 'bold 20px Thai'
      g.fillText('Z01–Z05 ซอมบี้เฉพาะกิจ • เทียบชีตต้นฉบับ infected-01 (ซ้าย) vs Rig ยืนก้ม+เดินยื่นแขน (ขวา)', 160, 39)
      const refScale = {'Z01': 0.985, 'Z02': 1.0, 'Z03': 0.937, 'Z04': 0.761, 'Z05': 1.015}
      actors.forEach((cid, i) => {
        const x0 = i * cw, y0 = header, gy = y0 + ch - 46
        g.fillStyle = '#f1ecdd'; g.fillRect(x0 + 4, y0 + 2, cw - 8, ch - 6)
        g.fillStyle = '#d6dbc9'; g.fillRect(x0 + 4, gy, cw - 8, 42)
        g.fillStyle = '#5c7464'; g.fillRect(x0 + 4, gy - 1, cw - 8, 1)
        const refH = 496 * 0.72 * refScale[cid]
        R.drawZombieRef(g, cid, x0 + 10, gy - refH, 126, refH)
        const info = F3Rig.zombieCharacters[cid]
        const m = F3Rig.sampleZombie('zWalkReach', 0.25, {profile: 'R08', baseProfile: info.baseProfile})
        R.draw(g, m, {x: x0 + 196, y: gy, scale: 0.62, character: cid})
        g.fillStyle = '#1f3229'; g.font = 'bold 14px Thai'; g.textAlign = 'center'
        g.fillText(`${cid} ${info.name} (R08/${info.baseProfile})`, x0 + cw / 2, gy + 26)
        g.textAlign = 'left'
      })
      return cv.toDataURL().split(',')[1]
    }''')
    (out / 'F3_Zombie_5Cast_Compare.png').write_bytes(base64.b64decode(b_compare))

    # Board 2: Zombie Idle & Locomotion (10 rows x 4 frames)
    def render_sheet(specs, title):
        return page.evaluate('''([specs, title]) => {
          const cw = 215, ch = 180, lw = 248, header = 58
          const cv = document.createElement('canvas')
          cv.width = lw + cw * 4; cv.height = header + ch * specs.length
          const g = cv.getContext('2d')
          g.fillStyle = '#0f1714'; g.fillRect(0, 0, cv.width, cv.height)
          g.fillStyle = '#d94f2b'; g.fillRect(14, 10, 120, 38)
          g.fillStyle = '#fff7e6'; g.font = '900 15px Arial'; g.fillText('ZOMBIE ONLY', 22, 35)
          g.fillStyle = '#f4f0e2'; g.font = 'bold 18px Thai'; g.fillText(title, 150, 36)
          specs.forEach(([zid, cid, us, sc], r) => {
            const y0 = header + r * ch, a = R.zombieActions[zid]
            const bp = F3Rig.zombieCharacters[cid].baseProfile
            g.fillStyle = '#15221d'; g.fillRect(4, y0 + 2, lw - 8, ch - 4)
            g.fillStyle = '#a8c95a'; g.font = 'bold 13px Thai'; g.fillText(a.label, 12, y0 + 44)
            g.fillStyle = '#c8d6bd'; g.font = '11px monospace'
            g.fillText(`${zid} • ${cid} (R08/${bp})`, 12, y0 + 68)
            g.fillText(`${a.group} • ${a.seconds.toFixed(2)}s`, 12, y0 + 88)
            us.forEach((u, c) => {
              const x0 = lw + c * cw, gy = y0 + ch - 18
              const m = R.sampleZombie(zid, u, {profile: 'R08', baseProfile: bp})
              g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, cw - 4, ch - 4); g.clip()
              g.fillStyle = '#f1ecdd'; g.fillRect(x0 + 2, y0 + 2, cw - 4, ch - 4)
              g.fillStyle = '#d6dbc9'; g.fillRect(x0 + 2, gy, cw - 4, 16)
              g.fillStyle = '#5c7464'; g.fillRect(x0 + 2, gy - 1, cw - 4, 1)
              R.draw(g, m, {x: x0 + cw / 2 - a.center * sc, y: gy, scale: sc, character: cid})
              g.fillStyle = '#1f3229'; g.font = 'bold 10px monospace'; g.fillText(`u=${u.toFixed(2)}`, x0 + 6, y0 + 15)
              g.restore()
            })
          })
          return cv.toDataURL().split(',')[1]
        }''', [specs, title])

    idle_loco_specs = [
        ['zIdleHunch',  'Z01', [0.00, 0.25, 0.50, 0.75], 0.42],
        ['zIdleTwitch', 'Z03', [0.00, 0.32, 0.40, 0.78], 0.42],
        ['zAlertTurn',  'Z02', [0.00, 0.24, 0.46, 0.85], 0.40],
        ['zIdleStop',   'Z05', [0.00, 0.26, 0.55, 0.90], 0.40],
        ['zWalkDrag',   'Z03', [0.00, 0.25, 0.50, 0.75], 0.42],
        ['zWalkReach',  'Z02', [0.00, 0.25, 0.50, 0.75], 0.40],
        ['zWalkLurch',  'Z05', [0.00, 0.25, 0.50, 0.75], 0.40],
        ['zRunChase',   'zbase',[0.00, 0.25, 0.50, 0.75], 0.38],
        ['zRunStagger', 'Z04', [0.00, 0.25, 0.50, 0.75], 0.46],
        ['zCrawlDrag',  'Z01', [0.00, 0.25, 0.50, 0.75], 0.38],
    ]
    b_il = render_sheet(idle_loco_specs, 'Zombie Rig (1/2) • นิ่ง-กระตุก + เดินลากขา-ยื่นแขน-วิ่งไล่-คลานตาม (10 ท่า)')
    (out / 'F3_Zombie_Idle_Loco_Sheet.png').write_bytes(base64.b64decode(b_il))

    # Board 3: Zombie Combat, Hurt, Death & Unnatural Rise (8 rows x 4 frames)
    combat_death_specs = [
        ['zAttackClaw',    'Z02', [0.00, 0.22, 0.48, 0.82], 0.38],
        ['zAttackDouble',  'Z05', [0.00, 0.22, 0.48, 0.82], 0.38],
        ['zBiteLunge',     'zbase',[0.00, 0.28, 0.56, 0.86], 0.38],
        ['zCrowdPush',     'Z03', [0.00, 0.25, 0.50, 0.75], 0.40],
        ['zHurtRecoil',    'Z04', [0.00, 0.28, 0.58, 0.90], 0.44],
        ['zDeathBack',     'Z01', [0.00, 0.30, 0.56, 0.92], 0.32],
        ['zDeathForward',  'Z02', [0.00, 0.35, 0.60, 0.92], 0.33],
        ['zRiseUnnatural', 'Z05', [0.00, 0.34, 0.60, 0.96], 0.34],
    ]
    b_cd = render_sheet(combat_death_specs, 'Zombie Rig (2/2) • ตะปบ-กัด-เบียดฝูง-ชะงัก-ล้มหงาย/ล้มคว่ำ-ลุกผิดธรรมชาติ (8 ท่า)')
    (out / 'F3_Zombie_Combat_Death_Sheet.png').write_bytes(base64.b64decode(b_cd))

    assert not errors, f'Playwright console/page errors: {errors}'
    print(f'Zombie Rig Audit OK (18 zombie motions, Z01-Z05 + zbase, 4 tabs, 78 human untouched, {framed} framed renders, 375px mobile, 0 JS errors)')
    browser.close()
