// Z is a full pose paired with costume A. Coordinates refer to the original
// 1536 × 1024 artwork. The paths pass through the gaps between silhouettes.
const infectedArt=[
  'infected-01.png','infected-02.png','infected-03.png',
  'infected-04.png','infected-05.png','infected-06.png'
].map(src=>{const image=new Image();image.src=src;return image})

// Left/right limits of the silhouette, sole, portrait centre and portrait span.
const infectedBounds=[
  [11,277,1009,174,152,232],[258,573,1009,491,113,208],[532,907,1009,825,198,210],
  [862,1152,1009,1064,347,221],[1159,1528,1011,1403,125,211],
  [8,274,1009,193,133,207],[268,582,1012,491,117,202],[532,893,1012,784,180,246],
  [844,1229,1010,1138,137,215],[1173,1527,1011,1406,241,227],
  [3,271,1006,200,139,195],[250,572,1006,477,180,219],[512,888,1006,787,117,202],
  [853,1192,1005,1089,169,248],[1159,1511,1009,1418,140,218],
  [10,284,1016,195,102,214],[245,569,1016,475,153,219],[503,883,1014,799,121,209],
  [814,1190,1016,1095,165,220],[1121,1523,1016,1410,132,251],
  [5,241,1011,175,123,196],[233,598,1010,513,133,212],[505,915,1009,829,163,210],
  [852,1195,1010,1128,184,191],[1155,1534,1010,1392,151,270],
  [8,321,1016,233,117,217],[265,649,1018,547,162,237],[579,843,1018,758,457,200],
  [838,1166,1016,1069,232,222],[1137,1531,1018,1410,170,213]
]
const seams=[
  ['284 0V248H244V1024','592 0V171H558V517H517V1024','924 0V311H853V1024','1156 0V1024'],
  ['295 0V180H251V1024','615 0V310H590V419L575 447 540 508V806H528V1024',
   '912 0V290H882V828H822V1024','1240 0V258H1205V455H1163V1024'],
  ['293 0V204H243V1024','578 0V270H549V412H515V550L496 593V1024',
   '897 0V410L840 522V1024','1214 0V310H1156V1024'],
  ['295 0V207H250V725H230V1024','580 0V255H569V425L536 480V763H492V958L510 976V1024',
   '901 0V367H835V714H809V965L826 980V1024','1202 0V302H1176V461L1173 478V495H1133V762H1106V1024'],
  ['248 0V720H221V1024','610 0V190H560V400L569 419 584 438V513H544V823H492V1024',
   '927 0V237H873V705H839V1024','1210 0V314H1180V728H1146V1024'],
  ['340 0V227L260 494V570L284 599V785H246V1024','665 0V500H615V543H576V1024',
   '860 0V480L839 535 827 548V1024','1171 0V326H1162V495L1162 518 1150 541V550H1114V1024']
]
// Build each clip from the area right of its left seam and left of its right seam.
const poses=infectedBounds.map(([left,right,sole,fx,fy,span],index)=>{
  const group=Math.floor(index/5),slot=index%5
  const scale=Math.min(1,374/(right-left+1))
  const dx=cast[index].cx-(left+right)*scale/2,dy=1000-sole*scale
  const cuts=seams[group]
  return {group,scale,dx,dy,face:[dx+fx*scale,dy+fy*scale,span*scale],
    left:slot>0?new Path2D('M'+cuts[slot-1]+'H1536V0Z'):null,
    right:slot<4?new Path2D('M'+cuts[slot]+'H0V0Z'):null}
})
function infectedFace(person){return poses[Number(person.id)-1].face}
function drawInfected(c,person){
  const {group,dx,dy,scale,left,right}=poses[Number(person.id)-1]
  c.save()
  c.translate(dx,dy);c.scale(scale,scale)
  if(left)c.clip(left)
  if(right)c.clip(right)
  c.drawImage(infectedArt[group],0,0)
  c.restore()
}
