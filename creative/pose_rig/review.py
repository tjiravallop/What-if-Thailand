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
    page.evaluate('R.ready')
    assert page.evaluate("id==='rushFront' && duration()===5.25")
    for key in ('rushFront','rushBack'):
        page.click('#'+key)
        page.locator('#phase').fill('470')
        page.click('#play')
        page.wait_for_function('pose.id===R.actions[id].next')
        page.click('#play')
        with page.expect_download(timeout=5000) as event:
            page.click('#track')
        target=out/'tracks'/(key+'_full.json')
        event.value.save_as(target)
        track=json.loads(target.read_text())
        frames=track['frames']
        assert track['seconds']==5.25 and len(frames)==127
        assert frames[59]['id']==key and frames[60]['id']==key.replace('rush','feed')
        assert all(abs(p['t']-i/24)<1e-6 for i,p in enumerate(frames))
    page.uncheck('#follow')
    page.get_by_text('ชุดเดิม',exact=True).click()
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
    actions=page.evaluate('R.actions')
    for name,action in actions.items():
        # Pace the three exports per action below Chromium's rapid-download limit.
        page.wait_for_timeout(425)
        page.get_by_text(action.get('group','ชุดเดิม'),exact=True).click()
        page.click('#'+name)
        page.locator('#phase').fill('410')
        assert page.evaluate('u===.41')
        page.click('#last')
        if 'mark' in action:
            page.click('#mark')
        for ext in ('png','json'):
            with page.expect_download(timeout=5000) as event:
                page.click('#'+ext)
            target=out/(name+'.'+ext)
            event.value.save_as(target)
            if ext=='json':
                pose=json.loads(target.read_text())['pose']
                assert pose['id']==name and pose['u']==action.get('mark',1)
                assert ('partner' in pose)==(action.get('group') in ('ฉากคู่','จู่โจม'))
            else:
                assert target.read_bytes().startswith(b'\x89PNG')
        with page.expect_download(timeout=5000) as event:
            page.click('#track')
        target=out/'tracks'/(name+'.json')
        event.value.save_as(target)
        track=json.loads(target.read_text())
        assert track['id']==name and track['fps']==24
        frames=track['frames']
        assert frames[0]['u']==0
        assert all(abs(p['t']-i/24)<1e-6 for i,p in enumerate(frames[:-1]))
        assert frames[-1]['u']<1 if track['loop'] else frames[-1]['u']==1
    page.set_viewport_size({'width':375,'height':810})
    for tab in page.locator('#groups button').all():
        tab.click()
        assert page.evaluate('document.body.scrollWidth<=375')
    assert not errors,errors
    # Check the camera bounds and rolling contact with no ground shadow.
    page.evaluate('''()=>{
      const test=document.createElement('canvas')
      test.width=800;test.height=560
      const g=test.getContext('2d',{willReadFrequently:true})
      const ink=(x,y,w,h)=>g.getImageData(x,y,w,h).data.some(n=>n>0)
      for(const [id,a] of Object.entries(R.actions)){
        if(!a.group)continue
        for(let i=0;i<=100;i++){
          const m=R.sample(id,i/100),view=m.camera||a,scale=view.scale
          for(const flip of [false,true]){
            g.clearRect(0,0,800,560)
            R.draw(g,m,{x:400+(flip?1:-1)*scale*view.center,y:view.ground??524,scale,shadow:false,flip})
            if(ink(0,0,800,3)||ink(0,0,3,560)||ink(797,0,3,560))
              throw Error('Out of frame '+id+' '+i)
            if(id==='roll'&&!ink(0,520,800,4))throw Error('No roll contact '+i)
          }
        }
      }
    }''')
    preview=page.evaluate('''()=>{
      const board=document.createElement('canvas')
      board.width=2400;board.height=2960
      const g=board.getContext('2d')
      g.scale(2,2)
      const rect=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)}
      const ink='#08252b',orange='#ff6436',teal='#85e4d4',paper='#f7f2e5'
      function text(s,x,y,n,col=paper){
        g.fillStyle=col;g.font='bold '+n+'px Thai, Arial, sans-serif';g.fillText(s,x,y)
      }
      rect(0,0,1200,1480,ink)
      rect(26,24,66,60,orange);text('F3',36,68,36,ink)
      text('WHAT IF THAILAND',115,51,26)
      text('MOTION LIBRARY    /    04',115,78,17,teal)
      g.textAlign='right';text('คลังท่าทาง  •  16 ท่าใหม่',1170,67,32);g.textAlign='left'
      function bounds(id,a){
        const test=document.createElement('canvas')
        test.width=800;test.height=560
        const ctx=test.getContext('2d')
        R.draw(ctx,R.sample(id,a.mark),{scale:a.scale,x:400-a.center*a.scale,y:524,shadow:false})
        const pixels=ctx.getImageData(0,0,800,560).data
        let left=800,right=0,top=560
        for(let j=3;j<pixels.length;j+=4){
          if(!pixels[j])continue
          const n=(j-3)/4
          left=Math.min(left,n%800);right=Math.max(right,n%800);top=Math.min(top,n/800)
        }
        return {center:a.center+((left+right)/2-400)/a.scale,w:(right-left)/a.scale,h:(524-top)/a.scale}
      }
      const catalog=Object.entries(R.actions).filter(([key,a])=>a.group && !('back' in a))
      for(const [i,[id,a]] of catalog.entries()){
        const x=26+i%4*290,y=151+Math.floor(i/4)*325
        if(i%4===0){
          text('0'+(i/4+1),x,y-12,18,orange)
          text(a.group,x+41,y-12,23,teal)
          rect(x+194,y-21,950,1,'#2d5153')
        }
        rect(x,y,278,275,paper)
        rect(x,y+40,278,1,'#d4d6c8')
        text(String(i+1).padStart(2,'0'),x+13,y+28,16,'#d94c20')
        text(a.label,x+50,y+29,21,ink)
        const {center,w,h}=bounds(id,a)
        const scale=Math.min(249/w,202/h,.76)
        const base=y+258
        rect(x+12,base,254,1,'#b6beb2')
        R.draw(g,R.sample(id,a.mark),{x:x+139-center*scale,y:base,scale})
      }
      text('F3   /   2D  RIG',26,1447,19,teal)
      g.textAlign='right';text('ชุดท่าเคลื่อนไหวและฉากคู่   •   มุมด้านข้าง',1170,1448,21)
      return board.toDataURL().split(',')[1]
    }''')
    (out/'F3_Poses.png').write_bytes(base64.b64decode(preview))
    attacks=page.evaluate('''()=>{
      const board=document.createElement('canvas')
      board.width=2640;board.height=1624
      const g=board.getContext('2d')
      g.scale(2,2)
      const rect=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)}
      const ink='#08252b',orange='#ff6436',teal='#85e4d4',paper='#f7f2e5'
      function text(s,x,y,n,col=paper){
        g.fillStyle=col;g.font='bold '+n+'px Thai, Arial, sans-serif';g.fillText(s,x,y)
      }
      rect(0,0,1320,812,ink)
      rect(24,20,65,56,orange);text('F3',35,61,34,ink)
      text('WHAT IF THAILAND',109,45,25)
      text('MOTION LIBRARY    /    05',109,70,16,teal)
      g.textAlign='right';text('ซอมบี้จู่โจม  •  สองทิศทาง',1294,59,33);g.textAlign='left'
      for(const [row,id] of ['rushFront','rushBack'].entries()){
        const y=136+337*row
        text(row?'02':'01',24,y-14,19,orange)
        text(row?'จากด้านหลัง   /   ล้มคว่ำ':'จากด้านหน้า   /   ล้มหงาย',71,y-14,24,teal)
        const times=row?[.46,1.61,2.04,3.82]:[.46,1.43,1.99,3.82]
        for(const [i,t] of times.entries()){
          const m=R.atTime(id,t,{follow:true})
          const x=24+i*320,scale=[.43,.51,.49,.54][i]
          const center=(row?[-146,138,260,274]:[143,9,-69,-108])[i]
          g.save()
          g.beginPath();g.rect(x,y,310,276);g.clip()
          rect(x,y,310,276,paper);rect(x,y+234,310,42,'#e4e6d9')
          rect(x,y+234,310,1,'#a8b8af')
          R.draw(g,m,{x:x+155-scale*center,y:y+234,scale})
          text(['เข้าประชิด','เสียหลัก','ล้มถึงพื้น','ก้มกินศพ'][i],x+14,y+263,20,ink)
          g.textAlign='right';text(t.toFixed(2)+' s',x+295,y+262,16,'#486360')
          g.restore()
        }
      }
      text('F3   /   2D  RIG',24,788,17,teal)
      g.textAlign='right';text('จู่โจม 2.50 วินาที    +    ท่ากินศพ 2.75 วินาที',1293,788,21)
      return board.toDataURL().split(',')[1]
    }''')
    (out/'F3_Attacks.png').write_bytes(base64.b64decode(attacks))
    browser.close()
    print('Offline controls, 25 PNGs, pose JSONs and 27 tracks, 375px viewport, 4040 camera checks and pose sheet OK')
