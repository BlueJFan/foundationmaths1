import {current} from './modules'
import type {Answer,Review} from './core'
export type RecordState={answer?:Answer; submitted?:boolean; correct?:boolean; review?:Review; rated?:boolean; attempts?:number}
export type Progress={module?:string;version:1;mcq:true;parts:Record<string,RecordState>;keywords:Record<string,boolean>}
const legacyKey='revision-studio:local:1'
export const storageKey=legacyKey+':mcq:'+current.slug
export const empty:Progress={module:current.code,version:1,mcq:true,parts:{},keywords:{}}
const strings=(items:unknown)=>Array.isArray(items)&&items.every(x=>typeof x==='string')
export function parseProgress(text:string):Progress {
  const data:Progress=JSON.parse(text)
  const record=(x:unknown)=>!!x&&typeof x==='object'&&!Array.isArray(x)
  function check(value:unknown){if(!value)throw Error('Invalid Revision Studio backup')}
  check((data.module??'4CCS1FC1')===current.code)
  check(data.mcq===undefined||data.mcq===true)
  check(data.version===1 && record(data.parts)&&record(data.keywords))
  check(Object.values(data.keywords).every(x=>typeof x==='boolean'))
  for(const state of Object.values(data.parts)){
    check(record(state))
    const {answer:a,review:r}=state
    for(const flag of [state.submitted,state.correct,state.rated])check(flag===undefined||typeof flag==='boolean')
    check(!state.rated||!!r)
    check(state.attempts===undefined||Number.isSafeInteger(state.attempts))
    if(a!==undefined){
      check(record(a))
      if(a.ids!==undefined)check(strings(a.ids))
    }
    if(r!==undefined)check([r.ease,r.repetitions,r.days,r.due,r.grade].every(Number.isFinite)&&r.grade>=0&&r.grade<=5&&r.ease>=1.3)
  }
  // Only retain supported fields when loading earlier browser data.
  const legacy=!Object.hasOwn(data,"mcq")
  data.parts=Object.fromEntries(Object.entries(data.parts).map(([id,state])=>{
    const {answer,submitted,correct,review,rated,attempts}=state
    if(legacy)return [id,{review,attempts}]
    return [id,{answer,submitted,correct,review,rated,attempts}]
  }))
  return {...data,module:current.code,mcq:true}
}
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
