import {current} from './modules'
import {key,type Task} from './core'
import type {RecordState} from './progress'
export const sessionKey='revision-studio:exam:mcq:'+current.slug
export type Session={ids:string[];deadline:number;index:number;records:Record<string,RecordState>;crossedOut?:Record<string,string[]>;complete?:boolean;expired?:boolean}
export function readStoredSession():Session|undefined{
  try{
    const parsed:unknown=JSON.parse(sessionStorage.getItem(sessionKey)??'null')
    if(!parsed||typeof parsed!=='object'||Array.isArray(parsed))return
    const value=parsed as Partial<Session>
    if(!Array.isArray(value.ids)||!value.ids.length||!value.ids.every(id=>typeof id==='string'))return
    if(!Number.isFinite(value.deadline)||!Number.isInteger(value.index)||!value.records||typeof value.records!=='object')return
    return value as Session
  }catch{return}
}
export function restoreSession(pool:Task[]):Session|undefined{
  const parsed=readStoredSession()
  if(parsed?.ids.every(id=>pool.some(t=>key(t)===id)))return parsed
}
