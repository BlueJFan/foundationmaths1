import {useState,useEffect} from 'react'
import { ArrowRight, Check, CircleCheck, Lightbulb, NotebookPen, RotateCcw, X, Network, Grid3X3, GitCompareArrows, ListChecks, Brain, Pencil } from 'lucide-react'
import {attempted,grade,schedule,writing,type Task} from './core'
import {Response,Worked} from './Widgets'
import {Figure,MathText as M,Badge} from './Figure'
import {Solution} from './Print'
import type {RecordState} from './progress'
import {Scratchpad} from './Scratchpad'

const formats={
  diagram:['Diagram',Network],steps:['Worked example',ListChecks],map:['Mapping',GitCompareArrows],
  grid:['Grid',Grid3X3],scratch:['Scratchpad',Pencil],recall:['Active recall',Brain]
} as const
type Props={task:Task; state:RecordState; save:(s:RecordState)=>void; next:()=>void;
  mode:'study'|'exam'|'drill'; position:string; last:boolean; retry?:boolean}
export function Question({task,state,save,next,mode,position,last,retry}:Props){
  const {part,activity}=task,r=part.response
  const a=state.answer??{}
  const [hints,H]=useState(0),[open,O]=useState(r.kind==='scratch'),[error,E]=useState('')
  const [round,R]=useState(0)
  const exam=mode==='exam', worked=activity.role==='worked'&&r.kind==='steps'
  const submitted=!!state.submitted
  const self=writing(r)&&!worked
  const mark=grade(r,a)
  const [format,Icon]=formats[r.kind]
  const pad=state.pad??{strokes:[],note:''}
  function submit(){
    if(submitted)return next()
    if(!attempted(r,a))return E('Complete your response before continuing.')
    if(exam)return next()
    save({...state,submitted:true,correct:self?undefined:mark.correct,attempts:(state.attempts??0)+1})
  }
  const hint=()=>H(Math.min(hints+1,part.hints.length,3))
  useEffect(()=>{
    function shortcut(e:KeyboardEvent){
      if(e.altKey||e.ctrlKey||e.metaKey||e.repeat||!(e.target instanceof HTMLElement)||
        e.target.matches('textarea, select, [type=file]')||document.querySelector('dialog[open]'))return
      const focusedControl=e.target.closest('button, summary')
      if(e.key==='Enter'&&(!focusedControl||!focusedControl.matches(':focus-visible'))&&(!worked||submitted)){
        e.preventDefault();submit()
      }
      if(e.key.toLowerCase()==='h'&&!e.target.matches('input')&&!exam&&!submitted)hint()
    }
    document.addEventListener('keydown',shortcut)
    return ()=>document.removeEventListener('keydown',shortcut)
  })
  const concept=task.lesson.concepts.find(c=>activity.conceptIds.includes(c.id))
  const title=activity.givens||concept?.title||format
  return <div className={open?'workspace split':'workspace'}>
    <section className="card question">
      <div className="row meta"><div className="flex flex-wrap gap-3 items-center"><span className="pill"><Icon/>{format}</span>
        <span>{position}</span><Badge scope={part.scope}/></div>
        <button className="soft" aria-pressed={open} onClick={()=>O(!open)}><NotebookPen/> Scratchpad</button></div>
      <h2><M text={title}/></h2>
      <p className="prompt"><M text={part.prompt}/></p>
      {activity.figure&&<div className="drawing"><Figure d={activity.figure}/></div>}
      <div className="stack" key={round}>
        {worked&&r.kind==='steps'?(!submitted&&<Worked r={r} done={()=>save({...state,submitted:true,correct:true})}/>):
          <fieldset disabled={submitted} className="stack"><Response r={r} a={a} set={answer=>{if(!submitted){E('');save({...state,answer})}}}/></fieldset>}
        {hints>0&&!exam&&<div className="hint">{part.hints.slice(0,hints).map((v,i)=><p key={v}><b>{i+1}/3</b> <M text={v}/></p>)}</div>}
        {error&&<p role="alert">{error}</p>}
        {submitted&&<div className="feedback stack" aria-live="polite">
          <h3>{self?'Compare your work':worked?'Worked solution':mark.correct?'Correct':'Review your answer'}</h3>
          {!self&&!worked&&mark.detail&&<p><M text={mark.detail}/></p>}
          <Solution part={part}/>
          {self&&<div className="flex gap-2"><button aria-pressed={state.correct===true} onClick={()=>save({...state,correct:true})}><Check/>Met rubric</button>
            <button aria-pressed={state.correct===false} onClick={()=>save({...state,correct:false})}><X/>Try again later</button></div>}
          {retry?<small>Extra practice · Your scheduled review is unchanged.</small>:state.rated?
            <small>Recall {state.review?.grade}/5 · Next review {new Date(state.review!.due).toLocaleDateString('en-GB')}</small>:
            <div><strong>How well did you recall this?</strong><div className="ratings">{[0,1,2,3,4,5].map(q=><button key={q} onClick={()=>save({...state,rated:true,review:schedule(state.review,q)})}>{q}</button>)}</div>
            <small>0 · No recall　 3 · With effort　 5 · Effortless</small></div>}
        </div>}
      </div>
      <footer className="row">
        {!exam&&!submitted&&part.hints.length>0&&<button className="hintBtn" disabled={hints>=Math.min(3,part.hints.length)} onClick={hint}><Lightbulb/>{hints?'Hint '+hints+'/3':'Show hint'} <kbd aria-hidden>H</kbd></button>}
        {submitted&&<button className="ghost" onClick={()=>{save({...state,answer:{},submitted:false,correct:undefined});H(0);R(round+1)}}><RotateCcw/> Retry</button>}
        {(!worked||submitted)&&<button className="primary ml-auto" onClick={submit}>
          {exam?(last?'Submit exam':'Next question'):submitted?(last?'Finish':'Next'):self?'View rubric':'Check answer'}
          {submitted||exam?<ArrowRight/>:<CircleCheck/>}<kbd aria-hidden>↵</kbd>
        </button>}
      </footer>
    </section>
    {open&&<Scratchpad pad={pad} change={pad=>save({...state,pad})} close={()=>O(false)} background={r.kind==='scratch'?r.background:undefined}/>}
  </div>
}
