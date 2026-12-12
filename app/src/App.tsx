import {Fragment,useState,useEffect,useRef} from 'react'
import {ArrowRight,BookOpen,Brain,Check,ChevronDown,ChevronRight,Database,Download,GraduationCap,LayoutDashboard,ListChecks,Moon,Sun,Upload,X,CalendarClock,Play} from 'lucide-react'
import {current,modules,downloadRoot} from './modules'
import {Generator} from './Prompts'
import {lessons} from './lessons'
import {eligible,mockEligible,exam,examMinutes,forecast,key,tasks,tiers,visible,type Task} from './core'
import {backup,empty,loadProgress,parseProgress,storageKey,type RecordState} from './progress'
import {Concept,Refs,Walkthrough} from './Learn'
import {Badge} from './Figure'
import {topicTitle} from './topicTitle'
import {Question} from './Question'
import {Exam} from './Exam'
import {restoreSession,type Session,sessionKey} from './session'
import './studio.css'

const pool=lessons.flatMap(tasks).filter(t=>t.activity.role==='practice')
const modes=[['home','Dashboard',LayoutDashboard],['learn','Quick Learn',BookOpen],['practice','Practice',ListChecks],['review','Review',Brain],['exam','Mock Exam',GraduationCap]] as const
type Mode=typeof modes[number][0]
const label=(id:string)=>id==='demo'?'Demo lesson':id.replaceAll('_',' ').replace(/^w/,'W')

const downloads=[
  ['Guided_Notes.pdf','Revision Guide (PDF)'],
  ['Practice_Workbook.pdf','Question Bank & Detailed Solutions (PDF)'],
  ['Mock_Exam.pdf','Mock Exam (PDF)'],
  ['Offline_Pack.zip','Full Offline Pack (.zip)']
] as const
function Downloads({week}:{week:string}){
  return <section className="downloads card">
    <h3><Download/> Offline Version Download · {label(week)}</h3>
    <div>{downloads.map(([suffix,title])=>{
      const file=week+'_'+suffix
      return <a key={suffix} download={file} href={downloadRoot+week+'/'+file}>{title}</a>
    })}</div>
  </section>
}

function ReviewBar({counts}:{counts:number[]}){
  return <div className="card reviewbar"><h3><CalendarClock/> Spaced revision</h3>
    {['Due now','Today','Tomorrow','This week'].map((s,i)=><div key={s} title={['Ready to review','Later today','Tomorrow','Following five days'][i]}>
      <b>{counts[i]}</b>{s}</div>)}</div>
}

