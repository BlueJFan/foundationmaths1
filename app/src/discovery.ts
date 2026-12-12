import type {Lesson} from './types/lesson'
import {tasks,type Task} from './core.ts'
import type {Progress} from './progressData'
import {topicTitle} from './topicTitle.ts'

export type SearchResult={
  id:string;lesson:Lesson;kind:'concept'|'worked'|'question';targetId:string
  title:string;detail:string;slides:number[];haystack:string
}

function refsText(refs:Lesson['sourceRefs']){
  return refs.flatMap(ref=>[ref.sourceFile,ref.slideTitle,ref.summaryNote,ref.question,
    ...ref.slideNumbers.map(n=>'Slide '+n)]).filter(Boolean).join(' ')
}

export function buildSearchIndex(lessons:Lesson[]):SearchResult[]{
  const rows:SearchResult[]=[]
  for(const lesson of lessons){
    for(const concept of lesson.concepts){
      const refs=refsText(concept.sourceRefs)
      const terms=[lesson.title,...(lesson.keywords??[]),concept.title,concept.plainEnglish,
        concept.courseRule,concept.watchOut,...(concept.notation??[]),concept.cheat?.text,refs].filter(Boolean)
      rows.push({id:lesson.id+'/'+concept.id,lesson,kind:'concept',targetId:concept.id,
        title:concept.title,detail:concept.plainEnglish,slides:concept.sourceRefs.flatMap(r=>r.slideNumbers),haystack:terms.join(' ').toLocaleLowerCase()})
    }
    for(const task of tasks(lesson)){
      const kind=task.activity.role==='worked'?'worked':'question'
      const refs=refsText(task.part.sourceRefs)
      const title=task.part.id+' · '+topicTitle(task)
      const searchDetail=(task.activity.givens+' '+task.part.prompt).trim()
      const detail=task.part.prompt
      const terms=[lesson.title,...(lesson.keywords??[]),title,detail,searchDetail,task.part.originLabel,
        ...lesson.concepts.filter(c=>task.activity.conceptIds.includes(c.id)).map(c=>c.title),refs].filter(Boolean)
      rows.push({id:lesson.id+'/'+task.part.id,lesson,kind,targetId:task.part.id,title,detail,
        slides:task.part.sourceRefs.flatMap(r=>r.slideNumbers),haystack:terms.join(' ').toLocaleLowerCase()})
    }
  }
  return rows
}

export function searchIndex(index:SearchResult[],query:string,limit=12):SearchResult[]{
  const normalized=query.trim().toLocaleLowerCase().replace(/\s+/g,' ')
  if(!normalized)return []
  const terms=normalized.split(' ')
  return index.map((row,order)=>{
    if(!terms.every(term=>row.haystack.includes(term)))return null
    const exact=row.title.toLocaleLowerCase()===normalized?0:row.title.toLocaleLowerCase().includes(normalized)?1:2
    return {row,order,score:exact*100+terms.reduce((n,t)=>n+(row.haystack.startsWith(t)?-3:0),0)}
  }).filter((item):item is {row:SearchResult;order:number;score:number}=>!!item)
    .sort((a,b)=>a.score-b.score||a.order-b.order).slice(0,limit).map(item=>item.row)
}

export type SprintPool='wrong'|'flagged'|'lucky'|'official'|'extra'|'multi'|'all'
export type SprintTimer=10|20|30|0
export function filterSprintTasks(items:Task[],progress:Progress,weeks:string[],pool:SprintPool):Task[]{
  const weekSet=new Set(weeks)
  return items.filter(task=>{
    if(task.activity.role!=='practice'||!weekSet.has(task.lesson.id))return false
    const state=progress.parts[task.lesson.id+'/'+task.part.id]
    const everWrong=state?.correct===false||state?.history?.some(attempt=>!attempt.correct)
    const lucky=state?.correct===true&&state.confidence==='guessed'||state?.history?.some(attempt=>attempt.correct&&attempt.confidence==='guessed')
    if(pool==='wrong')return !!everWrong
    if(pool==='flagged')return !!state?.flagged
    if(pool==='lucky')return !!lucky
    if(pool==='official')return task.part.origin==='official'
    if(pool==='extra')return task.part.origin==='generated'
    if(pool==='multi')return task.part.response.accepted.length>1
    return true
  })
}

export function mistakeTasks(items:Task[],progress:Progress):Task[]{
  return items.filter(task=>{
    if(task.activity.role!=='practice')return false
    const state=progress.parts[task.lesson.id+'/'+task.part.id]
    return state?.correct===false||!!state?.history?.some(attempt=>!attempt.correct)
  })
}

