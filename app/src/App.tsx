import {useState,useEffect,useRef} from 'react'
import {ArrowRight,BookOpen,Brain,Check,ChevronDown,ChevronRight,Database,Download,GraduationCap,LayoutDashboard,ListChecks,Moon,Sun,Upload,X,CalendarClock,Play} from 'lucide-react'
import {lessons} from './lessons'
import {eligible,mockEligible,exam,examMinutes,forecast,key,tasks,tiers,visible,type Task} from './core'
import {backup,empty,loadProgress,parseProgress,storageKey,type RecordState} from './progress'
import {Concept,Refs,Walkthrough} from './Learn'
import {Badge} from './Figure'
import {Question} from './Question'
import {Exam} from './Exam'
import {restoreSession,type Session,sessionKey} from './session'
import './studio.css'

const pool=lessons.flatMap(tasks).filter(t=>t.activity.role==='practice')
const modes=[['home','Dashboard',LayoutDashboard],['learn','Quick Learn',BookOpen],['practice','Practice',ListChecks],['review','Review',Brain],['exam','Mock Exam',GraduationCap]] as const
type Mode=typeof modes[number][0]
const label=(id:string)=>id==='demo'?'Demo lesson':id.replaceAll('_',' ').replace(/^w/,'W')

const downloads=[
  ['Guided_Notes.pdf','Download Revision Guide (PDF)'],
  ['Practice_Workbook.pdf','Download Question Bank & Solutions (PDF)'],
  ['Mock_Exam.pdf','Download Mock Exam (PDF)'],
  ['Offline_Pack.zip','Download Full Offline Pack (.zip)']
] as const
function Downloads({week}:{week:string}){
  const panel=useRef<HTMLDetailsElement>(null)
  useEffect(()=>{
    function outside(e:Event){
      if(panel.current&&!panel.current.contains(e.target as Node))panel.current.open=false
    }
    document.addEventListener('click',outside)
    return ()=>document.removeEventListener('click',outside)
  },[])
  return <details className="downloads" ref={panel} onKeyDown={e=>{
    if(e.key==='Escape'&&panel.current)panel.current.open=false
  }}>
    <summary><Download/>Offline Version Download<ChevronDown/></summary>
    <div className="menu card">
      <strong>{label(week)} · Offline revision</strong>
      {downloads.map(([suffix,title])=>{
        const file=week+'_'+suffix
        return <a key={suffix} download={file} href={import.meta.env.BASE_URL+'downloads/'+week+'/'+file}>{title}</a>
      })}
    </div>
  </details>
}

function ReviewBar({counts}:{counts:number[]}){
  return <div className="card reviewbar"><h3><CalendarClock/> Spaced revision</h3>
    {['Due now','Today','Tomorrow','This week'].map((s,i)=><div key={s} title={['Ready to review','Later today','Tomorrow','Following five days'][i]}>
      <b>{counts[i]}</b>{s}</div>)}</div>
}

