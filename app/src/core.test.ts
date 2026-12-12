import {describe,it,expect} from 'vitest'
import metadata from './generated/courseMetadata.json'
import {grade,schedule,toggleCrossedOut} from './core'
import {emptyProgress,importProgressBackup,type Progress} from './progressData'
import {buildSearchIndex,filterPracticeMetadata,filterSprintMetadata,searchIndex,type SprintPool} from './discovery'
import {questionShortcut,shouldHandleShortcut} from './hotkeys'
import type {LessonMetadata,TaskMetadata} from './courseMeta'

const lessons=(metadata as {modules:{lessons:LessonMetadata[]}[]}).modules[0].lessons
const baseTask=(id:string,changes:Partial<TaskMetadata>={}):TaskMetadata=>({
  key:'week_01/'+id,lessonId:'week_01',partId:id,activityRole:'practice',conceptIds:['c'],conceptTitles:['Concept'],conceptScopes:['unmarked'],
  origin:'official',originLabel:'Practice Work',difficulty:'Exam-Level',scope:'unmarked',estimatedMinutes:3,multiSelect:false,
  mockEligible:true,slideNumbers:[1],shortLabel:id,...changes,
})

describe('SM-2 scheduling',()=>{
  it('uses the initial intervals, grows the next interval, and resets a lapse',()=>{
    const now=Date.UTC(2026,0,1)
    const first=schedule(undefined,4,now)
    expect(first.days).toBe(3)
    const second=schedule(first,4,now)
    expect(second.days).toBe(8)
    const lapse=schedule(second,1,now)
    expect(lapse.days).toBe(0)
    expect(lapse.repetitions).toBe(0)
    expect(lapse.due).toBe(now+600000)
  })
  it('keeps ease at its lower bound and schedules correct lucky guesses early',()=>{
    const now=Date.UTC(2026,0,1)
    const low=schedule({ease:1.3,repetitions:9,days:500,due:now,grade:5},0,now)
    expect(low.ease).toBeGreaterThanOrEqual(1.3)
    const guessed=schedule(undefined,5,now,'guessed')
    const certain=schedule(undefined,5,now,'certain')
    expect(guessed.due).toBeLessThan(certain.due)
    expect(guessed.grade).toBe(2)
  })
})

describe('backup import validation',()=>{
  const store=()=>{
    const values=new Map<string,string>([['progress','keep-me']])
    return {values,getItem:(key:string)=>values.get(key)??null,setItem:(key:string,value:string)=>values.set(key,value)}
  }
  it('restores a valid backup completely',()=>{
    const storage=store(),data:Progress={module:'4CCS1FC1',version:1,mcq:true,parts:{'week_01/Q1':{submitted:true,correct:false,flagged:true,attempts:2,history:[{at:1,correct:false,answer:{ids:['B']}}]}},keywords:{'week_01/c1':true}}
    const imported=importProgressBackup(JSON.stringify(data),'4CCS1FC1','progress',storage,true)
    expect(JSON.parse(storage.getItem('progress')!)).toEqual(imported)
    expect(imported.parts['week_01/Q1'].history?.[0].answer?.ids).toEqual(['B'])
    expect(imported.keywords['week_01/c1']).toBe(true)
  })
  it('imports legacy records with safe defaults and preserves their review state',()=>{
    const storage=store(),legacy={version:1,parts:{'week_02/Q2':{attempts:4,review:{ease:2.3,repetitions:2,days:3,due:123,grade:4}}},keywords:{'week_02/c':true}}
    const imported=importProgressBackup(JSON.stringify(legacy),'4CCS1FC1','progress',storage,true)
    expect(imported.mcq).toBe(true)
    expect(imported.parts['week_02/Q2'].review).toEqual(legacy.parts['week_02/Q2'].review)
    expect(imported.parts['week_02/Q2'].answer).toBeUndefined()
    expect(imported.keywords['week_02/c']).toBe(true)
  })
  it('rejects malformed, truncated, wrong-type, and wrong-module data without touching storage',()=>{
    const invalid=['{','[]','"wrong type"',JSON.stringify({version:1,parts:[],keywords:{}}),
      JSON.stringify({module:'OTHER',version:1,mcq:true,parts:{},keywords:{}})]
    for(const text of invalid){
      const storage=store()
      expect(()=>importProgressBackup(text,'4CCS1FC1','progress',storage,true)).toThrow()
      expect(storage.getItem('progress')).toBe('keep-me')
    }
  })
})

