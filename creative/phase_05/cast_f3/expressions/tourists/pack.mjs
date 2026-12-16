import {extraFaces} from '../plus/assets.mjs'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=file=>readFileSync(file,'utf8')
const data=(file,type='image/png')=>'data:'+type+';base64,'+readFileSync(file).toString('base64')
const sheets=[1,2,3,4]
const src={
  title:'นักท่องเที่ยว',rearX:1190,
  plus:sheets.map(i=>extraFaces('face'+i)),
  artwork:sheets.map(i=>data('face'+i+'.png')),
  bodies:sheets.map(i=>data('wear'+i+'.png')),
  ...JSON.parse(read('anchors.json')),
  platform:data('../../../motion_15/platform.png')
}
const html=read('../extras/index.html')
 .replace('ตัวประกอบอโศก','นักท่องเที่ยวอโศก')
 .replace('ตัวประกอบบนชานชาลา','นักท่องเที่ยวที่อโศก')
 .replace('เลือกคนเพื่อเปลี่ยนชุดและสีหน้า ภาพฝูงชนด้านล่างจะเปลี่ยนตาม','เลือก 1 ใน 20 คน แล้วลองเปลี่ยนชุดและสีหน้า ฉากด้านล่างจะแสดงกลุ่มของคนนั้น')
 .replace('ฉากนี้ใช้ภาพนิ่งทั้ง 10 คน','ฉากนี้ใช้ภาพนิ่งกลุ่มละ 10 คน')
 .replace('FONT_URL',()=>data('../../../f3_v3/art/Thai.ttf','font/ttf'))
 .replace('FONT_LICENSE',()=>read('../../../f3_v3/art/Noto_font_license.txt').replaceAll('&','&amp;').replaceAll('<','&lt;'))
 .replace('/* SOURCE */',()=>JSON.stringify(src))
 .replace('/* SCRIPT */',()=>['../parts.js','tourists.js','../crowd-editor.js'].map(read).join('\n'))
mkdirSync('output',{recursive:true})
writeFileSync('output/F3_Tourists.html',html)
