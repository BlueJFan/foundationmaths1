import {useEffect, useRef, useState} from 'react'
import { Pencil, Highlighter, Eraser, Undo2, Trash2, Minus, Plus, X } from 'lucide-react'
import {Figure} from './Figure'
import type {Drawing} from './types/lesson'

type Tool='Pen'|'Highlighter'|'Eraser'
type Point=[number,number]
type Stroke={tool:Tool; points:Point[]}
export type Pad={strokes:Stroke[]; note:string}
const colors={Pen:'#312b70',Highlighter:'#ffcf3466',Eraser:'#000'}
const width={Pen:3,Highlighter:26,Eraser:36}
function paint(ctx:CanvasRenderingContext2D,stroke:Stroke) {
  ctx.globalCompositeOperation=stroke.tool==='Eraser'?'destination-out':'source-over'
  ctx.strokeStyle=colors[stroke.tool]
  ctx.lineWidth=width[stroke.tool]
  ctx.lineCap=ctx.lineJoin='round'
  ctx.beginPath()
  ctx.moveTo(...stroke.points[0])
  stroke.points.forEach(([x,y])=>ctx.lineTo(x,y))
  ctx.stroke()
}
export function Scratchpad({pad,change,close,background}:{pad:Pad;change:(pad:Pad)=>void;close:()=>void;background?:Drawing}){
  const canvas=useRef<HTMLCanvasElement>(null)
  const active=useRef<{id:number;stroke:Stroke}|null>(null)
  const [tool,T]=useState<Tool>('Pen'),[zoom,Z]=useState(1)
  function redraw(){
    const ctx=canvas.current!.getContext('2d')!
    ctx.clearRect(0,0,800,900)
    pad.strokes.forEach(s=>paint(ctx,s))
    if(active.current)paint(ctx,active.current.stroke)
  }
  useEffect(redraw,[pad])
  function point(e:React.PointerEvent<HTMLCanvasElement>):Point{
    const box=e.currentTarget.getBoundingClientRect()
    return [Math.round(800*(e.clientX-box.left)/box.width),Math.round(900*(e.clientY-box.top)/box.height)]
  }
  function finish(e:React.PointerEvent<HTMLCanvasElement>){
    if(e.pointerId!==active.current?.id)return
    change({...pad,strokes:[...pad.strokes,active.current.stroke]})
    active.current=null
  }
  return <aside className="card pad stack">
    <div className="row"><h3>Scratchpad</h3><button className="icon" aria-label="Close scratchpad" onClick={close}><X/></button></div>
    <div className="flex gap-1 flex-wrap">
      {([['Pen',Pencil],['Highlighter',Highlighter],['Eraser',Eraser]] as const).map(([name,Icon])=>
        <button className="icon" key={name} aria-label={name} title={name} aria-pressed={tool===name} onClick={()=>T(name)}><Icon/></button>)}
      <button className="icon" title="Undo stroke" aria-label="Undo stroke" onClick={()=>change({...pad,strokes:pad.strokes.slice(0,-1)})}><Undo2/></button>
      <button className="icon" title="Clear ink" aria-label="Clear ink" onClick={()=>change({...pad,strokes:[]})}><Trash2/></button>
      <button className="icon ml-auto" aria-label="Zoom out" disabled={zoom<=1} onClick={()=>Z(zoom-.25)}><Minus/></button>
      <button className="icon" aria-label="Zoom in" disabled={zoom>=3} onClick={()=>Z(zoom+.25)}><Plus/></button>
    </div>
    <div className="paper">
      <div style={{position:'relative',width:zoom*100+'%'}}>{background&&<Figure d={background}/>}
        <canvas ref={canvas} width="800" height="900" aria-label="Drawing area. Use the notes field for typed work."
          onPointerDown={e=>{
            if(active.current)return
            e.currentTarget.setPointerCapture(e.pointerId)
            active.current={id:e.pointerId,stroke:{tool,points:[point(e)]}}
            redraw()
          }}
          onPointerMove={e=>{
            if(active.current?.id!==e.pointerId)return
            active.current.stroke.points.push(point(e))
            redraw()
          }} onPointerUp={finish} onPointerCancel={finish} onLostPointerCapture={finish}/>
      </div>
    </div>
    <textarea placeholder="Type notes here…" aria-label="Scratchpad notes" value={pad.note} onChange={e=>change({...pad,note:e.target.value})}/>
  </aside>
}
