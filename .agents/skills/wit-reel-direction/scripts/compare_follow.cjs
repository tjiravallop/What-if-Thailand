// Compare projected standing heights with the project's actual planners.
const path = require('node:path')
const fs = require('node:fs')
const assert = require('node:assert/strict')
const base = path.resolve(process.argv[2] || '.agents/skills/wit-production/scripts')
function planner(file) {
  const source = path.join(base, file)
  if (!fs.existsSync(source)) {
    throw Error('Missing ' + source + '. Check the engine checkout and planner API first.')
  }
  return require(source)
}
const Camera = planner('camera_motion.js')
const World = planner('world_motion.js')
const frames = 49
const run = World.compile({frames, actors: [
  {id:'runner', motion:'run', strideM:2, at:[0,0,0], waypoints:[{f:48,at:[0,0,-4]}]}
]})
const read = f => run(f).map(actor => ({...actor, height:1.65}))
const follow = Camera.compile({frames, camera: {
  preset:'tracking', target:'runner', framing:'full', side:'center', shake:'steady'
}}, read)
const first = follow(0).key
const rows = []
const last = {}
// Reference planner 8003111: full framing, level camera, eye at 91% of height.
const eyeMin = 580, eyeMax = 720
const bounds = Camera.safe
assert(bounds, 'Check the planner safety API')
const outside = {fixed:0, partial:0, tracking:0}
for (let f=0; f<frames; f++) {
  const actor = read(f)[0]
  const now = follow(f).key
  for (const [mode,alpha] of [['fixed',0],['partial',.25],['tracking',1]]) {
    const lerp = k => first[k].map((a,j) => a + alpha*(now[k][j]-a))
    const key = {...now, eye:lerp('eye'), target:lerp('target')}
    const point = (k,y) => Camera.project(k, [actor.at[0], y, actor.at[2]])
    const eye = actor.height * .91
    const rawEye = point(key,eye)[1]
    const foot = point(key,0)[1]
    const height = foot - point(key,actor.height)[1]
    if (rawEye < eyeMin || rawEye > eyeMax) outside[mode]++
    // Reframe vertically without changing yaw or the projected height.
    // It is a second, moving camera demonstration, NOT a fixed-camera key.
    const wanted = 590 + 110 * (1-alpha) * f/(frames-1)
    const shift = (wanted-rawEye) * actor.height/height
    const lift = v => [v[0],v[1]+shift,v[2]]
    const framed = {...key, eye:lift(key.eye), target:lift(key.target)}
    const [x,y] = point(framed,eye)
    const footY = point(framed,0)[1]
    const focal = 960/Math.tan(key.fovY*Math.PI/360)
    assert(Math.abs(height-focal*actor.height/(key.eye[2]-actor.at[2])) < 1e-6)
    assert(Math.abs(footY-point(framed,actor.height)[1]-height) < 1e-6)
    assert(framed.eye[1] > 0 && footY <= 1860 && Math.abs(y-wanted)<1e-6)
    assert(y >= eyeMin && y <= eyeMax && y-.10*height >= bounds.top && y+.11*height <= bounds.bottom)
    assert(x-.085*height >= bounds.left && x+.085*height <= bounds.right)
    if (f) assert(mode==='tracking' ? Math.abs(height-last[mode])<1e-6 : height<last[mode])
    last[mode] = height
    rows.push({mode, f, z:actor.at[2], cameraZ:+key.eye[2].toFixed(3),
      heightPx:Math.round(height), rawFoot:Math.round(foot), rawEye:Math.round(rawEye),
      framedEye:Math.round(y), framedFoot:Math.round(footY)})
  }
}
console.log('Original samples outside eye range (of 49 per mode)',outside)
console.table(rows.filter(row => row.f%24 === 0))
const [fixed,partial,tracking] = rows.slice(-3)
assert.equal(tracking.heightPx,rows[2].heightPx,'Expected constant tracking scale')
assert(fixed.heightPx < partial.heightPx && partial.heightPx < tracking.heightPx)
