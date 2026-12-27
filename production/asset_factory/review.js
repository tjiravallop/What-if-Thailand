async function load() {
  const rows = await (await fetch('/decisions.json')).json()
  const board = document.querySelector('#board')
  document.querySelector('#summary').textContent =
    'เลือกแล้ว ' + rows.filter(r => r.choice==='Approved').length + ' / ' + rows.length +
    ' · แตะภาพเพื่อขยาย · Regen พักในคิวเท่านั้น'
  board.replaceChildren()
  for(const item of rows) {
    const card = document.querySelector('#card').content.firstElementChild.cloneNode(true)
    const get = selector => card.querySelector(selector)
    get('h2').textContent = item.asset_id+' · '+item.method+' · v'+item.version+' / '+item.key.slice(0,8)
    get('.details').textContent = item.choice+' · '+item.state+' · '+item.description
    board.append(card)
    if(!['done','invalid'].includes(item.state)) {
      while(card.children.length>2) card.lastElementChild.remove()
      continue
    }
    const [im,ref] = card.querySelectorAll('img')
    const path = '/art/'+item.key+'/'
    for(const img of [im,ref]) {
      img.loading = 'lazy'
      img.onclick = () => window.open(img.src,'_blank','noopener')
    }
    im.src = path+'image.png'
    ref.src = path+'reference.png'
    get('select').onchange = e => im.src = path+e.target.value+'.png'
    get('.qc').textContent = [...item.qc.errors,...item.qc.warnings].join(' · ') || 'ผ่านการตรวจไฟล์'
    const [minutes,leakage] = card.querySelectorAll('input')
    minutes.value = item.minutes
    leakage.value = item.leakage
    for(const b of card.querySelectorAll('button')) {
      b.onclick = async () => {
        b.disabled = true
        try {
          const res = await fetch('/decide',{method:'POST',headers:{'X-F3':'review','Content-Type':'application/json'},
            body:JSON.stringify({key:item.key,action:b.textContent,minutes:minutes.value||0,leakage:leakage.value})})
          if(!res.ok) throw Error(await res.text())
          await load()
        } catch(e) {alert(e.message)} finally { b.disabled=false }
      }
    }
  }
}
load()
