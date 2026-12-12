import {createRoot} from 'react-dom/client'
import '@fontsource-variable/inter'
import '@fontsource-variable/manrope'
import {Print, type Edition} from './Print'
import {validate} from './validate'
import {exam,key} from './core'
import type {Lesson} from './types/lesson'


Object.assign(window,{renderLesson:(input:Lesson[],edition:Edition,code:string,title:string,seed:number,exclude:string[])=>new Promise<void>((resolve,reject)=>{
  const loaded=input.map(validate)
  const paper=edition==='mock'?exam(loaded,()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296),exclude):undefined
  if(paper&&!paper.length)throw Error('No exam-scope questions')
  createRoot(document.getElementById('root')!,{onUncaughtError:reject}).render(
    <Print code={code} title={title} lesson={loaded[0]} edition={edition} paper={paper} ready={()=>{Object.assign(window,{paperIds:paper?.map(key)});resolve()}} fail={reject}/>
  )
})})
