import {extraFaces} from '../plus/assets.mjs'
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=file=>readFileSync(file,'utf8')
const data=(file,type='image/png')=>'data:'+type+';base64,'+readFileSync(file).toString('base64')
const src={
  plus:['C01-05','C06-10'].map(extraFaces),
  artwork:[data('C01-05.png'),data('C06-10.png')],
  anchors:JSON.parse(read('anchors.json')),
  platform:data('../../../motion_15/platform.png'),
  bodies:{}
}
for(const n of [1,2,3,6]){
  src.bodies[n-1]=data('../../lineup-'+(n===1?'':'0'+n+'-')+'a.png')
}
const html=read('index.html')
 .replace('FONT_URL',()=>data('../../../f3_v3/art/Thai.ttf','font/ttf'))
 .replace('FONT_LICENSE',()=>read('../../../f3_v3/art/Noto_font_license.txt').replaceAll('&','&amp;').replaceAll('<','&lt;'))
 .replace('/* SOURCE */',()=>JSON.stringify(src))
 .replace('/* SCRIPT */',()=>['../../cast.js','../parts.js','extras.js','../crowd-editor.js'].map(read).join('\n'))
mkdirSync('output',{recursive:true})
writeFileSync('output/F3_Crowd.html',html)
