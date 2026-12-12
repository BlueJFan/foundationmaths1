import {useEffect,useRef,useState,type CSSProperties} from 'react'
import {Eraser,Highlighter,PenLine,RotateCcw,Trash2,X} from 'lucide-react'
import {current} from './modules'

type Tool='pen'|'highlighter'|'eraser'
type Background='grid'|'dot'|'blank'
type Point={x:number;y:number;p:number}
type Stroke={tool:Tool;color:string;points:Point[]}
const palettes={light:['#174ea6','#a21caf','#9a3412'],dark:['#60a5fa','#f472b6','#facc15']}
function readDraft(key:string):Stroke[]{
  try{const data=JSON.parse(sessionStorage.getItem(key)??'[]');return Array.isArray(data)?data:[]}catch{return []}
}

export function Scratchpad({open,itemKey,onClose,dark}:{open:boolean;itemKey:string;onClose:()=>void;dark:boolean}){
  const canvas=useRef<HTMLCanvasElement>(null)
  const active=useRef<Stroke|undefined>(undefined)
  const palette=palettes[dark?'dark':'light']
  const [tool,setTool]=useState<Tool>('pen'),[colorIndex,setColorIndex]=useState(0)
  const color=palette[colorIndex]
  const [background,setBackground]=useState<Background>('grid'),[penOnly,setPenOnly]=useState(false)
  const storage='revision-studio:scratch:'+current.slug+':'+itemKey
  const [strokes,setStrokes]=useState<Stroke[]>(()=>readDraft(storage))
  useEffect(()=>{
    try{sessionStorage.setItem(storage,JSON.stringify(strokes.slice(-400)))}catch{/* A full session store must not block studying. */}
  },[storage,strokes])
  useEffect(()=>{
    const element=canvas.current
    if(!element)return
    const redraw=()=>{
      const rect=element.getBoundingClientRect(),ratio=Math.max(1,window.devicePixelRatio||1)
      element.width=Math.max(1,Math.round(rect.width*ratio));element.height=Math.max(1,Math.round(rect.height*ratio))
      const ctx=element.getContext('2d')
      if(!ctx)return
      ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,rect.width,rect.height)
      for(const stroke of strokes){
        ctx.save();ctx.globalCompositeOperation=stroke.tool==='eraser'?'destination-out':'source-over'
        ctx.strokeStyle=stroke.color;ctx.fillStyle=stroke.color;ctx.lineCap='round';ctx.lineJoin='round'
        ctx.globalAlpha=stroke.tool==='highlighter'?.28:1
        const points=stroke.points
        if(points.length===1){ctx.beginPath();ctx.arc(points[0].x,points[0].y,stroke.tool==='eraser'?9:2,0,Math.PI*2);ctx.fill()}
        else for(let i=1;i<points.length;i++){
          const a=points[i-1],b=points[i]
          ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y)
          ctx.lineWidth=stroke.tool==='eraser'?20:stroke.tool==='highlighter'?13:1.2+Math.max(a.p,b.p)*2.8
          ctx.stroke()
        }
        ctx.restore()
      }
    }
    redraw()
    const observer=new ResizeObserver(redraw);observer.observe(element)
    return ()=>observer.disconnect()
  },[strokes,open])
  function point(e:React.PointerEvent<HTMLCanvasElement>):Point{
    const rect=e.currentTarget.getBoundingClientRect()
    return {x:e.clientX-rect.left,y:e.clientY-rect.top,p:e.pointerType==='pen'&&e.pressure>0?e.pressure:.5}
  }
  function segment(stroke:Stroke,a:Point,b:Point){
    const ctx=canvas.current?.getContext('2d');if(!ctx)return
    ctx.save();ctx.globalCompositeOperation=stroke.tool==='eraser'?'destination-out':'source-over'
    ctx.globalAlpha=stroke.tool==='highlighter'?.28:1;ctx.strokeStyle=stroke.color;ctx.lineCap='round';ctx.lineJoin='round'
    ctx.lineWidth=stroke.tool==='eraser'?20:stroke.tool==='highlighter'?13:1.2+Math.max(a.p,b.p)*2.8
    ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();ctx.restore()
  }
  function start(e:React.PointerEvent<HTMLCanvasElement>){
    if(penOnly&&e.pointerType!=='pen')return
    e.preventDefault();e.currentTarget.setPointerCapture(e.pointerId)
    const p=point(e),stroke={tool,color,points:[p]}
    active.current=stroke
    if(tool==='eraser'){
      const ctx=canvas.current?.getContext('2d');ctx?.save();if(ctx){ctx.globalCompositeOperation='destination-out';ctx.beginPath();ctx.arc(p.x,p.y,10,0,Math.PI*2);ctx.fill();ctx.restore()}
    }else{
      const ctx=canvas.current?.getContext('2d');if(ctx){ctx.fillStyle=color;ctx.globalAlpha=tool==='highlighter'?.28:1;ctx.beginPath();ctx.arc(p.x,p.y,2,0,Math.PI*2);ctx.fill();ctx.globalAlpha=1}
    }
  }
  function move(e:React.PointerEvent<HTMLCanvasElement>){
    const stroke=active.current;if(!stroke)return
    e.preventDefault();const p=point(e),last=stroke.points[stroke.points.length-1]
    if(stroke.tool==='eraser'){
      const ctx=canvas.current?.getContext('2d');ctx?.save();if(ctx){ctx.globalCompositeOperation='destination-out';ctx.lineWidth=20;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(last.x,last.y);ctx.lineTo(p.x,p.y);ctx.stroke();ctx.restore()}
    }else segment(stroke,last,p)
    stroke.points.push(p)
  }
  function finish(){if(active.current){setStrokes(old=>[...old,active.current!].slice(-400));active.current=undefined}}
  return <>
    {open&&<button className="scratchpad-backdrop" aria-label="Close scratchpad" onClick={onClose}/>}
    <aside className={'scratchpad-panel'+(open?' open':'')} aria-label="Scratchpad" aria-hidden={!open}>
      <header><div><strong>Scratchpad</strong><small>Session only · {itemKey.split('/').at(-1)}</small></div><button className="icon" aria-label="Close scratchpad" onClick={onClose}><X/></button></header>
      <div className="scratchpad-tools" aria-label="Drawing tools">
        <button aria-pressed={tool==='pen'} title="Thin pen" onClick={()=>setTool('pen')}><PenLine/> Pen</button>
        <button aria-pressed={tool==='highlighter'} title="Highlighter" onClick={()=>setTool('highlighter')}><Highlighter/> Highlight</button>
        <button aria-pressed={tool==='eraser'} title="Eraser" onClick={()=>setTool('eraser')}><Eraser/> Erase</button>
      </div>
      <div className="scratchpad-tools palette" aria-label="Ink colour">
        {palette.map((ink,i)=><button key={ink} className="ink-swatch" style={{'--swatch':ink} as CSSProperties}
          aria-label={['Blue','Pink','Amber'][i]+' ink'} aria-pressed={color===ink} onClick={()=>{setColorIndex(i);setTool('pen')}}/>)}
        <label>Background <select value={background} onChange={e=>setBackground(e.target.value as Background)}>
          <option value="grid">Grid</option><option value="dot">Dot</option><option value="blank">Blank</option>
        </select></label>
      </div>
      <label className="pen-only"><input type="checkbox" checked={penOnly} onChange={e=>setPenOnly(e.target.checked)}/> Pen-Only · palm rejection</label>
      <div className={'scratchpad-canvas '+background}>
        <canvas ref={canvas} aria-label="Scratchpad drawing canvas" onPointerDown={start} onPointerMove={move}
          onPointerUp={finish} onPointerCancel={finish} onLostPointerCapture={finish}/>
      </div>
      <footer className="scratchpad-tools">
        <button onClick={()=>setStrokes(old=>old.slice(0,-1))}><RotateCcw/> Undo</button>
        <button onClick={()=>setStrokes([])}><Trash2/> Clear</button>
        <span className="scratchpad-count">{strokes.length} strokes</span>
      </footer>
    </aside>
  </>
}
