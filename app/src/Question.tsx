import {Explain} from './Prompts'
import {Origin} from './Origin'
import {useState,useEffect} from 'react'
import {ArrowRight,Flag as FlagIcon,Lightbulb,Pencil,RotateCcw} from 'lucide-react'
import {attempted,grade,multiple,schedule,ratings,toggleCrossedOut as crossOption,type Confidence,type Task} from './core'
import {Response} from './Widgets'
import {Figure,MathText as M,Badge} from './Figure'
import {Refs,Walkthrough} from './Learn'
import {Solution} from './Print'
import type {RecordState} from './progress'

import {topicTitle} from './topicTitle'
import {questionShortcut,shouldHandleShortcut} from './hotkeys'

type Props={task:Task;state:RecordState;save:(s:RecordState)=>void;next:()=>void;previous?:()=>void;nextItem?:()=>void;
  mode:'learn'|'practice'|'exam'|'review';position:string;last:boolean;first?:boolean;retry?:boolean;
  flagged?:boolean;toggleFlag?:()=>void;scratchpadOpen?:boolean;toggleScratchpad?:()=>void;
  crossedOut?:string[];setCrossedOut?:(ids:string[])=>void;onSubmitted?:(s:RecordState,correct:boolean)=>void}
export function Question({task,state,save,next,previous=()=>{},nextItem=()=>{},mode,position,last,first=false,retry,
  flagged=false,toggleFlag=()=>{},scratchpadOpen=false,toggleScratchpad=()=>{},crossedOut=[],setCrossedOut=()=>{},onSubmitted}:Props){
  const {part,activity}=task,r=part.response
  const a=state.answer??{}
  const [hints,H]=useState(0),[error,E]=useState(''),[round,R]=useState(0)
  const exam=mode==='exam',worked=activity.role==='worked'
  const submitted=!!state.submitted
  const mark=grade(r,a)
  function submit(){
    if(submitted)return next()
    if(!attempted(r,a))return E('Complete your response before continuing.')
    const outcome={...state,submitted:true,correct:mark.correct,attempts:(state.attempts??0)+1}
    if(exam){onSubmitted?.(outcome,mark.correct);return next()}
    save(outcome)
  }
  function crossOut(id:string){
    const next=crossOption(crossedOut,a,id)
    setCrossedOut(next.crossedOut)
    if(next.answer!==a)save({...state,answer:next.answer})
  }
  const hint=()=>H(Math.min(hints+1,part.hints.length,3))
  useEffect(()=>{
    function shortcut(e:KeyboardEvent){
      if(e.altKey||e.ctrlKey||e.metaKey||e.repeat||e.isComposing||!shouldHandleShortcut(e.target,!!document.querySelector('[role="dialog"],dialog[open]')))return
      const action=questionShortcut(e.key)
      if(!action)return
      if(typeof action==='object'){
        if(submitted)return
        const choice=r.choices[action.option]
        if(!choice)return
        e.preventDefault()
        const ids=a.ids??[]
        const nextIds=multiple(r)?ids.includes(choice.id)?ids.filter(id=>id!==choice.id):[...ids,choice.id]:ids.includes(choice.id)?[]:[choice.id]
        if(!crossedOut.includes(choice.id))save({...state,answer:{ids:nextIds}})
        return
      }
      if(action==='check'){e.preventDefault();if(submitted)nextItem();else submit()}
      if(action==='previous'){e.preventDefault();previous()}
      if(action==='next'){e.preventDefault();nextItem()}
      if(action==='hint'&&!exam&&!submitted){e.preventDefault();hint()}
      if(action==='flag'&&(mode==='practice'||exam)){e.preventDefault();toggleFlag()}
      if(action==='scratchpad'&&(mode==='practice'||mode==='learn'||exam)){e.preventDefault();toggleScratchpad()}
    }
    document.addEventListener('keydown',shortcut)
    return ()=>document.removeEventListener('keydown',shortcut)
  })

  return <section className="card question">
    <div className="row meta flex-wrap">
      <div className="flex flex-wrap gap-2 items-center"><span className="pill question-number">{!exam&&part.id+' · '}{position}</span><Badge scope={part.scope}/>{!worked&&!exam&&<Origin part={part}/>}</div>
      <div className="question-tools">
        {(mode==='practice'||exam)&&<button className={'flag-toggle'+(flagged?' flagged':'')} aria-pressed={flagged} onClick={toggleFlag}><FlagIcon/>{flagged?'Flagged':'Flag'}</button>}
        {(mode==='practice'||mode==='learn'||exam)&&<button className="scratchpad-toggle" aria-pressed={scratchpadOpen} onClick={toggleScratchpad}><Pencil/> Scratchpad</button>}
        {exam?<span>~{part.estimatedMinutes} min · {mark.max} mk</span>:<Refs info={part} compact={mode==='review'}/>}
      </div>
    </div>
    {!exam&&<h2>{topicTitle(task)}</h2>}
    {activity.givens&&<p className="givens"><M text={activity.givens}/></p>}
    <p className="prompt"><M text={part.prompt}/></p>
    {activity.figure&&(activity.animationSteps&&!exam&&(worked||submitted)?
      <Walkthrough d={activity.figure} steps={activity.animationSteps}/>:<div className="drawing"><Figure d={activity.figure}/></div>)}
    {worked&&<Explain lesson={task.lesson} task={task} concepts={task.lesson.concepts.filter(c=>activity.conceptIds.includes(c.id))}/>}
    <div className="stack" key={round}>
      <fieldset disabled={submitted} className="stack"><Response r={r} a={a} set={answer=>{if(!submitted){E('');save({...state,answer})}}}
        crossedOut={(mode==='practice'||exam)?crossedOut:[]} toggleCrossedOut={(mode==='practice'||exam)?crossOut:undefined}/></fieldset>
      {(mode==='practice'||exam)&&!submitted&&<div className="confidence-row" role="group" aria-label="Confidence before checking">
        <span>Confidence <small>optional</small></span>
        {([['guessed','Guessed'],['unsure','Unsure'],['certain','Certain']] as [Confidence,string][]).map(([value,title])=><button key={value}
          aria-pressed={state.confidence===value} onClick={()=>save({...state,confidence:value})}>{title}</button>)}
      </div>}
      {hints>0&&!exam&&<div className="hint">{part.hints.slice(0,hints).map((v,i)=><p key={v}><b>{i+1}/3</b> <M text={v}/></p>)}</div>}
      {error&&<p role="alert">{error}</p>}
      {submitted&&<div className="feedback stack" aria-live="polite">
        <h3>{mark.correct?'Correct':'Review your answer'}</h3>
        <p><M text={mark.detail}/></p>
        {state.correct&&state.confidence==='guessed'&&<p className="insight-tag lucky">Lucky guess · scheduled for an earlier review</p>}
        {state.correct===false&&state.confidence==='certain'&&<p className="insight-tag misconception">High-priority misconception · revisit this rule soon</p>}
        <Solution part={part} answer={a}/>
        {!worked&&(retry?<small>Extra practice · Your scheduled review is unchanged.</small>:state.rated?
          <small>Next review · {new Date(state.review!.due).toLocaleString('en-GB',{dateStyle:'medium',timeStyle:'short'})}</small>:
          <div><strong>How well did you recall this?</strong><div className="ratings">{ratings.map(([label,q])=>{
            const {days}=schedule(state.review,q,0,state.confidence)
            return <button key={q} onClick={()=>save({...state,rated:true,review:schedule(state.review,q,Date.now(),state.confidence)})}>{label} · {days?days+'d':'10m'}</button>
          })}</div></div>)}
      </div>}
    </div>
    <footer className="row">
      {!exam&&<button className="ghost item-step" disabled={first} onClick={previous}>← Previous item</button>}
      {!exam&&!submitted&&<button className="hintBtn" disabled={hints>=3} onClick={hint}><Lightbulb/>{hints?'Hint '+hints+'/3':'Show hint'} <kbd aria-hidden>H</kbd></button>}
      {submitted&&<button className="ghost" onClick={()=>{save({...state,answer:{},submitted:false,correct:undefined,confidence:undefined});setCrossedOut([]);H(0);R(round+1)}}><RotateCcw/> Retry</button>}
      {!exam&&<button className="ghost item-step" onClick={nextItem}>Next item →</button>}
      <button className="primary ml-auto" onClick={submit}>
        {exam?(last?'Submit exam':'Next question'):submitted?(last?'Finish':'Next'):'Check answer'}
        <ArrowRight/><kbd aria-hidden>↵</kbd>
      </button>
    </footer>
  </section>
}
