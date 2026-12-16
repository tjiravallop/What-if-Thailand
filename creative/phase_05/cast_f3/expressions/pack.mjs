import {extraFaces} from './plus/assets.mjs'
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=file=>readFileSync(file,'utf8')
const png=file=>'data:image/png;base64,'+readFileSync(file).toString('base64')
const thai=readFileSync('../../f3_v3/art/Thai.ttf').toString('base64')
const license=read('../../f3_v3/art/Noto_font_license.txt').replaceAll('&','&amp;').replaceAll('<','&lt;')
const template=read('index.html').replace('FONT_DATA',()=>thai).replace('FONT_LICENSE',()=>license)
 .replace('/* COMMON */',()=>read('../cast.js')).replace('/* APP */',()=>read('parts.js')+'\n'+read('expressions.js'))
mkdirSync('output',{recursive:true})
const groups=process.argv.length>2?process.argv.slice(2).map(Number):[1,2,3,4,5,6]
for(const n of groups){
 const id=String(n).padStart(2,'0')
 const atlas={group:n-1,body:png('../lineup-'+(n===1?'':id+'-')+'a.png')}
 for(const variant of ['a','b']){
  const file=id+variant
  atlas[variant]={plus:extraFaces(file),image:png(file+'.png'),frames:JSON.parse(read('anchors.json'))[file]}
 }
 writeFileSync('output/F3_Expressions_'+id+'.html',template.replace('/* DATA */',()=>JSON.stringify(atlas)))
}
