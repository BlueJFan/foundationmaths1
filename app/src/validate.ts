import type {Lesson, Drawing, StudyInfo, Scope, AnimationStep} from './types/lesson'

export function validate(lesson: Lesson) {
  function check(ok: unknown, where:string) {
    if(!ok) throw Error(lesson.id+' · Invalid '+where)
  }
  function ids(items:{id:string}[],where:string) {
    const set=new Set(items.map(x=>x.id))
    check(set.size===items.length && items.every(x=>x.id?.trim()),where+' IDs')
    return set
  }
  function info(obj:StudyInfo & {id:string;scope?:Scope}){
    check(Number.isFinite(obj.estimatedMinutes)&&obj.estimatedMinutes>0,obj.id+' minutes')
    check(obj.sourceRefs?.length && obj.sourceRefs.some(r=>r.slideNumbers.length) &&
      obj.sourceRefs.every(r=>r.sourceFile && r.slideTitle && r.summaryNote &&
        (r.question||r.slideNumbers.length) && r.slideNumbers.every(n=>Number.isInteger(n)&&n>0)),obj.id+' references')
    if('scope' in obj)check(['unmarked','not-exam','unresolved'].includes(obj.scope!),obj.id+' scope')
  }
  function animation(d:Drawing,steps:AnimationStep[]){
    check(steps?.length && steps.every(s=>s.caption&&s.activeNodes.every(id=>d.nodes.some(n=>n.id===id))&&
      s.activeEdges.every(i=>Number.isInteger(i)&&!!d.edges[i])&&
      (s.revealThrough===undefined||s.revealThrough>=0&&s.revealThrough<=d.edges.length)), 'animation')
  }
  function drawing(d:Drawing){
    const nodes=ids(d.nodes,'node')
    ids([...d.nodes,...d.regions??[]],'figure')
    check(d.alt && d.nodes.every(n=>Number.isFinite(n.x)&&Number.isFinite(n.y)) &&
      d.edges.every(e=>nodes.has(e.from)&&nodes.has(e.to)),'drawing')
    const m=d.machine
    if(m){
      check(nodes.has(m.initial)&&m.favourable.every(id=>nodes.has(id)) &&
        d.edges.every(e=>e.label && (m.alphabet.includes(e.label)||m.kind==='NFA'&&e.label==='ε')),'machine')
      if(m.kind==='DFA')check(d.nodes.every(n=>m.alphabet.every(letter=>
        d.edges.filter(e=>e.from===n.id&&e.label===letter).length===1)),'DFA transition')
    }
  }
  check(lesson.id && lesson.title && /^(demo|reading_week_2_6_nov|week_(0[1-9]|1[01]))$/.test(lesson.week),'lesson')
  info(lesson)
  const minutes=(xs:StudyInfo[])=>xs.reduce((total,x)=>total+x.estimatedMinutes,0)
  check(lesson.readingMinutes===minutes(lesson.concepts)+minutes(lesson.activities.filter(a=>a.role==='worked')) &&
    lesson.practiceMinutes===minutes(lesson.activities.filter(a=>a.role==='practice')) &&
    lesson.estimatedMinutes===lesson.readingMinutes+lesson.practiceMinutes,'time totals')
  const concepts=ids(lesson.concepts,'concept')
  ids([...lesson.concepts,...lesson.activities,...lesson.activities.flatMap(a=>a.parts)],'lesson')
  for(const c of lesson.concepts){
    info(c)
    check(c.plainEnglish&&c.courseRule&&c.watchOut&&c.figure,c.id)
    drawing(c.figure)
    animation(c.figure,c.animationSteps)
  }
  for(const a of lesson.activities){
    check(a.conceptIds.every(id=>concepts.has(id)) && a.parts.length,a.id)
    info(a)
    if(a.figure)drawing(a.figure)
    if(a.animationSteps)animation(a.figure!,a.animationSteps)
    for(const p of a.parts) {
      info(p)
      const r=p.response
      check(p.prompt && p.solution.finalAnswer && p.solution.why?.length>=2 && p.solution.why.every(Boolean) && p.solution.trapFeedback && p.hints.length===3 && p.hints.every(Boolean) && ['Warmup','Exam-Level','Tricky'].includes(p.difficulty) ,p.id)
      check(r.kind==='recall'&&r.choices?.length>=5&&r.accepted?.length>0&&
        r.accepted.length<r.choices.length&&new Set(r.accepted).size===r.accepted.length,p.id+' MCQ')
      const options=ids(r.choices,p.id)
      check(r.accepted.every(id=>options.has(id))&&new Set(r.choices.map(c=>c.label.trim())).size===options.size,p.id+' choices')
      for(const c of r.choices){
        if(c.figure)drawing(c.figure)
        check(c.label.trim()&&c.explanation?.trim()&&Number.isFinite(c.marks)&&
          (r.accepted.includes(c.id)?c.marks>0:c.marks<0),p.id+' option '+c.id)
      }
      check(p.origin==='official'?
        ['Tutorial Exercise','Small Group Tutorial','Practice Work','Mock Quiz'].includes(p.originLabel)&&p.sourceRefs.some(r=>r.question):
        p.originLabel==='AI-Generated Extra',p.id+' source badge')
      check(a.role==='worked'?p.origin==='worked':['official','generated','extension'].includes(p.origin),p.id+' origin')
    }
  }
  const bank=lesson.activities.filter(a=>a.role==='practice').flatMap(a=>a.parts)
  const fresh=bank.filter(p=>p.origin==='generated'&&p.scope==='unmarked'&&p.mockEligible!==false)
  check(fresh.length>=20&&new Set(fresh.map(p=>p.difficulty)).size===3,'generated coverage')
  for(const parts of [bank,fresh]){
    const count=parts.filter(p=>p.response.accepted.length>1).length
    check(count>=Math.ceil(parts.length*.4)&&count<=Math.floor(parts.length*.5),'multi-select proportion')
  }
  return lesson
}
