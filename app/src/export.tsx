import {createRoot} from 'react-dom/client'
import '@fontsource-variable/inter'
import '@fontsource-variable/manrope'
import {Print, type Edition} from './Print'
import {validate} from './validate'
import {exam} from './core'
import type {Lesson} from './types/lesson'
import {lessons} from './lessons'

Object.assign(window,{renderLesson:(input:Lesson[],edition:Edition)=>new Promise<void>((resolve,reject)=>{
  const loaded=input.length?input.map(validate):lessons
  const paper=edition==='mock'?exam(loaded):undefined
  if(paper&&!paper.length)throw Error('No exam-scope questions')
  createRoot(document.getElementById('root')!,{onUncaughtError:reject}).render(
    <Print lesson={loaded[0]} edition={edition} paper={paper} ready={resolve} fail={reject}/>
  )
})})
