import {useMemo} from 'react'
import {BookOpen} from 'lucide-react'
import type {LessonMetadata} from './courseMeta'
import type {Progress} from './progressData'

const weekLabel=(id:string)=>'W'+Number(id.slice(5))

export function ReadinessAnalytics({lessons,progress,onReference}:{lessons:LessonMetadata[];progress:Progress;onReference:()=>void}){
  const practice=useMemo(()=>lessons.flatMap(lesson=>lesson.tasks).filter(task=>task.activityRole==='practice'),[lessons])
  const missed=practice.filter(task=>{
    const state=progress.parts[task.key]
    return state?.correct===false||!!state?.history?.some(attempt=>!attempt.correct)
  })
  const flagged=practice.filter(task=>progress.parts[task.key]?.flagged)
  const lucky=practice.filter(task=>{
    const state=progress.parts[task.key]
    return state?.correct&&state.confidence==='guessed'||!!state?.history?.some(attempt=>attempt.correct&&attempt.confidence==='guessed')
  })
  const priority=practice.filter(task=>{
    const state=progress.parts[task.key]
    return state?.correct===false&&state.confidence==='certain'||!!state?.history?.some(attempt=>!attempt.correct&&attempt.confidence==='certain')
  })
  const weak=new Map<string,{title:string;week:string;count:number}>()
  for(const task of missed){
    const lesson=lessons.find(item=>item.id===task.lessonId)
    for(const concept of lesson?.concepts.filter(item=>task.conceptIds.includes(item.id))??[]){
      const id=task.lessonId+'/'+concept.id,entry=weak.get(id)??{title:concept.title,week:weekLabel(task.lessonId),count:0}
      entry.count++;weak.set(id,entry)
    }
  }
  const remaining=lessons.reduce((sum,lesson)=>sum+
    lesson.concepts.filter(concept=>!progress.keywords[lesson.id+'/'+concept.id]).reduce((n,concept)=>n+concept.estimatedMinutes,0)+
    lesson.tasks.filter(task=>task.activityRole==='practice'&&!progress.parts[task.key]?.correct).reduce((n,task)=>n+task.estimatedMinutes,0),0)
  const origins=['official','generated'] as const
  const originStats=origins.map(origin=>{
    const set=practice.filter(task=>task.origin===origin)
    const done=set.filter(task=>progress.parts[task.key]?.submitted).length
    return {origin,title:origin==='official'?'Official':'AI Extra',done,total:set.length}
  })
  const perWeek=lessons.map(lesson=>{
    const set=practice.filter(task=>task.lessonId===lesson.id)
    const attempts=set.flatMap(task=>{
      const state=progress.parts[task.key]
      if(state?.history?.length)return state.history.map(attempt=>attempt.correct)
      return state?.submitted?[!!state.correct]:[]
    })
    const correct=attempts.filter(Boolean).length
    return {lesson,attempts:attempts.length,correct,percent:attempts.length?Math.round(correct/attempts.length*100):0}
  })
  return <section className="readiness card" aria-label="Revision readiness analytics">
    <div className="row readiness-heading">
      <div><span className="eyebrow">REVISION SNAPSHOT</span><h2>Readiness</h2></div>
      <button className="reference-link" onClick={onReference}><BookOpen/> All-Weeks Cheat Sheet</button>
    </div>
    <div className="readiness-metrics" aria-label="Progress summary">
      <span><b>{(remaining/60).toFixed(1)}h</b> remaining</span>
      <span><b>{missed.length}</b> missed</span>
      <span><b>{lucky.length}</b> lucky guesses</span>
      <span><b>{priority.length}</b> high priority</span>
      <span><b>{flagged.length}</b> flagged</span>
    </div>
    <details className="readiness-details">
      <summary>Weekly accuracy, completion, and topic detail</summary>
      <div className="readiness-columns">
        <div className="readiness-weeks"><h3>Accuracy by week</h3><div className="accuracy-grid">
          {perWeek.map(({lesson,attempts,correct,percent})=><div className="accuracy-cell" key={lesson.id} title={`${correct} correct of ${attempts} attempts`}>
            <div><span>{weekLabel(lesson.id)}</span><b>{attempts?percent+'%':'—'}</b></div><progress value={percent} max="100"/></div>)}
        </div></div>
        <div className="origin-progress"><h3>Question bank completion</h3>{originStats.map(row=><div className="origin-stat" key={row.origin}>
          <div><span>{row.title}</span><b>{row.done}/{row.total}</b></div><progress value={row.done} max={row.total||1}/></div>)}
          <h3 className="weak-heading">Weakest topics</h3>{[...weak.values()].sort((a,b)=>b.count-a.count).slice(0,4).length?
            [...weak.values()].sort((a,b)=>b.count-a.count).slice(0,4).map(item=><span className="weak-tag" key={item.week+item.title}>{item.week} · {item.title} <b>{item.count}</b></span>):
            <p className="muted">Missed answers will surface here.</p>}
        </div>
      </div>
    </details>
  </section>
}
