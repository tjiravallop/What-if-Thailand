"""Test the packed library, then export only stills and reusable pose data."""
import json
import base64
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
out=root/'output'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=browser.new_page(viewport={'width':1160,'height':980})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((out/'F3_Rig.html').read_text())
    page.evaluate('document.fonts.ready')
    assert page.evaluate("id==='squat' && u===1")
    page.check('#hands')
    page.check('#flip')
    for name in ['chair','squat','faceDown','faceUp']:
        page.click('#'+name)
        page.locator('#phase').fill('540')
        page.click('#last')
        assert page.evaluate("pose.arm[0].palm.digits.length===4")
    page.uncheck('#flip')
    page.uncheck('#hands')
    page.click('#ride')
    for key in ['lean','seatX','pegX','pegY','barX','barY']:
        element=page.locator('#'+key)
        element.fill(str(int(element.input_value())+2))
        assert page.evaluate('config["'+key+'"]===R.bikeDefaults["'+key+'"]+2')
    page.click('#reset')
    page.check('#bones')
    page.check('#flip')
    page.uncheck('#props')
    page.click('#play')
    page.wait_for_function('u>0.02')
    page.click('#play')
    assert not page.evaluate('live')
    page.uncheck('#bones')
    page.uncheck('#flip')
    page.check('#props')
    for name in ['chair','squat','faceDown','faceUp','ride']:
        page.click('#'+name)
        page.locator('#phase').fill('410')
        assert page.evaluate('u===.41')
        page.click('#last')
        for ext in ('png','json'):
            with page.expect_download(timeout=5000) as event:
                page.click('#'+ext)
            target=out/(name+'.'+ext)
            event.value.save_as(target)
            if ext=='json':
                pose=json.loads(target.read_text())['pose']
                assert pose['id']==name and pose['u']==1
            else:
                assert target.read_bytes().startswith(b'\x89PNG')
    page.set_viewport_size({'width':375,'height':810})
    assert page.evaluate('document.body.scrollWidth<=375')
    assert not errors,errors
    preview=page.evaluate('''()=>{
      const board=document.createElement('canvas')
      board.width=2160;board.height=1980
      const g=board.getContext('2d')
      g.scale(2,2)
      const rect=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)}
      function text(s,x,y,n,col='#f7f1de'){
        g.fillStyle=col;g.font='bold '+n+'px Thai, sans-serif';g.fillText(s,x,y)
      }
      const ink='#08252b',orange='#ef592d',teal='#74dfd1'
      rect(0,0,1080,990,ink)
      rect(26,21,63,58,orange);text('F3',35,63,34,ink)
      text('WHAT IF THAILAND',111,47,26)
      text('CHARACTER RIG    /    03',111,72,16,teal)
      text('คลังท่าทาง   •   มุมด้านข้าง',739,63,25)
      function tile(key,no,x,y,w,h){
        rect(x,y,w,h,'#f6f1e3')
        rect(x,y+47,w,1,'#d3d6c5')
        text(no,x+18,y+33,20,orange)
        text(R.actions[key].label,x+61,y+33,22,ink)
        g.textAlign='right';text(key,x+w-16,y+32,16,'#49716d');g.textAlign='left'
      }
      tile('ride','01',26,103,525,416)
      R.draw(g,R.sample('ride',0),{x:240,y:493,scale:.684})
      tile('chair','02',561,103,242,416)
      R.draw(g,R.sample('chair',1),{x:648,y:493,scale:.80})
      tile('squat','03',813,103,241,416)
      R.draw(g,R.sample('squat',1),{x:894,y:493,scale:.88})
      for(const [i,key] of ['faceDown','faceUp'].entries()){
        const x=26+i*519
        tile(key,'0'+(4+i),x,529,509,390)
        const phases=i?[.4,.58,.74]:[.39,.59,.725]
        for(let j=0;j<3;j++){
          const pose=R.sample(key,phases[j])
          const focus=(pose.hip.x+pose.ear.x)*.5
          R.draw(g,pose,{x:x+83+165*j-focus*.29,y:751,scale:.29})
        }
        rect(x+15,762,480,1,'#c1cdc3')
        R.draw(g,R.sample(key,1),{x:x+(i?334:27),y:891,scale:.807})
      }
      text('F3   /   POSE LIBRARY',27,961,17,teal)
      text('หัวไหล่  •  ศอก  •  ข้อมือ  •  สะโพก  •  เข่า  •  ข้อเท้า',558,964,19)
      return board.toDataURL().split(',')[1]
    }''')
    (out/'F3_Poses.png').write_bytes(base64.b64decode(preview))
    browser.close()
    print('Offline HTML, controls, 5 PNGs, 5 JSON exports, 375 px viewport and pose sheet OK')
