// Bundle the existing F3 face and extracted Character Sheet head + body atlases inside the renderer.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('output',{recursive:true})
const read=s=>fs.readFileSync(s,'utf8')
const portrait=read('../phase_05/f3_v3/hero.js').split('function upper(')[0]
 .replace('const pitch=.014','const pitch=(m.swing??0)*.14+.014')
const atlas=fs.readFileSync('../phase_05/f3_v3/art/infected.png').toString('base64')
const castAtlas=fs.readFileSync('cast-heads.webp').toString('base64')
const castRects=read('cast-heads.json').trim()
const bodyAtlas=fs.readFileSync('cast-bodies.webp').toString('base64')
const bodyRects=read('cast-bodies.json').trim()
const zombieHeads=fs.readFileSync('zombie-heads.webp').toString('base64')
const zombieRects=read('zombie-heads.json').trim()
const zombieBodies=fs.readFileSync('zombie-bodies.webp').toString('base64')
const castSkins=read('cast-skins.js')
 .replace('@castAtlas',()=>castAtlas)
 .replace('@castRects',()=>castRects)
 .replace('@bodyAtlas',()=>bodyAtlas)
 .replace('@bodyRects',()=>bodyRects)
 .replace('@sideHeads',()=>fs.readFileSync('p9/zombie-profiles.webp').toString('base64'))
 .replace('@zombieHeads',()=>zombieHeads)
 .replace('@zombieRects',()=>zombieRects)
 .replace('@zombieBodies',()=>zombieBodies)
const draw=read('draw.js')
 .replace('// @castSkins',()=>castSkins)
 .replace('@atlas',()=>atlas)
 .replace('// @portrait',()=>portrait)
const code=read('poses.js')
 .replace("function atTimeZombie",()=>read("sequence.js")+"\n function atTimeZombie")
 .replace('// @motion',()=>read('motion.js'))
 .replace('// @locomotion',()=>read('locomotion.js'))
 .replace('// @extraMotions',()=>read('extra-motions.js'))
 .replace('// @zombieMotions',()=>read('zombie-motions.js'))
 .replace('// @profiles',()=>read('profiles.js'))
 .replace(' return {bones,profiles,resolveProfile,stairPresets,actions,zombieActions,bikeDefaults,sample,atTime,sampleZombie,atTimeZombie}',()=>draw+'\n return {bones,profiles,resolveProfile,stairPresets,actions,zombieActions,bikeDefaults,sample,atTime,sampleZombie,atTimeZombie,sequence,draw,ready,characters,zombieCharacters,castExpressions,drawCastRef,drawCastHead,drawZombieRef,drawZombieHead,drawZombieProfile}')
if(!code.includes('function portrait(')||!code.includes('function draw(')||!code.includes('function createCastRenderer(')||!code.includes('function resolveProfile(')||!code.includes('function sampleLocomotion(')||!code.includes('function sampleExtraMotion(')||!code.includes('function sampleZombieMotion(')||!code.includes('function drawZombieRef('))throw Error('missing source')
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
if(fs.existsSync('zombie-review.html'))packHtml('zombie-review.html','output/F3_Zombie_Rig_Review.html')
const pilots='../environments/handoff/pilots/'
const p4=read('p4.html')
 .replace('/*CONFIG*/',()=>read(pilots+'motion.json'))
 .replace('/*PRESETS*/',()=>read('p4.json'))
 .replace('/*PLATFORM*/',()=>read(pilots+'draw.js'))
 .replace('<script src="output/f3-rig.js"></script>',()=>'<script>'+code+'</script>')
 .replace('../phase_05/f3_v3/art/Thai.ttf','data:font/ttf;base64,'+font)
fs.writeFileSync('output/F3_P4.html',p4+license)

// Keep the complete P5 library opt-in for small P1–P4 tools.
const sheets=[0,1,2,3,4,5,'z'].map(i=>fs.readFileSync('p5-'+i+'.webp').toString('base64'))
const wardrobe=read('wardrobe.js').replace('/*OUTFITS*/',()=>read('outfits.json'))
 .replace('/*SPRITES*/',()=>JSON.stringify(sheets))
// Embed the reverse angles in the production library only. Standalone P5/P6
// review pages below still ship just their original seven sheets.
const portraits=Array.from({length:16},(_,i)=>fs.readFileSync('p9/heads-'+i+'.webp').toString('base64'))
// Worry is the approved R3 front. Each additional expression uses three
// sheets in the same 30-person order as the 45-degree keys.
const front={}
for(const face of ['shock','fear','anger','cry','smirk','happy','laugh','strain']){
 front[face]=[0,1,2].map(i=>fs.readFileSync('p9/front/'+face+'-'+i+'.webp').toString('base64'))
}
fs.writeFileSync('output/f3-wardrobe.js',wardrobe
 .replace('/*P9*/[]',()=>JSON.stringify(portraits))
 .replace('/*FRONT*/{}',()=>JSON.stringify(front)))
const review=read('p5.html')
 .replace('<script src="output/f3-rig.js"></script>',()=>'<script>'+code+'</script>')
 .replace('<script src="output/f3-wardrobe.js"></script>',()=>'<script>'+wardrobe+'</script>')
 .replace('/*TIMELINE*/',()=>read('p4.json'))
 .replace('../phase_05/f3_v3/art/Thai.ttf','data:font/ttf;base64,'+font)
fs.writeFileSync('output/F3_P5.html',review+license)

const p6=read('p6.html')
 .replace('/*CATALOG*/',()=>read('p6_catalog.json'))
 .replace('/*SCENES*/',()=>read('p6_scenes.json'))
 .replace('/*CONFIG*/',()=>read(pilots+'motion.json'))
 .replace('/*P6_STAGE*/',()=>read(pilots+'draw.js')+'\n'+read('p6-stage.js'))
 .replace('/*RIG*/',()=>code)
 .replace('/*WARDROBE*/',()=>wardrobe)
 .replace('/*P6*/',()=>read('p6.js'))
 .replace('../phase_05/f3_v3/art/Thai.ttf','data:font/ttf;base64,'+font)
fs.writeFileSync('output/F3_P6.html',p6+license)

// Unified P9 Scenes + G5 Compatibility bundle (f3-scenes.js).
const scenesBundle=[
 read('../../.agents/skills/wit-production/scripts/angle.js'),
 read('p9/hands/hands.js'),
 read('p9/motion/motion.js'),
 read('p9/scenes/catalog.js'),
 read('p9/scenes/actions.js'),
 read('p9/scenes/drawing.js'),
 read('p9/scenes/props.js'),
 read('p9/scenes/stage.js')
].join('\n')
fs.writeFileSync('output/f3-scenes.js',scenesBundle)
