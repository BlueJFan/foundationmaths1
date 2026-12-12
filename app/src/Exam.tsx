import {Origin} from './Origin'
import {useEffect,useState} from 'react'
import {Timer,GraduationCap} from 'lucide-react'
import {Question} from './Question'
import {Solution} from './Print'
import {Refs} from './Learn'
import {Figure,MathText as M} from './Figure'
import {Response} from './Widgets'
import {sessionKey,type Session} from './session'
import {attempted,examMinutes,grade,key,type Task} from './core'
import type {RecordState} from './progress'

type Revisit=(lesson:Task['lesson'],concept:Task['lesson']['concepts'][number])=>void
function Results({list,records,again,timeout,revisit}:{revisit:Revisit;list:Task[];records:Record<string,RecordState>;again:()=>void;timeout:boolean}){
  const weeks=[...new Set(list.map(t=>t.lesson.week))]
  const paperWeek=weeks.length===1?weeks[0]:'full-module'
  const marks=list.map(t=>{
    const r=t.part.response,a=records[key(t)]?.answer??{}
    const result=grade(r,a)
    return attempted(r,a)?result:{...result,score:0,correct:false,detail:'Incomplete response · '+result.detail}
  })
  const weak=new Map(list.flatMap((t,i)=>marks[i].correct?[]:
    t.lesson.concepts.filter(c=>t.activity.conceptIds.includes(c.id)).map(c=>[t.lesson.id+'/'+c.id,{lesson:t.lesson,c}] as const)))
  return <section className="card content stack exam-results" data-paper-week={paperWeek}>
    <h2>{timeout?'Time’s up · ':''}Exam results</h2>
    <p className="score">{marks.reduce((n,m)=>n+m.score,0)} / {marks.reduce((n,m)=>n+m.max,0)} marks</p>
    <h3>{weak.size?'Weak topics to revisit':'All questions correct'}</h3>
    {[...weak].map(([id,{lesson,c}])=><div className="row callout flex-wrap" key={id}><button onClick={()=>revisit(lesson,c)}>{c.title} · Quick Learn</button><Refs info={c} compact/></div>)}
    <h3>Question breakdown</h3>
    {list.map((t,i)=><details className="result" key={key(t)}><summary>Q{i+1} · <M text={t.activity.givens||t.part.id}/> <b>{marks[i].score} / {marks[i].max}</b></summary>
      <p><M text={t.part.prompt}/></p>
      {t.activity.figure&&<Figure d={t.activity.figure}/>}
      <Origin part={t.part}/><Refs info={t.part} compact/>
      {marks[i].detail&&<p><M text={marks[i].detail}/></p>}
      <fieldset disabled className="stack"><ResponseCopy task={t} state={records[key(t)]}/></fieldset>
      <Solution part={t.part}/>
      <details><summary>Hints</summary>{t.part.hints.map((v,j)=><p key={j}>{j+1} · <M text={v}/></p>)}</details>
    </details>)}
    <button className="primary" onClick={again}>New mock exam</button>
  </section>
}
function ResponseCopy({task,state}:{task:Task;state?:RecordState}){
  return <><small>Your response</small><Response r={task.part.response} a={state?.answer??{}} set={()=>{}}/></>
}
export function Exam({list,again,session,setSession,revisit,isFlagged=()=>false,toggleFlag=()=>{},onSubmitted=()=>{},scratchpadKey='',toggleScratchpad=()=>{}}:{revisit:Revisit;list:Task[];again:()=>void;session?:Session;setSession:React.Dispatch<React.SetStateAction<Session|undefined>>;
  isFlagged?:(task:Task)=>boolean;toggleFlag?:(task:Task)=>void;onSubmitted?:(task:Task,state:RecordState,correct:boolean)=>void;scratchpadKey?:string;toggleScratchpad?:(task:Task)=>void}){
  const [now,update]=useState(()=>Date.now())
  const [notice,warn]=useState('')
  const stopAt=session?.complete?undefined:session?.deadline
  useEffect(()=>{
    if(!stopAt)return
    const timer=setInterval(()=>{
      const time=Date.now()
      update(time)
      if(time>=stopAt)setSession(s=>s&&!s.complete?{...s,complete:true,expired:true}:s)
    },500)
    return ()=>clearInterval(timer)
  },[stopAt,setSession])
  useEffect(()=>{
    if(session)sessionStorage.setItem(sessionKey,JSON.stringify(session))
    else sessionStorage.removeItem(sessionKey)
  },[session])
  if(!session)return <section className="card intro content stack">
    <GraduationCap/><h2>{list.length} compulsory questions · {examMinutes(list.length)} minutes</h2>
    <p>Closed book. Answer every question. Choose one radio button for Single Answer. For Select ALL that apply, tick every correct box. Each wrong selection costs marks within that question, down to zero.</p>
    <p>The clock keeps running when you switch tabs. Answers submit automatically at zero. Hints, slide references and solutions appear after submission.</p>
    <button className="primary" disabled={!list.length} onClick={()=>{
      const start=Date.now()
      update(start);setSession({ids:list.map(key),deadline:start+examMinutes(list.length)*60000,index:0,records:{},crossedOut:{}})
    }}>Start timed mock</button>
  </section>
  const {index,records,deadline}=session
  if(session.complete)return <Results revisit={revisit} list={list} records={records} timeout={!!session.expired} again={()=>{sessionStorage.removeItem(sessionKey);again()}}/>
  const seconds=Math.max(0,Math.ceil((deadline-now)/1000))
  const clock=[Math.floor(seconds/3600),Math.floor(seconds%3600/60),seconds%60].map(x=>String(x).padStart(2,'0')).join(':')
  const task=list[index]
  const answered=list.map(t=>!!attempted(t.part.response,records[key(t)]?.answer??{}))
  function go(i:number){warn('');setSession({...session!,index:i});window.scrollTo(0,0)}
  function submit(){
    const missing=answered.indexOf(false)
    if(missing>=0){
      go(missing);warn('Complete every question before submitting.');return
    }
    setSession({...session!,complete:true})
  }
  return <div className="stack">
    <div className="card examnav">
      <strong role="timer"><Timer/> {clock}</strong>
      {list.map((t,i)=><button aria-pressed={i===index} key={key(t)} className={answered[i]?'answered':''} onClick={()=>go(i)}>{i+1}</button>)}
      <span>{answered.filter(Boolean).length} / {list.length} answered</span>
      <button onClick={submit}>Submit exam</button>
    </div>
    {notice&&<p role="alert">{notice}</p>}
    <Question key={key(task)} task={task} mode="exam" last={index===list.length-1} position={'Q'+(index+1)+' of '+list.length}
      flagged={isFlagged(task)} toggleFlag={()=>toggleFlag(task)} scratchpadOpen={scratchpadKey===key(task)} toggleScratchpad={()=>toggleScratchpad(task)}
      crossedOut={session.crossedOut?.[key(task)]??[]}
      setCrossedOut={ids=>setSession(s=>s&&!s.complete?{...s,crossedOut:{...s.crossedOut,[key(task)]:ids}}:s)}
      onSubmitted={(state,correct)=>onSubmitted(task,state,correct)}
      state={records[key(task)]??{}} save={s=>{if(Date.now()<deadline)setSession({...session,records:{...records,[key(task)]:s}})}}
      previous={()=>go(Math.max(0,index-1))} nextItem={()=>index===list.length-1?submit():go(index+1)}
      next={()=>index===list.length-1?submit():go(index+1)}/>
    <button className="ghost" onClick={()=>{
      if(confirm('End this mock and discard all its answers?')){
        sessionStorage.removeItem(sessionKey)
        warn('')
        again()
      }
    }}>Discard attempt</button>
  </div>
}
