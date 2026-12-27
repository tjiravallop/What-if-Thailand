// Pluggable 3D Thai Convenience Store Pack (starter kit for future 24 MART episodes).
(function (root) {
  function createMartShelfBay3D(T, toonGrad, {w = 1.8, h = 1.75, d = 0.56, levels = 4, color = '#d8dee2'} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'mart_shelf_bay_3d'
    group.userData.propType = '3d_solid'
    const back = C.makeBox(T, toonGrad, w, h, 0.06, {color})
    back.position.set(0, h * 0.5, -d * 0.5 + 0.03); group.add(back)
    for (let i = 0; i < levels; i++) {
      const y = 0.22 + (i / (levels - 1)) * (h - 0.36)
      const deck = C.makeBox(T, toonGrad, w, 0.05, d, {color})
      deck.position.set(0, y, 0); group.add(deck)
      const lip = C.makeBox(T, toonGrad, w, 0.04, 0.02, {color: '#e53935'}, false)
      lip.position.set(0, y + 0.02, d * 0.5); group.add(lip)
    }
    C.enableShadow(group, true, true)
    return {group}
  }
  function createMartCooler3D(T, toonGrad, {w = 2.4, h = 2.2, d = 0.78} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'mart_cooler_3d'
    group.userData.propType = '3d_solid'
    const box = C.makeBox(T, toonGrad, w, h, d, {color: '#e4ecf0'})
    box.position.y = h * 0.5; group.add(box)
    const glass = C.makeBox(T, toonGrad, w - 0.16, h - 0.32, 0.04, {color: '#bfe8f5', transparent: true, opacity: 0.42})
    glass.position.set(0, h * 0.48, d * 0.5 + 0.01); group.add(glass)
    C.enableShadow(group, true, true)
    return {group}
  }
  root.OneScenePackThaiMart = {createMartShelfBay3D, createMartCooler3D}
})(typeof window !== 'undefined' ? window : globalThis)
