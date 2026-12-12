import {Fragment,useState,useEffect,useRef,useCallback} from 'react'
import {ArrowLeft,ArrowRight,BookOpen,Brain,ChevronDown,ChevronRight,Database,Download,GraduationCap,LayoutDashboard,ListChecks,Moon,Sun,Upload,X,CalendarClock,Play,Menu,Search,CircleHelp,WifiOff,LoaderCircle} from 'lucide-react'
import {current,modules,downloadRoot,loadLesson,loadLessons,loadTasksForIds} from './modules'
import {Generator} from './Prompts'
import {lessons} from './lessons'
import {eligible,exam,forecast,key,tasks,tiers,visible,type Task} from './core'
import {backup,empty,loadProgress,importBackup,storageKey,type RecordState} from './progress'
import {Concept,Refs,Walkthrough} from './Learn'
import {Badge} from './Figure'
import {sidebarLabel,topicTitle} from './topicTitle'
import {Question} from './Question'
import {Exam} from './Exam'
import {readStoredSession,restoreSession,type Session,sessionKey} from './session'
import {Scratchpad} from './Scratchpad'
import {ReadinessAnalytics,SprintBuilder,MistakeBank} from './DashboardTools'
import {SearchPalette,ReferencePage} from './DiscoveryViews'
import {SprintRun} from './SprintRun'
import {filterPracticeMetadata,type SearchResult,type SprintTimer,type PracticeFilter} from './discovery'
import type {Lesson} from './types/lesson'
import {shouldHandleShortcut} from './hotkeys'
import './studio.css'

