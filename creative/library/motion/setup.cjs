const {createCanvas}=require('@napi-rs/canvas')
global.document={createElement:()=>createCanvas(1,1)}
const T=require('../../../.agents/skills/wit-production/scripts/vendor/three.min.js')
require('../../../.agents/skills/wit-stage-onescene/engine/toon_3d_core.js')
require('../../p3g/motion/probe.cjs')
require('./adapter.js')
module.exports={T,createCanvas}
global.F3Hands=require('../../pose_rig/p9/hands/hands.js')
