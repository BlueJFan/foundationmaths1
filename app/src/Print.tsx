import {refName} from './core'
import {useLayoutEffect,useRef} from 'react'
import type {Lesson,Part,ResponseSpec,StudyInfo} from './types/lesson'
import {tasks,shuffle,orderedSteps,tiers,eligible,examMinutes,grade,key,type Task} from './core'
import {Figure,MathText as M,Badge} from './Figure'
import './print.css'

export type Edition='notes'|'workbook'|'mock'

function PrintRefs({info,detail=false}:{info:StudyInfo;detail?:boolean}){
  return <div className="references">{info.sourceRefs.map(r=>
    <p key={refName(r)}><b>{refName(r)}</b>{!!r.slideNumbers.length&&<> · {r.slideTitle}</>} <span>{r.sourceFile}</span>{detail&&<> — {r.summaryNote}</>}</p>)}</div>
}

export function Solution({part,printing=false}:{part:Part;printing?:boolean}){
  const r=part.response,s=part.solution
  return <div className="solution">
    <div className="final"><b>Final answer</b> <M text={s.finalAnswer}/></div>
    {r.kind==='grid'&&<PaperGrid r={r} filled/>}
    {r.kind==='diagram'&&!Array.isArray(r.target)&&<Figure d={r.target}/>}
    {r.kind==='diagram'&&r.action==='select'&&Array.isArray(r.target)&&<Figure d={r.given} selected={r.target}/>}
    <h4>Step-by-step why</h4>
    <ol>{s.why.map((step,i)=><li key={i}><M text={step}/></li>)}</ol>
    <p className="trap"><b>Watch out</b> <M text={s.trapFeedback}/></p>
    {s.rubric?.map((line,i)=><p key={i}>✓ <M text={line}/></p>)}
    {printing&&<PrintRefs info={part} detail/>}
  </div>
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
    case 'recall':return <div className="options">{r.choices?.map(c=><div key={c.id}><i/> <M text={c.label}/>{c.figure&&<Figure d={c.figure}/>}</div>)}</div>
  }
}

const tier=(t:Task)=>eligible(t)?tiers.indexOf(t.part.difficulty):t.part.scope==='unmarked'?3:4
const groups=['Warmup Checks','Exam-Style Problems','Tricky / Edge Cases','Full Week · Self-assessment','Beyond the exam']
function Plan({l}:{l:Lesson}){
  return <div className="plan">
    <h2>Spaced Revision Plan</h2>
    <b>Read guide ~{l.readingMinutes} min　 /　 Do practice bank ~{l.practiceMinutes} min</b>
    <div>{['Day 1|Learn + warmups|25','Day 3|Rapid recall|10','Day 7|Mixed exam questions|15','Pre-exam|Cheat sheet + weak spots|10'].map(stage=>{
      const [day,action,time]=stage.split('|')
      return <div key={day}><b>{day} · ~{time}m</b><p>{action}</p><small>□　___ / ___</small></div>
    })}</div>
  </div>
}

function Notes({l}:{l:Lesson}){
  const cheat=l.concepts.filter(c=>c.cheat&&c.scope==='unmarked').sort((a,b)=>a.cheat!.rank-b.cheat!.rank)
  return <>
    <section data-chapter="Guided Notes">
      <div><h1>{l.title} <small>~{l.estimatedMinutes} min total</small></h1><Plan l={l}/></div>
      {[...l.concepts.map(c=>({scope:c.scope,card:<div key={c.id}><article>
        <h2>{c.title} <small>~{c.estimatedMinutes} min</small> <Badge scope={c.scope}/></h2>
        <div className="duo"><div>
          <p><b>In plain words</b> <M text={c.plainEnglish}/></p>
          <p><b>Course rule</b> <M text={c.courseRule}/></p>
          {c.notation?.map(n=><p key={n}><M text={n}/></p>)}
        </div><Figure d={c.figure}/></div>
        <p className="trap"><b>Watch out</b> <M text={c.watchOut}/></p>
        <PrintRefs info={c}/>
      </article></div>})),
      ...tasks(l).filter(t=>t.activity.role==='worked').map(({activity:a,part:p})=>({scope:p.scope,card:<div key={p.id}><article>
        <h2>Worked example · {p.id} <small>~{p.estimatedMinutes} min</small> <Badge scope={p.scope}/></h2>
        <div className="duo"><div><b><M text={a.givens}/></b><p><M text={p.prompt}/></p></div>{a.figure&&<Figure d={a.figure}/>}</div>
        <Solution part={p} printing/>
      </article></div>}))].sort((a,b)=>Number(a.scope!=='unmarked')-Number(b.scope!=='unmarked')).map(item=>item.card)}
    </section>
    <section data-chapter="Exam Cheat Sheet" data-cheat="true">
      <div><h1>1-Page Exam Cheat Sheet</h1>
      <div className={cheat.length>6?'columns compact':'columns'}>{cheat.map(c=><article key={c.id}>
        <h2>{c.title} <small>Slides {c.sourceRefs.flatMap(r=>r.slideNumbers).sort((a,b)=>a-b).join(', ')}</small></h2>
        <p><M text={c.cheat!.text}/></p>
        {cheat.length<=6&&c.notation?.map(n=><p key={n}><M text={n}/></p>)}
        <Figure d={c.figure}/>

      </article>)}</div></div>
    </section>
  </>
}

