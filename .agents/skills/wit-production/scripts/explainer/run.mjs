// Keep r170 in its own browser. No audio providers or automatic gallery downloads.
import {pathToFileURL} from 'node:url'
import {join} from 'node:path'
import {writeFileSync} from 'node:fs'
const [engine,out,request]=process.argv.slice(2)
const job=JSON.parse(request)
const load=file=>import(pathToFileURL(join(engine,'core/render',file+'.mjs')))
const {launchHeadlessBrowser,findChromeExecutable}=await load('browser')
const {runReadcheck}=await load('readcheck')
const {renderExplainer}=await load('render-video')
process.env.EXPLAINER_READY_TIMEOUT_MS ??= '60000'
const {chromium}=await import(pathToFileURL(join(engine,'node_modules/playwright-core/index.mjs')))
const browser=process.env.WIT_GPU==='1' ? await launchHeadlessBrowser() : await chromium.launch({
  executablePath:findChromeExecutable() || undefined,
  args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage']
})
const errors=[]
const local={
  async newContext(opts){
    const ctx=await browser.newContext({...opts,serviceWorkers:'block'})
    await ctx.route('**/*',route=>{
      const url=new URL(route.request().url())
      if(url.protocol==='http:' && url.hostname==='127.0.0.1')return route.continue()
      errors.push('Blocked external asset: '+url.origin)
      return route.abort()
    })
    ctx.on('page',p=>p.on('pageerror',error=>{console.error(error.message); errors.push(error.message)}))
    await ctx.addInitScript(data=>{window.WIT_CUE=data},job.cue||null)
    return ctx
  }
}
try {
  const {target,aspect,frames,fps,scale}=job
  const qa=await runReadcheck({target,aspects:[aspect],browserInstance:local,
    samples:frames || 8})
  const res=qa.aspects[aspect]
  writeFileSync(join(out,'readcheck.json'),JSON.stringify(qa,null,2))
  console.log(aspect,res.duration,'seconds',res.issues.length,'issues')
  if(!qa.passed||errors.length)throw Error([...res.issues,...errors].slice(0,8).join('\n'))
  if(frames && Math.round(res.duration*fps)!==frames)
    throw Error('Scene duration must match the shot. Adjust scene timing before review.')
  if(job.action==='preview'){
    await renderExplainer({target,aspect,fps,scale,browserInstance:local,
      duration:frames ? frames/fps : res.duration,outMp4:join(out,'video.mp4')})
    if(errors.length)throw Error(errors[0])
  }
} finally {await browser.close()}
