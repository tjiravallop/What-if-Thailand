// Build a single offline page. No dependencies beyond Node.js.
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=file=>readFileSync(file,'utf8')
let page=read('index.html').replace('<script src="cast.js"></script>',()=>'<script>'+read('cast.js')+'</script>')
for(const [path,mime] of [['lineup-a.png','image/png'],['heads-b.png','image/png'],['lineup-02-a.png','image/png'],['heads-02-b.png','image/png'],['../f3_v3/art/Thai.ttf','font/ttf']]){
 const data=readFileSync(path).toString('base64')
 page=page.replace(path,()=> 'data:'+mime+';base64,'+data)
}
const license=read('../f3_v3/art/Noto_font_license.txt')
page=page.replace('</html>',()=>'<details style="max-width:94%;margin:auto;color:#ddd"><summary>Font license · Noto Sans Thai</summary><pre style="white-space:pre-wrap">'+license.replaceAll('&','&amp;').replaceAll('<','&lt;')+'</pre></details></html>')
mkdirSync('output',{recursive:true})
writeFileSync('output/F3_Cast_20.html',page)
