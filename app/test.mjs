import {test} from 'node:test'
import assert from 'node:assert/strict'
import demo from './src/lessons/demo.json' with {type:'json'}
import sets from './src/lessons/week_01.json' with {type:'json'}
import {schedule,forecast,grade,exam,tasks,eligible,examMinutes} from './src/core.ts'

test('Week 1 listings preserve nesting, ignore duplicates and accept either minus sign',()=>{
  const check=(id,text)=>grade(tasks(sets).find(t=>t.part.id===id).part.response,{text}).correct
  assert.ok(check('T1.6b','{{5, 3, 3}}'))
  assert.ok(check('P1.1c','{{b,a}, {}, {a}, {b}}'))
  assert.ok(check('T1.2b','{5, -7, 1, −3}'))
  for(const text of ['{3,5}','{{3,5},}','{{3,5}}x','{{35}}','{{3,5}'])assert.ok(!check('T1.6b',text))
})

test('Week 1 mock selection and all signed option combinations',()=>{
  const paper=exam([sets])
  assert.equal(new Set(paper.map(t=>t.part.id)).size,10)
  assert.ok(paper.every(t=>t.part.response.kind==='recall'&&t.part.scope==='unmarked'&&t.activity.role==='practice'))
  for(const {part:{response:r}} of tasks(sets)){
    if(!r.choices)continue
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
test('mixed mock is capped and excludes written extensions and examples',()=>{
  const lessons=[demo,{...demo,id:'b'},{...demo,id:'c'}]
  const list=exam(lessons)
  assert.equal(list.length,10)
  assert.equal(new Set(list.map(t=>t.lesson.id)).size,3)
  assert.ok(list.every(t=>eligible(t)&&t.activity.role==='practice'&&t.part.response.kind!=='steps'))
  assert.equal(examMinutes(list.length),120)
  assert.equal(examMinutes(5),60)
  assert.equal(exam([{...demo,activities:demo.activities.slice(-2)}]).length,0)
})
test('signed choices, explicit variants and alternative valid mappings',()=>{
  const r=id=>tasks(demo).find(t=>t.part.id===id).part.response
  assert.equal(grade(r('D05'),{ids:['b','d']}).score,0)
  assert.equal(grade(r('D05'),{ids:['a','c']}).score,3)
  assert.equal(grade(r('D05'),{ids:['a','b']}).score,1)
  assert.equal(grade(r('D04'),{text:'04'}).correct,false)
  assert.ok(grade(r('D03'),{pairs:[['a','2'],['b','3'],['c','1']]}).correct)
})
