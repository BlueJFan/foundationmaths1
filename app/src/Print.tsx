import { useLayoutEffect, useRef } from 'react'
import type { Lesson, Part, ResponseSpec } from './types/lesson'
import { tasks, shuffle, orderedSteps, type Task } from './core'
import { Figure, MathText as M, Badge } from './Figure'
import './print.css'

export function Solution({part}:{part:Part}){
  const r=part.response
  function answer(){
    switch(r.kind){
      case 'steps': return <ol>{orderedSteps(r).map(s=><li key={s.id}><M text={s.statement+' '+s.reason}/></li>)}</ol>
      case 'grid': return <PaperGrid r={r} filled/>
      case 'diagram': {
        const items=[...r.given.nodes,...r.given.regions??[]]
        if(!Array.isArray(r.target))return <Figure d={r.target}/>
        return <><strong><M text={r.target.map(id=>items.find(x=>x.id===id)?.label).join(r.action==='trace'?' → ':', ')||'∅'}/></strong>
          {r.action==='select'&&<Figure d={r.given} selected={r.target}/>}</>
      }
      case 'map':return <table><tbody>{r.example.map(([x,y],i)=><tr key={i}><th><M text={r.left.find(n=>n.id===x)!.label}/></th><td>→</td><td><M text={r.right.find(n=>n.id===y)!.label}/></td></tr>)}</tbody></table>
      case 'recall':return <strong>{r.accepted.map((v,i)=>{
        const c=r.choices?.find(item=>item.id===v)
        return <span key={v}>{i?', ':''}<M text={c?.label??v}/>{c?.figure&&<Figure d={c.figure}/>}</span>
      })}</strong>
      case 'scratch':return null
    }
  }
  return <div className="solution">{answer()}<p><M text={part.solution.explanation}/></p>
    {part.solution.rubric?.map((line,i)=><p key={i}>□ <M text={line}/></p>)}</div>
}
function PaperGrid({r,filled=false}:{r:Extract<ResponseSpec,{kind:'grid'}>;filled?:boolean}){
  return <table><thead><tr><th/>{r.columns.map((s,i)=><th key={i}><M text={s}/></th>)}</tr></thead>
    <tbody>{(filled?r.completed:r.given).map((row,i)=><tr key={i}><th><M text={r.rows[i]}/></th>{row.map((s,j)=><td key={j}><M text={s??''}/></td>)}</tr>)}</tbody></table>
}
function Blank({r}:{r:ResponseSpec}){
  switch(r.kind){
    case 'grid':return <PaperGrid r={r}/>
    case 'diagram':return <>{r.inputWord!==undefined&&<p>Input word · {r.inputWord||'ε'}</p>}<Figure d={r.given}/></>
    case 'steps':return r.mode==='write'?null:<ul>{(r.mode==='order'?shuffle(r.steps):orderedSteps(r)).map(s=>
      <li key={s.id}>{r.mode==='order'?'___  ':''}<M text={s.statement}/>{r.mode==='complete'&&<M text={r.blanks.includes(s.id)?' ____________':' '+s.reason}/>}</li>)}</ul>
    case 'map':return <div className="paper-map">{[r.left,r.right].map((side,i)=><div key={i}>{side.map(n=><p key={n.id}><M text={n.label}/></p>)}</div>)}
      <svg width="100%" height="100%">{r.given.map(([x,y],i)=><line key={i} x1="0" x2="100%" y1={(r.left.findIndex(n=>n.id===x)+.5)*36} y2={(r.right.findIndex(n=>n.id===y)+.5)*36} stroke="#333"/>)}</svg></div>
    case 'scratch':return r.background?<Figure d={r.background}/>:null
    case 'recall':return <div className="options">{r.choices?.map(c=><div key={c.id}>□ <M text={c.label}/>{c.figure&&<Figure d={c.figure}/>}</div>)}</div>
  }
}
function Question({task,worked=false}:{task:Task;worked?:boolean}){
  const {part:p,activity:a}=task
  return <article data-question={worked?undefined:p.id} data-work={worked?undefined:p.work.heightMm} data-paper={p.work.paper}>
    <header><b>{p.id}</b> <Badge scope={p.scope}/>{!worked&&<span>Recall ___ / 5</span>}</header>
    {a.givens&&<h3><M text={a.givens}/></h3>}
    <p><M text={p.prompt}/></p>
    {a.figure&&<Figure d={a.figure}/>}
    {worked?<><p className="prediction">Predict the next step __________________________________</p><Solution part={p}/></>:<Blank r={p.response}/>}
  </article>
}
export type Edition='notes'|'workbook'

