import type {Answer,Review} from './core'
import type {Pad} from './Scratchpad'
export type RecordState={answer?:Answer; submitted?:boolean; correct?:boolean; pad?:Pad; review?:Review; rated?:boolean; attempts?:number}
export type Progress={version:1;parts:Record<string,RecordState>;keywords:Record<string,boolean>}
export const storageKey='revision-studio:local:1'
export const empty:Progress={version:1,parts:{},keywords:{}}
const strings=(items:unknown)=>Array.isArray(items)&&items.every(x=>typeof x==='string')
export function parseProgress(text:string):Progress {
  const data:Progress=JSON.parse(text)
  const record=(x:unknown)=>!!x&&typeof x==='object'&&!Array.isArray(x)
  function check(value:unknown){if(!value)throw Error('Invalid Revision Studio backup')}
  check(data.version===1 && record(data.parts)&&record(data.keywords))
  check(Object.values(data.keywords).every(x=>typeof x==='boolean'))
  for(const state of Object.values(data.parts)){
    check(record(state))
    const {answer:a,review:r,pad}=state
    for(const flag of [state.submitted,state.correct,state.rated])check(flag===undefined||typeof flag==='boolean')
    if(a!==undefined){
      check(record(a))
      if(a.text!==undefined)check(typeof a.text==='string')
      for(const items of [a.ids,a.cells])if(items!==undefined)check(strings(items))
      if(a.edges!==undefined)check(Array.isArray(a.edges)&&a.edges.every(e=>strings([e.from,e.to,e.label??''])))
      if(a.pairs!==undefined)check(Array.isArray(a.pairs)&&a.pairs.every(p=>strings(p)&&p.length===2))
    }
    if(r!==undefined)check([r.ease,r.repetitions,r.days,r.due,r.grade].every(Number.isFinite)&&r.grade>=0&&r.grade<=5&&r.ease>=1.3)
    if(pad!==undefined)check(typeof pad.note==='string'&&Array.isArray(pad.strokes)&&pad.strokes.every(s=>
      ['Pen','Eraser','Highlighter'].includes(s.tool)&&s.points.length&&s.points.every(p=>p.length===2&&p.every(Number.isFinite))))
  }
  return data
}
export function loadProgress(){
  const text=localStorage.getItem(storageKey)
  return text?parseProgress(text):empty
}
export function backup(data:Progress){
  const url=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  const link=document.createElement('a')
  link.href=url
  link.download='revision-studio-backup.json'
  link.click()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
}