export default function App(){
  const [session,setSession]=useState<Session|undefined>(()=>restoreSession(pool.filter(mockEligible)))
  const [paper,newPaper]=useState(()=>session?session.ids.map(id=>pool.find(t=>key(t)===id)!):exam(lessons))
  const [mode,change]=useState<Mode>(session?'exam':'home')
  const [lesson,choose]=useState(lessons[0])
  const [full,scope]=useState(false),[dark,theme]=useState(()=>localStorage.getItem('theme')==='dark')
  const [loaded]=useState(()=>{try{return loadProgress()}catch{return null}})
  const [progress,save]=useState(loaded??empty)
  const [message,msg]=useState(loaded?'':'Could not read your progress. Import a valid backup.')
  const [index,go]=useState(0),[keywords,checklist]=useState(false)
  const [now,tick]=useState(()=>Date.now())
  const [queue,setQueue]=useState<Task[]>([]),[retry,retryMode]=useState(false)
  const [attempt,record]=useState<RecordState>()
  const dialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>{
    const timer=setInterval(()=>tick(Date.now()),10000)
    return ()=>clearInterval(timer)
  },[])
  useEffect(()=>{
    if(!loaded&&progress===empty)return
    try{localStorage.setItem(storageKey,JSON.stringify(progress))}
    catch{queueMicrotask(()=>msg('Local storage is full. Export a backup to keep your progress.'))}
  },[progress,loaded])
  const concepts=lesson.concepts.filter(c=>visible(c.scope,full))
  const all=tasks(lesson).filter(t=>eligible(t,full))
  const worked=all.filter(t=>t.activity.role==='worked')
  const tier=(t:Task)=>eligible(t)?tiers.indexOf(t.part.difficulty):3
  const practice=all.filter(t=>t.activity.role==='practice').sort((a,b)=>tier(a)-tier(b))
  const learnt=concepts.filter(c=>progress.keywords[lesson.id+'/'+c.id]).length
  const correct=practice.filter(t=>progress.parts[key(t)]?.correct).length
  const available=pool.filter(t=>eligible(t,full))
  const dueAt=(t:Task)=>{
    const s=progress.parts[key(t)]
    return s?.review?.due??(s?.correct===false?0:Infinity)
  }
  const due=available.filter(t=>dueAt(t)<=now)
  const fresh=available.filter(t=>dueAt(t)===Infinity)
  const weak=available.filter(t=>(progress.parts[key(t)]?.review?.grade??5)<3)
  const counts=forecast(available.map(dueAt),now)
  const learn=mode==='learn',review=mode==='review',home=mode==='home',mock=mode==='exam'
  const running=session&&!session.complete
  const cards=review?queue:learn?worked:practice
  const active=cards[learn?index-concepts.length:index]
  const selected=learn?concepts[index]:undefined
  const length=cards.length+(learn?concepts.length:0)
  function jump(i:number){
    go(i);record(undefined);checklist(false);window.scrollTo(0,0)
  }
  function switchMode(m:Mode,i=0){
    if(running&&m!=='exam')return
    if(session?.complete&&m!=='exam'){
      sessionStorage.removeItem(sessionKey)
      setSession(undefined);newPaper(exam(lessons))
    }
    tick(Date.now());change(m);jump(i);setQueue([]);retryMode(false)
    if(m==='review')setQueue(available.filter(t=>dueAt(t)<=Date.now()))
  }
  function next(){
    if(index+1<length)jump(index+1)
    else if(learn)switchMode('practice')
    else if(review){jump(0);setQueue([]);retryMode(false)}
    else checklist(true)
  }
  function update(state:RecordState){
    if(review)record(state)
    if(!retry)save(prev=>({...prev,parts:{...prev.parts,[key(active)]:state}}))
  }
  async function restore(file:File){
    try{
      const data=parseProgress(await file.text())
      if(confirm('Replace your saved progress with this backup?')){
        localStorage.setItem(storageKey,JSON.stringify(data))
        save(data);switchMode('home');msg('Backup restored.')
      }
    }catch{msg('Could not import this backup. Check the file and available space.')}
    dialog.current?.close()
  }
  const first=concepts[0]
  const info=[
    ['learn','Quick Learn',BookOpen,concepts.length+' concepts · ~'+(concepts.reduce((n,c)=>n+c.estimatedMinutes,0)+worked.reduce((n,t)=>n+t.part.estimatedMinutes,0))+' min'],
    ['practice','Practice Questions',ListChecks,correct+' of '+practice.length+' correct'],
    ['review','Spaced Review Due',Brain,due.length+' due · '+fresh.length+' new'],
    ['exam','Mock Exam',GraduationCap,paper.length+' questions · '+examMinutes(paper.length)+' min']
  ] as const
  const outline=[...(learn?concepts.map(c=>({title:c.title,minutes:c.estimatedMinutes,done:progress.keywords[lesson.id+'/'+c.id]})):[]),
    ...cards.map(t=>({title:[t.part.id,t.activity.givens].filter(Boolean).join(' · '),minutes:t.part.estimatedMinutes,done:progress.parts[key(t)]?.correct}))]
  return <>
    <div className={'studio'+(dark?' dark':'')}>
      <header className="topbar"><div className="shell">
        <div className="brand"><img src="/favicon.svg" alt=""/>Revision Studio</div>
        <nav>{modes.map(([m,title,Icon])=><button key={m} disabled={!!running&&m!=='exam'} aria-current={mode===m?'page':undefined} onClick={()=>switchMode(m)}><Icon/>{title}</button>)}</nav>
        <div className="tools">
          {!running&&<button className="icon" aria-label="Backup and restore" title="Backup and restore" onClick={()=>dialog.current?.showModal()}><Database/></button>}
          <button className="icon" aria-label="Toggle dark mode" onClick={()=>{localStorage.setItem('theme',dark?'light':'dark');theme(!dark)}}>{dark?<Sun/>:<Moon/>}</button>
        </div>
      </div></header>
      <main className="shell">
        <div className="heading row">
          <div><div className="crumb">4CCS1FC1 <ChevronRight/>{mock||review?'All lessons':
            <label>{label(lesson.id)} <ChevronDown/><select aria-label="Select lesson" value={lesson.id} onChange={e=>{choose(lessons.find(l=>l.id===e.target.value)!);jump(0)}}>
              {lessons.map(l=><option key={l.id} value={l.id}>{label(l.id)} · {l.title}</option>)}</select></label>}</div>
            <h1>{mock?'Mock Exam':review?'Spaced Review':lesson.title}</h1></div>
          <div className="actions">
            {!mock&&<><span>Exam Scope</span><div className="segment">{['Exam Only','Full Week'].map((v,i)=>
              <button key={v} aria-pressed={full===!!i} onClick={()=>{scope(!!i);jump(0);setQueue([]);retryMode(false)}}>{v}</button>)}</div></>}
            {!running&&<Downloads week={lesson.week}/>}
          </div>
        </div>
        {message&&<div className="row callout" role="status">{message}<button onClick={()=>msg('')}><X/></button></div>}
        {home&&<div className="stack dashboard">
          <div className="launch">{info.map(([m,title,Icon,detail])=><button key={m} onClick={()=>switchMode(m)}>
            <span><Icon/></span><ArrowRight/><h3>{title}</h3><small>{detail}</small>
          </button>)}</div>
          <ReviewBar counts={counts}/>
          <div className="feature card">
            <div className="stack">
              <h4><Play/> Visual walkthrough</h4>
              <h2>{first?.title??lesson.title}</h2>
              <p>{first?.plainEnglish??lesson.objectives[0]}</p>
              <Refs info={first??lesson}/>
              <button className="primary" onClick={()=>switchMode('learn')}>Open Quick Learn <ArrowRight/></button>
            </div>
            {first&&<Walkthrough key={lesson.id} d={first.figure} steps={first.animationSteps}/>}
          </div>
          <div className="row overview flex-wrap"><strong>Full lesson</strong><Refs info={lesson}/>
            <span>Read ~{lesson.readingMinutes} min · Practice ~{lesson.practiceMinutes} min</span>
            <button onClick={()=>{switchMode('learn');checklist(true)}}><ListChecks/> Keywords {learnt}/{concepts.length}</button>
          </div>
        </div>}
        {mock&&<Exam list={paper} session={session} setSession={setSession} again={()=>{setSession(undefined);newPaper(exam(lessons))}}/>}
        {review&&<ReviewBar counts={counts}/>}
        {review&&!queue.length&&<section className="card intro content stack mt-4">
          <h2>{due.length?due.length+' due now':'You’re up to date'}</h2>
          <p>Rate a question after checking it. Again brings it back in ten minutes. Stronger recall earns a longer interval.</p>
          {!!due.length&&<button className="primary" onClick={()=>setQueue(due)}>Review due cards ({due.length})</button>}
          {!!fresh.length&&<button onClick={()=>setQueue(fresh)}>Start new cards ({fresh.length})</button>}
          {!!weak.length&&<button onClick={()=>{retryMode(true);setQueue(weak)}}>Retry weak spots ({weak.length})</button>}
        </section>}
        {!home&&!mock&&(!review||!!queue.length)&&<div className={'layout'+(review?' single mt-4':'')}>
          {!review&&<aside className="outline card">
            <div className="row"><h3>{learn?'Quick Learn':'Practice Questions'}</h3></div>
            <div className="row muted"><span>{learn?'Mastered':'Correct'}</span><span>{learn?learnt:correct} / {learn?concepts.length:practice.length}</span></div>
            <progress value={learn?learnt:correct} max={(learn?concepts.length:practice.length)||1}/>
            <hr/>
            {outline.map((item,i)=><button key={i} aria-pressed={!keywords&&i===index} onClick={()=>jump(i)}>
              <span className={item.done?'number done':'number'}>{item.done?<Check/>:i+1}</span>{item.title}
              <small className="ml-auto">{item.minutes}m</small></button>)}
            <hr/>
            <button aria-pressed={keywords} onClick={()=>checklist(true)}><ListChecks/> Keywords <small className="ml-auto">{learnt}/{concepts.length}</small></button>
          </aside>}
          <div className="min-w-0">
            {keywords?<section className="card content stack"><h2>Keywords Mastery Checklist</h2>
              {concepts.map(c=>{
                const id=lesson.id+'/'+c.id
                return <label className="choice" key={id}><input type="checkbox" checked={!!progress.keywords[id]} onChange={e=>save({...progress,keywords:{...progress.keywords,[id]:e.target.checked}})}/>{c.title} <Badge scope={c.scope}/></label>
              })}</section>:selected?<><Concept key={lesson.id+selected.id} c={selected}/>
                <div className="row mt-4"><button disabled={!index} onClick={()=>jump(index-1)}>Previous</button><button className="primary" onClick={next}>Next <ArrowRight/></button></div></>:active?
              <Question key={key(active)+mode} task={active} mode={mode} retry={retry} save={update} next={next} last={index===length-1}
                position={(learn?'Worked example':active.part.difficulty)+' · '+(index+1)+' / '+length}
                state={review?attempt??{review:progress.parts[key(active)]?.review}:progress.parts[key(active)]??{}}/>:<p>No items in this scope.</p>}
            {review&&<button className="mt-3" onClick={()=>{setQueue([]);jump(0);retryMode(false)}}>Back to review plan</button>}
          </div>
        </div>}
      </main>
      <dialog className="card" ref={dialog}><div className="stack"><div className="row"><h3>Backup & restore</h3><button className="icon" onClick={()=>dialog.current?.close()}><X/></button></div>
        <p>Progress and review schedules are saved in this browser.</p>
        <button onClick={()=>backup(progress)}><Download/> Export Backup JSON</button>
        <label className="choice"><Upload/> Import Backup JSON<input className="sr-only" type="file" accept=".json" onChange={e=>{const f=e.target.files?.[0];if(f)void restore(f);e.target.value=''}}/></label>
      </div></dialog>
    </div>
  </>
}
