import {readFileSync} from 'node:fs'
const read=file=>readFileSync(new URL(file,import.meta.url))
const settings=JSON.parse(read('adjustments.json'))
export function extraFaces(id){
  return {image:'data:image/png;base64,'+read(id+'.png').toString('base64'),...settings[id]}
}
