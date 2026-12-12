import type {LessonMetadata,TaskMetadata} from './courseMeta'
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