const modes=[['learn','Quick Learn',BookOpen],['practice','Practice',ListChecks],['review','Review',Brain],['exam','Mock Exams',GraduationCap]] as const
type Mode=typeof modes[number][0]|'sprint'|'reference'
const label=(id:string)=>id==='demo'?'Demo lesson':/^week_\d+$/.test(id)?'Week '+Number(id.slice(5)):id.replaceAll('_',' ').replace(/^w/,'W')
const moduleTaskMetadata=lessons.flatMap(lesson=>lesson.tasks)
const courseTitle='4CCS1FC1 Foundations of Computing 1 revision'
const initialWeekId=lessons[0]?.id??''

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
  const [session,setSession]=useState<Session|undefined>()
  const [paper,newPaper]=useState<Task[]>([])
  const [selectedExamId,setSelectedExamId]=useState<string>()
  const [mode,change]=useState<Mode|'home'>('home')
  const [lesson,choose]=useState<Lesson>()
  const [activeWeekId,setActiveWeekId]=useState(initialWeekId)
  const [loadingTarget,setLoadingTarget]=useState(initialWeekId)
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
  const [zen,setZen]=useState(false),[shortcutsOpen,setShortcutsOpen]=useState(false),[online,setOnline]=useState(()=>navigator.onLine)
  const loadIds=useCallback((ids:string[])=>loadTasksForIds(current.slug,ids),[])
  useEffect(()=>{
    const timer=setInterval(()=>tick(Date.now()),10000)
    return ()=>clearInterval(timer)
  },[])
  useEffect(()=>{
    const update=()=>setOnline(navigator.onLine)
    window.addEventListener('online',update);window.addEventListener('offline',update)
    return ()=>{window.removeEventListener('online',update);window.removeEventListener('offline',update)}
  },[])
  useEffect(()=>{
    let cancelled=false
    async function bootstrap(){
      const stored=readStoredSession()
      try{
        const [first,resumeTasks]=await Promise.all([
          loadLesson(current.slug,initialWeekId),stored?loadTasksForIds(current.slug,stored.ids):Promise.resolve([] as Task[]),
        ])
        if(cancelled)return
        choose(first);setActiveWeekId(first.id);setLoadingTarget('')
        if(stored){
          const restored=restoreSession(resumeTasks)
          if(restored){
            setSession(restored);newPaper(resumeTasks)
            setSelectedExamId(current.exams.find(e=>e.ids.join('|')===restored.ids.join('|'))?.id)
            change('exam')
          }
        }
      }catch{if(!cancelled)setLoadingTarget('Unable to load lesson data')}
    }
    void bootstrap()
    return ()=>{cancelled=true}
  },[])
  useEffect(()=>{
    if(!loaded&&progress===empty)return
    try{localStorage.setItem(storageKey,JSON.stringify(progress))}
    catch{queueMicrotask(()=>msg('Local storage is full. Export a backup to keep your progress.'))}
  },[progress,loaded])
  const concepts=lesson?.concepts.filter(c=>visible(c.scope,full))??[]
  const all=lesson?tasks(lesson).filter(t=>eligible(t,full)):[]
  const worked=all.filter(t=>t.activity.role==='worked')
  const tier=(t:Task)=>eligible(t)?tiers.indexOf(t.part.difficulty):3
  const practice=all.filter(t=>t.activity.role==='practice').sort((a,b)=>tier(a)-tier(b))
  const learnt=concepts.filter(c=>!!lesson&&progress.keywords[lesson.id+'/'+c.id]).length
  const correct=practice.filter(t=>progress.parts[key(t)]?.correct).length
  const available=moduleTaskMetadata.filter(t=>t.activityRole==='practice'&&(full||t.mockEligible))
  const dueAt=(t:(typeof available)[number])=>{
    const s=progress.parts[t.key]
    return s?.review?.due??(s?.correct===false?0:Infinity)
  }
  const dueMeta=available.filter(t=>dueAt(t)<=now)
  const freshMeta=available.filter(t=>dueAt(t)===Infinity)
  const weakMeta=available.filter(t=>(progress.parts[t.key]?.review?.grade??5)<3)
  const due=dueMeta
  const fresh=freshMeta
  const weak=weakMeta
  const counts=forecast(available.map(dueAt),now)
  const learn=mode==='learn',review=mode==='review',home=mode==='home',mock=mode==='exam',sprint=mode==='sprint',reference=mode==='reference'
  const running=session&&!session.complete
  const sprintRunning=sprint&&!!sprintTasks.length&&!sprintComplete
  const selectedExam=current.exams.find(e=>e.id===selectedExamId)
  const mockPaper=paper
  useEffect(()=>{
    function shortcut(e:KeyboardEvent){
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'&&shouldHandleShortcut(e.target,searchOpen||shortcutsOpen||!!document.querySelector('dialog[open]'))){
        e.preventDefault()
        if(!running&&!sprintRunning)setSearchOpen(true)
      }
    }
    document.addEventListener('keydown',shortcut)
    return ()=>document.removeEventListener('keydown',shortcut)
  },[running,sprintRunning,searchOpen,shortcutsOpen])
  const allowedPractice=new Set(filterPracticeMetadata(moduleTaskMetadata.filter(t=>t.lessonId===lesson?.id),progress,practiceFilter,full).map(t=>t.key))
  const filteredPractice=practice.filter(t=>allowedPractice.has(key(t)))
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
    if(m==='exam'&&mode!=='exam'&&lesson){
      const weekly=current.exams.find(e=>e.weekId===lesson.id)
      if(weekly){setSelectedExamId(weekly.id);void loadIds(weekly.ids).then(newPaper)}
      else if(!selectedExamId)void loadLesson(current.slug,lesson.id).then(fullLesson=>newPaper(exam([fullLesson])))
    }
    if(session?.complete&&m!=='exam'){
      sessionStorage.removeItem(sessionKey)
      setSession(undefined);newPaper([]);setSelectedExamId(undefined)
    }
    tick(Date.now());change(m);jump(i);setQueue([]);retryMode(false);setDrawerOpen(false)
    if(m==='practice')setCrossedOut({})
    if(m==='review'){
      const ids=dueMeta.map(t=>t.key)
      void loadIds(ids).then(setQueue)
    }
  }
  async function chooseWeek(id:string){
    if(running)return
    const target=lessons.find(l=>l.id===id)
    if(!target)return
    setActiveWeekId(id);setLoadingTarget(id)
    try{
      const nextLesson=await loadLesson(current.slug,id)
      choose(nextLesson);setLoadingTarget('');scope(false);setPracticeFilter('all');jump(0)
      if(mock&&!session?.complete){
        const weekly=current.exams.find(e=>e.weekId===id)
        setSelectedExamId(weekly?.id)
        newPaper(weekly?await loadIds(weekly.ids):exam([nextLesson]))
      }
    }catch{setLoadingTarget('Unable to load lesson data')}
  }
  async function launchLesson(target:(typeof lessons)[number],m:'learn'|'practice'){
    setActiveWeekId(target.id);setLoadingTarget(target.id)
    try{const loaded=await loadLesson(current.slug,target.id);choose(loaded);setLoadingTarget('');scope(false);setPracticeFilter('all');switchMode(m)}
    catch{setLoadingTarget('Unable to load lesson data')}
  }
  async function startSprint(items:(typeof moduleTaskMetadata)[number][],minutes:SprintTimer){
    setLoadingTarget('Loading sprint questions…')
    const loadedTasks=await loadIds(items.map(item=>item.key))
    setSprintTasks(loadedTasks);setSprintDeadline(minutes?Date.now()+minutes*60000:undefined);setSprintComplete(false);setLoadingTarget('')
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
  async function navigateSearch(result:SearchResult){
    const targetMeta=lessons.find(item=>item.id===result.lesson.id)
    if(!targetMeta)return
    setSearchOpen(false)
    setLoadingTarget(targetMeta.id)
    const target=await loadLesson(current.slug,targetMeta.id)
    choose(target);setActiveWeekId(target.id);setLoadingTarget('')
    scope(true);setPracticeFilter('all');setQueue([]);retryMode(false);setCrossedOut({})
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
    window.scrollTo(0,0)
  }
  async function openTask(task:Task){
    const target=await loadLesson(current.slug,task.lesson.id)
    const ordered=tasks(target).filter(t=>eligible(t,true)&&t.activity.role==='practice')
      .sort((a,b)=>tiers.indexOf(a.part.difficulty)-tiers.indexOf(b.part.difficulty))
    choose(target);setActiveWeekId(target.id);scope(true);setPracticeFilter('all');change('practice');jump(ordered.findIndex(t=>t.part.id===task.part.id))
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
      const text=await file.text()
      const data=importBackup(text)
      const cards=Object.keys(data.parts)
      const weeks=new Set([...cards,...Object.keys(data.keywords)].map(k=>k.split('/')[0]))
      const summary=cards.length+' cards across '+weeks.size+' week(s) · '+Object.values(data.keywords).filter(Boolean).length+' mastered keywords'
      if(!confirm('Replace saved '+current.code+' progress? '+summary))return
      importBackup(text,true)
      changed();save(data);switchMode('home');msg('Backup restored. '+summary)
    }catch{msg('Could not restore. Choose a valid '+current.code+' backup and check available space.')}
    dialog.current?.close()
  }
  const first=concepts[0]
  useEffect(()=>{
    if(!selected||!learn||keywords)return
    function shortcut(e:KeyboardEvent){
      if(e.altKey||e.ctrlKey||e.metaKey||!shouldHandleShortcut(e.target,shortcutsOpen||searchOpen||!!document.querySelector('dialog[open]')))return
      if(e.key==='ArrowLeft'){e.preventDefault();jump(Math.max(0,index-1))}
      if(e.key==='ArrowRight'){e.preventDefault();jump(Math.min(length-1,index+1))}
      if(e.key==='Enter'&&!(e.target as HTMLElement).closest('button')){e.preventDefault();next()}
    }
    document.addEventListener('keydown',shortcut)
    return ()=>document.removeEventListener('keydown',shortcut)
  })
  useEffect(()=>{
    document.title=courseTitle
    function onGlobalKey(e:KeyboardEvent){
      if(e.key==='Escape'&&shortcutsOpen&&!searchOpen&&!document.querySelector('dialog[open]')){e.preventDefault();setShortcutsOpen(false);return}
      if(!shouldHandleShortcut(e.target,searchOpen||!!document.querySelector('dialog[open]')))return
      if(e.key==='Escape'&&zen){setZen(false);return}
      if(e.key==='?' ){e.preventDefault();setShortcutsOpen(open=>!open)}
    }
    document.addEventListener('keydown',onGlobalKey)
    return ()=>document.removeEventListener('keydown',onGlobalKey)
  },[zen,searchOpen,shortcutsOpen])
  if(!lesson)return <div className="studio loading-shell"><LoaderCircle className="spin"/> Loading {current.code} lessons…</div>
  const outline=[...(learn?concepts.map(c=>({title:sidebarLabel(c.title),minutes:c.estimatedMinutes,done:progress.keywords[lesson.id+'/'+c.id],incorrect:false,id:c.id})):[]),
    ...cards.map(t=>{const state=progress.parts[key(t)];return {title:[t.part.id,topicTitle(t)].filter(Boolean).join(' · '),minutes:t.part.estimatedMinutes,done:state?.correct===true,incorrect:!!state?.submitted&&state.correct===false,id:t.part.id}})]
  return <>
    <div className={'studio'+(dark?' dark':'')+(zen?' zen':'')}>
      <header className="topbar"><div className="shell">
        <div className="topbar-left">
          <strong className="site-brand">{courseTitle}</strong>
          <label className="module-switch"><span>{current.code}</span><ChevronDown/>
            <select aria-label="Module Switcher" disabled={!!running||sprintRunning} value={current.slug} onChange={e=>{
              sessionStorage.setItem('studio:module',e.target.value);location.reload()
            }}>{modules.map(m=><option key={m.slug} value={m.slug}>{m.code} · {m.name}</option>)}</select>
          </label>
          <button className="all-weeks" disabled={!!running||sprintRunning} onClick={()=>switchMode('home')}><LayoutDashboard/> Dashboard / All Weeks</button>
          <label className="quick-week" title="Quick Week Switcher"><span>{label(activeWeekId)}</span><ChevronDown/>
            <select aria-label="Quick Week Switcher" disabled={!!running||sprintRunning} value={activeWeekId} onChange={e=>void chooseWeek(e.target.value)}>
              {lessons.map(l=><option key={l.id} value={l.id}>{label(l.id)} · {l.title}</option>)}
            </select>
          </label>
        </div>
        <nav aria-label="Study modes">{modes.map(([m,title,Icon])=><button key={m} disabled={!!running&&m!=='exam'||sprintRunning} aria-current={mode===m?'page':undefined} onClick={()=>switchMode(m)}>
          <Icon/>{title}{m==='review'&&due.length>0&&<b title="Cards due now">{due.length}</b>}{m==='practice'&&<b title="Correct practice questions">{correct}/{practice.length}</b>}
        </button>)}</nav>
        <div className="tools">
          {!online&&<span className="offline-indicator" role="status"><WifiOff/> Offline</span>}
          {!running&&!sprintRunning&&<button className="search-trigger" aria-label="Search all weeks" title="Search all weeks · Ctrl K" onClick={()=>setSearchOpen(true)}><Search/> Search <kbd>Ctrl K</kbd></button>}
          <button className="icon keyboard-help" aria-label="Keyboard shortcuts" title="Keyboard shortcuts (?)" onClick={()=>setShortcutsOpen(true)}><CircleHelp/></button>
          {!running&&!sprintRunning&&<button className="backup" title="Backup and restore" onClick={()=>dialog.current?.showModal()}><Database/><span>Backup Progress<small>{stamp?'Backup saved':'Not backed up'}</small></span></button>}
          <button className="icon" aria-label="Toggle dark mode" onClick={()=>{localStorage.setItem('theme',dark?'light':'dark');theme(!dark)}}>{dark?<Sun/>:<Moon/>}</button>
        </div>
      </div></header>
      <main className="shell" data-active-week={lesson.id}>
        {!reference&&<div className="heading row">
          <div><div className="crumb">{current.code} <ChevronRight/>{home?'All Weeks':reference?'Reference':sprint?'Custom Sprint':review||session?'All lessons':label(lesson.id)}</div>
            <h1>{home?courseTitle:reference?'All-Weeks Cheat Sheet':sprint?'Custom Sprint':mock?'Mock Exams':review?'Spaced Review':lesson.title}</h1></div>
          <div className="actions">
            {(mode==='practice'||sprint||mock)&&<button className="focus-toggle" aria-pressed={zen} onClick={()=>setZen(value=>!value)}>{zen?'Exit Focus Mode':'Focus Mode'} <kbd>Esc</kbd></button>}
            {!mock&&!home&&!reference&&!sprint&&<><span>Exam Scope</span><div className="segment">{['Exam Only','Full Week'].map((v,i)=>
              <button key={v} aria-pressed={full===!!i} onClick={()=>{scope(!!i);jump(0);setQueue([]);retryMode(false)}}>{v}</button>)}</div></>}
          </div>
        </div>}
        {!running&&!review&&!home&&!mock&&!sprint&&!reference&&<Downloads week={lesson.week}/>}
        {mock&&!session&&!running&&selectedExam?.weekId&&<Downloads week={selectedExam.weekId}/>}
        {mock&&!session&&!selectedExam?.weekId&&selectedExam&&<section className="downloads card paper-download" data-download-paper={selectedExam.id}>
          <h3><Download/> {selectedExam.title} · Offline Version</h3>
          <a download href={downloadRoot+'mocks/'+selectedExam.id+'_Mock_Exam.pdf'}>{selectedExam.title} PDF &amp; mark scheme</a>
        </section>}
        {mock&&session?.complete&&selectedExam?.weekId&&<Downloads week={selectedExam.weekId}/>}
        {mock&&session?.complete&&!selectedExam?.weekId&&selectedExam&&<section className="downloads card paper-download" data-download-paper={selectedExam.id}>
          <h3><Download/> Completed paper · {selectedExam.title}</h3>
          <a download href={downloadRoot+'mocks/'+selectedExam.id+'_Mock_Exam.pdf'}>{selectedExam.title} PDF &amp; mark scheme</a>
        </section>}
        {mock&&!session&&<section className="card papers">
          <h3>Choose a paper</h3>
          <div className="flex flex-wrap gap-2">{current.exams.map(e=><button key={e.id} aria-pressed={selectedExam===e} onClick={()=>{
            setSelectedExamId(e.id)
            if(e.weekId)void chooseWeek(e.weekId)
            else void loadIds(e.ids).then(newPaper)
          }}>{e.title}</button>)}
          <button aria-pressed={!selectedExam} onClick={()=>{setSelectedExamId(undefined);void loadLessons(current.slug).then(fullLessons=>newPaper(exam(fullLessons)))}}>Shuffle all weeks</button></div>
          <p>Coverage · {[...new Set(paper.map(t=>label(t.lesson.week)+' · '+t.lesson.title))].join(', ')}</p>
          {selectedExam&&<a download href={downloadRoot+(selectedExam.weekId?selectedExam.id:'mocks')+'/'+selectedExam.id+'_Mock_Exam.pdf'}>{selectedExam.title} · PDF &amp; mark scheme</a>}
          <a download href={downloadRoot+'mocks/4CCS1FC1_All_Weeks_Offline_Bundle.zip'}>All 11 Weeks Offline Bundle (.zip)</a>
        </section>}
        {message&&<div className="row callout" role="status">{message}<button onClick={()=>msg('')}><X/></button></div>}
        {reference&&<ReferencePage lessons={lessons} onClose={()=>switchMode('home')}/>}
        {loadingTarget&&<div className="loading-indicator" role="status"><LoaderCircle className="spin"/> {loadingTarget.startsWith('week_')?'Loading '+label(loadingTarget)+'…':loadingTarget}</div>}
        {home&&<div className="stack dashboard">
          <section className="week-grid" aria-label="Weeks">
            {lessons.map(l=>{
              const questions=l.tasks.filter(t=>t.activityRole==='practice')
              const mastered=questions.filter(t=>progress.parts[t.key]?.correct).length
              const total=l.readingMinutes+l.practiceMinutes
              const file=l.week+'_Offline_Pack.zip'
              return <article className="card week-card" key={l.id}>
                <div className="week-card-top"><span className="week-number">{label(l.id)}</span><span className="study-time">~{total} min study</span></div>
                <h2>{l.title}</h2>
                <div className="week-progress-label"><span>Practice progress</span><b>{mastered}/{questions.length}</b></div>
                <progress value={mastered} max={questions.length||1}/>
                <div className="week-actions">
                  <button onClick={()=>void launchLesson(l,'learn')}><BookOpen/> Learn</button>
                  <button onClick={()=>void launchLesson(l,'practice')}><ListChecks/> Practice</button>
                  <a href={downloadRoot+l.week+'/'+file} download={file} aria-label={label(l.id)+' offline pack'}><Download/> Offline</a>
                </div>
              </article>
            })}
          </section>
          <ReadinessAnalytics lessons={lessons} progress={progress} onReference={()=>switchMode('reference')}/>
          <div className="dashboard-tools-grid">
            <SprintBuilder lessons={lessons} items={moduleTaskMetadata} progress={progress} onLaunch={startSprint}/>
            <MistakeBank items={moduleTaskMetadata} progress={progress} loadTasks={loadIds} onDrill={items=>void startSprint(items,20)} onOpen={task=>void openTask(task)}/>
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
          toggleScratchpad={task=>toggleScratchpadFor(key(task))} again={()=>{setSession(undefined);setCrossedOut({});
            if(selectedExam)void loadIds(selectedExam.ids).then(newPaper)
            else void loadLessons(current.slug).then(fullLessons=>newPaper(exam(fullLessons)))
          }}/>}
        {sprint&&!!sprintTasks.length&&<SprintRun items={sprintTasks} deadline={sprintDeadline} complete={sprintComplete}
          progress={progress} onSave={(task,state,fresh)=>updateTask(task,state,fresh)} onFlag={toggleFlag} onDashboard={()=>{setSprintComplete(true);change('home');jump(0)}}
          onOpen={task=>{setSprintComplete(true);openTask(task)}} onFinish={()=>setSprintComplete(true)} crossedOut={crossedOut}
          setCrossedOut={setQuestionCrossed} scratchpadKey={scratchpadOpen?scratchpadKey:''} toggleScratchpad={task=>toggleScratchpadFor(key(task))}/>}
        {review&&<ReviewBar counts={counts}/>}
        {review&&!queue.length&&<section className="card intro content stack mt-4">
          <h2>{due.length?due.length+' due now':'You’re up to date'}</h2>
          <p>Rate a question after checking it. Again brings it back in ten minutes. Stronger recall earns a longer interval.</p>
          {!!due.length&&<button className="primary" onClick={()=>void loadIds(dueMeta.map(t=>t.key)).then(setQueue)}>Review due cards ({due.length})</button>}
          {!!fresh.length&&<button onClick={()=>void loadIds(freshMeta.map(t=>t.key)).then(setQueue)}>Start new cards ({fresh.length})</button>}
          {!!weak.length&&<button onClick={()=>{retryMode(true);void loadIds(weakMeta.map(t=>t.key)).then(setQueue)}}>Retry weak spots ({weak.length})</button>}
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
      {zen&&<button className="zen-exit" onClick={()=>setZen(false)}>Exit Focus Mode <kbd>Esc</kbd></button>}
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
      {shortcutsOpen&&<div className="shortcuts-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget)setShortcutsOpen(false)}}>
        <section className="shortcuts-modal card" role="dialog" aria-modal="true" aria-label="Keyboard shortcuts" onKeyDown={e=>{if(e.key==='Escape'){e.preventDefault();setShortcutsOpen(false)}}}>
          <div className="row"><h2>Keyboard shortcuts</h2><button className="icon" aria-label="Close keyboard shortcuts" onClick={()=>setShortcutsOpen(false)}><X/></button></div>
          <dl>{[['1–6','Toggle answer options A–F'],['Enter','Check answer; press again to advance'],['← / →','Previous or next item'],['H','Show next hint'],['F','Flag or unflag question'],['S','Open or close scratchpad'],['?','Open or close this guide'],['Esc','Exit Focus Mode']].map(([shortcut,description])=><div key={shortcut}><dt><kbd>{shortcut}</kbd></dt><dd>{description}</dd></div>)}</dl>
        </section>
      </div>}
      <SearchPalette lessons={lessons} open={searchOpen} onClose={()=>setSearchOpen(false)} onChoose={navigateSearch}/>
    </div>
  </>
}
