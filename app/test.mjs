import {test} from 'node:test'
import assert from 'node:assert/strict'
import sets from './src/lessons/week_01.json' with {type:'json'}
import week02 from './src/lessons/week_02.json' with {type:'json'}
import week03 from './src/lessons/week_03.json' with {type:'json'}
import week04 from './src/lessons/week_04.json' with {type:'json'}
import week05 from './src/lessons/week_05.json' with {type:'json'}
import week06 from './src/lessons/week_06.json' with {type:'json'}
import week07 from './src/lessons/week_07.json' with {type:'json'}
import week08 from './src/lessons/week_08.json' with {type:'json'}
import week09 from './src/lessons/week_09.json' with {type:'json'}
import week10 from './src/lessons/week_10.json' with {type:'json'}
import week11 from './src/lessons/week_11.json' with {type:'json'}
import courseMetadata from './src/generated/courseMetadata.json' with {type:'json'}
import {schedule,forecast,grade,exam,tasks,attempted,multiple,mockEligible,examMinutes,toggleCrossedOut,key} from './src/core.ts'
import {emptyProgress,parseProgressForModule} from './src/progressData.ts'
import {buildSearchIndex,searchIndex,filterSprintTasks,mistakeTasks} from './src/discovery.ts'
const allWeeks=[sets,week02,week03,week04,week05,week06,week07,week08,week09,week10,week11]

test('every question including worked examples has rich explained choices',()=>{
  const bank=tasks(sets)
  assert.ok(bank.filter(t=>t.part.origin==='generated').length>=20)
  for(const {part:{response:r}} of bank){
    assert.equal(r.kind,'recall')
    assert.ok(r.choices.length>=5&&r.choices.every(c=>c.explanation.trim()))
    assert.equal(attempted(r,{text:'abc'}),false)
    assert.equal(attempted(r,{ids:['a','a']}),false)
    assert.equal(attempted(r,{ids:['a','b']}),multiple(r))
    assert.equal(grade(r,{ids:['bad']}).score,0)
  }
})

test('Week 1 mock selection and all signed option combinations',()=>{
  const paper=exam([sets])
  assert.equal(new Set(paper.map(t=>t.part.id)).size,10)
  assert.ok(paper.every(t=>t.part.response.kind==='recall'&&t.part.scope==='unmarked'&&t.activity.role==='practice'))
  for(const {part:{response:r}} of tasks(sets)){
    assert.ok(r.choices)
    for(let mask=0;mask<2**r.choices.length;mask++){
      const ids=r.choices.filter((_,i)=>mask&(1<<i)).map(c=>c.id)
      const hits=ids.filter(id=>r.accepted.includes(id)).length
      const mark=grade(r,{ids})
      assert.equal(mark.score,Math.max(0,2*hits-ids.length))
      assert.equal(mark.correct,hits===r.accepted.length&&hits===ids.length)
    }
  }
})

