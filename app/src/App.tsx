import {Fragment,useState,useEffect,useRef} from 'react'
import {ArrowLeft,ArrowRight,BookOpen,Brain,ChevronDown,ChevronRight,Database,Download,GraduationCap,LayoutDashboard,ListChecks,Moon,Sun,Upload,X,CalendarClock,Play,Menu,Search} from 'lucide-react'
import {current,modules,downloadRoot} from './modules'
import {Generator} from './Prompts'
import {lessons} from './lessons'
import {eligible,mockEligible,exam,forecast,key,tasks,tiers,visible,type Task} from './core'
import {backup,empty,loadProgress,parseProgress,storageKey,type RecordState} from './progress'
import {Concept,Refs,Walkthrough} from './Learn'
import {Badge} from './Figure'
import {sidebarLabel,topicTitle} from './topicTitle'
import {Question} from './Question'
import {Exam} from './Exam'
import {restoreSession,type Session,sessionKey} from './session'
import {Scratchpad} from './Scratchpad'
import {ReadinessAnalytics,SprintBuilder,MistakeBank} from './DashboardTools'
import {SearchPalette,ReferencePage} from './DiscoveryViews'
import {SprintRun} from './SprintRun'
import type {SearchResult} from './discovery'
import './studio.css'

const pool=lessons.flatMap(tasks).filter(t=>t.activity.role==='practice')
const modes=[['learn','Quick Learn',BookOpen],['practice','Practice',ListChecks],['review','Review',Brain],['exam','Mock Exams',GraduationCap]] as const
type Mode=typeof modes[number][0]|'sprint'|'reference'
const label=(id:string)=>id==='demo'?'Demo lesson':/^week_\d+$/.test(id)?'Week '+Number(id.slice(5)):id.replaceAll('_',' ').replace(/^w/,'W')
type PracticeFilter='all'|'official'|'extra'|'unanswered'|'retry'|'flagged'

