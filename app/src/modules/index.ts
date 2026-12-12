import {validate} from '../validate'
import metadata from '../generated/courseMetadata.json'
import {lessonLoaders} from '../generated/lessonLoaders'
import type {Lesson} from '../types/lesson'
import type {Task} from '../core'
import type {LessonMetadata,ModuleMetadata} from '../courseMeta'

export const modules=metadata.modules as ModuleMetadata[]
export const current=modules.find(m=>m.slug===sessionStorage.getItem('studio:module'))??
  modules.find(m=>m.slug==='4ccs1fc1')??modules[0]
export const downloadRoot=import.meta.env.BASE_URL+'downloads/'+current.slug+'/'
const lessonCache=new Map<string,Lesson>()
const cacheKey=(slug:string,id:string)=>slug+'/'+id

export async function loadLesson(slug:string,id:string):Promise<Lesson>{
  const key=cacheKey(slug,id),cached=lessonCache.get(key)
  if(cached)return cached
  const loader=lessonLoaders[key]
  if(!loader)throw new Error('No lazy lesson loader registered for '+key)
  const lesson=validate(await loader())
  if(lesson.id!==id)throw new Error('Lesson chunk ID mismatch for '+key)
  lessonCache.set(key,lesson)
  return lesson
}

export async function loadLessons(slug:string,ids?:string[]):Promise<Lesson[]>{
  const module=modules.find(item=>item.slug===slug)
  if(!module)throw new Error('Unknown module '+slug)
  const wanted=ids?new Set(ids):undefined
  const selected=module.lessons.filter(item=>!wanted||wanted.has(item.id))
  return Promise.all(selected.map(item=>loadLesson(slug,item.id)))
}

export async function loadTasksForIds(slug:string,ids:string[]):Promise<Task[]>{
  const requested=new Set(ids)
  const lessonIds=[...new Set(ids.map(id=>id.split('/')[0]))]
  const lessons=await loadLessons(slug,lessonIds)
  const byId=new Map(lessons.flatMap(lesson=>lesson.activities.flatMap(activity=>activity.parts.map(part=>[
    lesson.id+'/'+part.id,{lesson,activity,part} satisfies Task,
  ] as const))))
  return ids.map(id=>byId.get(id)).filter((task):task is Task=>!!task&&requested.has(task.lesson.id+'/'+task.part.id))
}

export function taskMetadata(slug=current.slug):LessonMetadata['tasks']{
  return modules.find(item=>item.slug===slug)?.lessons.flatMap(lesson=>lesson.tasks)??[]
}
