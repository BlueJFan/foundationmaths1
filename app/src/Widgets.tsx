import {useId} from 'react'
import {multiple,selectionLabel,type Answer} from './core'
import {Figure,MathText} from './Figure'
import type {ResponseSpec} from './types/lesson'

export function Response({r,a,set,crossedOut=[],toggleCrossedOut}:{r:ResponseSpec;a:Answer;set:(a:Answer)=>void;crossedOut?:string[];toggleCrossedOut?:(id:string)=>void}){
  const name=useId(), ids=a.ids??[], multi=multiple(r)
  return <>
    <legend className="pill">{selectionLabel(r)}</legend>
    {r.choices.map(c=>{
      const crossed=crossedOut.includes(c.id)
      return <div className={'answer-option-row'+(crossed?' crossed-out':'')} key={c.id}
        onContextMenu={toggleCrossedOut?e=>{e.preventDefault();toggleCrossedOut(c.id)}:undefined}>
        <label className="choice">
          <input type={multi?'checkbox':'radio'} name={name} checked={ids.includes(c.id)} disabled={crossed}
            onChange={e=>set({ids:!multi?[c.id]:e.target.checked?[...ids,c.id]:ids.filter(id=>id!==c.id)})}/>
          <span><b>({c.id}) </b><MathText text={c.label}/>{c.figure&&<Figure d={c.figure}/>}</span>
        </label>
        {toggleCrossedOut&&<button type="button" className="crossout" aria-label={(crossed?'Restore':'Cross out')+' option '+c.id}
          aria-pressed={crossed} title={crossed?'Restore this option':'Cross out this option'} onClick={()=>toggleCrossedOut(c.id)}>{crossed?'↶':'×'}</button>}
      </div>
    })}
  </>
}
