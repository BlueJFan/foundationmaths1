import {current} from './modules'
import {emptyProgress,parseProgressForModule,importProgressBackup} from './progressData'
import type {Progress} from './progressData'
export type {AttemptRecord,RecordState,Progress} from './progressData'
const legacyKey='revision-studio:local:1'
export const storageKey=legacyKey+':mcq:'+current.slug
export const empty=emptyProgress(current.code)
export function parseProgress(text:string){return parseProgressForModule(text,current.code)}
export function importBackup(text:string,commit=false){return importProgressBackup(text,current.code,storageKey,localStorage,commit)}
export function loadProgress(){
  const text=localStorage.getItem(storageKey)??(current.slug==='4ccs1fc1'?localStorage.getItem(legacyKey+':mcq')??localStorage.getItem(legacyKey):null)
  return text?parseProgress(text):empty
}
export function backup(data:Progress){
  const url=URL.createObjectURL(new Blob([JSON.stringify({...data,module:current.code})],{type:'application/json'}))
  const link=document.createElement('a')
  link.href=url
  const now=new Date()
  const date=[now.getFullYear(),String(now.getMonth()+1).padStart(2,'0'),String(now.getDate()).padStart(2,'0')].join('-')
  link.download='revision-studio-backup-'+date+'.json'
  link.click()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
}
