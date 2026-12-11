import {useEffect, useState, useRef, useCallback} from 'react'
import {BookOpen, Moon, Sun, Database, Printer, ChevronDown, ChevronRight, GraduationCap, Brain, Check, ArrowRight, FileText, ListChecks, CheckCircle2, Download, Upload, X, PanelLeft, Layers, PenLine, RotateCcw} from 'lucide-react'
import {lessons} from './lessons'
import {eligible,exam,grade,key,tasks,visible,type Task} from './core'
import {backup,empty,loadProgress,parseProgress,storageKey,type RecordState} from './progress'
import {MathText as M, TeachingFigure, Badge} from './Figure'
import {Print,Solution,type Edition} from './Print'
import {Question} from './Question'
import './studio.css'

type Mode='study'|'exam'|'drill'
const label=(id:string)=>id==='demo'?'Demo lesson':id.replaceAll('_',' ').replace(/^w/,'W')
const pool=lessons.flatMap(tasks).filter(t=>t.activity.role==='practice')
const modes=[['study','Study',BookOpen],['drill','Drill Weak Spots',Brain],['exam','Mock Exam',GraduationCap]] as const

function Results({list,records,again}:{list:Task[];records:Record<string,RecordState>;again:()=>void}){
  const marks=list.map(t=>grade(t.part.response,records[key(t)]?.answer??{}))
  return <section className="card content stack"><h2>Exam results</h2>
    <p className="score">{marks.reduce((n,m)=>n+m.score,0)} / {marks.reduce((n,m)=>n+m.max,0)} marks</p>
    <p>Wrong choices deduct marks within their question, down to zero. Expand each result for the marking breakdown.</p>
    {list.map((t,i)=><details className="result" key={key(t)}><summary>{i+1}. {t.part.prompt&&<M text={t.part.prompt}/>} <b>{marks[i].score} / {marks[i].max}</b></summary>
      {t.activity.givens&&<p><M text={t.activity.givens}/></p>}
      {marks[i].detail&&<p><M text={marks[i].detail}/></p>}
      <p>{marks[i].correct?'Correct':'Incorrect'} · {t.part.id}</p>
      <Solution part={t.part}/>{t.part.hints.map((v,j)=><p key={j}>Hint {j+1} · <M text={v}/></p>)}</details>)}
    <button className="primary" onClick={again}><RotateCcw/> New mock exam</button></section>
}

