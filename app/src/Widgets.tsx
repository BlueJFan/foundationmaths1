import {useId} from 'react'
import {multiple,selectionLabel,type Answer} from './core'
import {Figure,MathText} from './Figure'
import type {ResponseSpec} from './types/lesson'

export function Response({r,a,set}:{r:ResponseSpec;a:Answer;set:(a:Answer)=>void}){
  const name=useId(), ids=a.ids??[], multi=multiple(r)
  return <>
    <legend className="pill">{selectionLabel(r)}</legend>
    {r.choices.map(c=><label className="choice" key={c.id}>
      <input type={multi?'checkbox':'radio'} name={name} checked={ids.includes(c.id)}
        onChange={e=>set({ids:!multi?[c.id]:e.target.checked?[...ids,c.id]:ids.filter(id=>id!==c.id)})}/>
      <span><b>({c.id}) </b><MathText text={c.label}/>{c.figure&&<Figure d={c.figure}/>}</span>
    </label>)}
  </>
}
