from identity import pair as locked
from plates import *
import base64,subprocess
ro=HERE.parents[3]
if __name__=='__main__':
    path=ro/'episodes/EP001/v1.4/g6/r2/EP001-G6-R2-Review.mp4'
    for f in [1601,1700,2450,2738]:
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(f/24),'-i',str(path),'-frames:v','1','-q:v','2',str(cache/f'old{f}.jpg')],check=True)
    server,port=r.start_repo_server()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True,args=['--disable-gpu'],executable_path=r.get_chrome_executable())
            p=b.new_page()
            p.goto(f'http://127.0.0.1:{port}/episodes/EP002/motion/ep002_stage.html')
            p.evaluate('F3Wardrobe.ready')
            for name,pair,pose,angle,face in [
                ('exit',locked('G03'),'f3.walkHeavy',135,'worry'),('orange',locked('G01'),'freeze',45,'worry'),('cab',locked('G02'),'sit',315,'worry'),('grey',locked('G02'),'freeze',315,'fear'),('greyRun',locked('G02'),'flee',270,'fear'),
                ('blue',locked('G03'),'freeze',315,'worry'),('rear',locked('G03'),'f3.walkHeavy',180,'worry'),
                ('nurse','19/19A','talk',315,'worry'),('driver','24/24A','flee',180,'shock'),('run','13/13A','flee',180,'fear'),
                ('shift',locked('G03'),'freeze',180,'worry'),('helper','01/01A','freeze',180,'worry'),
                ("other","13/13A","freeze",180,"worry"),("seat",locked('G01'),"sit",45,'worry')]:
                data=p.evaluate("""([pair,k,angle,face])=>{
                  let c=document.createElement('canvas');c.width=520;c.height=740
                  let g=c.getContext('2d');g.translate(260,690);g.scale(2.25,2.25)
                  let f=F3Scenes.sample(k,.32,pair,{face})
                  F3Scenes.action(g,f,angle)
                  return c.toDataURL().split(',')[1]
                }""",[pair,pose,angle,face])
                (cache/(name+'.png')).write_bytes(base64.b64decode(data))
            for eyes,name in [(False,'shadow'),(True,'whiteEyes')]:
                data=p.evaluate('''([pair,eyes])=>{
                  const c=document.createElement('canvas');c.width=520;c.height=740
                  const f=F3Scenes.sample('sit',.32,pair,{face:'worry'})
                  const v=F3Scenes.project(f,0).list[0]
                  const s=3.5
                  const x=260-s*(v.origin[0]+v.p.face[0])
                  const y=300-s*(v.origin[1]+v.p.face[1])
                  const g=c.getContext('2d')
                  F3Scenes.silhouette(g,f,0,{x,y,scale:s,alpha:1,color:'#101722',canvasSize:1500})
                  // G02 is a human rig. Register the reveal to the projected face.
                  if(eyes){
                    g.fillStyle='#fffade'
                    for(const dx of [-1,1]){
                      g.beginPath();g.ellipse(260+dx*18,291,9,5,dx*-.16,0,2*Math.PI);g.fill()
                    }
                  }
                  return c.toDataURL().split(',')[1]
                }''',[locked('G02'),eyes])
                (cache/(name+'.png')).write_bytes(base64.b64decode(data))
            b.close()
    finally:server.shutdown()
