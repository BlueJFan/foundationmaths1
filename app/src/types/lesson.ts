export type Week = "reading_week_2_6_nov" | `week_0${1|2|3|4|5|6|7|8|9}` | "week_10" | "week_11"
export type ID = string
export type Source = { mdPath: string; heading: string; slide?: number }
export type Scope = "unmarked" | "not-exam" | "unresolved"
export type Step = { id: ID; statement: string; reason: string; requires: ID[] }
export type Pair = [ID, ID]
export type Item = { id: ID; label: string }
export type Drawing = {
  nodes: (Item & { x: number; y: number })[]
  edges: { from: ID; to: ID; label?: string }[]
  directed: boolean
  machine?: { kind: "DFA" | "NFA"; alphabet: string[]; initial: ID; favourable: ID[] }
  regions?: (Item & { svgPath: string })[]
  alt: string
}
export type ResponseSpec =
  | { kind: "diagram"; given: Drawing; inputWord?: string; action: "edit" | "trace" | "select";
      target: Drawing | ID[]; check: "edges" | "order" | "sequence" | "selection" | "rubric" }
  | { kind: "grid"; rows: string[]; columns: string[];
      given: (string | null)[][]; completed: string[][]; allowed?: string[] }
  | { kind: "steps"; mode: "order" | "complete" | "write";
      steps: Step[]; blanks: ID[] }
  | { kind: "map"; left: Item[]; right: Item[]; given: Pair[];
      rule: "exact" | "function" | "injection" | "surjection" | "bijection"; example: Pair[] }
  | { kind: "scratch"; background?: Drawing }
  | { kind: "recall"; choices?: (Item & { figure?: Drawing; marks?: number })[]
      accepted: string[] }

export type Part = {
  id: ID
  prompt: string
  scope: Scope
  sources: Source[]
  response: ResponseSpec
  hints: string[]
  solution: { explanation: string; rubric?: string[] }
  work: { heightMm: number; paper: "plain" | "ruled" | "dots" }
}
export type Lesson = {
  id: ID
  week: Week
  title: string
  objectives: string[]
  concepts: {
    id: ID; title: string; body: string; notation?: string[]
    sources: Source[]; scope: Scope; figure?: Drawing
    cheat?: { text: string; rank: number }
  }[]
  activities: {
    id: ID; conceptIds: ID[]; role: "worked" | "practice"
    givens: string; figure?: Drawing; parts: Part[]
  }[]
}