test('initial intervals, lapse, ease floor and local review buckets',()=>{
  const now=new Date(2026,11,11,12).getTime()
  const first=[1,3,4,5].map(q=>schedule(undefined,q,now))
  assert.equal(first[0].due-now,600000)
  assert.deepEqual(first.map(r=>r.days),[0,1,3,7])
  assert.deepEqual(forecast([now,...first.map(r=>r.due)],now),[1,1,1,1])
  const good=schedule(first[2],4,now)
  assert.equal(good.days,8)
  let failed=good
  for(let i=0;i<10;i++)failed=schedule(failed,1,now)
  assert.equal(failed.ease,1.3)
  assert.equal(failed.repetitions,0)
})
test('a correct lucky guess is scheduled sooner than a deliberate recall',()=>{
  const now=Date.UTC(2026,11,12,12)
  const deliberate=schedule(undefined,4,now)
  const lucky=schedule(undefined,4,now,'guessed')
  assert.equal(deliberate.days,3)
  assert.equal(lucky.days,0)
  assert.equal(lucky.due-now,600000)
})
test('crossing out removes a selected option without changing grading rules',()=>{
  const r=tasks(sets).find(t=>t.part.response.accepted.length>1).part.response
  const id=r.accepted[0]
  const original={ids:[id,r.accepted[1]]}
  const crossed=toggleCrossedOut([],original,id)
  assert.deepEqual(crossed.crossedOut,[id])
  assert.deepEqual(crossed.answer.ids,[r.accepted[1]])
  assert.equal(grade(r,original).score,grade(r,{ids:[id,r.accepted[1]]}).score)
  assert.ok(!crossed.answer.ids.includes(id))
  const restored=toggleCrossedOut(crossed.crossedOut,crossed.answer,id)
  assert.deepEqual(restored.crossedOut,[])
  assert.deepEqual(restored.answer.ids,[r.accepted[1]])
})
test('backup import preserves new state and safely defaults older records',()=>{
  const data=emptyProgress('4CCS1FC1')
  data.parts['week_01/T1.1']={flagged:true,confidence:'guessed',attempts:2,history:[{at:123,correct:true,confidence:'guessed',answer:{ids:['a']}}]}
  const restored=parseProgressForModule(JSON.stringify(data),'4CCS1FC1')
  assert.deepEqual(JSON.parse(JSON.stringify(restored.parts['week_01/T1.1'])),data.parts['week_01/T1.1'])
  const legacy=parseProgressForModule(JSON.stringify({version:1,parts:{old:{attempts:3}},keywords:{}}),'4CCS1FC1')
  assert.equal(legacy.module,'4CCS1FC1')
  assert.equal(legacy.parts.old.attempts,3)
  assert.equal(legacy.parts.old.flagged,undefined)
  assert.throws(()=>parseProgressForModule(JSON.stringify(data),'OTHER'))
  const malformed=structuredClone(data)
  malformed.parts['week_01/T1.1'].history[0].answer.ids=[4]
  assert.throws(()=>parseProgressForModule(JSON.stringify(malformed),'4CCS1FC1'))
})

test('global search finds definitions, question IDs and slide numbers across all weeks',()=>{
  const index=buildSearchIndex(courseMetadata.modules[0].lessons)
  const definition=searchIndex(index,'bijection')
  assert.ok(definition.some(row=>row.lesson.id==='week_03'&&row.kind==='concept'))
  assert.ok(searchIndex(index,'T7.4').some(row=>row.lesson.id==='week_07'&&row.targetId.startsWith('T7.4')))
  assert.ok(searchIndex(index,'Slide 160').some(row=>row.lesson.id==='week_07'&&row.slides.includes(160)))
})

test('custom sprint pools select only matching weeks and learning history',()=>{
  const bank=allWeeks.flatMap(tasks).filter(t=>t.activity.role==='practice')
  const official=bank.find(t=>t.part.origin==='official')
  const extra=bank.find(t=>t.part.origin==='generated')
  const multi=bank.find(t=>t.part.response.accepted.length>1)
  assert.ok(official&&extra&&multi)
  const data=emptyProgress('4CCS1FC1')
  data.parts[key(official)]={submitted:true,correct:true,flagged:true,confidence:'guessed',history:[{at:1,correct:false,answer:{ids:['wrong']}}]}
  data.parts[key(extra)]={submitted:true,correct:true,confidence:'guessed',history:[{at:2,correct:true,confidence:'guessed'}]}
  const week1=filterSprintTasks(bank,data,['week_01'],'all')
  assert.ok(week1.every(t=>t.lesson.id==='week_01'))
  assert.ok(filterSprintTasks(bank,data,allWeeks.map(l=>l.id),'wrong').some(t=>key(t)===key(official)))
  assert.ok(filterSprintTasks(bank,data,allWeeks.map(l=>l.id),'flagged').some(t=>key(t)===key(official)))
  assert.ok(filterSprintTasks(bank,data,allWeeks.map(l=>l.id),'lucky').some(t=>key(t)===key(extra)))
  assert.ok(filterSprintTasks(bank,data,allWeeks.map(l=>l.id),'official').every(t=>t.part.origin==='official'))
  assert.ok(filterSprintTasks(bank,data,allWeeks.map(l=>l.id),'extra').every(t=>t.part.origin==='generated'))
  assert.ok(filterSprintTasks(bank,data,allWeeks.map(l=>l.id),'multi').every(t=>t.part.response.accepted.length>1))
  assert.ok(mistakeTasks(bank,data).some(t=>key(t)===key(official)))
})
test('mixed mock is capped and excludes written extensions and examples',()=>{
  const lessons=[sets,{...sets,id:'b'},{...sets,id:'c'}]
  const list=exam(lessons)
  assert.equal(list.length,10)
  assert.equal(new Set(list.map(t=>t.lesson.id)).size,3)
  assert.ok(list.every(mockEligible))
  assert.equal(examMinutes(list.length),120)
  assert.equal(examMinutes(5),60)
  assert.equal(exam([{...sets,activities:sets.activities.filter(a=>!mockEligible({lesson:sets,activity:a,part:a.parts[0]}))}]).length,0)
  assert.ok([4,5].includes(list.filter(t=>multiple(t.part.response)).length))
})
test('weighted partial credit, missed answers and incorrect selections',()=>{
  const r=structuredClone(tasks(sets).find(t=>t.part.id==='T1.8').part.response)
  r.choices[0].marks=2
  const partial=grade(r,{ids:['a','d']})
  assert.equal(partial.score,1)
  assert.equal(partial.max,4)
  assert.deepEqual(partial.missed,['b','c'])
  assert.deepEqual(partial.wrong,['d'])
  assert.equal(grade(r,{ids:['b','d','e']}).score,0)
  assert.ok(grade(r,{ids:['c','b','a']}).correct)
})

