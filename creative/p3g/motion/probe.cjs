const {createCanvas,Image,Path2D}=require('@napi-rs/canvas')
const dir=process.env.F3||require('path').resolve(__dirname,'../../pose_rig/output')
Object.assign(global,{Image,Path2D})
Object.assign(global,{Image,Path2D,F3Rig:require(dir+'/f3-rig.js'),F3Wardrobe:require(dir+'/f3-wardrobe.js')})
require(dir+'/f3-scenes.js')
const c=createCanvas(640,360),g=c.getContext('2d'),fs=require('fs')
const blue=F3Wardrobe.outfits.find(x=>x.id==='27')
blue.shirt='#51baff'
module.exports={c,g,fs}
