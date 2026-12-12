import { useId } from 'react'
import katex from 'katex'
import 'katex/dist/katex.min.css'
import type { Drawing, Scope } from './types/lesson'
import type { Edge } from './core'

export function MathText({text}:{text:string}){
  return <>{text.split(/(\$\$[\s\S]*?\$\$|\$[^$\n]+\$|\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\])/g).map((s,i)=>{
    if(i%2===0)return s
    const displayMode=s.startsWith('$$')||s.startsWith('\\[')
    const cut=displayMode||s.startsWith('\\')?2:1
    return <span className="math-scroll" key={i} dangerouslySetInnerHTML={{__html:katex.renderToString(s.slice(cut,-cut),{displayMode,throwOnError:false})}}/>
  })}</>
}
export function Badge({scope}:{scope:Scope}){
  return scope==='unmarked'?null:<span className="badge">{scope==='not-exam'?'[Not Exam Material]':'[Scope unresolved]'}</span>
}
function labelAt(text:string,x:number,y:number) {
  return text.includes('$')?<foreignObject x={x-58} y={y-20} width="116" height="40">
    <div style={{textAlign:'center',fontSize:18,fontWeight:650,lineHeight:'40px',whiteSpace:'nowrap'}}><MathText text={text}/></div></foreignObject>:
    <text x={x} y={y} textAnchor="middle" dy=".32em" fontSize="18" fontWeight="650">{text}</text>
}

type Props = {d:Drawing; selected?:string[]; onPick?:(id:string)=>void; count?:number; route?:string[]; input?:string; activeEdges?:number[]}
export function Figure({d,selected=[],onPick,count,route=[],input,activeEdges=[]}:Props){
  const id='arrow'+useId().replace(/[^a-z0-9]/gi,'')
  const node=(key:string)=>d.nodes.find(n=>n.id===key)!
  const directed=d.directed||!!d.machine
  const r=27
  const xs=d.nodes.map(n=>n.x),ys=d.nodes.map(n=>n.y)
  if(d.regions?.length){xs.push(0,500);ys.push(0,260)}
  const path=(e:Edge)=>{
    const a=node(e.from), b=node(e.to)
    const group=d.edges.filter(f=>(f.from===e.from&&f.to===e.to)||(f.to===e.from&&f.from===e.to))
    const index=group.indexOf(e)
    const dx=b.x-a.x,dy=b.y-a.y,dist=Math.hypot(dx,dy)
    if(!dist){
      // Give the two symbol loops separate arrowheads. On the bottom
      // row, fan them downwards to clear transitions from higher states.
      if(d.machine && group.length<=2){
        const bottom=a.y===Math.max(...ys) && a.y>Math.min(...ys)
        const angle=bottom ? Math.PI+(index-(group.length-1)/2)*Math.PI/2 : index*Math.PI
        const point=(x:number,y:number)=>[
          a.x+x*Math.cos(angle)-y*Math.sin(angle),
          a.y+x*Math.sin(angle)+y*Math.cos(angle),
        ]
        const [x,y]=point(0,-94)
        return {p:'M'+point(-15,-24)+' C'+point(-52,-90)+' '+point(52,-90)+' '+point(16,-27),x,y}
      }
      const h=87+index*37, w=52+index*20
      return {p:'M'+(a.x-17)+' '+(a.y-22)+' C'+(a.x-w)+' '+(a.y-h)+' '+(a.x+w)+' '+(a.y-h)+' '+(a.x+17)+' '+(a.y-23),
        x:a.x,y:a.y-h*.75-20}
    }
    const bend=(index-(group.length-1)/2)*Math.min(96,dist*.55)*(a.id<b.id?1:-1)
    const cx=(a.x+b.x)/2-dy/dist*bend,cy=(a.y+b.y)/2+dx/dist*bend
    const clip=(n:typeof a,pad:number)=>{
      const scale=(r+pad)/Math.hypot(cx-n.x,cy-n.y)
      return [n.x+(cx-n.x)*scale,n.y+(cy-n.y)*scale]
    }
    const start=clip(a,1),end=clip(b,directed?5:1)
    const offset=(bend>0?1:-1)*15
    return {p:'M'+start+' Q'+cx+','+cy+' '+end,
      x:(start[0]+2*cx+end[0])/4-dy/dist*offset,y:(start[1]+2*cy+end[1])/4+dx/dist*offset}
  }
  const curves=d.edges.map(path)
  curves.forEach(({x,y})=>{xs.push(x);ys.push(y)})
  if(d.machine)xs.push(node(d.machine.initial).x-46)
  const bounds=[Math.min(...xs)-62,Math.min(...ys)-40,Math.max(...xs)+62,Math.max(...ys)+44]
  bounds[1]=Math.min(bounds[1],...d.nodes.map(n=>n.y-46))
  bounds[3]=Math.max(bounds[3],...d.nodes.map(n=>n.y+46))
  const pick=(key:string)=>onPick?{onClick:()=>onPick(key),className:'pick'}:{}
  return <svg className="figure" role="img" aria-label={d.alt} shapeRendering="geometricPrecision" viewBox={[bounds[0],bounds[1],bounds[2]-bounds[0],bounds[3]-bounds[1]].join(' ')}>
    <defs>{['ink','accent'].map(color=><marker key={color} id={id+color} markerWidth="8" markerHeight="8" refX="6" refY="3.5" orient="auto">
      <path d="M0 0 L7 3.5 L0 7 Z" fill={'var(--'+color+')'}/></marker>)}</defs>
    {d.regions?.map(reg=><path key={reg.id} {...pick(reg.id)} d={reg.svgPath} stroke="var(--accent)" fill="var(--accent)" fillOpacity={selected.includes(reg.id)?.55:.08}><title>{reg.label}</title></path>)}
    {d.machine&&<path d={'M'+(node(d.machine.initial).x-80)+' '+node(d.machine.initial).y+' h48'} fill="none" stroke="var(--ink)" strokeWidth="2.3" markerEnd={'url(#'+id+'ink)'}/>}
    {d.edges.slice(0,count).map((e,i)=>{
      const {x,y,p}=curves[i]
      const hit=activeEdges.includes(i)||route.some((v,j)=>v===e.from&&route[j+1]===e.to&&(input===undefined||input[j]===e.label))
      const color=hit?'accent':'ink'
      return <g key={i} style={{color:'var(--'+color+')'}}>
        <path className={activeEdges.includes(i)?'moving':undefined} pathLength={100} d={p} stroke="currentColor" strokeWidth={hit?3:2.1} fill="none" markerEnd={directed?'url(#'+id+color+')':undefined}/>
        {e.label&&labelAt(e.label,x,y)}
      </g>
    })}
    {d.nodes.map(n=>{
      const active=selected.includes(n.id), accept=d.machine?.favourable.includes(n.id)
      const color=active?'var(--accent)':accept?'var(--green)':'var(--ink)'
      return <g key={n.id} {...pick(n.id)} style={{color}}>
        {active&&<circle className="halo" cx={n.x} cy={n.y} r={r+6} fill="var(--accent)" opacity=".14"/>}
        <circle cx={n.x} cy={n.y} r={r} fill={active?'var(--tint)':accept?'var(--mint)':'var(--surface)'} stroke={color} strokeWidth={active?3.4:2.3}/>
        {accept&&<circle cx={n.x} cy={n.y} r={r-5} fill="none" stroke={color} strokeWidth="1.8"/>}
        {labelAt(n.label,n.x,n.y)}
      </g>
    })}
  </svg>
}
