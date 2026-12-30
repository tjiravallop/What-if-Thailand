const {compile,rows,N}=require('./stage.cjs')
const assert=require('node:assert/strict')
const split=require('./expression.cjs')
const {execFileSync}=require('node:child_process')
F3Wardrobe.ready.then(()=>{
 for(const n of [3,4,5]){
  const row=rows[11].slice()
  row[5]=row[5].slice(0,n)
  const s=compile(row)
  const starts=s.actors.map(a=>a.t.ranges[2].action)
  assert.equal(new Set(starts).size,n)
  assert.equal(new Set(s.actors.map(a=>a.events[0].frame)).size,n)
  const get=f=>s.sample(f).people.map(a=>[a.at,a.p.arms[0].hand])
  const prev=get(34);get(95);assert.deepEqual(prev,get(34))
  console.log('crowd',n,starts)
 }
 assert.throws(()=>compile([...rows[0].slice(0,3),.1,0,rows[0][5]]))
 for(const i of [4,5,6,8,10,11]){
  const {actors:[a,b]}=compile(rows[i-1])
  const target=rows[i-1][4]
  const start=(x,k)=>x.t.ranges[k].action
  const delay=i===4?start(b,2)-start(a,2):i===6?b.t.ranges[1].first-start(a,1):
   i===8?b.emotion[1]-32:i===11?start(b,1)-start(a,1):b.emotion[1]-a.emotion[1]
  assert.equal(delay,target)
  console.log(i,'delay',delay)
 }
 const cues=Object.entries(require('../emotional/catalog.json')).flatMap(([emotion,[bodyAction]])=>
 ['Subtle','Cinematic','Cartoon','Comedy'].map(actingStyle=>split({emotion,bodyAction,actingStyle,
  intensity:80,gazeTarget:45,onsetFrames:8,holdFrames:16,releaseFrames:6},'A',0,[.5,0]).expression))
 if(process.argv[2])execFileSync('python',['-B','-c',
  'import json,jsonschema,sys; s=json.load(open(sys.argv[1])); [jsonschema.validate(q,s) for q in json.load(sys.stdin)]',process.argv[2]],{input:JSON.stringify(cues)})
})
