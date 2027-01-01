// Room404 (3571e90), inspired by Explainer Video physical-world.js. See LICENSE.
// Accept the caller's Three namespace. Never swap the host's renderer or rig.
globalThis.WitStudio = (() => {
  function environment(THREE,r) {
    const c = document.createElement('canvas');
    c.width = 512;
    c.height = 256;
    const g = c.getContext('2d');
    const sky = g.createLinearGradient(0, 0, 0, 256);
    sky.addColorStop(0.0, '#182b44');
    sky.addColorStop(0.35, '#0e1b2d');
    sky.addColorStop(0.50, '#2c4158');
    sky.addColorStop(0.55, '#0b1018');
    sky.addColorStop(1.0, '#04070d');
    g.fillStyle = sky;
    g.fillRect(0, 0, 512, 256);

    // Cool moonlight softbox + warm desk practical bounce + cyan rim strip
    const panels = [
      { x: 56, y: 26, w: 145, h: 48, col: 'rgba(186,230,253,0.92)' },
      { x: 300, y: 44, w: 130, h: 44, col: 'rgba(255,214,153,0.88)' },
      { x: 185, y: 96, w: 110, h: 22, col: 'rgba(125,211,252,0.58)' },
      { x: 380, y: 120, w: 80, h: 18, col: 'rgba(251,146,60,0.45)' },
    ];
    for (const p of panels) {
      g.fillStyle = p.col;
      g.fillRect(p.x, p.y, p.w, p.h);
    }

    const tex = new THREE.CanvasTexture(c);
    tex.mapping = THREE.EquirectangularReflectionMapping;
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    const pmrem = new THREE.PMREMGenerator(r);
    pmrem.compileEquirectangularShader();
    const rt = pmrem.fromEquirectangular(tex);
    pmrem.dispose();
    tex.dispose();
    return rt;
  }

  function attach(THREE,renderer,scene,{exposure=1.14,reflection=true}={}) {
    const original=[renderer.toneMapping,renderer.toneMappingExposure,scene.environment]
    const target=reflection ? environment(THREE,renderer) : null
    scene.environment=target?.texture ?? null
    renderer.toneMapping=THREE.ACESFilmicToneMapping
    renderer.toneMappingExposure=exposure
    return () => {
      renderer.toneMapping=original[0]
      renderer.toneMappingExposure=original[1]
      scene.environment=original[2]
      target?.dispose()
    }
  }

  // Three r160: calculate posed bounds without normalizing the source geometry.
  function projectBounds(THREE,object,camera,width,height) {
    camera.updateMatrixWorld()
    object.updateWorldMatrix(true,true)
    const bounds=new THREE.Box3().setFromObject(object,true)
    if(bounds.isEmpty())return null
    const rect=new THREE.Box2()
    for(const x of [bounds.min.x,bounds.max.x])
      for(const y of [bounds.min.y,bounds.max.y])
        for(const z of [bounds.min.z,bounds.max.z]){
          const v=new THREE.Vector3(x,y,z).applyMatrix4(camera.matrixWorldInverse)
          if(v.z>=-camera.near)return null // near-plane intersections need manual review
          v.applyMatrix4(camera.projectionMatrix)
          rect.expandByPoint(new THREE.Vector2((1+v.x)*width/2,(1-v.y)*height/2))
        }
    return {x0:rect.min.x,y0:rect.min.y,x1:rect.max.x,y1:rect.max.y}
  }
  return {attach,projectBounds}
})()
