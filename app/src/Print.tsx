import {Origin} from './Origin'
import {refName} from './core'
import {useLayoutEffect,useRef} from 'react'
import type {Lesson,Part,ResponseSpec,StudyInfo} from './types/lesson'
import {tasks,selectionLabel,multiple,tiers,eligible,grade,key,type Task,type Answer} from './core'
import {Figure,MathText as M,Badge} from './Figure'
import {mockDurationMinutes,studyTiming} from './timing'
import './print.css'

export type Edition='notes'|'workbook'|'mock'

function PrintRefs({info,detail=false}:{info:StudyInfo;detail?:boolean}){
  if(detail){
    const files=info.sourceRefs.reduce<Record<string,StudyInfo["sourceRefs"]>>((groups,ref)=>{(groups[ref.sourceFile]??=[]).push(ref);return groups},{})
    return <div className="references">{Object.entries(files).map(([file,refs])=>
      <p key={file}><span>{file}</span> · {refs.map(r=><span key={refName(r)}><b>{refName(r)}</b> {r.slideNumbers.length?r.slideTitle:''} </span>)}</p>)}</div>
  }
  return <div className="references">{info.sourceRefs.map((r,i)=>
    <p key={`${r.sourceFile}:${refName(r)}:${i}`}><b>{refName(r)}</b>{!!r.slideNumbers.length&&<> · {r.slideTitle}</>} <span>{r.sourceFile}</span></p>)}
    </div>
}

export function Solution({part,printing=false,answer}:{part:Part;printing?:boolean;answer?:Answer}){
  const r=part.response,s=part.solution
  return <div className="solution">
    <div className="final"><b>Final answer</b> <M text={s.finalAnswer}/></div>
    <h4>Step-by-step why</h4>
    <ol>{s.why.map((step,i)=><li key={i}><M text={step}/></li>)}</ol>
    <p className="trap"><b>Watch out</b> <M text={s.trapFeedback}/></p>
    <div className="option-key"><h4>Option reasoning</h4>
      {r.choices.map(c=>{
        const accepted=r.accepted.includes(c.id),selected=answer?.ids?.includes(c.id)??false
        const state=accepted?(selected?'matched':'missed'):(selected?'wrong':'neutral')
        const feedback=answer?(accepted?(selected?'Correct selection':'Missed correct option'):(selected?'Wrong selection':'Incorrect option')):(accepted?'Correct option':'Distractor')
        return <p className={'option-explanation '+state} key={c.id}><b>({c.id}) {feedback} · {c.marks>0?'+':''}{c.marks}</b> · <M text={c.explanation}/></p>
      })}
    </div>
    {printing&&<PrintRefs info={part} detail/>}
  </div>
}
function Blank({r}:{r:ResponseSpec}){
  return <>
    <small className="mode">{selectionLabel(r)}</small>
    <div className={'options '+(multiple(r)?'multi':'single')}>{r.choices.map(c=>
      <div key={c.id}><i/><span><b>({c.id}) </b><M text={c.label}/>{c.figure&&<Figure d={c.figure}/>}</span></div>)}
    </div>
  </>
}

const tier=(t:Task)=>eligible(t)?tiers.indexOf(t.part.difficulty):3
const groups=['Warmup Checks','Exam-Style Problems','Tricky / Edge Cases','Beyond the exam']
function Plan({timing}:{timing:ReturnType<typeof studyTiming>}){
  return <div className="plan">
    <h2>Spaced Revision Plan</h2>
    <b>Learn ~{timing.learn} min　 ·　 Practice ~{timing.practice} min　 ·　 Total ~{timing.total} min</b>
    <div>{['Day 1|Learn + warmups|25','Day 3|Rapid recall|10','Day 7|Mixed exam questions|15','Pre-exam|Cheat sheet + weak spots|10'].map(stage=>{
      const [day,action,time]=stage.split('|')
      return <div key={day}><b>{day} · ~{time}m</b><p>{action}</p><small>□　___ / ___</small></div>
    })}</div>
  </div>
}