function Bank({list,mock,l}:{list:Task[];mock:boolean;l:Lesson}){
  const label=(i:number)=>mock?'Q'+(i+1):list[i].part.id
  const marks=list.map(t=>grade(t.part.response,{}).max)
  const cover=mock?<div className="cover">
    <h1>4CCS1FC1 · Mock Exam</h1>
    <b>{examMinutes(list.length)} minutes　 /　 {list.length} compulsory questions　 /　 {marks.reduce((n,m)=>n+m,0)} marks</b>
    <p>Closed book. Answer every question. Give short answers or select all and only the correct options. Wrong choices lose marks within that question, down to zero. No written proofs.</p>
  </div>:<div><h1>Question Bank <small>~{l.practiceMinutes} min</small></h1><p>{l.title} · {list.length} questions · Check your answers after the final question.</p></div>
  return <>
    <section data-chapter={mock?'Mock Exam':'Question Bank'} data-bank="true">
      {list.map((t,i)=>{
        const {part:p,activity:a}=t
        const r=p.response
        const figure=r.kind==='diagram'?r.given:a.figure
        return <div key={key(t)} data-question={key(t)}>
          {!i&&cover}
          {!mock&&(!i||tier(list[i-1])!==tier(t))&&<h3>{groups[tier(t)]}</h3>}
          <article><header><b>{label(i)}</b> <M text={a.givens}/> <Badge scope={p.scope}/>
            {!mock&&<small>{p.difficulty}</small>}<small>~{p.estimatedMinutes} min</small>
            {mock&&<b>{marks[i]} mk</b>}</header>
            <div className={figure?'duo':''}><div><p><M text={p.prompt}/></p>
              {r.kind==='diagram'?r.inputWord!==undefined&&<p>Input word · {r.inputWord||'ε'}</p>:<Blank r={r}/>}</div>
              {figure&&<Figure d={figure}/>}</div>
            {!mock&&<PrintRefs info={p}/>}
          </article>
        </div>
      })}
    </section>
    <section data-chapter={mock?'Full Mark Scheme':'Detailed Solutions'}>
      {list.map(({part:p},i)=><div data-key={key(list[i])} key={key(list[i])}>
        {!i&&<h1>{mock?'Full Mark Scheme & Step-by-Step Why':'Answer Key · Detailed Solutions'}</h1>}
        <article>
          <header><b>{label(i)}</b> {list[i].activity.givens} <Badge scope={p.scope}/><small>~{p.estimatedMinutes} min</small>{mock&&<b>{marks[i]} mk</b>}</header>
          <Solution part={p} printing/>
          {mock&&<p className="marks"><b>Marking</b> {p.response.kind==='recall'&&p.response.choices?
            <M text={grade(p.response,{}).detail+' · minimum 0'}/>:'1 for a correct response, 0 otherwise.'}</p>}
        </article>
      </div>)}
    </section>
  </>
}