function Manuscript({lesson:l,edition}:{lesson:Lesson;edition:Edition}){
  const practice=tasks(l).filter(t=>t.activity.role==='practice')
  if(edition==='workbook')return <>
    <section data-chapter="Practice Workbook">
      <h1>{l.title}</h1>
      {practice.map(t=><Question task={t} key={t.part.id}/>)}
    </section>
    <section data-chapter="Answer Key"><h1>Answer Key</h1>
      {practice.map(({part})=><article data-key={part.id} key={part.id}><header><b>{part.id}</b> <Badge scope={part.scope}/></header><Solution part={part}/></article>)}
    </section>
  </>
  const cheat=l.concepts.filter(c=>c.cheat&&c.scope==='unmarked').sort((a,b)=>a.cheat!.rank-b.cheat!.rank)
  const conventions=l.concepts.filter(c=>c.scope==='unmarked').flatMap(c=>c.notation??[])
  return <>
    <section data-chapter="Guided Notes">
      <h1>{l.title}</h1>
      <article>{l.objectives.map(s=><p key={s}><M text={s}/></p>)}</article>
      <article className="box"><h3>Course Conventions</h3>{(conventions.length?conventions:['ℕ starts at 0. ℕ⁺ starts at 1.']).map((s,i)=><p key={i}><M text={s}/></p>)}</article>
      {l.concepts.map(c=><article key={c.id}><h2>{c.title} <Badge scope={c.scope}/></h2><p><M text={c.body}/></p>
        {c.scope!=='unmarked'&&c.notation?.map(n=><p key={n}><M text={n}/></p>)}
        {c.figure&&<Figure d={c.figure}/>}</article>)}
      <article className="box traps"><h3>Exam Traps</h3><p>Choose every correct option. A wrong selection can cost marks within that question. Check the format of short answers before submitting.</p></article>
      {tasks(l).filter(t=>t.activity.role==='worked').map(t=><div key={t.part.id}><h2>Worked example</h2><Question task={t} worked/></div>)}
    </section>
    <section data-chapter="Exam Cheat Sheet" data-cheat="true">
      <h1>1-Page Exam Cheat Sheet</h1><div className="columns">
        {cheat.map(c=><article key={c.id}><h2>{c.title}</h2><p><M text={c.cheat!.text}/></p>
          {c.notation?.map(n=><p key={n}><M text={n}/></p>)}
          {c.figure&&<Figure d={c.figure}/>}</article>)}
      </div>
    </section>
  </>
}

// Measure real font and SVG geometry in Chromium. Reserve a small rounding
// allowance inside the A4 printable rectangle to avoid spurious blank pages.
function paginate(source:HTMLElement,output:HTMLElement,lesson:Lesson,edition:Edition) {
  const mm=96/25.4
  const element=(tag:string,cls:string,text='')=>{
    const el=document.createElement(tag)
    el.className=cls
    el.textContent=text
    return el
  }
  output.replaceChildren()
  for(const section of source.querySelectorAll<HTMLElement>('section[data-chapter]')){
    const cheat=!!section.dataset.cheat
    function newPage(){
      const notes=edition==='notes'&&!cheat
      const sheet=element('div','sheet'+(notes?' guided':''))
      const header=element('div','running','FC1    /    '+(lesson.id==='demo'?'Demo lesson':lesson.week.replaceAll('_',' ')))
      header.append(element('b','',section.dataset.chapter))
      const body=element('div','pagebody')
      if(notes) {
        const column=element('aside','margin-notes','ANNOTATIONS')
        for(let i=0;i<25;i++)column.append(element('i',''))
        sheet.append(column)
      }
      sheet.append(header,body,element('footer','running','Revision Studio     /     '+lesson.title))
      output.append(sheet)
      return body
    }
    let body=newPage()
    const remaining=()=> (body.getBoundingClientRect().bottom-(body.lastElementChild?.getBoundingClientRect().bottom??body.getBoundingClientRect().top))/mm
    for(const node of section.children){
      const block=node.cloneNode(true) as HTMLElement
      let work=Number(block.dataset.work||0)
      const minimum=Math.min(work,24)
      body.append(block)
      // Split only when a complete box cannot fit on an empty page.
      if(remaining()<work+.2 && !cheat && body.children.length>1 &&
        (remaining()<minimum || block.getBoundingClientRect().height/mm+work<242.8)){
        block.remove()
        body=newPage()
        body.append(block)
      }
      if(remaining()<minimum-.1 || body.scrollWidth>body.clientWidth+2)
        throw Error((cheat?'Cheat sheet overflow. Shorten ranked summaries': 'Oversized content. Split this block')+' · '+block.textContent?.slice(0,75))
      while(work>.05){
        const amount=work>remaining()-.2 ? Math.min(remaining()-.2,Math.max(20,work-20)) : work
        const space=element('div','work '+block.dataset.paper)
        space.style.height=amount+'mm'
        if(block.dataset.paper==='ruled'){
          for(let line=9;line<amount-2;line+=9)space.append(element('i',''))
        }
        body.append(space)
        work-=amount
        if(work>.05){
          body=newPage()
          body.append(element('h3','',block.dataset.question+' · continued'))
        }
      }
    }
  }
  // Point SVG fragment references to visible clones in print media.
  for(const svg of output.querySelectorAll('svg')){
    for(const marker of svg.querySelectorAll('marker')){
      const id=marker.id
      marker.id='print-'+id
      svg.querySelectorAll('[marker-end="url(#'+id+')"]').forEach(path=>path.setAttribute('marker-end','url(#'+marker.id+')'))
    }
  }
  const pages=output.querySelectorAll('.sheet')
  pages.forEach((sheet,i)=>sheet.querySelector('footer')!.append(element('b','',(i+1)+' / '+pages.length)))
  if(edition==='workbook'){
    const ids=(attr:string)=>Array.from(output.querySelectorAll('['+attr+']'),e=>e.getAttribute(attr))
    const questions=ids('data-question')
    if(new Set(questions).size!==questions.length || JSON.stringify(questions)!==JSON.stringify(ids('data-key')))throw Error('Answer key mismatch')
  }
}
export function Print({lesson,edition,ready,fail}:{lesson:Lesson;edition:Edition;ready:()=>void;fail:(error:string)=>void}){
  const source=useRef<HTMLDivElement>(null),out=useRef<HTMLDivElement>(null)
  useLayoutEffect(()=>{
    let live=true
    void source.current!.offsetHeight
    document.fonts.ready.then(()=>{
      if(!live)return
      try {paginate(source.current!,out.current!,lesson,edition);ready()}
      catch(err){fail(String(err))}
    })
    return ()=>{live=false}
  },[edition,lesson,ready,fail])
  return <div className="print-root"><div ref={source} className="manuscript"><Manuscript lesson={lesson} edition={edition}/></div><div ref={out} className="pages"/></div>
}
