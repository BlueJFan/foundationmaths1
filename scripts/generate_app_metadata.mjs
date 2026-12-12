import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..')
const src=path.join(root,'app','src')
const moduleRoot=path.join(src,'modules')
const generated=path.join(src,'generated')
fs.mkdirSync(generated,{recursive:true})

const readJson=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const slugify=id=>id.replaceAll('\\','/')
const modules=[]
const loaders=[]

for(const entry of fs.readdirSync(moduleRoot,{withFileTypes:true}).filter(e=>e.isDirectory()).sort((a,b)=>a.name.localeCompare(b.name))){
  const slug=entry.name,moduleDir=path.join(moduleRoot,slug),configPath=path.join(moduleDir,'module.json')
  if(!fs.existsSync(configPath))continue
  const config=readJson(configPath)
  if(config.code.toLowerCase()!==slug)throw new Error(`Module code ${config.code} does not match ${slug}`)
  const lessons=config.lessons.map(relative=>{
    const absolute=path.resolve(moduleDir,relative),lesson=readJson(absolute)
    const concepts=lesson.concepts.map(concept=>({
      id:concept.id,title:concept.title,plainEnglish:concept.plainEnglish,courseRule:concept.courseRule,watchOut:concept.watchOut,
      notation:concept.notation,scope:concept.scope,estimatedMinutes:concept.estimatedMinutes,cheat:concept.cheat,
      slideNumbers:[...new Set(concept.sourceRefs.flatMap(ref=>ref.slideNumbers??[]))],
    }))
    const conceptById=new Map(lesson.concepts.map(concept=>[concept.id,concept]))
    const tasks=lesson.activities.flatMap(activity=>activity.parts.map(part=>{
      const linked=activity.conceptIds.map(id=>conceptById.get(id)).filter(Boolean)
      const topic=linked[0]?.title??part.id
      const matrix=lesson.id==='week_07'&&part.id.match(/^T7\.4-(M\d+)$/)
      const shortLabel=matrix?'Adjacency matrix '+matrix[1]:part.id==='P2.2-covers'?'Hasse covers':topic
      return {
        key:lesson.id+'/'+part.id,lessonId:lesson.id,partId:part.id,activityRole:activity.role,
        conceptIds:[...activity.conceptIds],conceptTitles:linked.map(concept=>concept.title),conceptScopes:linked.map(concept=>concept.scope),
        origin:part.origin,originLabel:part.originLabel,difficulty:part.difficulty,scope:part.scope,
        estimatedMinutes:part.estimatedMinutes,multiSelect:part.response.accepted.length>1,
        mockEligible:activity.role==='practice'&&part.mockEligible!==false&&part.scope==='unmarked'&&linked.every(concept=>concept.scope==='unmarked'),
        slideNumbers:[...new Set(part.sourceRefs.flatMap(ref=>ref.slideNumbers??[]))],shortLabel,
      }
    }))
    const relativeFromGenerated=slugify(path.relative(generated,absolute))
    loaders.push(`  ${JSON.stringify(slug+'/'+lesson.id)}:()=>import(${JSON.stringify(relativeFromGenerated)}).then(m=>m.default as Lesson),`)
    return {id:lesson.id,week:lesson.week,title:lesson.title,readingMinutes:lesson.readingMinutes,practiceMinutes:lesson.practiceMinutes,
      keywords:lesson.keywords??[],concepts,tasks}
  })
  const paperDir=path.join(moduleDir,'papers')
  const exams=fs.existsSync(paperDir)?fs.readdirSync(paperDir).filter(name=>name.endsWith('.json')).sort().map(name=>{
    const paper=readJson(path.join(paperDir,name)),id=path.basename(name,'.json')
    return {id,title:paper.title,weekId:lessons.some(lesson=>lesson.id===id)?id:undefined,ids:paper.ids}
  }):[]
  modules.push({code:config.code,name:config.name,slug,lessons,exams})
}

if(!modules.length)throw new Error('No module configurations found')
fs.writeFileSync(path.join(generated,'courseMetadata.json'),JSON.stringify({modules}),{encoding:'utf8'})
fs.writeFileSync(path.join(generated,'lessonLoaders.ts'),[
  "import type {Lesson} from '../types/lesson'",
  'export const lessonLoaders:Record<string,()=>Promise<Lesson>>={',
  ...loaders,
  '}',
  '',
].join('\n'),{encoding:'utf8'})
console.log(`Generated metadata for ${modules.reduce((n,m)=>n+m.lessons.length,0)} lessons in ${modules.length} module(s)`)