const downloads=[
  ['Guided_Notes.pdf','Revision Guide (PDF)'],
  ['Practice_Workbook.pdf','Question Bank & Detailed Solutions (PDF)'],
  ['Mock_Exam.pdf','Mock Exam (PDF)'],
  ['Offline_Pack.zip','Full Offline Pack (.zip)']
] as const
function Downloads({week}:{week:string}){
  return <section className="downloads card" data-download-week={week}>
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
  const mockPaper=session?.complete?session.ids.map(id=>pool.find(t=>key(t)===id)!).filter(Boolean):paper
  const selectedExam=current.exams.find(e=>e.list.length===mockPaper.length&&e.list.every((t,i)=>key(t)===key(mockPaper[i])))
  const [mode,change]=useState<Mode|'home'>(session&&!session.complete?'exam':'home')
  const [lesson,choose]=useState(lessons[0])
  const [full,scope]=useState(false),[dark,theme]=useState(()=>localStorage.getItem('theme')==='dark')
  const [loaded]=useState(()=>{try{return loadProgress()}catch{return null}})
  const [progress,save]=useState(loaded??empty)
  const [message,msg]=useState(loaded?'':'Could not read your progress. Import a valid backup.')
  const [index,go]=useState(0),[keywords,checklist]=useState(false)
  const [now,tick]=useState(()=>Date.now())
  const [queue,setQueue]=useState<Task[]>([]),[retry,retryMode]=useState(false)
  const [attempt,record]=useState<RecordState>()
  const [practiceFilter,setPracticeFilter]=useState<PracticeFilter>('all')
  const [drawerOpen,setDrawerOpen]=useState(false)
  const [crossedOut,setCrossedOut]=useState<Record<string,string[]>>({})
  const [scratchpadOpen,setScratchpadOpen]=useState(false)
  const [scratchpadKey,setScratchpadKey]=useState('')
  const [searchOpen,setSearchOpen]=useState(false)
  const [sprintTasks,setSprintTasks]=useState<Task[]>([])
  const [sprintDeadline,setSprintDeadline]=useState<number|undefined>()
  const [sprintComplete,setSprintComplete]=useState(false)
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
  const learn=mode==='learn',review=mode==='review',home=mode==='home',mock=mode==='exam',sprint=mode==='sprint',reference=mode==='reference'
  const running=session&&!session.complete
  const sprintRunning=sprint&&!!sprintTasks.length&&!sprintComplete
  useEffect(()=>{
    function shortcut(e:KeyboardEvent){
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){
        e.preventDefault()
        if(!running&&!sprintRunning)setSearchOpen(true)
      }
    }
    document.addEventListener('keydown',shortcut)
    return ()=>document.removeEventListener('keydown',shortcut)
  },[running,sprintRunning])
  const filteredPractice=practice.filter(t=>{
    const state=progress.parts[key(t)]
    if(practiceFilter==='official')return t.part.origin==='official'
    if(practiceFilter==='extra')return t.part.origin==='generated'
    if(practiceFilter==='unanswered')return !state?.submitted
    if(practiceFilter==='retry')return state?.correct===false||(state?.review?.grade??5)<3
    if(practiceFilter==='flagged')return !!state?.flagged
    return true
  })
  const cards=sprint?sprintTasks:review?queue:learn?worked:filteredPractice
  const active=cards[learn?index-concepts.length:index]
  const selected=learn?concepts[index]:undefined
  const length=cards.length+(learn?concepts.length:0)
  useEffect(()=>{
    const row=document.querySelector<HTMLElement>('.outline-item[aria-pressed=true]')
    const panel=row?.parentElement
    if(!row||!panel)return
    const offset=row.getBoundingClientRect().top-panel.getBoundingClientRect().top
    if(offset<0||offset+row.offsetHeight>panel.clientHeight)
      panel.scrollTop+=offset-panel.clientHeight/2
  },[mode,index,keywords,lesson,full])
  function jump(i:number){
    go(i);record(undefined);checklist(false);setDrawerOpen(false);window.scrollTo(0,0)
  }
  function switchMode(m:Mode|'home',i=0){
    if(running&&m!=='exam')return
    if(sprintRunning&&m!=='sprint')return
    if(m==='sprint'&&!sprintTasks.length)return
    if(m==='exam'&&mode!=='exam')newPaper(current.exams.find(e=>e.week===lesson)?.list??exam([lesson]))
    if(session?.complete&&m!=='exam'){
      sessionStorage.removeItem(sessionKey)
      setSession(undefined);newPaper(exam(lessons))
    }
    tick(Date.now());change(m);jump(i);setQueue([]);retryMode(false);setDrawerOpen(false)
    if(m==='practice')setCrossedOut({})
    if(m==='review')setQueue(available.filter(t=>dueAt(t)<=Date.now()))
  }
  function chooseWeek(id:string){
    if(running)return
    const nextLesson=lessons.find(l=>l.id===id)
    if(!nextLesson)return
    choose(nextLesson);scope(false);setPracticeFilter('all');jump(0)
    if(mock&&!session?.complete)newPaper(current.exams.find(e=>e.week===nextLesson)?.list??exam([nextLesson]))
  }
  function launchLesson(target:typeof lesson,m:'learn'|'practice'){
    choose(target);scope(false);setPracticeFilter('all');switchMode(m)
  }
  function startSprint(items:Task[],minutes:number){
    setSprintTasks(items);setSprintDeadline(minutes?Date.now()+minutes*60000:undefined);setSprintComplete(false)
    setQueue([]);retryMode(false);change('sprint');jump(0);setCrossedOut({})
  }
  function next(){
    if(index+1<length)jump(index+1)
    else if(learn)switchMode('practice')
    else if(review){jump(0);setQueue([]);retryMode(false)}
    else checklist(true)
  }
  function updateTask(task:Task,state:RecordState,forceAttempt=false){
    if(review){
      record(state)
      if(!retry&&state.rated&&state.review){
        changed()
        save(prev=>{
          const id=key(task),existing=prev.parts[id]??{}
          return {...prev,parts:{...prev.parts,[id]:{...existing,review:state.review,rated:true}}}
        })
      }
      return
    }
    if(!retry){
      changed();save(prev=>{
        const id=key(task),existing=prev.parts[id]??{}
        const fresh=state.submitted===true&&(forceAttempt||existing.submitted!==true)
        const history=fresh?[...(existing.history??[]),{at:Date.now(),correct:!!state.correct,confidence:state.confidence,answer:state.answer}].slice(-100):state.history??existing.history
        return {...prev,parts:{...prev.parts,[id]:{...existing,...state,...(fresh?{history,attempts:(existing.attempts??0)+1}:{})}}}
      })
    }
  }
  function update(state:RecordState){if(active)updateTask(active,state)}
  function toggleFlag(task:Task){
    changed();save(prev=>{const id=key(task),existing=prev.parts[id]??{};return {...prev,parts:{...prev.parts,[id]:{...existing,flagged:!existing.flagged}}}})
  }
  function recordMockOutcome(task:Task,state:RecordState,correct:boolean){
    changed();save(prev=>{
      const id=key(task),existing=prev.parts[id]??{}
      const history=[...(existing.history??[]),{at:Date.now(),correct,confidence:state.confidence,answer:state.answer}].slice(-100)
      return {...prev,parts:{...prev.parts,[id]:{...existing,...state,flagged:existing.flagged,review:existing.review,rated:existing.rated,
        attempts:(existing.attempts??0)+1,history}}}
    })
  }
  function setQuestionCrossed(task:Task,ids:string[]){setCrossedOut(prev=>({...prev,[key(task)]:ids}))}
  function toggleScratchpadFor(id:string){
    if(scratchpadOpen&&scratchpadKey===id){setScratchpadOpen(false);return}
    setScratchpadKey(id);setScratchpadOpen(true)
  }
  function navigateSearch(result:SearchResult){
    const target=lessons.find(item=>item.id===result.lesson.id)
    if(!target)return
    choose(target);scope(true);setPracticeFilter('all');setQueue([]);retryMode(false);setCrossedOut({})
    if(result.kind==='concept'){
      change('learn');jump(target.concepts.findIndex(c=>c.id===result.targetId))
    }else if(result.kind==='worked'){
      const workedTasks=tasks(target).filter(t=>eligible(t,true)&&t.activity.role==='worked')
      change('learn');jump(target.concepts.length+workedTasks.findIndex(t=>t.part.id===result.targetId))
    }else{
      const questionTasks=tasks(target).filter(t=>eligible(t,true)&&t.activity.role==='practice')
        .sort((a,b)=>(tiers.indexOf(a.part.difficulty))-(tiers.indexOf(b.part.difficulty)))
      change('practice');jump(questionTasks.findIndex(t=>t.part.id===result.targetId))
    }
    setSearchOpen(false);window.scrollTo(0,0)
  }
  function openTask(task:Task){
    const target=lessons.find(item=>item.id===task.lesson.id)
    if(!target)return
    const ordered=tasks(target).filter(t=>eligible(t,true)&&t.activity.role==='practice')
      .sort((a,b)=>tiers.indexOf(a.part.difficulty)-tiers.indexOf(b.part.difficulty))
    choose(target);scope(true);setPracticeFilter('all');change('practice');jump(ordered.findIndex(t=>t.part.id===task.part.id))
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
  useEffect(()=>{
    if(!selected||!learn||keywords)return
    function shortcut(e:KeyboardEvent){
      if(e.altKey||e.ctrlKey||e.metaKey||!(e.target instanceof HTMLElement)||e.target.matches('input,textarea,select')||document.querySelector('dialog[open]'))return
      if(e.key==='ArrowLeft'){e.preventDefault();jump(Math.max(0,index-1))}
      if(e.key==='ArrowRight'){e.preventDefault();jump(Math.min(length-1,index+1))}
      if(e.key==='Enter'&&!e.target.closest('button')){e.preventDefault();next()}
    }
    document.addEventListener('keydown',shortcut)
    return ()=>document.removeEventListener('keydown',shortcut)
  })
  const outline=[...(learn?concepts.map(c=>({title:sidebarLabel(c.title),minutes:c.estimatedMinutes,done:progress.keywords[lesson.id+'/'+c.id],incorrect:false,id:c.id})):[]),
    ...cards.map(t=>{const state=progress.parts[key(t)];return {title:[t.part.id,topicTitle(t)].filter(Boolean).join(' · '),minutes:t.part.estimatedMinutes,done:state?.correct===true,incorrect:!!state?.submitted&&state.correct===false,id:t.part.id}})]
  return <>
    <div className={'studio'+(dark?' dark':'')}>
      <header className="topbar"><div className="shell">
        <div className="topbar-left">
          <label className="module-switch"><span>{current.code}</span><ChevronDown/>
            <select aria-label="Module Switcher" disabled={!!running||sprintRunning} value={current.slug} onChange={e=>{
              sessionStorage.setItem('studio:module',e.target.value);location.reload()
            }}>{modules.map(m=><option key={m.slug} value={m.slug}>{m.code} · {m.name}</option>)}</select>
          </label>
          <button className="all-weeks" disabled={!!running||sprintRunning} onClick={()=>switchMode('home')}><LayoutDashboard/> Dashboard / All Weeks</button>
          <label className="quick-week" title="Quick Week Switcher"><span>{label(lesson.id)}</span><ChevronDown/>
            <select aria-label="Quick Week Switcher" disabled={!!running||sprintRunning} value={lesson.id} onChange={e=>chooseWeek(e.target.value)}>
              {lessons.map(l=><option key={l.id} value={l.id}>{label(l.id)} · {l.title}</option>)}
            </select>
          </label>
        </div>
        <nav aria-label="Study modes">{modes.map(([m,title,Icon])=><button key={m} disabled={!!running&&m!=='exam'||sprintRunning} aria-current={mode===m?'page':undefined} onClick={()=>switchMode(m)}>
          <Icon/>{title}{m==='review'&&due.length>0&&<b title="Cards due now">{due.length}</b>}{m==='practice'&&<b title="Correct practice questions">{correct}/{practice.length}</b>}
        </button>)}</nav>
        <div className="tools">
          {!running&&!sprintRunning&&<button className="search-trigger" aria-label="Search all weeks" title="Search all weeks · Ctrl K" onClick={()=>setSearchOpen(true)}><Search/> Search <kbd>Ctrl K</kbd></button>}
          {!running&&!sprintRunning&&<button className="backup" title="Backup and restore" onClick={()=>dialog.current?.showModal()}><Database/><span>Backup Progress<small>{stamp?'Backup saved':'Not backed up'}</small></span></button>}
          <button className="icon" aria-label="Toggle dark mode" onClick={()=>{localStorage.setItem('theme',dark?'light':'dark');theme(!dark)}}>{dark?<Sun/>:<Moon/>}</button>
        </div>
      </div></header>
      <main className="shell">
        {!reference&&<div className="heading row">
          <div><div className="crumb">{current.code} <ChevronRight/>{home?'All Weeks':reference?'Reference':sprint?'Custom Sprint':review||session?'All lessons':label(lesson.id)}</div>
            <h1>{home?'All Weeks':reference?'All-Weeks Cheat Sheet':sprint?'Custom Sprint':mock?'Mock Exams':review?'Spaced Review':lesson.title}</h1></div>
          <div className="actions">
            {!mock&&!home&&!reference&&!sprint&&<><span>Exam Scope</span><div className="segment">{['Exam Only','Full Week'].map((v,i)=>
              <button key={v} aria-pressed={full===!!i} onClick={()=>{scope(!!i);jump(0);setQueue([]);retryMode(false)}}>{v}</button>)}</div></>}
          </div>
        </div>}
        {!running&&!review&&!home&&!mock&&!sprint&&!reference&&<Downloads week={lesson.week}/>}
        {mock&&!session&&!running&&selectedExam?.week&&<Downloads week={selectedExam.week.week}/>}
        {mock&&!session&&!selectedExam?.week&&selectedExam&&<section className="downloads card paper-download" data-download-paper={selectedExam.id}>
          <h3><Download/> {selectedExam.title} · Offline Version</h3>
          <a download href={downloadRoot+'mocks/'+selectedExam.id+'_Mock_Exam.pdf'}>{selectedExam.title} PDF &amp; mark scheme</a>
        </section>}
        {mock&&session?.complete&&selectedExam?.week&&<Downloads week={selectedExam.week.week}/>}
        {mock&&session?.complete&&!selectedExam?.week&&selectedExam&&<section className="downloads card paper-download" data-download-paper={selectedExam.id}>
          <h3><Download/> Completed paper · {selectedExam.title}</h3>
          <a download href={downloadRoot+'mocks/'+selectedExam.id+'_Mock_Exam.pdf'}>{selectedExam.title} PDF &amp; mark scheme</a>
        </section>}
        {mock&&!session&&<section className="card papers">
          <h3>Choose a paper</h3>
          <div className="flex flex-wrap gap-2">{current.exams.map(e=><button key={e.id} aria-pressed={selectedExam===e} onClick={()=>{
            newPaper(e.list);if(e.week)choose(e.week)
          }}>{e.title}</button>)}
          <button aria-pressed={!selectedExam} onClick={()=>newPaper(exam(lessons))}>Shuffle all weeks</button></div>
          <p>Coverage · {[...new Set(paper.map(t=>label(t.lesson.week)+' · '+t.lesson.title))].join(', ')}</p>
          {selectedExam&&<a download href={downloadRoot+(selectedExam.week?selectedExam.id:'mocks')+'/'+selectedExam.id+'_Mock_Exam.pdf'}>{selectedExam.title} · PDF &amp; mark scheme</a>}
          <a download href={downloadRoot+'mocks/4CCS1FC1_All_Weeks_Offline_Bundle.zip'}>All 11 Weeks Offline Bundle (.zip)</a>
        </section>}
        {message&&<div className="row callout" role="status">{message}<button onClick={()=>msg('')}><X/></button></div>}
        {reference&&<ReferencePage lessons={lessons} onClose={()=>switchMode('home')}/>}
        {home&&<div className="stack dashboard">
          <section className="week-grid" aria-label="Weeks">
            {lessons.map(l=>{
              const questions=tasks(l).filter(t=>t.activity.role==='practice')
              const mastered=questions.filter(t=>progress.parts[key(t)]?.correct).length
              const total=l.readingMinutes+l.practiceMinutes
              const file=l.week+'_Offline_Pack.zip'
              return <article className="card week-card" key={l.id}>
                <div className="week-card-top"><span className="week-number">{label(l.id)}</span><span className="study-time">~{total} min study</span></div>
                <h2>{l.title}</h2>
                <div className="week-progress-label"><span>Practice progress</span><b>{mastered}/{questions.length}</b></div>
                <progress value={mastered} max={questions.length||1}/>
                <div className="week-actions">
                  <button onClick={()=>launchLesson(l,'learn')}><BookOpen/> Learn</button>
                  <button onClick={()=>launchLesson(l,'practice')}><ListChecks/> Practice</button>
                  <a href={downloadRoot+l.week+'/'+file} download={file} aria-label={label(l.id)+' offline pack'}><Download/> Offline</a>
                </div>
              </article>
            })}
          </section>
          <ReadinessAnalytics lessons={lessons} progress={progress} onReference={()=>switchMode('reference')}/>
          <div className="dashboard-tools-grid">
            <SprintBuilder lessons={lessons} items={pool} progress={progress} onLaunch={startSprint}/>
            <MistakeBank items={pool} progress={progress} onDrill={items=>startSprint(items,20)} onOpen={openTask}/>
          </div>
          <Generator key={lesson.id} lesson={lesson}/>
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
        }} list={mockPaper} session={session} setSession={setSession} isFlagged={task=>!!progress.parts[key(task)]?.flagged}
          toggleFlag={toggleFlag} onSubmitted={recordMockOutcome} scratchpadKey={scratchpadOpen?scratchpadKey:''}
          toggleScratchpad={task=>toggleScratchpadFor(key(task))} again={()=>{setSession(undefined);newPaper(exam(lessons));setCrossedOut({})}}/>}
        {sprint&&!!sprintTasks.length&&<SprintRun items={sprintTasks} deadline={sprintDeadline} complete={sprintComplete}
          progress={progress} onSave={(task,state,fresh)=>updateTask(task,state,fresh)} onFlag={toggleFlag} onDashboard={()=>{setSprintComplete(true);change('home');jump(0)}}
          onOpen={task=>{setSprintComplete(true);openTask(task)}} onFinish={()=>setSprintComplete(true)} crossedOut={crossedOut}
          setCrossedOut={setQuestionCrossed} scratchpadKey={scratchpadOpen?scratchpadKey:''} toggleScratchpad={task=>toggleScratchpadFor(key(task))}/>}
        {review&&<ReviewBar counts={counts}/>}
        {review&&!queue.length&&<section className="card intro content stack mt-4">
          <h2>{due.length?due.length+' due now':'You’re up to date'}</h2>
          <p>Rate a question after checking it. Again brings it back in ten minutes. Stronger recall earns a longer interval.</p>
          {!!due.length&&<button className="primary" onClick={()=>setQueue(due)}>Review due cards ({due.length})</button>}
          {!!fresh.length&&<button onClick={()=>setQueue(fresh)}>Start new cards ({fresh.length})</button>}
          {!!weak.length&&<button onClick={()=>{retryMode(true);setQueue(weak)}}>Retry weak spots ({weak.length})</button>}
        </section>}
        {!home&&!mock&&!reference&&!sprint&&(!review||!!queue.length)&&<div className={'layout'+(review?' single mt-4':'')}>
          {!review&&!keywords&&<div className="compact-nav" aria-label="Item navigation">
            <button className="topics-toggle" onClick={()=>setDrawerOpen(true)}><Menu/> Topics / Questions</button>
            <button aria-label="Previous item" disabled={!index} onClick={()=>jump(Math.max(0,index-1))}><ArrowLeft/> Prev</button>
            <label><span className="sr-only">Item selector</span><select aria-label="Item selector" value={index} onChange={e=>jump(Number(e.target.value))}>
              {outline.map((item,i)=><option key={item.id} value={i}>{i+1} / {outline.length} · {item.title}</option>)}
            </select></label>
            <button aria-label="Next item" disabled={!length||index>=length-1} onClick={()=>jump(Math.min(length-1,index+1))}>Next <ArrowRight/></button>
          </div>}
          {!review&&<>
            {drawerOpen&&<button className="drawer-backdrop" aria-label="Close topics drawer" onClick={()=>setDrawerOpen(false)}/>}
            <aside className={'outline card'+(drawerOpen?' drawer-open':'')} aria-label={learn?'Quick Learn topics':'Practice questions'}>
              <div className="row outline-heading"><h3>{learn?'Quick Learn':'Practice Questions'}</h3>{drawerOpen&&<button className="icon drawer-close" aria-label="Close topics drawer" onClick={()=>setDrawerOpen(false)}><X/></button>}</div>
              {learn?<>
                <div className="row muted"><span>Concepts mastered</span><span>{learnt} / {concepts.length}</span></div>
                <progress value={learnt} max={concepts.length||1}/>
                <div className="row muted worked-count"><span>Worked examples</span><span>{worked.filter(t=>progress.parts[key(t)]?.correct).length} / {worked.length}</span></div>
                <progress value={worked.filter(t=>progress.parts[key(t)]?.correct).length} max={worked.length||1}/>
              </>:<>
                <div className="row muted"><span>Practice progress</span><span>{correct} / {practice.length} correct</span></div>
                <progress value={correct} max={practice.length||1}/>
                <div className="filter-chips" aria-label="Filter practice questions">
                  {([['all','All'],['official','Official'],['extra','AI Extra'],['unanswered','Unanswered'],['retry','Needs Retry'],['flagged','Flagged']] as [PracticeFilter,string][]).map(([value,title])=><button key={value} aria-pressed={practiceFilter===value} onClick={()=>{setPracticeFilter(value);go(0);record(undefined);checklist(false);window.scrollTo(0,0)}}>{title}</button>)}
                </div>
              </>}
              <hr/>
              {learn&&<div className="outline-section">Concepts <span>{learnt}/{concepts.length}</span></div>}
              {outline.map((item,i)=><Fragment key={item.id}>
                {learn&&i===concepts.length&&<div className="outline-section">Worked examples <span>{worked.filter(t=>progress.parts[key(t)]?.correct).length}/{worked.length}</span></div>}
                <button className="outline-item" aria-pressed={!keywords&&i===index} onClick={()=>jump(i)}>
                  <span className={'outcome '+(item.done?'correct':item.incorrect?'incorrect':'pending')} aria-label={item.done?'Completed correctly':item.incorrect?'Needs retry':'Not completed'}>{item.done?'✓':item.incorrect?'×':'•'}</span>
                  <span className="item-title" title={item.title}>{item.title}</span><small>{item.minutes}m</small>
                </button>
              </Fragment>)}
              <hr/>
              <button className="keywords-link" aria-pressed={keywords} onClick={()=>checklist(true)}><ListChecks/> Keywords <small>{learnt}/{concepts.length}</small></button>
            </aside>
          </>}
          <div className="min-w-0">
            {keywords?<section className="card content stack"><h2>Keywords Mastery Checklist</h2>
              {concepts.map(c=>{
                const id=lesson.id+'/'+c.id
                return <label className="choice" key={id}><input type="checkbox" checked={!!progress.keywords[id]} onChange={e=>{changed();save({...progress,keywords:{...progress.keywords,[id]:e.target.checked}})}}/>{c.title} <Badge scope={c.scope}/></label>
              })}</section>:selected?<><Concept lesson={lesson} key={lesson.id+selected.id} c={selected} scratchpadOpen={scratchpadOpen&&scratchpadKey===lesson.id+'/'+selected.id} toggleScratchpad={()=>toggleScratchpadFor(lesson.id+'/'+selected.id)}/>
                <div className="row mt-4 item-controls"><button disabled={!index} onClick={()=>jump(index-1)}>← Previous item</button><button className="primary" onClick={next}>Next item <ArrowRight/></button></div></>:active?
              <Question key={key(active)+mode} task={active} mode={mode} retry={retry} save={update} next={next} previous={()=>jump(Math.max(0,index-1))} nextItem={()=>index+1<length?jump(index+1):next()} first={!index} last={index===length-1}
                position={(learn?'Worked example':active.part.difficulty)+' · '+(index+1-(learn?concepts.length:0))+' / '+cards.length}
                state={review?attempt??{review:progress.parts[key(active)]?.review}:progress.parts[key(active)]??{}}
                flagged={!!progress.parts[key(active)]?.flagged} toggleFlag={()=>toggleFlag(active)}
                crossedOut={crossedOut[key(active)]??[]} setCrossedOut={ids=>setQuestionCrossed(active,ids)}
                scratchpadOpen={scratchpadOpen&&scratchpadKey===key(active)} toggleScratchpad={()=>toggleScratchpadFor(key(active))}/>:<p>No items in this scope.</p>}
            {review&&<button className="mt-3" onClick={()=>{setQueue([]);jump(0);retryMode(false)}}>Back to review plan</button>}
          </div>
        </div>}
        {mode==='practice'&&<Generator key={lesson.id} lesson={lesson}/>}
      </main>
      <Scratchpad key={scratchpadKey||lesson.id} open={scratchpadOpen} itemKey={scratchpadKey||lesson.id} onClose={()=>setScratchpadOpen(false)} dark={dark}/>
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
      <SearchPalette lessons={lessons} open={searchOpen} onClose={()=>setSearchOpen(false)} onChoose={navigateSearch}/>
    </div>
  </>
}
