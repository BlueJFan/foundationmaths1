import {useState} from 'react'
import {MathText} from './Figure'
import {Copy,Sparkles} from 'lucide-react'
import {current} from './modules'
import type {Lesson,StudyInfo} from './types/lesson'
import {tasks,eligible} from './core'
import type {Task} from './core'

function copyText(info:StudyInfo){
  return info.sourceRefs.filter(r=>r.slideNumbers.length).map(r=>
    [r.sourceFile,'Slides '+r.slideNumbers.join(', '),r.slideTitle].join(' · ')).join('\n')
}
function context(l:Lesson){
  return [current.code,current.name,l.week,l.title].join(' · ')
}
function rule(c:Lesson['concepts'][number]){
  return [c.title,c.plainEnglish,c.courseRule,...c.notation??[],copyText(c)].join('\n')
}
function CopyPrompt({text,label}:{text:string;label:string}){
  const [status,set]=useState('')
  async function copy(){
    try{
      await navigator.clipboard.writeText(text)
      set('Copied!')
      setTimeout(()=>set(''),2200)
    }catch{set('Select and copy the prompt below.')}
  }
  return <div className="copy"><button onClick={copy}><Copy/>{label}</button>
    <strong role="status">{status}</strong>
    {status.startsWith('Select')&&<textarea readOnly value={text} onFocus={e=>e.target.select()}/>}
  </div>
}
export function Generator({lesson:l}:{lesson:Lesson}){
  const text=[context(l),'Official keywords',...(l.keywords??l.objectives),
    'Follow these lecture rules and notation exactly.',...l.concepts.filter(c=>c.scope==='unmarked').map(rule),
    '[Not Exam Material] Exclude these topics and unresolved or proof-only parts.',
    ...l.concepts.filter(c=>c.scope!=='unmarked').map(c=>c.title+' · '+copyText(c)),
    ...tasks(l).filter(t=>!eligible(t)||t.part.mockEligible===false).map(t=>t.part.id+' '+t.part.prompt),
    'Write 10 fresh exam-style problem-solving MCQs across the keywords, from warmup to tricky. Give 5–6 or more distinct plausible options with letter IDs. Use Single Answer for one correct and Select ALL that apply for 4–5 questions with 2+ correct, including one with three. No clues in questions.',
    'Verify each option independently. In a separate key give all accepted IDs, step-by-step Why solutions, trap explanations for every option and the supplied slide references. Score +1 per correct selection and −1 per wrong selection, floor each question at zero. Never invent references.'].join('\n')
  return <section className="generator card">
    <div><h3><Sparkles/> Generate More Questions Like This</h3>
      <p>Want unlimited extra questions? Copy this ready-made prompt and paste it into ChatGPT, Gemini, or Claude to generate more exam-style MCQs matched to this exact week's syllabus and slide conventions.</p></div>
    <CopyPrompt text={text} label="Copy Question-Generator Prompt"/>
    <details className="prompt-preview"><summary>Preview prompt</summary><pre><MathText text={text}/></pre></details>
  </section>
}
export function Explain({lesson,concepts,task}:{lesson:Lesson;concepts:Lesson['concepts'];task?:Task}){
  const example=task?[task.part.id,task.activity.givens,task.part.prompt,task.activity.figure?.alt,
    ...task.part.response.choices.map(c=>c.id+' '+c.label),copyText(task.part)]:[]
  const text=[context(lesson),...example,...concepts.map(rule),
    'Explain this section even more clearly. Keep the lecturer’s definitions, scope and notation exact. Use an intuitive analogy, step-by-step examples and a quick check MCQ with five plausible options. Put its answer and reasoning at the end.'].join('\n')
  return <CopyPrompt label="Copy 'Explain Clearly' AI Prompt" text={text}/>
}
