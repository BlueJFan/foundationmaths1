import type { Drawing, Lesson, Part, ResponseSpec, Scope, SourceRef } from './types/lesson'

export type Task = { lesson: Lesson; activity: Lesson['activities'][number]; part: Part }
export type Edge = Drawing['edges'][number]
export type Answer = { ids?: string[] }
export type Review = { ease: number; repetitions: number; days: number; due: number; grade: number }
export type Confidence = 'guessed' | 'unsure' | 'certain'
export function toggleCrossedOut(crossedOut:string[],answer:Answer,id:string){
  const adding=!crossedOut.includes(id)
  return {crossedOut:adding?[...crossedOut,id]:crossedOut.filter(value=>value!==id),
    answer:adding?{...answer,ids:(answer.ids??[]).filter(value=>value!==id)}:answer}
}
export function schedule(previous: Review | undefined, grade: number, now = Date.now(), confidence?: Confidence): Review {
  // A correct lucky guess should return quickly for a second, deliberate recall.
  if(confidence==='guessed'&&grade>=3)grade=2
  const {ease=2.5, repetitions=0, days=0} = previous ?? {}
  // Four initial learning intervals, followed by SM-2 ease scaling.
  const interval = grade<3 ? 0 : !repetitions ? [1,3,7][grade-3] :
    Math.max(days+1, Math.round(days*(grade===3?1.2:grade===4?ease:ease*1.3)))
  const due = new Date(now)
  if(interval)due.setDate(due.getDate()+interval)
  else due.setTime(now+600000)
  return {ease: Math.max(1.3, ease + 0.1 - (5-grade)*(0.08+(5-grade)*0.02)),
    repetitions: grade < 3 ? 0 : repetitions+1, days: interval, due: due.getTime(), grade}
}
export const tasks = (lesson: Lesson) => lesson.activities.flatMap(activity =>
  activity.parts.map(part => ({lesson, activity, part})))
export const key = (t: Task) => t.lesson.id + '/' + t.part.id
export const visible = (scope: Scope, full: boolean) => full || scope === 'unmarked'
export function eligible({part, activity, lesson}: Task, full=false) {
  return full || (visible(part.scope,false) &&
    activity.conceptIds.every(id => lesson.concepts.find(c=>c.id===id)?.scope === 'unmarked'))
}
export function shuffle<T>(list: T[],random=Math.random) {
  const copy = [...list]
  for(let i=copy.length-1;i>0;i--){
    const j = Math.floor(random()*(i+1))
    ;[copy[i],copy[j]] = [copy[j],copy[i]]
  }
  return copy
}
export const mockEligible=(t:Task)=>eligible(t)&&t.activity.role==='practice'&&t.part.mockEligible!==false
export const multiple=(r:ResponseSpec)=>r.accepted.length>1
export const selectionLabel=(r:ResponseSpec)=>multiple(r)?'Select ALL that apply':'Single Answer'

export function exam(lessons: Lesson[],random=Math.random,exclude:string[]=[]) {
  const pools=shuffle(lessons,random).map(l=>shuffle(tasks(l).filter(t=>mockEligible(t)&&!exclude.includes(key(t))&&!exclude.includes(t.part.id)),random))
  const selected:Task[]=[]
  const multiTarget=4+Math.floor(random()*2)
  while(selected.length<10&&pools.some(p=>p.length)){
    for(const pool of pools){
      if(!pool.length||selected.length===10)continue
      const wantMulti=selected.filter(t=>multiple(t.part.response)).length<Math.round((selected.length+1)*multiTarget/10)
      const i=pool.findIndex(t=>multiple(t.part.response)===wantMulti)
      selected.push(...pool.splice(Math.max(i,0),1))
    }
  }
  return selected
}

export function attempted(r:ResponseSpec,a:Answer){
  const ids=a.ids??[]
  return ids.length>0&&(multiple(r)||ids.length===1)&&new Set(ids).size===ids.length&&
    ids.every(id=>r.choices.some(c=>c.id===id))
}

export function grade(r:ResponseSpec,a:Answer){
  const picks=new Set(attempted(r,a)?a.ids:[])
  const missed=r.accepted.filter(id=>!picks.has(id))
  const wrong=[...picks].filter(id=>!r.accepted.includes(id))
  const max=r.choices.reduce((s,c)=>s+Math.max(0,c.marks),0)
  const score=Math.max(0,r.choices.reduce((s,c)=>s+(picks.has(c.id)?c.marks:0),0))
  const detail=[score+' / '+max+' marks','Missed correct options · '+(missed.join(', ')||'None'),
    'Wrongly selected · '+(wrong.join(', ')||'None')].join('  |  ')
  return {score,max,correct:!missed.length&&!wrong.length,missed,wrong,detail}
}

export const examMinutes=(count:number)=>count*12
export const tiers=['Warmup','Exam-Level','Tricky'] as const
export const ratings=[['Again',1],['Hard',3],['Good',4],['Easy',5]] as const
export function forecast(times:number[],now:number){
  const date=new Date(now)
  date.setHours(0,0,0,0)
  const boundary=(offset:number)=>{
    const day=new Date(date)
    day.setDate(day.getDate()+offset)
    return day.getTime()
  }
  const tomorrow=boundary(1),after=boundary(2),week=boundary(7)
  return [times.filter(t=>t<=now).length,times.filter(t=>t>now&&t<tomorrow).length,
    times.filter(t=>t>=tomorrow&&t<after).length,times.filter(t=>t>=after&&t<week).length]
}
export const refName=(r:SourceRef)=>r.slideNumbers.length?
  (r.slideNumbers.length===1?'Slide ':'Slides ')+r.slideNumbers.join(', '):r.slideTitle+' · Q'+r.question
