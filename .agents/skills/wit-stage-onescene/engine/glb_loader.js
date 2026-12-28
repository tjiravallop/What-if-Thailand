// Lightweight 100% offline Binary glTF 2.0 (.glb) loader with automatic F3 Toon + Ink styling.
// Attaches window.OneSceneGLB. Zero CDN, CI/Playwright safe.
(function (root) {
  function b64ToArrayBuffer(b64) {
    const clean = b64.includes(',') ? b64.split(',')[1] : b64
    const bin = typeof atob === 'function'
      ? atob(clean)
      : Buffer.from(clean, 'base64').toString('binary')
    const len = bin.length
    const bytes = new Uint8Array(len)
    for (let i = 0; i < len; i++) bytes[i] = bin.charCodeAt(i)
    return bytes.buffer
  }

  function componentByteSize(compType) {
    if (compType === 5120 || compType === 5121) return 1
    if (compType === 5122 || compType === 5123) return 2
    if (compType === 5125 || compType === 5126) return 4
    throw Error('Unsupported GLB componentType: ' + compType)
  }

  function numComponents(typeStr) {
    return ({SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16})[typeStr] || 3
  }

  function readAccessor(gltf, binBytes, accIdx) {
    const acc = gltf.accessors[accIdx]
    const bv = gltf.bufferViews[acc.bufferView]
    const nComp = numComponents(acc.type)
    const cSize = componentByteSize(acc.componentType)
    const stride = bv.byteStride || (nComp * cSize)
    const base = (bv.byteOffset || 0) + (acc.byteOffset || 0)
    const view = new DataView(binBytes.buffer, binBytes.byteOffset, binBytes.byteLength)

    let out
    if (acc.componentType === 5126) out = new Float32Array(acc.count * nComp)
    else if (acc.componentType === 5123) out = new Uint16Array(acc.count * nComp)
    else if (acc.componentType === 5125) out = new Uint32Array(acc.count * nComp)
    else out = new Float32Array(acc.count * nComp)

    for (let i = 0; i < acc.count; i++) {
      const off = base + i * stride
      for (let c = 0; c < nComp; c++) {
        const p = off + c * cSize
        if (acc.componentType === 5126) out[i * nComp + c] = view.getFloat32(p, true)
        else if (acc.componentType === 5123) out[i * nComp + c] = view.getUint16(p, true)
        else if (acc.componentType === 5125) out[i * nComp + c] = view.getUint32(p, true)
        else if (acc.componentType === 5121) out[i * nComp + c] = view.getUint8(p)
        else if (acc.componentType === 5120) out[i * nComp + c] = view.getInt8(p)
        else if (acc.componentType === 5122) out[i * nComp + c] = view.getInt16(p, true)
      }
    }
    return {array: out, nComp, count: acc.count}
  }

  function parseGLB(T, base64OrBuf, {
    toonGrad = null,
    ink = true,
    thresholdDeg = 28,
    normalizeHeightM = null,
    colorOverride = null,
    name = 'glb_prop',
    anchors = {},
  } = {}) {
    const ab = typeof base64OrBuf === 'string' ? b64ToArrayBuffer(base64OrBuf) : base64OrBuf
    const dv = new DataView(ab)
    const magic = dv.getUint32(0, true)
    const version = dv.getUint32(4, true)
    if (magic !== 0x46546C67 || version !== 2) {
      throw Error(`Invalid GLB header (magic=0x${magic.toString(16)}, version=${version})`)
    }
    const totalLen = dv.getUint32(8, true)
    let offset = 12
    let gltf = null
    let binBytes = null
    while (offset < totalLen && offset + 8 <= ab.byteLength) {
      const chunkLen = dv.getUint32(offset, true)
      const chunkType = dv.getUint32(offset + 4, true)
      offset += 8
      if (chunkType === 0x4E4F534A) { // JSON
        const txt = new TextDecoder('utf-8').decode(new Uint8Array(ab, offset, chunkLen))
        gltf = JSON.parse(txt)
      } else if (chunkType === 0x004E4942) { // BIN
        binBytes = new Uint8Array(ab, offset, chunkLen)
      }
      offset += chunkLen
    }
    if (!gltf || !binBytes) throw Error('GLB missing JSON or BIN chunk')

    const Core = root.OneSceneCore
    const grad = toonGrad || (Core ? Core.createToonGradientMap(T) : null)
    const group = new T.Group()
    group.name = name
    group.userData.propType = '3d_solid'
    group.userData.isGLB = true

    let triCount = 0
    let meshCount = 0

    function buildMesh(meshIdx) {
      const mg = new T.Group()
      const mDef = gltf.meshes[meshIdx]
      mg.name = mDef.name || `${name}_m${meshIdx}`
      for (const prim of (mDef.primitives || [])) {
        const geo = new T.BufferGeometry()
        const pos = readAccessor(gltf, binBytes, prim.attributes.POSITION)
        geo.setAttribute('position', new T.BufferAttribute(pos.array, 3))
        if (prim.attributes.NORMAL !== undefined) {
          const nrm = readAccessor(gltf, binBytes, prim.attributes.NORMAL)
          geo.setAttribute('normal', new T.BufferAttribute(nrm.array, 3))
        }
        if (prim.attributes.TEXCOORD_0 !== undefined) {
          const uv = readAccessor(gltf, binBytes, prim.attributes.TEXCOORD_0)
          geo.setAttribute('uv', new T.BufferAttribute(uv.array, 2))
        }
        if (prim.indices !== undefined) {
          const idx = readAccessor(gltf, binBytes, prim.indices)
          geo.setIndex(new T.BufferAttribute(idx.array, 1))
          triCount += Math.floor(idx.count / 3)
        } else {
          triCount += Math.floor(pos.count / 3)
        }
        if (prim.attributes.NORMAL === undefined) geo.computeVertexNormals()
        geo.computeBoundingSphere()

        let baseColor = colorOverride || '#c4ccd2'
        let emissive = null
        let doubleSided = false
        if (prim.material !== undefined && gltf.materials?.[prim.material]) {
          const matDef = gltf.materials[prim.material]
          if (!colorOverride) {
            const bcf = matDef.pbrMetallicRoughness?.baseColorFactor
            if (bcf && bcf.length >= 3) {
              baseColor = new T.Color(bcf[0], bcf[1], bcf[2])
            }
          }
          const ef = matDef.emissiveFactor
          if (ef && ef.length >= 3 && (ef[0] > 0 || ef[1] > 0 || ef[2] > 0)) {
            emissive = new T.Color(ef[0], ef[1], ef[2])
          }
          if (matDef.doubleSided) doubleSided = true
        }
        const matOpts = {
          color: baseColor,
          gradientMap: grad,
          side: doubleSided ? T.DoubleSide : T.FrontSide,
        }
        if (emissive) {
          matOpts.emissive = emissive
          matOpts.emissiveIntensity = 1.0
        }
        const mat = new T.MeshToonMaterial(matOpts)
        const mesh = new T.Mesh(geo, mat)
        mesh.castShadow = true
        mesh.receiveShadow = true
        mesh.userData.role = 'solid_3d_prop'
        if (ink && Core) Core.addInkOutline(T, mesh, {thresholdDeg})
        mg.add(mesh)
        meshCount++
      }
      return mg
    }

    function buildNode(nodeIdx) {
      const nd = gltf.nodes[nodeIdx]
      const holder = nd.mesh !== undefined ? buildMesh(nd.mesh) : new T.Group()
      if (nd.name) holder.name = nd.name
      if (nd.matrix) {
        const m = new T.Matrix4().fromArray(nd.matrix)
        m.decompose(holder.position, holder.quaternion, holder.scale)
      } else {
        if (nd.translation) holder.position.set(...nd.translation)
        if (nd.rotation) holder.quaternion.set(...nd.rotation)
        if (nd.scale) holder.scale.set(...nd.scale)
      }
      for (const ch of (nd.children || [])) holder.add(buildNode(ch))
      return holder
    }

    const sceneDef = gltf.scenes?.[gltf.scene ?? 0]
    if (sceneDef && sceneDef.nodes) {
      for (const ni of sceneDef.nodes) group.add(buildNode(ni))
    } else if (gltf.meshes) {
      for (let i = 0; i < gltf.meshes.length; i++) group.add(buildMesh(i))
    }

    function attachAnchors(targetRoot) {
      const anchorMap = {}
      for (const [ak, coords] of Object.entries(anchors || {})) {
        const m = new T.Object3D()
        m.name = `${name}_anchor_${ak}`
        m.position.set(coords[0], coords[1], coords[2])
        targetRoot.add(m)
        anchorMap[ak] = m
      }
      return anchorMap
    }

    if (normalizeHeightM) {
      const box = new T.Box3().setFromObject(group)
      const sz = new T.Vector3()
      const ctr = new T.Vector3()
      box.getSize(sz)
      box.getCenter(ctr)
      const sc = normalizeHeightM / Math.max(1e-4, sz.y)
      group.scale.setScalar(sc)
      // Wrap in pivot so bottom sits cleanly at y=0 and XZ centered
      const pivot = new T.Group()
      pivot.name = name
      pivot.userData.propType = '3d_solid'
      pivot.userData.isGLB = true
      group.position.set(-ctr.x * sc, -box.min.y * sc, -ctr.z * sc)
      pivot.add(group)
      const anchorMap = attachAnchors(pivot)
      return {group: pivot, triCount, meshCount, anchors: anchorMap}
    }
    const anchorMap = attachAnchors(group)
    return {group, triCount, meshCount, anchors: anchorMap}
  }

  root.OneSceneGLB = {parseGLB, b64ToArrayBuffer}
})(typeof window !== 'undefined' ? window : globalThis)