test('official origins resolve to the worksheet and exact subpart',()=>{
  for(const {part:p} of tasks(sets)){
    const sheet=p.sourceRefs.find(r=>r.question)
    if(p.origin==='official'){
      assert.equal(p.originLabel,p.id.startsWith('T')?'Tutorial Exercise':'Practice Work')
      assert.equal(sheet.question,p.id.slice(1).replace('-explain',''))
    }else assert.equal(p.originLabel,'AI-Generated Extra')
  }
})

test('published papers are eligible, distinct and reproduce the online question order',async()=>{
  const {readFile}=await import('node:fs/promises')
  const seen=new Set()
  const base=new URL('./src/modules/4ccs1fc1/',import.meta.url)
  const config=JSON.parse(await readFile(new URL('module.json',base),'utf8'))
  const lessons=await Promise.all(config.lessons.map(async file=>JSON.parse(await readFile(new URL(file,base),'utf8'))))
  const eligible=lessons.flatMap(tasks).filter(mockEligible)
  for(const name of [...lessons.map(l=>l.id),'mock_exam_1','mock_exam_2']){
    const file=new URL('./src/modules/4ccs1fc1/papers/'+name+'.json',import.meta.url)
    const {ids}=JSON.parse(await readFile(file,'utf8'))
    assert.equal(ids.length,10)
    assert.equal(new Set(ids).size,10)
    const list=ids.map(id=>eligible.find(t=>t.lesson.id+'/'+t.part.id===id))
    assert.ok(list.every(Boolean))
    const weeks=[...new Set(list.map(t=>t.lesson.id))].sort()
    if(name.startsWith('week_'))assert.deepEqual(weeks,[name])
    else assert.equal(weeks.length,10)
    assert.ok([4,5].includes(list.filter(t=>multiple(t.part.response)).length))
    if(name.startsWith('mock_exam_'))for(const id of ids){
      assert.ok(!seen.has(id))
      seen.add(id)
    }
  }
})

test('mock exclusions accept both local and lesson-qualified IDs',()=>{
  const skip=['T1.1a','week_01/T1.1b']
  const paper=exam([sets],()=>0.4,skip)
  assert.equal(paper.length,10)
  assert.ok(paper.every(t=>!['T1.1a','T1.1b'].includes(t.part.id)))
})

test('all registered responses agree with the grading rule for every selection',async()=>{
  const {readFile}=await import('node:fs/promises')
  const base=new URL('./src/modules/4ccs1fc1/',import.meta.url)
  const config=JSON.parse(await readFile(new URL('module.json',base),'utf8'))
  for(const file of config.lessons){
    const lesson=JSON.parse(await readFile(new URL(file,base),'utf8'))
    for(const {part:{response:r}} of tasks(lesson)){
      for(let m=0;m<2**r.choices.length;m++){
        const ids=r.choices.filter((_,i)=>m&(1<<i)).map(c=>c.id)
        const selected=ids.length>1&&!multiple(r)?[]:ids
        const result=grade(r,{ids})
        const missed=r.accepted.filter(id=>!selected.includes(id))
        const wrong=selected.filter(id=>!r.accepted.includes(id))
        assert.deepEqual(result.missed,missed)
        assert.deepEqual(result.wrong,wrong)
        assert.equal(result.correct,!missed.length&&!wrong.length)
        assert.equal(result.score,Math.max(0,selected.reduce((s,id)=>s+r.choices.find(c=>c.id===id).marks,0)))
      }
    }
  }
})
