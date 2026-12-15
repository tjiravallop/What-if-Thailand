// Bundle the existing F3 face inside the renderer without changing the episode sources.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('output',{recursive:true})
const read=s=>fs.readFileSync(s,'utf8')
const portrait=read('../phase_05/f3_v3/hero.js').split('function upper(')[0]
const atlas=fs.readFileSync('../phase_05/f3_v3/art/infected.png').toString('base64')
const draw=read('draw.js').replace('@atlas',()=>atlas).replace('// @portrait',()=>portrait)
const code=read('poses.js').replace('// @motion',()=>read('motion.js')).replace(' return {bones,actions,bikeDefaults,sample,atTime}',()=>draw+'\n return {bones,actions,bikeDefaults,sample,atTime,draw,ready}')
if(!code.includes('function portrait(')||!code.includes('function draw('))throw Error('missing source')
fs.writeFileSync('output/f3-rig.js',code)
const font=fs.readFileSync('../phase_05/f3_v3/art/Thai.ttf').toString('base64')
const html=read('demo.html').replace('<script src="output/f3-rig.js"></script>',()=>'<script>'+code+'</script>').replace('../phase_05/f3_v3/art/Thai.ttf','data:font/ttf;base64,'+font)
fs.writeFileSync('output/F3_Rig.html',html+'\n<!--\n'+read('../phase_05/f3_v3/art/Noto_font_license.txt')+'\n-->')
