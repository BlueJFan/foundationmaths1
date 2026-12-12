import {current} from './modules'
import {key,type Task} from './core'
import type {RecordState} from './progress'
export const sessionKey='revision-studio:exam:mcq:'+current.slug
export type Session={ids:string[];deadline:number;index:number;records:Record<string,RecordState>;crossedOut?:Record<string,string[]>;complete?:boolean;expired?:boolean}
export function restoreSession(pool:Task[]):Session|undefined{
  try{
    const parsed=JSON.parse(sessionStorage.getItem(sessionKey)??'null') as Session|null
    if(parsed?.ids.length&&parsed.ids.every(id=>pool.some(t=>key(t)===id)))return parsed
  }catch{return}
}
