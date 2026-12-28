// Diagnostics on the submitted world, no helper meshes or changes to visibility.
window.inspectBts=({world,camera,backend,f})=>{
  const ray=new THREE.Raycaster(), solids=[]
  world.traverse(o=>{
    if(o.isMesh && o.visible && !o.material.transparent && o.material.visible) solids.push(o)
  })
  const hits=(origin,dir,limit)=>{
    ray.set(new THREE.Vector3(...origin),new THREE.Vector3(...dir))
    ray.far=limit
    return ray.intersectObjects(solids,false)[0]?.distance??null
  }
  const floor=[0,3.88].map(x=>hits([x,.3,0],[0,-1,0],.4))
  const gap=hits([1.44,.3,0],[0,-1,0],.4)
  const portal=hits([1,.5,0],[1,0,0],.85)
  const edges=[],seen=new Set()
  ray.far=camera.far
  for(const x of [-.98,-.5,0,.5,.98]) for(const y of [-.98,-.5,0,.5,.98]){
    ray.setFromCamera({x,y},camera)
    const first=ray.intersectObjects(solids,false)[0]
    if(!first) edges.push([x,y])
    else seen.add(first.object.material.name||first.object.geometry.type)
  }
  window.audit={backend,f,floor,gap,portal,edges,seen:[...seen],calls:window.btsDrawCalls}
}
