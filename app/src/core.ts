import type { Drawing, Lesson, Pair, Part, ResponseSpec, Scope, SourceRef } from './types/lesson'

export type Task = { lesson: Lesson; activity: Lesson['activities'][number]; part: Part }
export type Edge = Drawing['edges'][number]
export type Answer = { ids?: string[]; pairs?: Pair[]; edges?: Edge[]; cells?: string[]; text?: string }
export type Review = { ease: number; repetitions: number; days: number; due: number; grade: number }
export function schedule(previous: Review | undefined, grade: number, now = Date.now()): Review {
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
export const writing = (r: ResponseSpec) =>
  (r.kind === 'steps' && r.mode === 'write') || (r.kind === 'diagram' && r.check === 'rubric')
export const visible = (scope: Scope, full: boolean) => full || scope === 'unmarked'
export function eligible({part, activity, lesson}: Task, full=false) {
  return full || (visible(part.scope,false) && !writing(part.response) &&
    activity.conceptIds.every(id => lesson.concepts.find(c=>c.id===id)?.scope === 'unmarked'))
}
export function shuffle<T>(list: T[]) {
  const copy = [...list]
  for(let i=copy.length-1;i>0;i--){
    const j = Math.floor(Math.random()*(i+1))
    ;[copy[i],copy[j]] = [copy[j],copy[i]]
  }
  return copy
}
export function exam(lessons: Lesson[]) {
  const pools = shuffle(lessons).map(l=>shuffle(tasks(l).filter(t=>eligible(t) &&
    t.activity.role==='practice' && t.part.response.kind!=='steps')))
  const selected: Task[] = []
  while (pools.some(pool=>pool.length) && selected.length<10) {
    for(const pool of pools) if(pool.length && selected.length<10) selected.push(pool.pop()!)
  }
  return selected
}

const same = (a: unknown[], b: unknown[]) => JSON.stringify(a)===JSON.stringify(b)
const sorted = (a: unknown[]) => a.map(x=>JSON.stringify(x)).sort()
export const equalSet = (a: unknown[],b: unknown[]) => same(sorted(a),sorted(b))
export function edgeKey(edge: Edge, drawing: Drawing, order=false) {
  const pair = [edge.from,edge.to]
  if(order) {
    const y = (id:string)=>drawing.nodes.find(n=>n.id===id)!.y
    if(y(edge.from)<y(edge.to)) pair.reverse()
  } else if (!drawing.directed && !drawing.machine) pair.sort()
  return [...pair,edge.label??'']
}
export function mapping(pairs: Pair[], r: Extract<ResponseSpec,{kind:'map'}>) {
  const sources = new Set(pairs.map(p=>p[0])).size
  const outputs = new Set(pairs.map(p=>p[1])).size
  const fn = sources===r.left.length && pairs.length===sources
  return {fn, unique: outputs===pairs.length, onto: outputs===r.right.length,
    unused: r.right.filter(x=>!pairs.some(p=>p[1]===x.id))}
}
export const gridValues = (r: Extract<ResponseSpec,{kind:'grid'}>,a: Answer) =>
  r.given.flat().map((cell,i)=>cell??a.cells?.[i]??'')
export function attempted(r: ResponseSpec, a: Answer) {
  switch(r.kind) {
    case 'grid': return gridValues(r,a).every(c=>c.trim())
    case 'steps': return r.mode==='write'? !!a.text?.trim(): r.mode==='order'?
      a.ids?.length===r.steps.length:r.blanks.every((_,i)=>a.cells?.[i]?.trim())
    case 'map': return !!a.pairs && (r.rule==='exact'||r.left.every(x=>a.pairs!.some(([id])=>x.id===id)))
    case 'diagram': return r.action==='edit' ? !!a.edges : r.action==='trace' ? !!a.ids?.length : !!a.ids
    case 'recall': return r.choices?!!a.ids?.length:!!a.text?.trim()

  }
}
// Parse finite listings at each brace depth so {{a,b}} stays distinct from {a,b}.
function listing(text:string) {
  const tokens=text.replaceAll('−','-').match(/-?\d+|[a-zA-Z]+|[^\s]/gu)??[]
  let i=0
  function read(depth:number):string|undefined {
    if(depth>32)return
    const token=tokens[i++]
    if(token==='∅')return '{}'
    if(token!=='{')return token && /^(-?\d+|[a-zA-Z]+)$/.test(token)?token:undefined
    const items=new Set<string>()
    if(tokens[i]!=='}'){
      while(true){
        const item=read(depth+1)
        if(!item)return
        items.add(item)
        if(tokens[i]!==',')break
        i++
      }
    }
    if(tokens[i++]==='}')return '{'+[...items].sort().join(',')+'}'
  }
  const value=read(0)
  return i===tokens.length?value:undefined
}
export function grade(r: ResponseSpec,a: Answer) {
  const ids = a.ids??[]
  const result = (correct:boolean, detail='')=>({score:Number(correct), max:1, correct,detail})
  switch(r.kind){
    case 'recall': {
      if(!r.choices) {
        const value=a.text?.trim()??''
        if(r.accepted.includes(value))return result(true)
        const set=listing(value)
        return result(!!set?.startsWith('{')&&r.accepted.some(v=>listing(v)===set))
      }
      const weight = (id:string)=>r.choices!.find(c=>c.id===id)?.marks ?? (r.accepted.includes(id)?1:-1)
      const max=r.accepted.reduce((s,id)=>s+weight(id),0)
      const score=Math.max(0,ids.reduce((s,id)=>s+weight(id),0))
      return {score,max,correct:equalSet(ids,r.accepted),detail:r.choices.map(c=>
        c.label+' '+(weight(c.id)>0?'+':'')+weight(c.id)+(ids.includes(c.id)?' ✓':'')).join(' · ')}
    }
    case 'grid': {
      const values=gridValues(r,a)
      const i=r.completed.flat().findIndex((c,i)=>c!==values[i].trim())
      return result(i<0,i<0?'All entries match.':'Check row '+r.rows[Math.floor(i/r.columns.length)]+', column '+r.columns[i%r.columns.length]+'.')
    }
    case 'map': {
      const pairs=a.pairs??r.given
      const {fn,unique,onto,unused}=mapping(pairs,r)
      return result(r.rule==='exact'?equalSet(pairs,r.example):fn &&
        (!['injection','bijection'].includes(r.rule)||unique) &&
        (!['surjection','bijection'].includes(r.rule)||onto),
        [fn?'One output per input':'Check outgoing counts',unique?'No collisions':'Shared outputs',onto?'Full coverage':'Unused: '+unused.map(x=>x.label).join(', ')].join(' · '))
    }
    case 'diagram': {
      if(Array.isArray(r.target)) return result(r.check==='selection'?equalSet(ids,r.target):same(ids,r.target))
      const target = r.target
      return result(equalSet((a.edges??r.given.edges).map(e=>edgeKey(e,r.given,r.check==='order')),
        target.edges.map(e=>edgeKey(e,target,r.check==='order'))))
    }
    case 'steps': {
      if(r.mode==='complete') return result(r.blanks.every((id,i)=>a.cells?.[i]?.trim()===r.steps.find(s=>s.id===id)?.reason))
      return result(equalSet(ids,r.steps.map(s=>s.id))&&r.steps.every(s=>s.requires.every(dep=>ids.indexOf(dep)<ids.indexOf(s.id))))
    }

  }
}
export function orderedSteps(r: Extract<ResponseSpec,{kind:'steps'}>) {
  const result: typeof r.steps = []
  while(result.length<r.steps.length){
    const next=r.steps.find(s=>!result.includes(s)&&s.requires.every(id=>result.some(step=>step.id===id)))
    if(!next) throw Error('Missing or cyclic step dependency')
    result.push(next)
  }
  return result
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
