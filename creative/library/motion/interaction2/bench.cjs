const {layout,simulate,metrics,modes}=require('./flow.cjs')
const {plan,draw}=require('./gait.cjs'),{createCanvas}=require('../setup.cjs')
const assert=require('node:assert/strict'),fs=require('node:fs')
F3Wardrobe.ready.then(()=>{
 const rows=[],img=createCanvas(768,768),g=img.getContext('2d')
 for(const [i,mode] of modes.entries())for(const n of i<7?[i===3?1:i===6?5:2]:[5,10,20]){
  const input=layout(mode,n),t=performance.now(),h=simulate(input,360),ms=performance.now()-t
  const m=metrics(input,h)
  assert.deepEqual(h,simulate(input,360))
  const start=performance.now(),q=plan(input),prepared=performance.now()
  const probe=f=>{for(const a of q.tracks)draw(a,f,g)}
  for(let i=0;i<12;i++)probe(52+i)
  const elapsed=performance.now()-prepared
  probe(40);const before=img.toBuffer('image/png');probe(110);probe(40);assert.deepEqual(img.toBuffer('image/png'),before)
  const row={mode,n,...m,simulationMs:ms,planMs:prepared-start,paintMsPerFrame:elapsed/12,locks:q.locks,
   slip:q.maxSlip,maxCorrection:q.maxCorrection,events:q.events.length}
  console.log(mode,n,m.clearance,m.minProgress,q.maxCorrection.toFixed(3),row.paintMsPerFrame.toFixed(1))
  rows.push(row)
 }
 fs.writeFileSync(process.argv[2],JSON.stringify(rows,null,2))
})