export default function App(){
  const [dark,setDark]=useState(()=>localStorage.getItem('theme')==='dark')
  const [loaded]=useState(()=>{try{return loadProgress()}catch{return null}})
  const [progress,setProgress]=useState(loaded??empty)
  const [message,msg]=useState(loaded?'':'Saved data could not be read. Import a valid backup before continuing.')
  const [now,setNow]=useState(()=>Date.now())
  const [full,scope]=useState(false),[lesson,choose]=useState(lessons[0])
  const [mode,setMode]=useState<Mode>('study')
  const [view,setView]=useState(''), [menu,setMenu]=useState(false)
  const [list,setList]=useState<Task[]>([]),[index,I]=useState(0)
  const [records,setRecords]=useState<Record<string,RecordState>>({})
  const [retry,setRetry]=useState(false)
  const [edition,setEdition]=useState<Edition>()
  const dialog=useRef<HTMLDialogElement>(null)
  const [outline,showOutline]=useState(false)
  const study=mode==='study', mock=mode==='exam'
  const all=tasks(lesson).filter(t=>eligible(t,full))
  const practice=all.filter(t=>t.activity.role==='practice')
  const worked=all.filter(t=>t.activity.role==='worked')
  const concepts=lesson.concepts.filter(c=>visible(c.scope,full))
  const selected=study?(view?all.find(t=>key(t)===view):practice[0]):list[index]
  const group=selected?.activity.role==='worked'?worked:practice
  const position=study?group.findIndex(t=>key(t)===view||(!view&&t===selected)):index
  const count=study?group.length:list.length
  const complete=practice.filter(t=>progress.parts[key(t)]?.correct).length
  const queue=pool.filter(t=>eligible(t,full))
  const due=queue.filter(t=>{
    const r=progress.parts[key(t)]
    return r?.review?r.review.due<=now:r?.correct===false
  })
  const weak=queue.filter(t=>{
    const r=progress.parts[key(t)]
    return r?.review?r.review.grade<3:r?.correct===false
  })
  const fresh=queue.filter(t=>!progress.parts[key(t)]?.review&&!due.includes(t))
  const [inSession,run]=useState(false)
  const [hideSidebar,hide]=useState(false)
  useEffect(()=>{
    const timer=setInterval(()=>setNow(Date.now()),60000)
    return ()=>clearInterval(timer)
  },[])
  useEffect(()=>{
    if(!loaded && progress===empty)return
    try{localStorage.setItem(storageKey,JSON.stringify(progress))}
    catch{queueMicrotask(()=>msg('Local storage is full. Export a backup to keep your work.'))}
  },[progress,loaded])
  const printReady=useCallback(()=>{window.print();setEdition(undefined)},[])
  const printFail=useCallback((error:string)=>{setEdition(undefined);msg(error)},[])
  function navigate(v:string){
    setView(v);showOutline(false);window.scrollTo(0,0)
  }
  function switchMode(m:Mode){
    setNow(Date.now())
    setMode(m);run(false);setList([]);setRecords({});I(0);setRetry(false);setMenu(false);showOutline(false)
  }
  function begin(items:Task[],again=false){
    setList(items);I(0);setRetry(again);setRecords({});run(true)
  }
  function save(state:RecordState){
    const k=key(selected!)
    if(!study)setRecords(prev=>({...prev,[k]:state}))
    if(!mock&&!retry)setProgress(prev=>({...prev,parts:{...prev.parts,[k]:state}}))
  }
  function next(){
    if(study)navigate(group[position+1]?key(group[position+1]):'keywords')
    else {
      I(index+1)
      window.scrollTo(0,0)
    }
  }
  function title(t:Task){
    return lesson.concepts.find(c=>t.activity.conceptIds.includes(c.id))?.title||t.part.id
  }
  async function restore(file:File){
    try{
      const data=parseProgress(await file.text())
      if(confirm('Replace your saved progress and scratchpads with this backup?')){
        localStorage.setItem(storageKey,JSON.stringify(data))
        setProgress(data);switchMode('study');dialog.current?.close();msg('Backup restored.')
      }
    }catch{dialog.current?.close();msg('Could not import this backup. Check the file format and available space.')}
  }
  const active=selected&&(study?progress.parts[key(selected)]:
    records[key(selected)]??(mock?{}:{review:progress.parts[key(selected)]?.review,pad:progress.parts[key(selected)]?.pad}))
  const mastery=concepts.filter(c=>progress.keywords[lesson.id+'/'+c.id]).length
  const examCount=Math.min(10,pool.filter(t=>eligible(t)&&t.part.response.kind!=='steps').length)
  return <>
    <div className={'studio'+(dark?' dark':'')} onClick={()=>menu&&setMenu(false)}>
      <header className="topbar"><div className="shell">
        <div className="brand"><img src="/favicon.svg" alt=""/>Revision Studio</div>
        <nav>{modes.map(([m,text,Icon])=><button key={m} aria-current={mode===m?'page':undefined} onClick={()=>{if(mode!==m)switchMode(m)}}><Icon/>{text}{m==='drill'&&!!due.length&&<b>{due.length}</b>}</button>)}</nav>
        <div className="tools">
          <button className="icon" aria-label="Backup and restore" title="Backup and restore" onClick={()=>dialog.current?.showModal()}><Database/></button>
          <button className="icon" aria-label="Toggle dark mode" title="Toggle theme" onClick={()=>{localStorage.setItem('theme',dark?'light':'dark');setDark(!dark)}}>{dark?<Sun/>:<Moon/>}</button>
        </div>
      </div></header>
      <main className="shell">
        <div className="heading row">
          <div>
            <div className="crumb">4CCS1FC1 <ChevronRight/>{study?<label>{label(lesson.id)} <ChevronDown/>
              <select aria-label="Select lesson" value={lesson.id} onChange={e=>{choose(lessons.find(l=>l.id===e.target.value)!);navigate('')}}>
                {lessons.map(l=><option key={l.id} value={l.id}>{label(l.id)} · {l.title}</option>)}
              </select></label>:'All lessons'}</div>
            <h1>{study?lesson.title:mock?'Mock Exam':'Drill Weak Spots'}</h1>
          </div>
          <div className="actions">
            {!mock&&!inSession&&<><span>Exam Scope</span><div className="segment">{['Exam Only','Full Week'].map((v,i)=>
              <button key={v} aria-pressed={full===!!i} onClick={()=>{scope(!!i);if(selected&&!eligible(selected,!!i))navigate('')}}>{v}</button>)}</div></>}
            {study&&<div className="relative"><button className="printbtn" aria-expanded={menu} onClick={()=>setMenu(!menu)}><Printer/> Print <ChevronDown/></button>
              {menu&&<div className="menu card"><button onClick={()=>setEdition('notes')}><FileText/> Print Guided Notes</button>
                <button onClick={()=>setEdition('workbook')}><PenLine/> Print Blank Workbook</button></div>}</div>}
          </div>
        </div>
        {message&&<div className="row callout" role="status">{message}<button onClick={()=>msg('')}><X/></button></div>}
        <div className={'layout'+(!study||hideSidebar?' single':'')}>
          {study&&<button className="mobile-outline" onClick={()=>showOutline(!outline)}><PanelLeft/> Lesson outline <ChevronDown/></button>}
          {study&&!hideSidebar&&<aside className={'outline card'+(outline?' expanded':'')}>
            <div className="row"><h3>Lesson outline</h3><button className="icon" title="Collapse outline" aria-label="Collapse outline" onClick={()=>hide(true)}><PanelLeft/></button></div>
            <div className="row muted"><span>Progress</span><span>{complete} / {practice.length}</span></div>
            <progress value={complete} max={practice.length||1}/>
            <h4>Learn</h4>
            <button aria-pressed={view==='notes'} onClick={()=>navigate('notes')}><BookOpen/>Guided notes</button>
            {worked.map((t,i)=><button key={key(t)} aria-pressed={selected===t} onClick={()=>navigate(key(t))}><Layers/> Worked example {worked.length>1?i+1:''}</button>)}
            <h4>Practice</h4>
            {practice.map((t,i)=><button key={key(t)} aria-pressed={selected===t} onClick={()=>navigate(key(t))}>
              <span className={progress.parts[key(t)]?.correct?'number done':'number'}>{progress.parts[key(t)]?.correct?<Check/>:i+1}</span>
              {title(t)}{t.part.scope!=='unmarked'?' *':''}{selected===t&&<ChevronRight className="ml-auto"/>}</button>)}
            <hr/>
            <button aria-pressed={view==='keywords'} onClick={()=>navigate('keywords')}><ListChecks/> Keywords <small className="ml-auto">{mastery}/{concepts.length}</small></button>
          </aside>}
          <div className="min-w-0">
            {study&&hideSidebar&&<button className="mb-3" onClick={()=>hide(false)}><PanelLeft/> Show outline</button>}
            {study&&!selected&&<section className="card content stack">
              {view==='keywords'?<><h2>Keywords Mastery Checklist</h2><p>Tick each concept you can explain from memory.</p>
                {concepts.map(c=>{
                  const id=lesson.id+'/'+c.id
                  return <label className="choice" key={id}><input type="checkbox" checked={!!progress.keywords[id]} onChange={e=>setProgress({...progress,keywords:{...progress.keywords,[id]:e.target.checked}})}/>{c.title} <Badge scope={c.scope}/></label>
                })}</>:<><h2>Guided notes</h2>{lesson.objectives.map(s=><p key={s}><M text={s}/></p>)}
                {concepts.map(c=><article className="stack" key={c.id}><h3>{c.title} <Badge scope={c.scope}/></h3><p><M text={c.body}/></p>
                  {c.notation?.map(s=><div className="callout" key={s}><M text={s}/></div>)}
                  {c.figure&&<TeachingFigure d={c.figure}/>}</article>)}</>}
            </section>}
            {!study&&!inSession&&<section className="card content stack intro">
              {mock?<><GraduationCap/><h2>10-question mock exam</h2>
                <p>{examCount} compulsory questions available across {lessons.length} loaded lesson{lessons.length===1?'':'s'}. Exam Only applies throughout. Hints and marks appear after submission.</p>
                <p>Choose all correct options. Wrong selections lose marks within the question, with a minimum of zero.</p>
                <button className="primary" disabled={!examCount} onClick={()=>begin(exam(lessons))}>Start mock exam <ArrowRight/></button></>:
                <><Brain/><h2>{due.length} due for review</h2><p>Recall grades schedule each new review. A grade below 3 brings the question back tomorrow.</p>
                  {!!due.length&&<button className="primary" onClick={()=>begin(due)}>Review due questions</button>}
                  {!!weak.length&&<button onClick={()=>begin(weak,true)}>Retry weak spots ({weak.length})</button>}
                  {!!fresh.length&&<button onClick={()=>begin(fresh)}>Start new cards ({fresh.length}) <ArrowRight/></button>}</>}
            </section>}
            {!study&&inSession&&!selected&&(mock?<Results list={list} records={records} again={()=>begin(exam(lessons))}/>:
              <section className="card content stack"><CheckCircle2/><h2>Review complete</h2><button onClick={()=>switchMode('drill')}>Back to queue</button></section>)}
            {selected&&<Question key={mode+key(selected)} task={selected} state={active??{}} save={save} mode={mode} next={next} last={position===count-1}
              retry={retry} position={(selected.activity.role==='worked'?'Example ':'Question ')+(position+1)+' of '+count}/>}
            {!study&&inSession&&selected&&<div className="row mt-4">
              <button onClick={()=>switchMode(mode)}>End session</button>
              {index>0&&mock&&<button onClick={()=>I(index-1)}>Previous question</button>}</div>}
          </div>
        </div>
      </main>
      <dialog className="card" ref={dialog}><div className="stack"><div className="row"><h3>Backup & restore</h3><button className="icon" onClick={()=>dialog.current?.close()}><X/></button></div>
        <p>Progress, recall schedules and scratchpads are stored in this browser.</p>
        <button onClick={()=>backup(progress)}><Download/> Export Backup JSON</button>
        <label className="choice"><Upload/> Import Backup JSON<input className="sr-only" type="file" accept=".json" onChange={e=>{const file=e.target.files?.[0];if(file)void restore(file);e.target.value=''}}/></label>
      </div></dialog>
    </div>
    {edition&&<Print lesson={lesson} edition={edition} ready={printReady} fail={printFail}/>}
  </>
}
