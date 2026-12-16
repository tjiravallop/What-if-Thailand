from assemble import catalog,source
from common import *
from PIL import Image
import importlib.util
spec=importlib.util.spec_from_file_location('bulk','../bulk/review.py')
review=importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
qa=out/'QA'
qa.mkdir(exist_ok=True)
def validate():
    # Footprint of the actual opaque shoes relative to the project anchor.
    alpha=Image.open('../../bangkok/cast.png').getchannel('A')
    left,_,right,_=alpha.crop((0,1560,1080,1630)).point(lambda a:255 if a>119 else 0).getbbox()
    for i,s in enumerate(catalog(),9):
        folder=source(i)
        assert s['id']==tag(i)
        assert s['camera']=={12:'BRIDGE',14:'AERIAL',19:'BRIDGE'}.get(i,'STREET')
        a,b,c=s['travel']
        assert 0<=a<b<c<=260
        assert len(s['marks'])==(0 if i==14 else 3)
        last_y=last_h=0
        for y,x,h,lo,hi in s['marks']:
            assert 0<=lo<x<hi<=1080 and a<x<1080-a and last_y<y<=1920 and last_h<h<y
            if i in (20,21,22):
                # Inner edge of the yellow strip in track(), in phone coordinates.
                vx,vy={20:(974,769),21:(674,704),22:(890,819)}[i]
                margin=(y-vy)*256/971
                for pan in (-1,0,1):
                    origin=vx-260-pan*a
                    if i==21:gap=origin+margin-(hi-pan*a+(right-405)*h/1003)
                    else:gap=lo-pan*a+(left-405)*h/1003-(origin-margin)
                    assert gap>10,(i,y,gap)
                    s.setdefault('platformGapPx',[]).append(round(gap,1))
            last_y,last_h=y,h
        for j,k in enumerate(layers):
            img=Image.open(folder/(k+'.png'))
            assert img.format=='PNG' and img.size==(1600,1920)
            alpha=img.convert('RGBA').getchannel('A')
            assert alpha.getextrema()==((0,255) if j else (255,255)),(s['id'],k,alpha.getextrema())
            for pan in [-1,0,1]:
                x=260+pan*s['travel'][j]
                assert alpha.crop((x,0,x+1080,1920)).getbbox(),(i,k,pan)
        try:review.check(folder,s)
        except ValueError as e:
            s['referenceGate']=str(e)
            assert str(e) in ('check photo date separately','requires separate rights review')
        else:s['referenceGate']='review evidence manually'
        yield s

def capture(page,name,ids,marks=False):
    img=page.evaluate("""async ([ids,marks])=>{
      const sheet=document.createElement('canvas'),pen=sheet.getContext('2d')
      let cols=marks?3:ids.length===9?3:4, w=marks?260:396, h=w*16/9
      sheet.width=cols*w+40;sheet.height=Math.ceil((marks?ids.length:ids.length/cols)*(h+56))+135
      pen.fillStyle='#09151e';pen.fillRect(0,0,sheet.width,sheet.height)
      pen.fillStyle='#66d4bd';pen.font='700 21px F3';pen.fillText('F3   /   BANGKOK     •     BG LIBRARY     /     01',32,44)
      pen.fillStyle='#ffe8b2';pen.font='700 36px F3'
      pen.fillText(marks?'ทดสอบสเกล • ไกล กลาง ใกล้':ids.length===9?'ฉากใหม่ 9 มุม':'คลังฉาก T09 – T24',32,94)
      let n=0
      for(const id of ids){
       await choose(id-9)
       for(let j=0;j<(marks?3:1);j++){
        const x=20+w*(n%cols),y=116+Math.floor(n/cols)*(h+56)
        if(marks){$('actor').value=j;$('pan').value=(j-1)*100;$('path').checked=true;draw()}
        pen.drawImage(cv,x+7,y,w-14,h-24)
        pen.fillStyle=active.isNew?'#ffb355':'#6ed6c5';pen.font='700 20px F3';pen.fillText(active.id,x+9,y+h+12)
        pen.fillStyle='#f7e8cc';pen.font='600 21px F3';pen.fillText(active.short,x+68,y+h+12)
        n++
       }
      }
      return sheet.toDataURL('image/jpeg',.93).split(',')[1]
    }""",[ids,marks])
    (qa/(name+'.jpg')).write_bytes(base64.b64decode(img))
def check():
    rows=list(validate())
    errors=[]
    with sync_playwright() as p:
        page=page_for(p)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content((out/'F3_BG_Library.html').read_text())
        page.evaluate('window.start')
        assert page.evaluate('scenes.length===16')
        for width,height in [(1366,900),(375,812)]:
            page.set_viewport_size(dict(width=width,height=height))
            for i in range(16):
                page.locator('nav button').nth(i).click()
                page.wait_for_function('ready')
                assert page.evaluate('active.id')==tag(i+9)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert page.locator('#actor').is_disabled()==(i+9==14)
                if i+9==16:page.screenshot(path=qa/f'viewer_{width}.jpg',full_page=True)
        for i,s in enumerate(rows):
            stats=page.evaluate("""async i=>{
              await choose(i)
              let count=0,checked=0
              for(let pan of [-100,0,100]){
                $('pan').value=pan
                for(let j=-1;j<active.marks.length;j++){
                  $('actor').value=j;draw();count++
                  if(j>=0){
                    let [y,x,h]=active.marks[j],u=x-pan*active.travel[0]/100
                    if(u-226*h/1003<0||u+224*h/1003>1080)checked++
                  }
                }
              }
              for(const el of document.querySelectorAll('input[type=checkbox]'))el.checked=false
              $('actor').value=-1;draw()
              if(c.getImageData(0,0,1080,1920).data.some(v=>v))throw Error('not clear')
              for(let key of ['far','mid','near']){
                $(key).checked=true;draw()
                if(!c.getImageData(0,0,1080,1920).data.some(v=>v))throw Error('missing '+key)
                $(key).checked=false
              }
              return {count,opaqueBoundsOutside:checked}
            }""",i)
            s['ui']=stats
        page.evaluate('choose(7)')
        with page.expect_download() as d:
            page.locator('#save').click()
        assert Image.open(d.value.path()).size==(1080,1920)
        assert not errors,errors
        write(qa/'results.json',rows)
        capture(page,'F3_New',sorted(new))
        capture(page,'F3_Index',list(range(9,25)))
        capture(page,'scale_a',[16,18,19,20],True)
        capture(page,'scale_b',[21,22,23,24],True)
        print('compositions',sum(s['ui']['count'] for s in rows))
if __name__=='__main__':check()
