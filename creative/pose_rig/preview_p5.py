"""Contact sheets and an animation reel using exactly the shipped P5 bundle."""
import base64
from pathlib import Path
import shutil
import subprocess
from playwright.sync_api import sync_playwright

out=Path(__file__).resolve().parent/'output'
with sync_playwright() as api:
    browser=api.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page()
    page.set_content((out/'F3_P5.html').read_text())
    page.evaluate('window.ready')
    page.evaluate("""async ()=>{
      await document.fonts.ready
      const cv=document.createElement('canvas'),g=cv.getContext('2d')
      const label=(t,x,y,font=25,color='#ffeccc')=>{
        g.fillStyle=color;g.font='bold '+font+'px thai';g.fillText(t,x,y)
      }
      const fill=(color,x,y,w,h)=>{g.fillStyle=color;g.fillRect(x,y,w,h)}
      const jpeg=()=>cv.toDataURL('image/jpeg',.94).split(',')[1]
      const standard=id=>id.startsWith('W')?'T'+id.slice(1):id+'A'
      window.sheet=(z)=>{
        cv.width=2200;cv.height=z?1550:2450
        fill('#0c1b23',0,0,cv.width,cv.height)
        label(z?'F3    /    ผู้ติดเชื้อ   01–30':'F3    /    คนเมือง   01–30      +      เดินทาง   W01–W20',32,69,39)
        const list=z?W.undead:W.outfits.map(o=>({outfit:o.id,head:standard(o.id)}))
        list.forEach(({outfit,head},i)=>{
          const a=W.bind(outfit,head),x=i%10*220,y=Math.floor(i/10)*450+114
          fill(i%2?'#91a6a4':'#9db2ac',x+5,y,210,389)
          a.draw(g,a.sample(z?'zIdleHunch':'idleBreath',.28),z?'infected':'worry',{x:x+(z?65:97),y:y+375,scale:z?.65:.72})
          label(head,x+10,y+423,23,'#82e7d3')
          label(W.outfits[i].label,x+76,y+422,18)
        })
        return jpeg()
      }
      const scenes=[
        [['01','01A'],['01','01B'],['01','C02']],
        [['18','18B'],['12','12A'],['23','23A']],
        [['W04','T04'],['W16','T16'],['W13','T13']],
        [['07','Z07'],['17','Z17'],['28','Z28']]
      ].map(row=>row.map(parts=>W.bind(...parts)))
      const labels=['สลับหัวบนชุดเดียวกัน','คนเมืองออกวิ่ง','นักเดินทาง','ผู้ติดเชื้อ']
      window.movie=i=>{
        const scene=Math.floor(i/72),t=i%72/24
        cv.width=1200;cv.height=860
        fill('#0d1d25',0,0,1200,860)
        label('F3    /    P5      +      0'+(scene+1),33,63,29,'#86dfcc')
        label(labels[scene],405,67,39)
        for(const [j,a] of scenes[scene].entries()){
          const x=12+j*396
          g.save();g.beginPath();g.rect(x,106,386,648);g.clip()
          fill(j===1?'#aabfb8':'#9bb3b1',x,106,386,648)
          for(let k=0;k<10;k++)fill('#1d4b501a',x,128+k*64,386,1)
          fill('#718888',x,695,386,60)
          const motion=['walk','run','walk',['zWalkDrag','zWalkReach','zRunChase'][j]][scene]
          const u=t/(a.zombie?R.zombieActions:R.actions)[motion].seconds
          const m=a.sample(motion,u%1)
          const e=a.zombie?'infected':[['happy','smirk','laugh'],['worry','shock','fear'],['happy','worry','strain']][scene][Math.floor(t)]
          const scale=scene===1?.9:a.zombie?.82:1.02
          const offset=(m.groundOffset||0)+Math.floor(u)*(m.cycleTravel||0)
          for(let k=0;k<7;k++)fill('#d3dfc883',x+90*k-offset*scale%90,710,52,3)
          a.draw(g,m,e,{x:x+(a.zombie?132:185),y:695,scale})
          g.restore()
          label(a.outfit+'   /   '+a.head,x+17,815,30)
          label(a.zombie?'ติดเชื้อ':faceName(e),x+220,814,24,'#ffac72')
        }
        fill('#ff9558',0,852,1200*(i+1)/288,8)
        return jpeg()
      }
    }""")
    for z,name in [(False,'human'),(True,'zombie')]:
        (out/f'P5_{name}.jpg').write_bytes(base64.b64decode(page.evaluate('sheet',z)))
    cmd=['ffmpeg','-v','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','24','-i','-',
         '-an','-c:v','libx264','-threads','3','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',
         '-movflags','+faststart',str(out/'P5_showcase.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(288):
            proc.stdin.write(base64.b64decode(page.evaluate('movie',i)))
    assert proc.returncode==0
    browser.close()
