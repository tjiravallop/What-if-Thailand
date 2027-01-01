const assert=require('node:assert/strict')
require('./readcheck.js')
const {inspect,transform,collect}=WitReadcheck
const text={text:'อ่อนนุช',alpha:1,x0:100,x1:200,y0:100,y1:120}
const hit={...text,x0:170,x1:260,label:'thumb'}
const check=(texts,objects=[])=>inspect(texts,objects,540,960).issues.map(x=>x[0])
assert.deepEqual(check([text],[hit]),['obstacle'])
assert.deepEqual(check([text],[{...hit,x0:175}]),[])
assert.deepEqual(check([text],[{...hit,avoid:false}]),[])
assert.deepEqual(check([text,{...text,x0:151,x1:251}]),['collision'])
assert.deepEqual(check([text,{...text,alpha:.3}]),[])
assert.deepEqual(check([{...text,x0:1}]),['edge'])
assert.deepEqual(check([{...text,x0:-200,x1:-100}]),[])
const rotate={a:0,b:1,c:-1,d:0,e:300,f:0}
assert.deepEqual(transform(rotate,text),{x0:180,x1:200,y0:100,y1:200})
const recorder=collect()
recorder.thumb(rotate)
assert.ok(recorder.obstacles.length)
console.log('PASS Canvas readcheck thresholds, rotation and visibility')
