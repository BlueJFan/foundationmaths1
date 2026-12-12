import {startTransition,useEffect,useMemo,useRef,useState} from 'react'
import {BookOpen,Flag,Flame,GraduationCap,Play,Timer,TriangleAlert} from 'lucide-react'
import type {LessonMetadata,TaskMetadata} from './courseMeta'
import {type Task} from './core'
import type {Progress} from './progressData'
import {filterSprintMetadata,mistakeMetadata,type SprintPool,type SprintTimer} from './discovery'

const weekLabel=(id:string)=>'W'+Number(id.slice(5))

export function ReadinessAnalytics({lessons,progress,onReference}:{lessons:LessonMetadata[];progress:Progress;onReference:()=>void}){
  const practice=useMemo(()=>lessons.flatMap(lesson=>lesson.tasks).filter(t=>t.activityRole==='practice'),[lessons])
  const mistakes=mistakeMetadata(practice,progress)
  const flagged=practice.filter(t=>progress.parts[t.key]?.flagged)
  const lucky=practice.filter(t=>{
    const state=progress.parts[t.key]
    return state?.correct&&state.confidence==='guessed'||!!state?.history?.some(a=>a.correct&&a.confidence==='guessed')
  })
  const priority=practice.filter(t=>{
    const state=progress.parts[t.key]
    return state?.correct===false&&state.confidence==='certain'||!!state?.history?.some(a=>!a.correct&&a.confidence==='certain')
  })
  const weak=new Map<string,{title:string;week:string;count:number}>()
  for(const task of mistakes){
    const lesson=lessons.find(item=>item.id===task.lessonId)
    for(const concept of lesson?.concepts.filter(c=>task.conceptIds.includes(c.id))??[]){
      const id=task.lessonId+'/'+concept.id,entry=weak.get(id)??{title:concept.title,week:weekLabel(task.lessonId),count:0}
      entry.count++;weak.set(id,entry)
    }
  }
  const remaining=lessons.reduce((sum,lesson)=>sum+
    lesson.concepts.filter(c=>!progress.keywords[lesson.id+'/'+c.id]).reduce((n,c)=>n+c.estimatedMinutes,0)+
    lesson.tasks.filter(t=>t.activityRole==='practice'&&!progress.parts[t.key]?.correct).reduce((n,t)=>n+t.estimatedMinutes,0),0)
  const origins=['official','generated'] as const
  const originStats=origins.map(origin=>{
    const set=practice.filter(t=>t.origin===origin)
    const done=set.filter(t=>progress.parts[t.key]?.submitted).length
    return {origin,title:origin==='official'?'Official':'AI Extra',done,total:set.length}
  })
  const perWeek=lessons.map(lesson=>{
    const set=practice.filter(t=>t.lessonId===lesson.id)
    const attempts=set.flatMap(t=>{
      const state=progress.parts[t.key]
      if(state?.history?.length)return state.history.map(a=>a.correct)
      return state?.submitted?[!!state.correct]:[]
    })
    const correct=attempts.filter(Boolean).length
    return {lesson,attempts:attempts.length,correct,percent:attempts.length?Math.round(correct/attempts.length*100):0}
  })
  return <section className="readiness card" aria-label="Revision readiness analytics">
    <div className="row readiness-heading"><div><span className="eyebrow">YOUR REVISION SNAPSHOT</span><h2>Readiness across all weeks</h2></div>
      <button className="reference-link" onClick={onReference}><BookOpen/> All-Weeks Cheat Sheet</button></div>
    <div className="metric-grid">
      <div className="metric"><strong>{mistakes.length}</strong><span><TriangleAlert/> Mistakes</span></div>
      <div className="metric"><strong>{lucky.length}</strong><span><Flame/> Lucky guesses</span></div>
      <div className="metric"><strong>{priority.length}</strong><span><GraduationCap/> High priority</span></div>
      <div className="metric"><strong>{flagged.length}</strong><span><Flag/> Flagged</span></div>
      <div className="metric"><strong>{(remaining/60).toFixed(1)}h</strong><span>Estimated remaining</span></div>
    </div>
    <div className="readiness-columns">
      <div className="readiness-weeks"><h3>Accuracy by week</h3><div className="accuracy-grid">
        {perWeek.map(({lesson,attempts,correct,percent})=><div className="accuracy-cell" key={lesson.id} title={`${correct} correct of ${attempts} attempts`}>
          <div><span>{weekLabel(lesson.id)}</span><b>{attempts?percent+'%':'—'}</b></div><progress value={percent} max="100"/></div>)}
      </div></div>
      <div className="origin-progress"><h3>Question bank completion</h3>{originStats.map(row=><div className="origin-stat" key={row.origin}>
        <div><span>{row.title}</span><b>{row.done}/{row.total}</b></div><progress value={row.done} max={row.total||1}/></div>)}
        <h3 className="weak-heading">Weakest topic tags</h3>{[...weak.values()].sort((a,b)=>b.count-a.count).slice(0,4).length?
          [...weak.values()].sort((a,b)=>b.count-a.count).slice(0,4).map(item=><span className="weak-tag" key={item.week+item.title}>{item.week} · {item.title} <b>{item.count}</b></span>):
          <p className="muted">Missed answers will surface here.</p>}
      </div>
    </div>
  </section>
}

