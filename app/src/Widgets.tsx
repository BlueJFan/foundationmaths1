import { useState } from 'react'
import { ArrowRight, Undo2, X, Check, ChevronRight } from 'lucide-react'
import { gridValues, mapping, orderedSteps, shuffle, type Answer } from './core'
import { Figure, MathText as M } from './Figure'
import type { ResponseSpec, Pair, Item } from './types/lesson'

type Props<K extends ResponseSpec['kind']=ResponseSpec['kind']> = {
  r:Extract<ResponseSpec,{kind:K}>; a:Answer; set:(a:Answer)=>void
}
function toggle<T>(items:T[],x:T){return items.includes(x)?items.filter(v=>v!==x):[...items,x]}
function Diagram({r,a,set}:Props<'diagram'>){
  const d=r.given, ids=a.ids??[], edges=a.edges??d.edges
  const [from,F]=useState(d.nodes[0]?.id),[to,T]=useState(d.nodes[0]?.id),[label,L]=useState('')
  const items=[...d.nodes,...d.regions??[]]
  const name=(id:string)=>items.find(n=>n.id===id)?.label
  const trace=r.action==='trace', edit=r.action==='edit'
  const pick=(id:string)=>set({ids:trace?[...ids,id]:toggle(ids,id)})
  const word=r.inputWord===undefined?null:Array.from(r.inputWord)
  return <>
    <div className="drawing">
      {word&&<div className="word">Input word {word.length?word.map((letter,i)=><span key={i} className={i===ids.length-1?'current':i<ids.length-1?'consumed':''}>{letter}</span>):'ε'}</div>}
      <Figure d={{...d,edges}} onPick={edit?undefined:pick} selected={trace?ids.slice(-1):ids} route={trace?ids:[]} input={r.inputWord}/>
      {d.machine&&<div className="legend"><span><ArrowRight size={17}/>Initial state</span><span><i/>Favourable state</span></div>}
    </div>
    {edit?<div className="stack">
      <div className="flex gap-2 flex-wrap items-center">
        {([['From',from,F],['To',to,T]] as const).map(([title,value,change])=><label key={title}>{title} <select value={value} onChange={e=>change(e.target.value)}>{d.nodes.map(n=><option value={n.id} key={n.id}>{n.label}</option>)}</select></label>)}
        <input placeholder="Edge label" aria-label="Edge label" value={label} onChange={e=>L(e.target.value)}/>
        <button onClick={()=>set({edges:[...edges,{from,to,label:label.trim()}]})}>Add edge</button>
      </div>
      <div className="flex flex-wrap gap-2">{edges.map((e,i)=><button key={i} onClick={()=>set({edges:edges.filter((_,j)=>j!==i)})}>{name(e.from)} {d.directed?'→':'—'} {name(e.to)} {e.label}<X/></button>)}</div>
    </div>:<>
      <div className="flex items-center gap-3 flex-wrap">
        <strong>{trace?'Add state':'Select'}</strong>
        {items.map(n=><button className="state" key={n.id} aria-pressed={!trace&&ids.includes(n.id)} onClick={()=>pick(n.id)}><M text={n.label}/></button>)}
        {trace&&<button className="ghost ml-auto" disabled={!ids.length} onClick={()=>set({ids:ids.slice(0,-1)})}><Undo2/> Undo</button>}
      </div>
      {trace&&<div className="sequence" aria-live="polite">
        {Array.from({length:Math.max(ids.length,(word?.length??0)+1)},(_,i)=><span key={i}>
          {i>0&&<ArrowRight/>}<b className={ids[i]?'filled':i===ids.length?'now':''}>{name(ids[i])||'?'}</b>
        </span>)}
      </div>}
    </>}
  </>
}
function Grid({r,a,set}:Props<'grid'>){
  const values=gridValues(r,a)
  const [focus,setFocus]=useState(-1)
  return <div className="overflow-x-auto"><table><thead><tr><th/>{r.columns.map((c,i)=><th className={focus>=0 && focus%r.columns.length===i?'lit':''} key={i}><M text={c}/></th>)}</tr></thead>
    <tbody>{r.rows.map((row,i)=><tr key={i}><th className={Math.floor(focus/r.columns.length)===i?'lit':''}><M text={row}/></th>
      {r.given[i].map((given,j)=>{
        const k=i*r.columns.length+j
        const props={'aria-label':row+' / '+r.columns[j], value:values[k],onFocus:()=>setFocus(k),
          onChange:(e:{target:{value:string}})=>set({cells:values.with(k,e.target.value)})}
        return <td key={j}>{given!==null?<M text={given}/>:r.allowed?
          <select {...props}><option value="">–</option>{r.allowed.map(c=><option key={c}>{c}</option>)}</select>:<input {...props}/>}</td>
      })}</tr>)}</tbody></table></div>
}
export function Mapper({r,a,set}:Props<'map'>){
  const pairs=a.pairs??r.given
  const [left,select]=useState('')
  const y=(items:Item[],id:string)=>items.findIndex(n=>n.id===id)*58+25
  const fixed=(x:string,v:string)=>r.given.some(([s,t])=>s===x&&t===v)
  function connect(v:string){
    if(!left || fixed(left,v))return
    const next:Pair[] = pairs.some(([x,t])=>x===left&&t===v)?pairs.filter(([x,t])=>x!==left||t!==v):[...pairs,[left,v]]
    set({pairs:next})
    select('')
  }
  const {unused}=mapping(pairs,r)
  return <div className="stack"><p>Select an input, then a target. Repeat a pair to remove it.</p>
    <div className="mapper">
      <div>{r.left.map(n=><button key={n.id} aria-pressed={left===n.id} onClick={()=>select(n.id)}><M text={n.label}/></button>)}</div>
      <svg width="100%" height={Math.max(r.left.length,r.right.length)*58} aria-label="Mapping lines">
        {pairs.map(([x,v])=><line key={JSON.stringify([x,v])} x1="0" x2="100%" y1={y(r.left,x)} y2={y(r.right,v)} stroke={fixed(x,v)?'var(--muted)':'var(--accent)'} strokeWidth="2"/>)}
      </svg>
      <div>{r.right.map(n=><button key={n.id} disabled={!left||fixed(left,n.id)} onClick={()=>connect(n.id)}><M text={n.label}/></button>)}</div>
    </div>
    <div className="flex gap-2 flex-wrap">{pairs.map(([x,v])=><button key={JSON.stringify([x,v])} disabled={fixed(x,v)} onClick={()=>set({pairs:pairs.filter(([s,t])=>s!==x||t!==v)})}>
      {r.left.find(n=>n.id===x)?.label} → {r.right.find(n=>n.id===v)?.label} {!fixed(x,v)&&<X/>}</button>)}</div>
    <small>Unused targets · {unused.map(n=>n.label).join(', ')||'None'}</small></div>
}
function Steps({r,a,set}:Props<'steps'>){
  const [pool]=useState(()=>shuffle(r.steps))
  const ids=a.ids??[]
  if(r.mode==='write')return <textarea aria-label="Your argument" value={a.text??''} onChange={e=>set({text:e.target.value})}/>
  if(r.mode==='complete')return <div className="stack">{orderedSteps(r).map(s=>{
    const i=r.blanks.indexOf(s.id)
    return <label key={s.id}><M text={s.statement}/> {i<0?<M text={s.reason}/>:<select value={a.cells?.[i]??''} onChange={e=>set({cells:r.blanks.map((_,j)=>i===j?e.target.value:a.cells?.[j]??'')})}><option value="">Choose a reason</option>{pool.map(p=><option key={p.id}>{p.reason}</option>)}</select>}</label>
  })}</div>
  return <div className="stack">{ids.map((id,i)=><button key={id} onClick={()=>set({ids:toggle(ids,id)})}>{i+1}. <M text={pool.find(s=>s.id===id)!.statement}/><X/></button>)}
    <small>Choose the next step</small>{pool.filter(s=>!ids.includes(s.id)).map(s=><button key={s.id} onClick={()=>set({ids:[...ids,s.id]})}><M text={s.statement}/></button>)}</div>
}
export function Worked({r,done}:{r:Extract<ResponseSpec,{kind:'steps'}>;done:()=>void}){
  const steps=orderedSteps(r)
  const [index,I]=useState(0), [prediction,P]=useState('')
  return <div className="stack">
    {steps.slice(0,index).map((s,i)=><div className="callout" key={s.id}><strong>{i+1}. <M text={s.statement}/></strong><p><M text={s.reason}/></p>
      {!!s.requires.length&&<small>Uses step {s.requires.map(id=>steps.findIndex(v=>v.id===id)+1).join(', ')}</small>}</div>)}
    {index<steps.length&&<>
      <label>Predict step {index+1} of {steps.length}<input className="w-full mt-2" placeholder="What happens next, and why?" value={prediction} onChange={e=>P(e.target.value)}/></label>
      <button className="primary" onClick={()=>{I(index+1);P('');if(index+1===steps.length)done()}}>Reveal step <ChevronRight/></button></>}
  </div>
}
function Recall({r,a,set}:Props<'recall'>){
  return r.choices?<div className="stack">{r.choices.map(c=><label className="choice" key={c.id}>
    <input type="checkbox" checked={a.ids?.includes(c.id)??false} onChange={()=>set({ids:toggle(a.ids??[],c.id)})}/>
    <M text={c.label}/>{c.figure&&<Figure d={c.figure}/>}</label>)}</div>:
    <input className="w-full" aria-label="Your answer" placeholder="Your answer" value={a.text??''} onChange={e=>set({text:e.target.value})}/>
}
export function Response({r,a,set}:Props){
  const props={a,set}
  switch(r.kind){
    case 'diagram':return <Diagram {...props} r={r}/>
    case 'grid':return <Grid {...props} r={r}/>
    case 'map':return <Mapper {...props} r={r}/>
    case 'steps':return <Steps {...props} r={r}/>
    case 'recall':return <Recall {...props} r={r}/>
    case 'scratch':return <p className="flex items-center gap-2"><Check/> Sketch or type in your scratchpad, then compare with the rubric.</p>
  }
}