describe('practice filters and option elimination',()=>{
  const items=[baseTask('official'),baseTask('extra',{origin:'generated',originLabel:'AI-Generated Extra'}),
    baseTask('scope',{scope:'not-exam'}),baseTask('multi',{multiSelect:true})]
  const progress=emptyProgress('4CCS1FC1')
  progress.parts['week_01/extra']={submitted:true,correct:true}
  progress.parts['week_01/scope']={submitted:true,correct:false,review:{ease:2.5,repetitions:0,days:0,due:0,grade:1}}
  progress.parts['week_01/multi']={flagged:true}
  it('implements All, Official, AI Extra, Unanswered, Needs Retry, and Flagged',()=>{
    expect(filterPracticeMetadata(items,progress,'all',true).map(t=>t.partId)).toEqual(['official','extra','scope','multi'])
    expect(filterPracticeMetadata(items,progress,'official',true).map(t=>t.partId)).toEqual(['official','scope','multi'])
    expect(filterPracticeMetadata(items,progress,'extra',true).map(t=>t.partId)).toEqual(['extra'])
    expect(filterPracticeMetadata(items,progress,'unanswered',true).map(t=>t.partId)).toEqual(['official','multi'])
    expect(filterPracticeMetadata(items,progress,'retry',true).map(t=>t.partId)).toEqual(['scope'])
    expect(filterPracticeMetadata(items,progress,'flagged',true).map(t=>t.partId)).toEqual(['multi'])
  })
  it('crossing out removes an active selection while grading ignores cross-out display state',()=>{
    const response={kind:'recall' as const,accepted:['A'],choices:[{id:'A',label:'yes',marks:1,explanation:''},{id:'B',label:'no',marks:-1,explanation:''}]}
    const first=toggleCrossedOut([],{ids:['A']},'A')
    expect(first.crossedOut).toEqual(['A'])
    expect(first.answer.ids).toEqual([])
    expect(grade(response,{ids:['A']}).score).toBe(1)
    expect(grade(response,{ids:['B']}).score).toBe(0)
  })
})

describe('generated global search and sprint pools',()=>{
  const index=buildSearchIndex(lessons)
  it('finds a title, a definition, a question ID, and slide 160 across all weeks',()=>{
    expect(searchIndex(index,'bijection').length).toBeGreaterThan(0)
    expect(searchIndex(index,'surjective').length).toBeGreaterThan(0)
    expect(searchIndex(index,'T7.4').some(row=>row.lesson.id==='week_07')).toBe(true)
    expect(searchIndex(index,'Slide 160').length).toBeGreaterThan(0)
    expect(new Set(index.map(row=>row.lesson.id)).size).toBe(11)
  })
  it('filters sprint pools by history, flags, origin, multiplicity, and week',()=>{
    const tasks=[baseTask('wrong'),baseTask('flagged',{lessonId:'week_02',key:'week_02/flagged'}),
      baseTask('lucky',{origin:'generated',originLabel:'AI-Generated Extra'}),baseTask('multi',{multiSelect:true})]
    const progress=emptyProgress('4CCS1FC1')
    progress.parts['week_01/wrong']={correct:false,history:[{at:1,correct:false}]}
    progress.parts['week_02/flagged']={flagged:true}
    progress.parts['week_01/lucky']={correct:true,confidence:'guessed'}
    const pools:SprintPool[]=['wrong','flagged','lucky','official','extra','multi','all']
    expect(pools.map(pool=>filterSprintMetadata(tasks,progress,['week_01'],pool).map(t=>t.partId))).toEqual([
      ['wrong'],[],['lucky'],['wrong','multi'],['lucky'],['multi'],['wrong','lucky','multi'],
    ])
    expect(filterSprintMetadata(tasks,progress,['week_02'],'flagged').map(t=>t.partId)).toEqual(['flagged'])
  })
})

describe('keyboard shortcut guards',()=>{
  const target=(selector:string)=>({closest:(query:string)=>query.includes(selector)?{}:null}) as unknown as EventTarget
  it('blocks inputs, selects, textareas, search and modal focus but allows other elements',()=>{
    expect(shouldHandleShortcut(target('input'))).toBe(false)
    expect(shouldHandleShortcut(target('textarea'))).toBe(false)
    expect(shouldHandleShortcut(target('select'))).toBe(false)
    expect(shouldHandleShortcut(target('[role="dialog"]'))).toBe(false)
    expect(shouldHandleShortcut(target('button'))).toBe(true)
    expect(shouldHandleShortcut(target('button'),true)).toBe(false)
    expect(shouldHandleShortcut(null)).toBe(false)
  })
  it('maps the full question shortcut set',()=>{
    expect(questionShortcut('1')).toEqual({option:0})
    expect(questionShortcut('6')).toEqual({option:5})
    expect(questionShortcut('Enter')).toBe('check')
    expect(questionShortcut('ArrowLeft')).toBe('previous')
    expect(questionShortcut('ArrowRight')).toBe('next')
    expect(questionShortcut('h')).toBe('hint')
    expect(questionShortcut('F')).toBe('flag')
    expect(questionShortcut('s')).toBe('scratchpad')
    expect(questionShortcut('?')).toBe('toggle-shortcut-help')
  })
})
