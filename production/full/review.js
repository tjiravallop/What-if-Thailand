;(()=>{
  const {manifest,board}=project
  window.files=project.files
  const $=id=>document.getElementById(id)
  const buttons=[...document.querySelectorAll('.ticks button')]
  const flags=['','✓','✎','!']
  const nav=document.querySelector('nav')
  let reviews=board.map(({id,revision})=>({id,revision,decision:0,notes:[]}))
  let pos=0,frame=0,pin=null,playing=false,busy=true,chain=Promise.resolve()
  const status=text=>$('status').textContent=text
  const track=project.track?new Audio(project.track):null
  let compare=false,run=0
  const version=()=>compare?'R01':project.revision
  const timecode=()=> (board[pos].start+frame)/24
  const layers={}
  const layerReady=Promise.all(Object.entries(project.overlays||{}).map(([key,url])=>{
    const layer=new Image()
    layers[key]=layer
    layer.src=url
    return layer.decode()
  }))
  if(track){
    $('cc').checked=true
    const toggles=document.createElement('div')
    toggles.className='line'
    toggles.style.marginTop='10px'
    toggles.innerHTML='<label><input type="checkbox" id="sound" checked> เสียง</label>'+
      '<label><input type="checkbox" id="continuous" checked> เล่นต่อเนื่อง</label>'+
      '<button id="compare">เทียบ R01</button>'
    $('rate').parentElement.after(toggles)
    $('sound').onchange=()=>{track.muted=compare||!$('sound').checked}
    $('rate').onchange=()=>{track.playbackRate=parseFloat($('rate').value)}
    $('compare').onclick=()=>{
      pause()
      compare=!compare
      $('compare').textContent=compare?'กลับ R02':'เทียบ R01'
      $('compare').setAttribute('aria-pressed',compare)
      $('sound').disabled=compare
      $('sound').onchange()
      describe()
      seek(frame)
    }
    status('ภาพตาม R01 • เพิ่มเสียงและตั้งเวลาซับใน R02')
  }
  const drafts=board.map(()=>({}))
  const current=()=>manifest.shots[pos]
  const button=(text,fn)=>{
    const b=document.createElement('button')
    b.textContent=text;b.onclick=fn
    return b
  }
  board.forEach((s,i)=>{
    const b=button('',()=>choose(i))
    b.innerHTML='<span class="num"></span><b></b><i></i>'
    b.querySelector('span').textContent=s.id
    b.querySelector('b').textContent=s.title
    b.title=s.title
    nav.append(b)
  })
  const shots=document.createElement('div')
  shots.className='line'
  shots.append(button('‹ ช็อตก่อน',()=>choose(pos-1)),button('ช็อตถัดไป ›',()=>choose(pos+1)))
  $('rate').parentElement.after(shots)
  function refresh(){
    reviews.forEach((r,i)=>{
      nav.children[i].setAttribute('aria-pressed',i===pos)
      nav.children[i].querySelector('i').textContent=flags[r.decision]
    })
    $('count').textContent=reviews.filter(r=>r.decision).length+' / '+board.length
    const r=reviews[pos]
    buttons.forEach((b,i)=>b.setAttribute('aria-pressed',r.decision===i+1))
    $('mark').textContent=r.decision?flags[r.decision]:'รอตรวจ'
    $('notes').replaceChildren()
    r.notes.forEach((n,i)=>{
      const row=document.createElement('div')
      row.className='line'
      const b=button((n.view?n.view+' ':'')+'#'+n.frame+(n.pin?' ◉ ':' ')+n.text,()=>{pause();seek(n.frame);mark(n.pin)})
      b.style.flex='1'
      row.append(b,button('ลบ',()=>{r.notes.splice(i,1);refresh()}))
      $('notes').append(row)
    })
  }
  function mark(p){
    pin=p
    $('pin').style.display=p?'block':'none'
    if(p)Object.assign($('pin').style,{left:p.x*100+'%',top:p.y*100+'%'})
  }
  function seek(f){
    if(busy)return
    const s=current()
    frame=Math.max(0,Math.min(s.duration_frames-1,Math.round(f)))
    if(s.producer==='f3_rig')window.renderShotFrame(frame,true)
    else renderFrame(frame,s.duration_frames,s.params)
    mark(null)
    $('scrub').value=frame
    $('clock').textContent='#'+frame+' / '+(s.duration_frames-1)+'　'+((board[pos].start+frame)/24).toFixed(2)+' s'
    const sub=(compare?project.previous:manifest.subtitles)[pos]
    $('caption').textContent=sub.text
    const showText=$('cc').checked&&frame>=sub.offset_frames&&frame<sub.offset_frames+sub.duration_frames
    $('caption').hidden=!showText
    if(project.overlays&&!compare){
      $('caption').classList.add('accessible')
      const layer=layers[showText?board[pos].id:'blank']
      stageCanvas.getContext('2d').drawImage(layer,0,0)
    }else $('caption').classList.remove('accessible')
  }
  function pause(){
    run++;playing=false;track?.pause();$('play').textContent='▶ เล่น'
  }
  function describe(){
    const b=board[pos]
    $('meta').textContent=b.id+'　/　'+b.resolved+'　·　'+version()+'　·　DRAFT'
    $('warn').textContent=[...b.warnings,compare?'กำลังดู R01 แบบเงียบ • ความเห็นจะบันทึกใน R02 พร้อมระบุรุ่นอ้างอิง':''].join(' ')
  }
  async function show(i,advance=false){
    busy=true
    await Promise.all([window.SHOT_READY,layerReady])
    drafts[pos]={text:$('note').value,pin,frame}
    pos=i
    const b=board[i],s=current(),p=s.params
    if(s.producer==='f3_rig'){
      for(const k of ['far','mid','near','image','extra','pole']){
        if(p.scene[k])p.scene[k+'_url']=window.files[p.scene[k]]
      }
      await window.initShot({...s,width:1080,height:1920,fps:24})
    }else await initCustomShot(p)
    describe()
    $('line').textContent=$('caption').textContent=b.line
    $('title').textContent=b.title
    $('info').textContent=b.camera.kind+'　/　'+b.sound

    $('scrub').max=s.duration_frames-1
    $('note').value=drafts[i].text||''
    refresh();busy=false
    seek(!advance&&drafts[i].text?drafts[i].frame:0)
    if(drafts[i].text)mark(drafts[i].pin)
  }
  function choose(i){
    if(i<0||i>=board.length)return
    pause();busy=true
    chain=chain.then(()=>show(i)).catch(e=>{status('เปิดภาพไม่ได้ '+e.message);throw e})
    return chain
  }
  $('stage').onclick=e=>{
    pause()
    const r=$('stage').getBoundingClientRect()
    mark({x:(e.clientX-r.left)/r.width,y:(e.clientY-r.top)/r.height})
    $('note').focus({preventScroll:true})
  }
  $('note').onfocus=pause
  $('clear').onclick=()=>mark(null)
  $('add').onclick=()=>{
    const text=$('note').value.trim()
    pause()
    if(!text)return status('พิมพ์คอมเมนต์ก่อนบันทึก')
    reviews[pos].notes.push({frame,pin,text,view:version()})
    $('note').value=''
    refresh();status('บันทึกในหน้านี้แล้ว • ส่งออก JSON ก่อนปิด')
  }
  buttons.forEach((b,i)=>b.onclick=()=>{
    const r=reviews[pos];r.decision=r.decision===i+1?0:i+1;refresh()
  })
  $('all').onclick=()=>{reviews.forEach(r=>{if(!r.decision)r.decision=1});refresh();status('ให้ผ่านเฉพาะช็อตที่ยังรอตรวจ')}
  $('play').onclick=async()=>{
    if(playing)return pause()
    if(busy)return
    if(frame===current().duration_frames-1)seek(0)
    playing=true;$('play').textContent='Ⅱ หยุด'
    const token=++run
    async function start(){
      if(!track)return
      track.playbackRate=parseFloat($('rate').value)
      track.currentTime=timecode()
      track.muted=compare||!$('sound').checked
      try{await track.play()}
      catch(err){
        if(run===token){pause();status('เล่นเสียงไม่ได้ • '+err.message)}
      }
    }
    await start()
    let t=performance.now(),f=frame
    async function tick(now){
      if(!playing||run!==token)return
      f=track?track.currentTime*24-board[pos].start:f+(now-t)*.024*parseFloat($('rate').value)
      t=now
      if(f>=current().duration_frames||track?.ended){
        track?.pause()
        if(track&&$('continuous').checked){
          if(pos===board.length-1){seek(current().duration_frames-1);pause();return}
          chain=chain.then(()=>show(pos+1,true))
          await chain
          if(!playing||run!==token)return
        }else seek(0)
        f=0
        await start()
      }
      if(frame!==Math.floor(f))seek(Math.floor(f))
      requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  }
  $('cc').onchange=()=>seek(frame)
  $('scrub').oninput=e=>{pause();seek(+e.target.value)}
  $('prev').onclick=()=>{pause();seek(frame-1)}
  $('next').onclick=()=>{pause();seek(frame+1)}
  document.onkeydown=e=>{
    if(['TEXTAREA','INPUT','SELECT'].includes(e.target.tagName))return
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault();$(e.key==='ArrowLeft'?'prev':'next').click()
    }
  }
  const output=()=>JSON.stringify({project:manifest.episode_id,revision:project.revision,
    decisions:['รอตรวจ',...buttons.map(b=>b.textContent)],fps:24,shots:reviews},null,2)
  $('save').onclick=()=>{
    const a=document.createElement('a')
    a.href=URL.createObjectURL(new Blob([output()],{type:'application/json'}))
    a.download=manifest.episode_id+'-'+project.revision+'-notes.json'
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
  }
  $('copy').onclick=async()=>{
    try{await navigator.clipboard.writeText(output());status('คัดลอกแล้ว')}
    catch{
      const el=document.createElement('textarea')
      el.value=output();$('output').append(el);el.select()
      if(document.execCommand('copy')){el.remove();status('คัดลอกแล้ว')}
      else status('เลือกและคัดลอก JSON ด้านล่าง')
    }
  }
  function restore(data){
    const valid=v=>Number.isFinite(v)&&v>=0&&v<=1
    if(data.project!==manifest.episode_id||data.revision!==project.revision||
      !Array.isArray(data.shots)||data.shots.length!==board.length||
      data.shots.some((r,i)=>r.id!==board[i].id||r.revision!==board[i].revision||
        ![0,1,2,3].includes(r.decision)||!Array.isArray(r.notes)||
        r.notes.some(n=>typeof n.text!=='string'||!Number.isInteger(n.frame)||n.frame<0||
          n.frame>=manifest.shots[i].duration_frames||(n.pin!==null&&(!valid(n.pin.x)||!valid(n.pin.y)))))){
      throw Error('ข้อมูลหรือรุ่นช็อตไม่ตรงกัน')
    }
    reviews=data.shots;refresh();status('นำเข้าคอมเมนต์แล้ว')
  }
  $('load').onclick=()=>$('file').click()
  $('file').onchange=async e=>{
    try{restore(JSON.parse(await e.target.files[0].text()))}
    catch(err){status('นำเข้าไม่ได้ • '+err.message)}
    e.target.value=''
  }
  window.studio={choose,seek,restore,output,track}
  window.ready=choose(0)
})()
