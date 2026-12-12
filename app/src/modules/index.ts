import {validate} from '../validate'
import type {Lesson} from '../types/lesson'
import {tasks,key,mockEligible} from '../core'

type Config={code:string;name:string;lessons:string[]}
type Paper={title:string;ids:string[]}
const configs=import.meta.glob<Config>('./*/module.json',{eager:true,import:'default'})
const content=import.meta.glob<Lesson>(['../lessons/week_*.json','../lessons/reading_*.json','./*/lessons/*.json'],{eager:true,import:'default'})
const papers=import.meta.glob<Paper>('./*/papers/*.json',{eager:true,import:'default'})
export const modules=Object.entries(configs).map(([file,config])=>{
  const slug=file.split('/')[1]
  if(config.code.toLowerCase()!==slug||!config.lessons.length)throw Error('Invalid module '+file)
  const lessons=config.lessons.map(path=>{
    const id=path.startsWith('../../')?path.slice(3):'./'+slug+'/'+path.replace(/^\.\//,'')
    return validate(content[id])
  })
  if(new Set(lessons.map(l=>l.id)).size!==lessons.length)throw Error('Duplicate lesson ID')
  const pool=new Map(lessons.flatMap(tasks).filter(mockEligible).map(t=>[key(t),t]))
  const exams=Object.entries(papers).filter(([path])=>path.startsWith('./'+slug+'/papers/')).map(([path,p])=>{
    const id=path.split('/').at(-1)!.slice(0,-5)
    const week=lessons.find(l=>l.week===id)
    if(!p.ids.length||p.ids.length>10||new Set(p.ids).size!==p.ids.length||p.ids.some(k=>!pool.has(k)))throw Error('Invalid paper '+path)
    return {id,title:p.title,week,list:p.ids.map(k=>pool.get(k)!)}
  }).sort((a,b)=>Number(!!b.week)-Number(!!a.week))
  return {...config,slug,lessons,exams}
})
export const current=modules.find(m=>m.slug===sessionStorage.getItem('studio:module'))??
  modules.find(m=>m.slug==='4ccs1fc1')??modules[0]
export const downloadRoot=import.meta.env.BASE_URL+'downloads/'+current.slug+'/'
