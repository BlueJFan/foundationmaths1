export type Week = "demo" | "reading_week_2_6_nov" | `week_0${1|2|3|4|5|6|7|8|9}` | "week_10" | "week_11"
export type ID = string
export type SourceRef = {
  sourceFile: string
  slideNumbers: number[]
  slideTitle: string
  summaryNote: string
  question?: string
}
export type StudyInfo = { estimatedMinutes: number; sourceRefs: SourceRef[] }
export type AnimationStep = {
  caption: string
  activeNodes: ID[]
  activeEdges: number[]
  revealThrough?: number
}
export type Difficulty = "Warmup" | "Exam-Level" | "Tricky"
export type Scope = "unmarked" | "not-exam" | "unresolved"
export type Item = { id: ID; label: string }
export type Drawing = {
  nodes: (Item & { x: number; y: number })[]
  edges: { from: ID; to: ID; label?: string }[]
  directed: boolean
  machine?: { kind: "DFA" | "NFA"; alphabet: string[]; initial: ID; favourable: ID[] }
  regions?: (Item & { svgPath: string })[]
  alt: string
}
export type ResponseSpec = {
  kind: "recall"
  choices: (Item & { figure?: Drawing; marks: number; explanation: string })[]
  accepted: ID[]
}

export type Part = StudyInfo & {
  id: ID
  prompt: string
  origin: "official" | "generated" | "worked" | "extension"
  originLabel: "Tutorial Exercise" | "Small Group Tutorial" | "Practice Work" | "Mock Quiz" | "AI-Generated Extra"
  mockEligible?: boolean
  scope: Scope
  difficulty: Difficulty
  response: ResponseSpec
  hints: string[]
  solution: {
    finalAnswer: string
    why: string[]
    trapFeedback: string

  }
}
export type Lesson = StudyInfo & {
  readingMinutes: number
  practiceMinutes: number
  id: ID
  week: Week
  title: string
  keywords?: string[]
  objectives: string[]
  concepts: (StudyInfo & {
    id: ID; title: string; plainEnglish: string; courseRule: string; watchOut: string; notation?: string[]
    scope: Scope; figure: Drawing; animationSteps: AnimationStep[]
    cheat?: { text: string; rank: number }
  })[]
  activities: (StudyInfo & {
    id: ID; conceptIds: ID[]; role: "worked" | "practice"
    givens: string; figure?: Drawing; animationSteps?: AnimationStep[]; parts: Part[]
  })[]
}
