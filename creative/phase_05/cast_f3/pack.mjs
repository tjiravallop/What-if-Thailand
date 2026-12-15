// Bundle the source page, its local atlases, platform and licensed font.
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=file=>readFileSync(file,'utf8')
let page=read('index.html')
 .replace(/<script src="([\w-]+\.js)"><\/script>/g,(_,path)=>'<script>'+read(path)+'</script>')
 .replace(/([\w./-]+\.(?:png|ttf))(?=['")])/g,(_,path)=>{
   const mime=path.endsWith('.png')?'image/png':'font/ttf'
   return 'data:'+mime+';base64,'+readFileSync(path).toString('base64')
 })
const license=read('../f3_v3/art/Noto_font_license.txt')
page=page.replace('</html>',()=>'<details style="max-width:94%;margin:auto;color:#ddd"><summary>Font license · Noto Sans Thai</summary><pre style="white-space:pre-wrap">'+license.replaceAll('&','&amp;').replaceAll('<','&lt;')+'</pre></details></html>')
mkdirSync('output',{recursive:true})
writeFileSync('output/F3_Cast_60.html',page)
