import {Explain} from './Prompts'
import {refName} from './core'
import {useState,useEffect} from 'react'
import type {Drawing,StudyInfo,AnimationStep,Lesson} from './types/lesson'
import {MathText,Figure,Badge} from './Figure'
import {Play,Pause,SkipBack,SkipForward,RotateCcw,Clock3,BookMarked,TriangleAlert,Pencil} from 'lucide-react'
export function Refs({info,compact=false}:{info:StudyInfo;compact?:boolean}){
  const first=info.sourceRefs[0]
  const sourceTitle=first?.summaryNote||first?.slideTitle||'Source reference'
  return <div className="refs">
    <span className="time"><Clock3/> ~{info.estimatedMinutes} min</span>
    <details className={compact?'compact-refs':''}><summary><BookMarked/><span className="slide-pill">{first?refName(first):'No slide reference'}</span><span className="ref-teaser">{sourceTitle}</span>{info.sourceRefs.length>1&&<small>+{info.sourceRefs.length-1}</small>}</summary>
      {info.sourceRefs.map((r,i)=><div key={`${r.sourceFile}:${refName(r)}:${i}`}><strong>{refName(r)} · {r.slideTitle}</strong><small>{r.sourceFile}</small><p>{r.summaryNote}</p></div>)}
    </details>
  </div>
}
export function Walkthrough({d,steps}:{d:Drawing;steps:AnimationStep[]}){
  const [i,setIndex]=useState(0),[playing,play]=useState(false)
  const frame=steps[i]
  const last=i===steps.length-1
  useEffect(()=>{
    if(!playing)return
    const timer=setTimeout(()=>{
      if(i+1>=steps.length-1)play(false)
      setIndex(Math.min(i+1,steps.length-1))
    },3000)
    return ()=>clearTimeout(timer)
  },[playing,i,steps.length])
  function jump(index:number){play(false);setIndex(index)}
  return <div className="walk">
    <div className="drawing">
      <Figure key={i} d={d} count={frame.revealThrough} selected={frame.activeNodes} activeEdges={frame.activeEdges}/>
    </div>
    <div className="player">
      <button className="primary" onClick={()=>{if(last)setIndex(0);play(!playing)}}>{playing?<Pause/>:<Play/>}{playing?'Pause':'Play'}</button>
      <button aria-label="Step back" title="Step back" disabled={i===0} onClick={()=>jump(i-1)}><SkipBack/></button>
      <button aria-label="Step forward" title="Step forward" disabled={last} onClick={()=>jump(i+1)}><SkipForward/></button>
      <button aria-label="Reset" title="Reset" onClick={()=>jump(0)}><RotateCcw/></button>
      <span>Step {i+1} / {steps.length}</span>
    </div>
    <p aria-live="polite"><MathText text={frame.caption}/></p>
  </div>
}
export function Concept({c,lesson,scratchpadOpen=false,toggleScratchpad=()=>{}}:{lesson:Lesson;c:Lesson['concepts'][number];scratchpadOpen?:boolean;toggleScratchpad?:()=>void}){
  return <article className="card content concept stack">
    <div className="row flex-wrap"><h2>{c.title}</h2><Badge scope={c.scope}/><Refs info={c}/><button className="scratchpad-toggle" aria-pressed={scratchpadOpen} onClick={toggleScratchpad}><Pencil/> Scratchpad</button></div>
    <div><h4>In plain words · The 10-second idea</h4><p><MathText text={c.plainEnglish}/></p></div>
    <div className="callout"><h4>The exact course rule</h4><p><MathText text={c.courseRule}/></p>
      {c.notation?.map(n=><p className="mt-2" key={n}><MathText text={n}/></p>)}</div>
    <Explain lesson={lesson} concepts={[c]}/>
    <Walkthrough d={c.figure} steps={c.animationSteps}/>
    <div className="hint"><strong><TriangleAlert className="inline"/> Watch out </strong><MathText text={c.watchOut}/></div>
  </article>
}