// Find page breaks using measured blocks. Penalise singletons across the
// whole chapter so the last card never sits alone if it can share a page.
function breaks(heights:number[],capacity:number,bank:boolean,headings:boolean[]){
  const n=heights.length
  const cost=Array<number>(n+1).fill(Infinity),end:number[]=[]
  cost[n]=0
  for(let i=n-1;i>=0;i--){
    let height=0
    for(let j=i;j<n&&(!bank||j<i+3);j++){
      height+=heights[j]
      if(height>capacity)break
      const score=cost[j+1]+1+(1-height/capacity)**2+(j===i&&bank?100:0)-(headings[j+1]?.3:0)
      if(score<cost[i]){cost[i]=score;end[i]=j+1}
    }
    if(!end[i])throw Error('Oversized print card '+(i+1)+'. Shorten this block or split its parts.')
  }
  return end
}

function paginate(source:HTMLElement,output:HTMLElement,title:string){
  output.replaceChildren()
  for(const chapter of source.querySelectorAll<HTMLElement>('section[data-chapter]')){
    const blocks=Array.from(chapter.children)
    const heights=blocks.map(el=>el.getBoundingClientRect().height)
    if(chapter.scrollWidth>chapter.clientWidth+1)throw Error('Horizontal overflow in '+chapter.dataset.chapter)
    const capacity=242*96/25.4
    if(chapter.dataset.cheat&&heights[0]>capacity)throw Error('Cheat sheet overflow. Shorten ranked summaries.')
    const end=breaks(heights,capacity,!!chapter.dataset.bank,blocks.map(b=>!!b.querySelector('h3')))
    for(let i=0;i<blocks.length;i=end[i]){
      const sheet=document.createElement('div')
      sheet.className='sheet'
      const header=document.createElement('div')
      header.className='running'
      header.textContent='REVISION STUDIO    /    4CCS1FC1'
      const label=document.createElement('b')
      label.textContent=chapter.dataset.chapter!
      header.append(label)
      const body=document.createElement('div')
      body.className='pagebody'+(chapter.dataset.bank?' bank':'')
      for(const block of blocks.slice(i,end[i]))body.append(block.cloneNode(true))
      const footer=document.createElement('footer')
      footer.className='running'
      footer.textContent=title
      sheet.append(header,body,footer)
      output.append(sheet)
      // Use extra space for larger diagrams while keeping cards at their natural height.
      if(chapter.dataset.bank){
        for(const duo of body.querySelectorAll('.duo')){
          duo.classList.add('large-figure')
          if(body.scrollHeight>body.clientHeight)duo.classList.remove('large-figure')
        }
      }
      if(body.scrollHeight>body.clientHeight+1)throw Error('Vertical overflow in '+label.textContent)
    }
  }
  for(const marker of output.querySelectorAll('marker')){
    const id=marker.id
    marker.id='print-'+id
    marker.closest('svg')!.querySelectorAll('[marker-end="url(#'+id+')"]').forEach(el=>el.setAttribute('marker-end','url(#'+marker.id+')'))
  }
  const pages=output.querySelectorAll('.sheet')
  pages.forEach((sheet,i)=>{
    const b=document.createElement('b')
    b.textContent=(i+1)+' / '+pages.length
    sheet.querySelector('footer')!.append(b)
  })
  const ids=(attr:string)=>Array.from(output.querySelectorAll('['+attr+']'),e=>e.getAttribute(attr))
  const questions=ids('data-question')
  if(new Set(questions).size!==questions.length||JSON.stringify(questions)!==JSON.stringify(ids('data-key')))throw Error('Answer key mismatch')
}

export function Print({lesson,edition,ready,fail,paper}:{lesson:Lesson;edition:Edition;ready:()=>void;fail:(error:string)=>void;paper?:Task[]}){
  const source=useRef<HTMLDivElement>(null),out=useRef<HTMLDivElement>(null)
  useLayoutEffect(()=>{
    let live=true
    void source.current!.offsetHeight
    document.fonts.ready.then(()=>{
      if(!live)return
      try {
        paginate(source.current!,out.current!,edition==='mock'?'Foundations of Computing I':lesson.title)
        ready()
      }catch(err){fail(String(err))}
    })
    return ()=>{live=false}
  },[edition,lesson,ready,fail,paper])
  const mock=edition==='mock'
  const list=mock?paper!:tasks(lesson).filter(t=>t.activity.role==='practice').sort((a,b)=>tier(a)-tier(b))
  return <div className="print-root">
    <div ref={source} className="manuscript">{edition==='notes'?<Notes l={lesson}/>:<Bank list={list} mock={mock} l={lesson}/>}</div>
    <div ref={out} className="pages"/>
  </div>
}
