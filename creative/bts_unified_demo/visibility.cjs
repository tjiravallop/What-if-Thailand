// Exercise the skill runtime itself in two independent JS workers.
const assert=require('node:assert/strict')
const {Worker,isMainThread,parentPort}=require('node:worker_threads')
const path=require('node:path')
const root=path.resolve(__dirname,'../..')
const {actors}=require(root+'/creative/stage_onescene_demo/tea_room_demo/scene.json')
require(root+'/.agents/skills/wit-stage-onescene/engine/toon_3d_core.js')
function sample(reverse){
  const out={}
  for(const {id,waypoints:keys} of actors){
    const frames=keys.flatMap(k=>[k.frame-1,k.frame,k.frame+1]).filter(f=>f>=0)
    for(const f of reverse?frames.reverse():frames){
      const state=OneSceneCore.evalActorPath(keys,f)
      const key=keys.filter(k=>k.frame<=f).at(-1)||keys[0]
      assert.equal(state.visible,key.visible!==false,id+' f'+f)
      out[id+':'+f]=state
    }
  }
  return out
}
if(isMainThread){
  const expected=sample(false)
  assert.deepEqual(sample(true),expected)
  const id=actors.find(a=>a.waypoints.some(k=>k.frame===264)).id
  assert.deepEqual([263,264,265].map(f=>expected[id+':'+f].visible),[false,true,true])
  for(let i=0;i<2;i++) new Worker(__filename).on('message',data=>{
    assert.deepEqual(data,expected)
    console.log('Tea seek + worker',Object.keys(data).length,'samples')
  })
}else parentPort.postMessage(sample(true))
