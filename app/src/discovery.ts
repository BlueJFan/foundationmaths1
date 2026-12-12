import type {LessonMetadata,TaskMetadata} from './courseMeta'
import type {Task} from './core.ts'
import type {Progress} from './progressData'

export type SearchResult={
  id:string;lesson:LessonMetadata;kind:'concept'|'worked'|'question';targetId:string
  title:string;detail:string;slides:number[];haystack:string
}

export function buildSearchIndex(lessons:LessonMetadata[]):SearchResult[]{
  const rows:SearchResult[]=[]
  for(const lesson of lessons){
    for(const concept of lesson.concepts){
      const refs=concept.slideNumbers.map(n=>'Slide '+n).join(' ')
      const terms=[lesson.title,...(lesson.keywords??[]),concept.title,concept.plainEnglish,
        concept.courseRule,concept.watchOut,...(concept.notation??[]),concept.cheat?.text,refs].filter(Boolean)
      rows.push({id:lesson.id+'/'+concept.id,lesson,kind:'concept',targetId:concept.id,
        title:concept.title,detail:concept.plainEnglish,slides:concept.slideNumbers,haystack:terms.join(' ').toLocaleLowerCase()})
    }
    for(const task of lesson.tasks){
      const kind=task.activityRole==='worked'?'worked':'question'
      const refs=task.slideNumbers.map(n=>'Slide '+n).join(' ')
      const title=task.partId+' · '+task.shortLabel
      const terms=[lesson.title,...(lesson.keywords??[]),title,task.partId,task.shortLabel,task.originLabel,
        ...task.conceptTitles,refs].filter(Boolean)
      rows.push({id:task.key,lesson,kind,targetId:task.partId,title,detail:'',slides:task.slideNumbers,
        haystack:terms.join(' ').toLocaleLowerCase()})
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

export type PracticeFilter='all'|'official'|'extra'|'unanswered'|'retry'|'flagged'
export function filterPracticeMetadata(items:TaskMetadata[],progress:Progress,filter:PracticeFilter,full=false):TaskMetadata[]{
  return items.filter(task=>{
    if(task.activityRole!=='practice'||(!full&&(task.scope!=='unmarked'||!task.conceptScopes.every(scope=>scope==='unmarked'))))return false
    const state=progress.parts[task.key]
    if(filter==='official')return task.origin==='official'
    if(filter==='extra')return task.origin==='generated'
    if(filter==='unanswered')return !state?.submitted
    if(filter==='retry')return state?.correct===false||(state?.review?.grade??5)<3
    if(filter==='flagged')return !!state?.flagged
    return true
  })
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

export function filterSprintMetadata(items:TaskMetadata[],progress:Progress,weeks:string[],pool:SprintPool):TaskMetadata[]{
  const weekSet=new Set(weeks)
  return items.filter(task=>{
    if(task.activityRole!=='practice'||!weekSet.has(task.lessonId))return false
    const state=progress.parts[task.key]
    const everWrong=state?.correct===false||state?.history?.some(attempt=>!attempt.correct)
    const lucky=state?.correct===true&&state.confidence==='guessed'||state?.history?.some(attempt=>attempt.correct&&attempt.confidence==='guessed')
    if(pool==='wrong')return !!everWrong
    if(pool==='flagged')return !!state?.flagged
    if(pool==='lucky')return !!lucky
    if(pool==='official')return task.origin==='official'
    if(pool==='extra')return task.origin==='generated'
    if(pool==='multi')return task.multiSelect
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

export function mistakeMetadata(items:TaskMetadata[],progress:Progress):TaskMetadata[]{
  return items.filter(task=>{
    if(task.activityRole!=='practice')return false
    const state=progress.parts[task.key]
    return state?.correct===false||!!state?.history?.some(attempt=>!attempt.correct)
  })
}

