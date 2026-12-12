import {useEffect,useMemo,useRef,useState} from 'react'
import {BookOpen,Search,X} from 'lucide-react'
import type {LessonMetadata} from './courseMeta'
import type {SearchResult} from './discovery'
import {buildSearchIndex,searchIndex} from './discovery'

const weekLabel=(id:string)=>/^week_/.test(id)?'Week '+Number(id.slice(5)):id.replaceAll('_',' ')

export function SearchPalette({lessons,open,onClose,onChoose}:{lessons:LessonMetadata[];open:boolean;onClose:()=>void;onChoose:(result:SearchResult)=>void}){
  const [query,setQuery]=useState(''),[active,setActive]=useState(0)
  const input=useRef<HTMLInputElement>(null)
  const index=useMemo(()=>buildSearchIndex(lessons),[lessons])
  const results=useMemo(()=>searchIndex(index,query),[index,query])
  useEffect(()=>{if(open)requestAnimationFrame(()=>input.current?.focus())},[open])
  if(!open)return null
  const selectedIndex=Math.min(active,Math.max(0,results.length-1))
  const openResult=(result:SearchResult)=>{setQuery('');setActive(0);onChoose(result)}
  const choose=()=>{const result=results[selectedIndex];if(result)openResult(result)}
  const close=()=>{setQuery('');setActive(0);onClose()}
  return <div className="search-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget)close()}}>
    <section className="search-palette" role="dialog" aria-modal="true" aria-label="Search all weeks">
      <div className="search-input-row"><Search/><input ref={input} value={query} onChange={e=>{setQuery(e.target.value);setActive(0)}}
        onKeyDown={e=>{
          if(e.key==='ArrowDown'){e.preventDefault();setActive(n=>Math.min(Math.max(0,results.length-1),n+1))}
          else if(e.key==='ArrowUp'){e.preventDefault();setActive(n=>Math.max(0,n-1))}
          else if(e.key==='Enter'){e.preventDefault();choose()}
          else if(e.key==='Escape'){e.preventDefault();close()}
        }} placeholder="Search concepts, questions, keywords, or slide numbers…" aria-label="Search all weeks"/>
        <button aria-label="Close search" onClick={close}><X/></button></div>
      <div className="search-result-list" role="listbox" aria-label="Search results">
        {!query.trim()?<p className="search-empty">Try “bijection”, “T7.4”, or “Slide 160”.</p>:results.length?results.map((result,i)=><button key={result.id}
          role="option" aria-selected={selectedIndex===i} className={selectedIndex===i?'active':''} onMouseEnter={()=>setActive(i)} onClick={()=>openResult(result)}>
          <span className="search-result-kind">{result.kind==='concept'?'Quick Learn':result.kind==='worked'?'Worked example':'Practice'}</span>
          <b>{result.title}</b><small>{weekLabel(result.lesson.id)} · {result.lesson.title}{result.slides.length?' · Slide '+[...new Set(result.slides)].join(', '):''}</small>
          {result.detail&&<span className="search-detail">{result.detail}</span>}
        </button>):<p className="search-empty">No matches across the registered weeks.</p>}
      </div>
      <div className="search-foot"><span>↑ ↓ Navigate · Enter Open · Esc Close</span><kbd>Ctrl K</kbd></div>
    </section>
  </div>
}

export function ReferencePage({lessons,onClose}:{lessons:LessonMetadata[];onClose:()=>void}){
  const [week,setWeek]=useState('all'),[query,setQuery]=useState(''),[hideNotExam,setHideNotExam]=useState(true)
  const concepts=useMemo(()=>lessons.flatMap(lesson=>lesson.concepts.map(concept=>({lesson,concept}))),[lessons])
  const shown=concepts.filter(({lesson,concept})=>{
    if(week!=='all'&&lesson.id!==week)return false
    if(hideNotExam&&concept.scope==='not-exam')return false
    const text=[lesson.title,concept.title,concept.plainEnglish,concept.courseRule,concept.watchOut,
      ...(concept.notation??[]),concept.cheat?.text].join(' ').toLocaleLowerCase()
    return text.includes(query.trim().toLocaleLowerCase())
  })
  return <section className="reference-page" aria-label="All-Weeks Cheat Sheet">
    <header className="reference-heading card"><div><span className="eyebrow">READ-ONLY COURSE REFERENCE</span><h1><BookOpen/> All-Weeks Cheat Sheet</h1>
      <p>Course rules, notation, and concept summaries compiled directly from the lesson bank.</p></div>
      <button aria-label="Close reference" onClick={onClose}><X/> Back</button></header>
    <div className="reference-controls card">
      <label className="reference-search"><Search/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Find a term, rule, or notation" aria-label="Search cheat sheet"/></label>
      <label className="reference-hide"><input type="checkbox" checked={hideNotExam} onChange={e=>setHideNotExam(e.target.checked)}/> Hide [Not Exam Material]</label>
      <div className="reference-weeks" aria-label="Filter reference by week">
        <button aria-pressed={week==='all'} onClick={()=>setWeek('all')}>All Weeks</button>
        {lessons.map(lesson=><button key={lesson.id} aria-pressed={week===lesson.id} onClick={()=>setWeek(lesson.id)}>{weekLabel(lesson.id)}</button>)}
      </div>
    </div>
    <p className="reference-count">{shown.length} course reference{shown.length===1?'':'s'}</p>
    <div className="reference-grid">{shown.map(({lesson,concept})=><article className="reference-card card" key={lesson.id+'/'+concept.id}>
      <div className="reference-card-top"><span>{weekLabel(lesson.id)} · {lesson.title}</span>{concept.scope==='not-exam'?<b className="scope-not-exam">[Not Exam Material]</b>:concept.scope==='unresolved'?<b className="scope-unresolved">[Scope Unresolved]</b>:null}</div>
      <h2>{concept.title}</h2><p className="reference-idea">{concept.plainEnglish}</p>
      <div className="reference-rule"><h3>Course rule</h3><p>{concept.courseRule}</p></div>
      {!!concept.notation?.length&&<div className="reference-notation"><h3>Notation</h3><ul>{concept.notation.map(item=><li key={item}>{item}</li>)}</ul></div>}
      {concept.cheat&&<p className="reference-cheat"><b>Quick cue</b> {concept.cheat.text}</p>}
      {concept.watchOut&&<p className="reference-watch"><b>Watch out</b> {concept.watchOut}</p>}
    </article>)}</div>
    {!shown.length&&<section className="card reference-empty">No reference entries match those filters.</section>}
  </section>
}
