import {useEffect,useState} from 'react'
import {ArrowLeft,ArrowRight,Clock3,LayoutDashboard} from 'lucide-react'
import {grade,key,type Task} from './core'
import type {Progress,RecordState} from './progress'
import {Question} from './Question'

type Props={items:Task[];deadline?:number;complete:boolean;progress:Progress;onSave:(task:Task,state:RecordState,fresh:boolean)=>void;
  onFlag:(task:Task)=>void;onDashboard:()=>void;onOpen:(task:Task)=>void;onFinish:()=>void;crossedOut:Record<string,string[]>;
  setCrossedOut:(task:Task,ids:string[])=>void;scratchpadKey:string;toggleScratchpad:(task:Task)=>void}
const format=(seconds:number)=>`${Math.floor(seconds/60).toString().padStart(2,'0')}:${(seconds%60).toString().padStart(2,'0')}`

export function SprintRun({items,deadline,complete,progress,onSave,onFlag,onDashboard,onOpen,onFinish,crossedOut,setCrossedOut,scratchpadKey,toggleScratchpad}:Props){
  const [index,setIndex]=useState(0),[now,setNow]=useState(()=>Date.now()),[runRecords,setRunRecords]=useState<Record<string,RecordState>>({})
  useEffect(()=>{const timer=setInterval(()=>setNow(Date.now()),1000);return()=>clearInterval(timer)},[])
  useEffect(()=>{if(deadline&&now>=deadline&&!complete)onFinish()},[deadline,now,complete,onFinish])
  const remaining=deadline?Math.max(0,Math.ceil((deadline-now)/1000)):undefined
  if(!items.length)return <section className="card sprint-empty"><h2>No questions in this sprint</h2><button onClick={onDashboard}>Back to Dashboard</button></section>
  if(complete){
    const outcomes=items.map(task=>({task,state:runRecords[key(task)]??{}}))
    const attempted=outcomes.filter(({state})=>state.submitted)
    const correct=attempted.filter(({state})=>state.correct).length
    const wrong=outcomes.filter(({state})=>state.submitted&&state.correct===false)
    const earned=attempted.reduce((n,{task,state})=>n+grade(task.part.response,state.answer??{}).score,0)
    const maximum=attempted.reduce((n,{task})=>n+grade(task.part.response,{}).max,0)
    return <section className="card sprint-summary content stack">
      <span className="eyebrow">SPRINT COMPLETE{deadline&&remaining===0?' · TIME ENDED':''}</span><h1>Session breakdown</h1>
      <div className="sprint-summary-metrics"><div><b>{earned}/{maximum}</b><span>Marks</span></div><div><b>{correct}/{attempted.length}</b><span>Correct</span></div><div><b>{attempted.length}/{items.length}</b><span>Attempted</span></div><div><b>{wrong.length}</b><span>Needs review</span></div></div>
      {wrong.length>0&&<div className="stack sprint-review-list"><h2>Questions to revisit</h2>{wrong.map(({task,state})=><article key={key(task)}>
        <button onClick={()=>onOpen(task)}><b>{task.part.id}</b> · {task.lesson.title}</button>
        <p>Missed correct options: {grade(task.part.response,state.answer??{}).missed.join(', ')||'None'} · Wrong selections: {grade(task.part.response,state.answer??{}).wrong.join(', ')||'None'}</p>
        <p>{task.part.solution.trapFeedback}</p>
      </article>)}</div>}
      <div className="row flex-wrap"><button className="primary" onClick={()=>onDashboard()}><LayoutDashboard/> Back to Dashboard</button>
        {!!wrong.length&&<button onClick={()=>onOpen(wrong[0].task)}>Review first weak topic</button>}</div>
    </section>
  }
  const task=items[index],saved=progress.parts[key(task)]??{},state=runRecords[key(task)]??{}
  function saveRunState(value:RecordState){
    const previous=runRecords[key(task)]??{}
    const fresh=value.submitted===true&&!previous.submitted
    setRunRecords(old=>({...old,[key(task)]:value}))
    onSave(task,value,fresh)
  }
  return <div className="sprint-run stack">
    <header className="card sprint-run-heading"><div><span className="eyebrow">CUSTOM SPRINT</span><h1>{task.lesson.title}</h1></div>
      <div className="sprint-timer" role="timer"><Clock3/>{remaining===undefined?'Untimed':format(remaining)}</div>
      <span>Question {index+1} of {items.length}</span><button onClick={onFinish}>End Sprint</button></header>
    <div className="sprint-progress" role="progressbar" aria-valuenow={index+1} aria-valuemin={1} aria-valuemax={items.length}><span style={{width:`${100*(index+1)/items.length}%`}}/></div>
    <Question key={key(task)+'-sprint'} task={task} state={state} save={saveRunState} mode="practice"
      position={`Sprint · ${index+1} / ${items.length}`} last={index===items.length-1} first={index===0}
      previous={()=>setIndex(i=>Math.max(0,i-1))} next={()=>index+1<items.length?setIndex(i=>i+1):onFinish()}
      nextItem={()=>index+1<items.length?setIndex(index+1):onFinish()}
      flagged={!!saved.flagged} toggleFlag={()=>onFlag(task)} crossedOut={crossedOut[key(task)]??[]}
      setCrossedOut={ids=>setCrossedOut(task,ids)} scratchpadOpen={scratchpadKey===key(task)} toggleScratchpad={()=>toggleScratchpad(task)}/>
    <div className="row sprint-run-controls"><button disabled={!index} onClick={()=>setIndex(i=>Math.max(0,i-1))}><ArrowLeft/> Previous</button>
      <div>{items.map((item,i)=><button key={key(item)} aria-label={`Question ${i+1}${progress.parts[key(item)]?.submitted?', answered':''}`} aria-pressed={i===index}
        className={progress.parts[key(item)]?.submitted?'done':''} onClick={()=>setIndex(i)}>{i+1}</button>)}</div>
      <button onClick={()=>index+1<items.length?setIndex(i=>i+1):onFinish()}>{index+1===items.length?'Finish sprint':'Skip'} <ArrowRight/></button></div>
  </div>
}