function Notes({l}:{l:Lesson}){
  const timing=studyTiming(l.concepts,tasks(l).map(t=>({role:t.activity.role,estimatedMinutes:t.part.estimatedMinutes})))
  const cheat=l.concepts.filter(c=>c.cheat&&c.scope==='unmarked').sort((a,b)=>a.cheat!.rank-b.cheat!.rank)
  return <>
    <section data-chapter="Guided Notes">
      <div><h1>{l.title} <small>~{timing.total} min total</small></h1><Plan timing={timing}/></div>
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
        <h2>Worked example · {p.id} <small>~{p.estimatedMinutes} min</small> <Badge scope={p.scope}/> <Origin part={p}/></h2>
        <div className="duo"><div><b><M text={a.givens}/></b><p><M text={p.prompt}/></p></div>{a.figure&&<Figure d={a.figure}/>}</div>
        <Blank r={p.response}/>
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

function Bank({list,mock,l,title}:{title:string;list:Task[];mock:boolean;l:Lesson}){
  const label=(i:number)=>mock?'Q'+(i+1):list[i].part.id
  const marks=list.map(t=>grade(t.part.response,{}).max)
  const timing=studyTiming(l.concepts,tasks(l).map(t=>({role:t.activity.role,estimatedMinutes:t.part.estimatedMinutes})))
  const mockMinutes=mockDurationMinutes(list,title==='Full-Module Mock Exam 1'||title==='Full-Module Mock Exam 2')
  const cover=mock?<div className="cover">
    <h1>{title}</h1>
    <b>{mockMinutes} minutes　 /　 {list.length} compulsory questions　 /　 {marks.reduce((n,m)=>n+m,0)} marks</b>
    <p>Closed book. Answer every question. Mark one circle for Single Answer. Tick all and only the correct boxes for Select ALL that apply. Wrong choices lose marks within that question, down to zero. No written proofs.</p>
  </div>:<div><h1>Question Bank <small>Learn ~{timing.learn} min · Practice ~{timing.practice} min · Total ~{timing.total} min</small></h1><p>{l.title} · {list.length} questions · Check your answers after the final question.</p></div>
  return <>
    <section data-chapter={mock?'Mock Exam':'Question Bank'} data-bank="true">
      {list.map((t,i)=>{
        const {part:p,activity:a}=t
        const r=p.response
        const figure=a.figure
        return <div key={key(t)} data-question={key(t)}>
          {!i&&cover}
          {!mock&&(!i||tier(list[i-1])!==tier(t))&&<h3>{groups[tier(t)]}</h3>}
          <article><header><b>{label(i)}</b> <M text={a.givens}/> <Badge scope={p.scope}/> <Origin part={p}/>
            {!mock&&<small>{p.difficulty}</small>}<small>~{p.estimatedMinutes} min</small>
            {mock&&<b>{marks[i]} mk</b>}</header>
            <div className={figure?'duo':''}><div><p><M text={p.prompt}/></p>
              </div>{figure&&<Figure d={figure}/>}</div>
            <Blank r={r}/>
            {!mock&&<PrintRefs info={p}/>}
          </article>
        </div>
      })}
    </section>
    <section data-chapter={mock?'Full Mark Scheme':'Detailed Solutions'}>
      {list.map(({part:p},i)=><div data-key={key(list[i])} key={key(list[i])}>
        {!i&&<h1>{mock?'Full Mark Scheme & Step-by-Step Why':'Answer Key · Detailed Solutions'}</h1>}
        <article>
          <header><b>{label(i)}</b>  <Badge scope={p.scope}/> <Origin part={p}/><small>~{p.estimatedMinutes} min</small>{mock&&<b>{marks[i]} mk</b>}</header>
          <Solution part={p} printing/>
          {mock&&<p className="marks">Add the signed marks of selected options only. Minimum 0.</p>}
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

function paginate(source:HTMLElement,output:HTMLElement,title:string,code:string){
  output.replaceChildren()
  for(const chapter of source.querySelectorAll<HTMLElement>('section[data-chapter]')){
    const blocks=Array.from(chapter.children)
    const heights=blocks.map(el=>el.getBoundingClientRect().height)
    if(chapter.scrollWidth>chapter.clientWidth+1)throw Error('Horizontal overflow in '+chapter.dataset.chapter)
    const capacity=242*96/25.4
    if(chapter.dataset.cheat&&heights[0]>capacity)throw Error('Cheat sheet overflow. Shorten ranked summaries.')
    heights.forEach((h,j)=>{
      if(h>capacity)throw Error(chapter.dataset.chapter+' '+(j+1)+' too tall at '+Math.round(h)+'px')
    })
    const end=breaks(heights,capacity,!!chapter.dataset.bank,blocks.map(b=>!!b.querySelector('h3')))
    for(let i=0;i<blocks.length;i=end[i]){
      const sheet=document.createElement('div')
      sheet.className='sheet'
      const header=document.createElement('div')
      header.className='running'
      header.textContent='REVISION STUDIO    /    '+code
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

export function Print({lesson,edition,ready,fail,paper,code,title}:{code:string;title:string;lesson:Lesson;edition:Edition;ready:()=>void;fail:(error:string)=>void;paper?:Task[]}){
  const source=useRef<HTMLDivElement>(null),out=useRef<HTMLDivElement>(null)
  useLayoutEffect(()=>{
    let live=true
    void source.current!.offsetHeight
    document.fonts.ready.then(()=>{
      if(!live)return
      try {
        paginate(source.current!,out.current!,edition==='mock'?title:lesson.title,code)
        ready()
      }catch(err){fail(String(err))}
    })
    return ()=>{live=false}
  },[edition,lesson,ready,fail,paper,code,title])
  const mock=edition==='mock'
  const list=mock?paper!:tasks(lesson).filter(t=>t.activity.role==='practice').sort((a,b)=>tier(a)-tier(b))
  return <div className="print-root">
    <div ref={source} className="manuscript">{edition==='notes'?<Notes l={lesson}/>:<Bank title={title} list={list} mock={mock} l={lesson}/>}</div>
    <div ref={out} className="pages"/>
  </div>
}
