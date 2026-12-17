// Bundle the existing F3 face and extracted Character Sheet head + body atlases inside the renderer.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('output',{recursive:true})
const read=s=>fs.readFileSync(s,'utf8')
const portrait=read('../phase_05/f3_v3/hero.js').split('function upper(')[0]
const atlas=fs.readFileSync('../phase_05/f3_v3/art/infected.png').toString('base64')
const castAtlas=fs.readFileSync('cast-heads.webp').toString('base64')
const castRects=read('cast-heads.json').trim()
const bodyAtlas=fs.readFileSync('cast-bodies.webp').toString('base64')
const bodyRects=read('cast-bodies.json').trim()
const castSkins=read('cast-skins.js')
 .replace('@castAtlas',()=>castAtlas)
 .replace('@castRects',()=>castRects)
 .replace('@bodyAtlas',()=>bodyAtlas)
 .replace('@bodyRects',()=>bodyRects)
const draw=read('draw.js')
 .replace('// @castSkins',()=>castSkins)
 .replace('@atlas',()=>atlas)
 .replace('// @portrait',()=>portrait)
const code=read('poses.js')
 .replace('// @motion',()=>read('motion.js'))
 .replace('// @locomotion',()=>read('locomotion.js'))
 .replace('// @extraMotions',()=>read('extra-motions.js'))
 .replace('// @profiles',()=>read('profiles.js'))
 .replace(' return {bones,profiles,resolveProfile,stairPresets,actions,bikeDefaults,sample,atTime}',()=>draw+'\n return {bones,profiles,resolveProfile,stairPresets,actions,bikeDefaults,sample,atTime,draw,ready,characters,castExpressions,drawCastRef,drawCastHead}')
if(!code.includes('function portrait(')||!code.includes('function draw(')||!code.includes('function createCastRenderer(')||!code.includes('function resolveProfile(')||!code.includes('function sampleLocomotion(')||!code.includes('function sampleExtraMotion('))throw Error('missing source')
fs.writeFileSync('output/f3-rig.js',code)
const font=fs.readFileSync('../phase_05/f3_v3/art/Thai.ttf').toString('base64')
const license='\n<!--\n'+read('../phase_05/f3_v3/art/Noto_font_license.txt')+'\n-->'
const packHtml=(src,dest)=>{
 const html=read(src)
  .replace('<script src="output/f3-rig.js"></script>',()=>'<script>'+code+'</script>')
  .replace('../phase_05/f3_v3/art/Thai.ttf','data:font/ttf;base64,'+font)
 fs.writeFileSync(dest,html+license)
}
packHtml('demo.html','output/F3_Rig.html')
if(fs.existsSync('cast-review.html'))packHtml('cast-review.html','output/F3_Cast_Rig_Review.html')