export function SprintBuilder({lessons,items,progress,onLaunch}:{lessons:LessonMetadata[];items:TaskMetadata[];progress:Progress;onLaunch:(items:TaskMetadata[],minutes:SprintTimer)=>void}){
  const [weeks,setWeeks]=useState<string[]>(lessons.map(l=>l.id))
  const [pool,setPool]=useState<SprintPool>('all')
  const [minutes,setMinutes]=useState<SprintTimer>(20)
  const available=filterSprintMetadata(items,progress,weeks,pool)
  const toggleWeek=(id:string)=>setWeeks(old=>old.includes(id)?old.filter(w=>w!==id):[...old,id])
  return <section className="card sprint-builder" aria-label="Custom Sprint builder">
    <div className="row"><div><span className="eyebrow">A SHORT, TARGETED SESSION</span><h2><Timer/> Custom Sprint</h2></div><b className="pill">{available.length} questions</b></div>
    <fieldset className="sprint-weeks"><legend>Target weeks</legend><div>{lessons.map(lesson=><label key={lesson.id}><input type="checkbox" checked={weeks.includes(lesson.id)} onChange={()=>toggleWeek(lesson.id)}/>{weekLabel(lesson.id)}</label>)}</div>
      <div className="row sprint-week-actions"><button onClick={()=>setWeeks(lessons.map(l=>l.id))}>All weeks</button><button onClick={()=>setWeeks([])}>Clear</button></div>
    </fieldset>
    <div className="sprint-options"><label>Question pool<select value={pool} onChange={e=>setPool(e.target.value as SprintPool)}>
      <option value="wrong">Previously Wrong</option><option value="flagged">Flagged</option><option value="lucky">Lucky Guesses</option>
      <option value="official">Official Only</option><option value="extra">AI Extra Only</option><option value="multi">Multi-Select Only</option><option value="all">All</option>
    </select></label><label>Timer<select value={minutes} onChange={e=>setMinutes(Number(e.target.value) as SprintTimer)}>
      <option value="10">10m</option><option value="20">20m</option><option value="30">30m</option><option value="0">Untimed</option>
    </select></label></div>
    <button className="primary sprint-launch" disabled={!available.length} onClick={()=>onLaunch(available,minutes)}><Play/> Start Custom Sprint</button>
  </section>
}

export function MistakeBank({items,progress,loadTasks,onDrill,onOpen}:{items:TaskMetadata[];progress:Progress;loadTasks:(ids:string[])=>Promise<Task[]>;onDrill:(items:TaskMetadata[])=>void;onOpen:(task:Task)=>void}){
  const missed=mistakeMetadata(items,progress)
  const [details,setDetails]=useState<Record<string,Task>>({})
  const loader=useRef(loadTasks)
  useEffect(()=>{loader.current=loadTasks},[loadTasks])
  const ids=missed.map(task=>task.key).join('|')
  useEffect(()=>{
    let cancelled=false
    if(ids)void loader.current(ids.split('|')).then(tasks=>{
      if(!cancelled)startTransition(()=>setDetails(Object.fromEntries(tasks.map(task=>[task.lesson.id+'/'+task.part.id,task]))))
    }).catch(()=>{})
    return ()=>{cancelled=true}
  },[ids])
  const groups=new Map<string,TaskMetadata[]>()
  for(const task of missed)groups.set(task.lessonId,[...(groups.get(task.lessonId)??[]),task])
  return <section className="card mistake-bank" aria-label="Mistake Bank">
    <div className="row"><div><span className="eyebrow">TURN MISSES INTO RETRIEVAL PRACTICE</span><h2><TriangleAlert/> Mistake Bank</h2></div>
      <button className="primary" disabled={!missed.length} onClick={()=>onDrill(missed)}>Drill My Mistakes <Play/></button></div>
    {!missed.length?<p className="muted">Questions you miss will be collected here with the distractors you selected.</p>:
      <div className="mistake-groups">{[...groups].map(([week,group])=><details key={week} open={groups.size===1}>
        <summary>{weekLabel(week)} · {group.length} missed question{group.length===1?'':'s'}</summary>
        {group.map(meta=>{
          const task=details[meta.key]
          const state=progress.parts[meta.key]!,history=[...(state.history??[])].reverse()
          const lastWrong=history.find(attempt=>!attempt.correct)
          const selected=lastWrong?.answer?.ids??(state.correct===false?state.answer?.ids:undefined)??[]
          const distractors=task?.part.response.choices.filter(choice=>selected.includes(choice.id)&&!task.part.response.accepted.includes(choice.id))??[]
          const omitted=task?.part.response.accepted.filter(id=>!selected.includes(id))??[]
          return <article className="mistake-row" key={meta.key}>
            {task?<><button className="mistake-title" onClick={()=>onOpen(task)}><b>{task.part.id}</b> · {meta.shortLabel}</button>
              <p><strong>Selected distractors:</strong> {distractors.length?distractors.map(choice=><span key={choice.id} className="mistake-distractor"><b>({choice.id})</b> {choice.label} — {choice.explanation}</span>):<span>{lastWrong?.answer?'None selected; review the omitted correct options.':'Older backup has no saved answer snapshot.'}</span>}</p>
              {!!omitted.length&&<p><strong>Missed correct options:</strong> {omitted.join(', ')}</p>}
              <p className="mistake-trap"><strong>Trap feedback:</strong> {task.part.solution.trapFeedback}</p></>:<p className="muted">Loading exact choices and trap feedback…</p>}
          </article>
        })}
      </details>)}</div>}
  </section>
}
