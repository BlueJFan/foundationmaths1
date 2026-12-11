import {useState,useEffect} from 'react'
import {ArrowRight,Check,Lightbulb,RotateCcw,X} from 'lucide-react'
import {attempted,grade,schedule,writing,ratings,type Task} from './core'
import {Response,Worked} from './Widgets'
import {Figure,MathText as M,Badge} from './Figure'
import {Refs,Walkthrough} from './Learn'
import {Solution} from './Print'
import type {RecordState} from './progress'

type Props={task:Task;state:RecordState;save:(s:RecordState)=>void;next:()=>void;
  mode:'learn'|'practice'|'exam'|'review';position:string;last:boolean;retry?:boolean}
export function Question({task,state,save,next,mode,position,last,retry}:Props){
  const {part,activity}=task,r=part.response
  const a=state.answer??{}
  const [hints,H]=useState(0),[error,E]=useState(''),[round,R]=useState(0)
  const exam=mode==='exam',worked=activity.role==='worked'&&r.kind==='steps'
  const submitted=!!state.submitted
  const self=writing(r)&&!worked
  const mark=grade(r,a)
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
      const focused=e.target.closest('button, summary')
      if(e.key==='Enter'&&(!focused||!focused.matches(':focus-visible'))&&(!worked||submitted)){
        e.preventDefault();submit()
      }
      if(e.key.toLowerCase()==='h'&&!e.target.matches('input')&&!exam&&!submitted)hint()
    }
    document.addEventListener('keydown',shortcut)
    return ()=>document.removeEventListener('keydown',shortcut)
  })
  const concept=task.lesson.concepts.find(c=>activity.conceptIds.includes(c.id))
  return <section className="card question">
    <div className="row meta flex-wrap">
      <div className="flex gap-2 items-center"><span className="pill">{position}</span>{!exam&&part.id} <Badge scope={part.scope}/></div>
      {exam?<span>~{part.estimatedMinutes} min · {mark.max} mk</span>:<Refs info={part}/>}
    </div>
    <h2><M text={activity.givens||concept?.title||part.id}/></h2>
    <p className="prompt"><M text={part.prompt}/></p>
    {activity.figure&&(activity.animationSteps&&!exam?
      <Walkthrough d={activity.figure} steps={activity.animationSteps}/>:<div className="drawing"><Figure d={activity.figure}/></div>)}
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
        {!worked&&(retry?<small>Extra practice · Your scheduled review is unchanged.</small>:state.rated?
          <small>Next review · {new Date(state.review!.due).toLocaleString('en-GB',{dateStyle:'medium',timeStyle:'short'})}</small>:
          <div><strong>How well did you recall this?</strong><div className="ratings">{ratings.map(([label,q])=>{
            const {days}=schedule(state.review,q,0)
            return <button key={q} onClick={()=>save({...state,rated:true,review:schedule(state.review,q)})}>{label} · {days?days+'d':'10m'}</button>
          })}</div></div>)}
      </div>}
    </div>
    <footer className="row">
      {!exam&&!submitted&&<button className="hintBtn" disabled={hints>=3} onClick={hint}><Lightbulb/>{hints?'Hint '+hints+'/3':'Show hint'} <kbd aria-hidden>H</kbd></button>}
      {submitted&&<button className="ghost" onClick={()=>{save({...state,answer:{},submitted:false,correct:undefined});H(0);R(round+1)}}><RotateCcw/> Retry</button>}
      {(!worked||submitted)&&<button className="primary ml-auto" onClick={submit}>
        {exam?(last?'Submit exam':'Next question'):submitted?(last?'Finish':'Next'):self?'View rubric':'Check answer'}
        <ArrowRight/><kbd aria-hidden>↵</kbd>
      </button>}
    </footer>
  </section>
}