export default function App(){
  const [session,setSession]=useState<Session|undefined>(()=>restoreSession(pool.filter(mockEligible)))
  const [paper,newPaper]=useState(()=>session?session.ids.map(id=>pool.find(t=>key(t)===id)!):current.exams[0]?.list??exam(lessons))
  const selectedExam=current.exams.find(e=>e.list.length===paper.length&&e.list.every((t,i)=>key(t)===key(paper[i])))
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
  const picker=useRef<HTMLInputElement>(null)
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
  useEffect(()=>{
    const row=document.querySelector<HTMLElement>('.outline [aria-pressed=true]')
    const panel=row?.parentElement
    if(!row||!panel)return
    const offset=row.getBoundingClientRect().top-panel.getBoundingClientRect().top
    if(offset<0||offset+row.offsetHeight>panel.clientHeight)
      panel.scrollTop+=offset-panel.clientHeight/2
  },[mode,index,keywords,lesson,full])
  function jump(i:number){
    go(i);record(undefined);checklist(false);window.scrollTo(0,0)
  }
  function switchMode(m:Mode,i=0){
    if(running&&m!=='exam')return
    if(m==='exam'&&mode!=='exam')newPaper(current.exams.find(e=>e.week===lesson)?.list??exam([lesson]))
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
    if(!retry)changed()
    if(!retry)save(prev=>({...prev,parts:{...prev.parts,[key(active)]:state}}))
  }
  const stampKey=storageKey+':backup'
  const [stamp,setStamp]=useState(()=>localStorage.getItem(stampKey))
  function stampBackup(){
    backup(progress)
    const value=new Date().toISOString()
    localStorage.setItem(stampKey,value)
    setStamp(value)
  }
  function changed(){
    if(stamp){localStorage.removeItem(stampKey);setStamp(null)}
  }
  async function restore(file:File){
    try{
      const data=parseProgress(await file.text())
      const cards=Object.keys(data.parts)
      const weeks=new Set([...cards,...Object.keys(data.keywords)].map(k=>k.split('/')[0]))
      const summary=cards.length+' cards across '+weeks.size+' week(s) · '+Object.values(data.keywords).filter(Boolean).length+' mastered keywords'
      if(!confirm('Replace saved '+current.code+' progress? '+summary))return
      localStorage.setItem(storageKey,JSON.stringify(data))
      changed();save(data);switchMode('home');msg('Backup restored. '+summary)
    }catch{msg('Could not restore. Choose a valid '+current.code+' backup and check available space.')}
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
    ...cards.map(t=>({title:[t.part.id,topicTitle(t)].filter(Boolean).join(' · '),minutes:t.part.estimatedMinutes,done:progress.parts[key(t)]?.correct}))]
  return <>
    <div className={'studio'+(dark?' dark':'')}>
      <header className="topbar"><div className="shell">
        <div className="brand"><img src="/favicon.svg" alt=""/>Revision Studio</div>
        <nav>{modes.map(([m,title,Icon])=><button key={m} disabled={!!running&&m!=='exam'} aria-current={mode===m?'page':undefined} onClick={()=>switchMode(m)}><Icon/>{title}</button>)}</nav>
        <div className="tools">
          {!running&&<button className="backup" title="Backup and restore" onClick={()=>dialog.current?.showModal()}><Database/> Backup Progress</button>}
          <button className="icon" aria-label="Toggle dark mode" onClick={()=>{localStorage.setItem('theme',dark?'light':'dark');theme(!dark)}}>{dark?<Sun/>:<Moon/>}</button>
        </div>
      </div></header>
      <main className="shell">
        <div className="heading row">
          <div><div className="crumb"><label>{current.code} · {current.name} <ChevronDown/>
            <select aria-label="Module Switcher" disabled={!!running} value={current.slug} onChange={e=>{
              sessionStorage.setItem('studio:module',e.target.value);location.reload()
            }}>{modules.map(m=><option key={m.slug} value={m.slug}>{m.code} · {m.name}</option>)}</select></label> <ChevronRight/>{review||session?'All lessons':
            <label>{label(lesson.id)} <ChevronDown/><select aria-label="Select lesson" value={lesson.id} onChange={e=>{const nextLesson=lessons.find(l=>l.id===e.target.value)!
              choose(nextLesson);jump(0)
              if(mock)newPaper(current.exams.find(x=>x.week===nextLesson)?.list??exam([nextLesson]))}}>
              {lessons.map(l=><option key={l.id} value={l.id}>{label(l.id)} · {l.title}</option>)}</select></label>}</div>
            <h1>{mock?'Mock Exam':review?'Spaced Review':lesson.title}</h1></div>
          <div className="actions">
            {!mock&&<><span>Exam Scope</span><div className="segment">{['Exam Only','Full Week'].map((v,i)=>
              <button key={v} aria-pressed={full===!!i} onClick={()=>{scope(!!i);jump(0);setQueue([]);retryMode(false)}}>{v}</button>)}</div></>}

          </div>
        </div>
        {!running&&!review&&<Downloads week={lesson.week}/>}
        {(home||mode==='practice')&&<Generator key={lesson.id} lesson={lesson}/>}
        {mock&&!session&&<section className="card papers">
          <h3>Choose a paper</h3>
          <div className="flex flex-wrap gap-2">{current.exams.map(e=><button key={e.id} aria-pressed={selectedExam===e} onClick={()=>{
            newPaper(e.list);if(e.week)choose(e.week)
          }}>{e.title}</button>)}
          <button aria-pressed={!selectedExam} onClick={()=>newPaper(exam(lessons))}>Shuffle all weeks</button></div>
          <p>Coverage · {[...new Set(paper.map(t=>label(t.lesson.week)+' · '+t.lesson.title))].join(', ')}</p>
          {selectedExam&&<a download href={downloadRoot+(selectedExam.week?selectedExam.id:'mocks')+'/'+selectedExam.id+'_Mock_Exam.pdf'}>{selectedExam.title} · PDF &amp; mark scheme</a>}
        </section>}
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
        {mock&&<Exam revisit={(l,c)=>{
          choose(l);scope(false)
          switchMode('learn',l.concepts.filter(item=>visible(item.scope,false)).indexOf(c))
        }} list={paper} session={session} setSession={setSession} again={()=>{setSession(undefined);newPaper(exam(lessons))}}/>}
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
            <div className="row muted"><span>{learn?'Concepts mastered':'Correct'}</span><span>{learn?learnt:correct} / {learn?concepts.length:practice.length}</span></div>
            <progress value={learn?learnt:correct} max={(learn?concepts.length:practice.length)||1}/>
            <hr/>
            {outline.map((item,i)=><Fragment key={i}>
              {learn&&i===concepts.length&&<div className="row muted">Worked examples ({worked.length})</div>}
              <button aria-pressed={!keywords&&i===index} onClick={()=>jump(i)}>
              <span className={item.done?'number done':'number'}>{item.done?<Check/>:i+1}</span><span className="item-title" title={item.title}>{item.title}</span>
              <small className="ml-auto">{item.minutes}m</small></button></Fragment>)}
            <hr/>
            <button aria-pressed={keywords} onClick={()=>checklist(true)}><ListChecks/> Keywords <small className="ml-auto">{learnt}/{concepts.length}</small></button>
          </aside>}
          <div className="min-w-0">
            {keywords?<section className="card content stack"><h2>Keywords Mastery Checklist</h2>
              {concepts.map(c=>{
                const id=lesson.id+'/'+c.id
                return <label className="choice" key={id}><input type="checkbox" checked={!!progress.keywords[id]} onChange={e=>{changed();save({...progress,keywords:{...progress.keywords,[id]:e.target.checked}})}}/>{c.title} <Badge scope={c.scope}/></label>
              })}</section>:selected?<><Concept lesson={lesson} key={lesson.id+selected.id} c={selected}/>
                <div className="row mt-4"><button disabled={!index} onClick={()=>jump(index-1)}>Previous</button><button className="primary" onClick={next}>Next <ArrowRight/></button></div></>:active?
              <Question key={key(active)+mode} task={active} mode={mode} retry={retry} save={update} next={next} last={index===length-1}
                position={(learn?'Worked example':active.part.difficulty)+' · '+(index+1-(learn?concepts.length:0))+' / '+cards.length}
                state={review?attempt??{review:progress.parts[key(active)]?.review}:progress.parts[key(active)]??{}}/>:<p>No items in this scope.</p>}
            {review&&<button className="mt-3" onClick={()=>{setQueue([]);jump(0);retryMode(false)}}>Back to review plan</button>}
          </div>
        </div>}
      </main>
      <dialog className="card" ref={dialog}><div className="stack"><div className="row"><h3>Backup & restore</h3><button aria-label="Close backup" className="icon" onClick={()=>dialog.current?.close()}><X/></button></div>
        <p>{current.code} progress lives in this browser. Save a copy before moving to another device.</p>
        <span className="pill" role="status">{stamp?'Last backed up · '+new Date(stamp).toLocaleString():'Save a backup to protect your latest progress.'}</span>
        <button className="primary" onClick={stampBackup}><Download/> Download Backup (.json)</button>
        <button className="drop" onClick={()=>picker.current?.click()} onDragOver={e=>e.preventDefault()} onDrop={e=>{
          e.preventDefault()
          const f=e.dataTransfer.files[0]
          if(f)void restore(f)
        }}><Upload/> Restore From Backup (.json)<small>Choose a file or drop it here</small></button>
        <input ref={picker} hidden type="file" accept=".json" onChange={e=>{const f=e.target.files?.[0];if(f)void restore(f);e.target.value=''}}/>
      </div></dialog>
    </div>
  </>
}
