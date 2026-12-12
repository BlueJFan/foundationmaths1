import type {Answer,Confidence,Review} from './core'

export type AttemptRecord={at:number;correct:boolean;confidence?:Confidence;answer?:Answer}
export type RecordState={answer?:Answer;submitted?:boolean;correct?:boolean;review?:Review;rated?:boolean;attempts?:number;flagged?:boolean;confidence?:Confidence;history?:AttemptRecord[]}
export type Progress={module?:string;version:1;mcq:true;parts:Record<string,RecordState>;keywords:Record<string,boolean>}
export const emptyProgress=(module:string):Progress=>({module,version:1,mcq:true,parts:{},keywords:{}})
const strings=(items:unknown)=>Array.isArray(items)&&items.every(x=>typeof x==='string')
const record=(value:unknown):value is Record<string,unknown>=>!!value&&typeof value==='object'&&!Array.isArray(value)
function check(value:unknown):asserts value{if(!value)throw Error('Invalid Revision Studio backup')}

export function parseProgressForModule(text:string,module:string):Progress {
  const raw:unknown=JSON.parse(text)
  check(record(raw))
  const data=raw as unknown as Progress
  check((data.module??module)===module)
  check(data.mcq===undefined||data.mcq===true)
  check(data.version===1&&record(data.parts)&&record(data.keywords))
  check(Object.values(data.keywords).every(x=>typeof x==='boolean'))
  for(const value of Object.values(data.parts)){
    check(record(value))
    const state=value as unknown as RecordState
    const {answer:a,review:r}=state
    for(const flag of [state.submitted,state.correct,state.rated,state.flagged])check(flag===undefined||typeof flag==='boolean')
    check(!state.rated||!!r)
    check(state.attempts===undefined||(Number.isSafeInteger(state.attempts)&&state.attempts>=0))
    check(state.confidence===undefined||['guessed','unsure','certain'].includes(state.confidence))
    check(state.history===undefined||(Array.isArray(state.history)&&state.history.length<=100&&state.history.every(item=>
      record(item)&&Number.isFinite(item.at)&&typeof item.correct==='boolean'&&
      (item.confidence===undefined||['guessed','unsure','certain'].includes(item.confidence))&&
      (item.answer===undefined||(record(item.answer)&&(item.answer.ids===undefined||strings(item.answer.ids)))))))
    if(a!==undefined){
      check(record(a))
      if(a.ids!==undefined)check(strings(a.ids))
    }
    if(r!==undefined)check(record(r)&&[r.ease,r.repetitions,r.days,r.due,r.grade].every(Number.isFinite)&&
      Number(r.grade)>=0&&Number(r.grade)<=5&&Number(r.ease)>=1.3)
  }
  const legacy=!Object.hasOwn(data,'mcq')
  data.parts=Object.fromEntries(Object.entries(data.parts).map(([id,value])=>{
    const state=value as RecordState
    const {answer,submitted,correct,review,rated,attempts,flagged,confidence,history}=state
    if(legacy)return [id,{review,attempts,flagged,confidence,history}]
    return [id,{answer,submitted,correct,review,rated,attempts,flagged,confidence,history}]
  }))
  return {...data,module,mcq:true}
}

export interface StorageLike{getItem:(key:string)=>string|null;setItem:(key:string,value:string)=>void}
export function importProgressBackup(text:string,module:string,key:string,storage:StorageLike,commit=false):Progress{
  const data=parseProgressForModule(text,module)
  if(commit)storage.setItem(key,JSON.stringify(data))
  return data
}
