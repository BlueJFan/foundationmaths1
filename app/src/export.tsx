import {createRoot} from 'react-dom/client'
import '@fontsource-variable/inter'
import '@fontsource-variable/manrope'
import {Print, type Edition} from './Print'
import {validate} from './validate'
import type {Lesson} from './types/lesson'

Object.assign(window,{renderLesson:(lesson:Lesson,edition:Edition)=>new Promise<void>((resolve,reject)=>{
  validate(lesson)
  createRoot(document.getElementById('root')!,{onUncaughtError:reject}).render(
    <Print lesson={lesson} edition={edition} ready={resolve} fail={reject}/>
  )
})})
