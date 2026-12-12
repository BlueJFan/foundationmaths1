import type {Difficulty,Scope,SourceRef,Lesson} from './types/lesson'
import type {Task} from './core'

export type ConceptMetadata=Pick<Lesson['concepts'][number],
  'id'|'title'|'plainEnglish'|'courseRule'|'watchOut'|'notation'|'scope'|'estimatedMinutes'|'cheat'> & {slideNumbers:number[]}
export type TaskMetadata={
  key:string;lessonId:string;partId:string;activityRole:'worked'|'practice';conceptIds:string[];conceptTitles:string[];conceptScopes:Scope[]
  origin:Task['part']['origin'];originLabel:Task['part']['originLabel'];difficulty:Difficulty;scope:Scope;estimatedMinutes:number
  multiSelect:boolean;mockEligible:boolean;slideNumbers:number[];shortLabel:string
}
export type LessonMetadata={
  id:string;week:Lesson['week'];title:string;readingMinutes:number;practiceMinutes:number;keywords:string[]
  concepts:ConceptMetadata[];tasks:TaskMetadata[]
}
export type ExamMetadata={id:string;title:string;weekId?:string;ids:string[]}
export type ModuleMetadata={code:string;name:string;slug:string;lessons:LessonMetadata[];exams:ExamMetadata[]}
export type SourceLite=Pick<SourceRef,'slideNumbers'|'slideTitle'|'summaryNote'>
