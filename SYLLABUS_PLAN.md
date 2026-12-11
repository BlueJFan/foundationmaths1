# Revision Studio · Syllabus plan

## Section 1: Full 11-Week Syllabus Map (Table)

**Source review pending.** The supplied workspace has an empty `extracted/` directory. The week identifiers come from the brief. Every dash means **unknown**, including in the exam column. No week assignments, exclusions or conventions have been inferred from the example topics. Sections 2 and 3 are design proposals pending the coverage check.

| Week | Core topics | Exact exercise and question formats | [not exam material] | Course definitions and notation | Markdown evidence |
|---|---|---|---|---|---|
| `week_01` | — | — | — | — | — |
| `week_02` | — | — | — | — | — |
| `week_03` | — | — | — | — | — |
| `week_04` | — | — | — | — | — |
| `week_05` | — | — | — | — | — |
| `week_06` | — | — | — | — | — |
| `week_07` | — | — | — | — | — |
| `week_08` | — | — | — | — | — |
| `week_09` | — | — | — | — | — |
| `week_10` | — | — | — | — | — |
| `week_11` | — | — | — | — | — |
| `reading_week_2_6_nov` | — | — | — | — | — |

For each row, use `extracted/course_manifest.json` to locate every `is_keywords: true` Markdown file. Read those in full and scan the other Markdown for slide titles, definitions, exercise headings, subparts and scope labels. Cite the file and slide or heading beside each finding. Record the requested action, givens and expected output, preserving course symbols. Limit an exclusion to the marked item. Distinguish “no label found in reviewed text” from “confirmed examinable”. Flag image-dependent details for later review.

## Section 2: Minimal Reusable Interactive Widgets

Use six React components. Each question has one primary response format. The scratchpad and recall controls can wrap any format. A multipart question shares its givens and assigns a format to each part. The examples below illustrate capabilities requested in the brief.

| Component | Teaching mode | Practice and feedback | Static equivalent |
|---|---|---|---|
| SVG diagram engine | Reveal vertices, directed edges, loops, labels or cover relations in stages. Highlight a path or a set region. | Add or remove edges, select regions, trace a route or construct a Hasse diagram. Check the labelled structure and ordering constraints independently of pixel positions. | Vector drawing with stable labels. Supply only the given marks in practice and overlay a labelled solution in the key. |
| Grid | Show how one row of a truth table or one matrix entry follows from the givens. Highlight dependencies. | Fill cells, complete missing columns or convert a relation to a matrix. Lock givens and identify the first inconsistent cell with its rule. | Repeat headers, keep row labels, and leave editable cells empty. |
| Worked example and proof builder | Reveal a statement, its justification and its dependencies one step at a time. Fade hints on a second attempt. | Order steps, supply reasons, complete a derivation or write a proof or counterexample. Accept any valid dependency order. Use a rubric for original arguments. | Numbered worked steps in notes, prompts and writing lines in practice, complete reasoning in the key. |
| Matching and bijection mapper | Reuse the SVG engine in two columns. Show domain, codomain, images and unused targets. | Connect definitions or build a function. Check outgoing counts, collisions and coverage separately. Accept any mapping meeting the stated constraints. | Two labelled lists with room for arrows and a tabular mapping in the key. |
| Stylus and touch scratchpad | Annotate an example on a separate ink layer. Support pen, eraser, undo, zoom and typed notes. | Attach rough work to any part. Persist strokes in page-relative coordinates. Let the learner compare with a rubric and self-assess. | Blank, ruled or dotted working area sized per part. |
| Active recall and SM-2 review | Ask for a definition, notation reading or method before revealing the answer. | Use choice, short answer or any embedded task. After feedback, collect a 0–5 recall grade for the part. Requeue missed concepts. | Retrieval prompts with stable IDs and a self-rating box. Keep workbook answers in the key. |

**Review policy.** Start each part at ease 2.5 and zero successful repetitions. For grades 3–5, schedule 1 day, then 6 days, then the previous interval multiplied by the prior ease and rounded to whole days. Grades below 3 reset the success count and schedule 1 day. After each grade q, add `0.1 − (5−q) × (0.08 + (5−q) × 0.02)` to ease, with a floor of 1.3. Keep optional same-session retries separate from scheduled grades. Exclude explicitly marked material from exam review by default.

**Coverage test.** For example, one relation can feed a grid, an SVG drawing and a proof prompt asking the learner to justify a property. Keep the same element order and labels throughout. Provide keyboard controls and a text equivalent for every drawing or drag action. Check every sourced exercise subpart against one response format, an assessment method and a usable paper equivalent before signing off coverage.

## Section 3: Unified Data Contract (`Lesson` TypeScript Schema)

The following type sketch is for review only. A lesson owns the source text, examples, tasks and solutions. All renderers consume those same records. Strings support inline LaTeX and retain the lecturer’s symbols.

```ts
type Week = "reading_week_2_6_nov" | `week_0${1|2|3|4|5|6|7|8|9}` | "week_10" | "week_11"
type ID = string
type Source = { mdPath: string; heading: string; slide?: number }
type Scope = "unmarked" | "not-exam" | "unresolved"
type Step = { id: ID; statement: string; reason: string; requires: ID[] }
type Pair = [ID, ID]
type Item = { id: ID; label: string }
type Drawing = {
  nodes: (Item & { x: number; y: number })[]
  edges: { from: ID; to: ID; label?: string }[]
  directed: boolean
  regions?: (Item & { svgPath: string })[]
  alt: string
}
type ResponseSpec =
  | { kind: "diagram"; given: Drawing; action: "edit" | "trace" | "select";
      target: Drawing | ID[]; check: "edges" | "order" | "sequence" | "selection" | "rubric" }
  | { kind: "grid"; rows: string[]; columns: string[];
      given: (string | null)[][]; completed: string[][]; allowed?: string[] }
  | { kind: "steps"; mode: "order" | "complete" | "write";
      steps: Step[]; blanks: ID[] }
  | { kind: "map"; left: Item[]; right: Item[]; given: Pair[];
      rule: "exact" | "function" | "injection" | "surjection" | "bijection"; example: Pair[] }
  | { kind: "scratch"; background?: Drawing }
  | { kind: "recall"; choices?: Item[]; accepted: string[] }

type Part = {
  id: ID
  prompt: string
  scope: Scope
  sources: Source[]
  response: ResponseSpec
  hints: string[]
  solution: { explanation: string; rubric?: string[] }
  work: { heightMm: number; paper: "plain" | "ruled" | "dots" }
}
type Lesson = {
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
```

**Validation.** Require unique stable IDs, resolvable references, nonempty source lists, rectangular grids, consistent givens and acyclic proof dependencies. Require a rubric for free writing, ink and other responses with multiple valid answers that the checker cannot evaluate. For choice questions, accepted values are choice IDs. For short answers, use explicit variants. Keep learner responses, ink and SM-2 state outside the lesson, keyed by learner and part ID.

| Output | Content and layout |
|---|---|
| Interactive web app | Render concepts and worked examples in teaching mode. Show practice givens and controls first. Reveal hints on request and explanations after an attempt. Display scope warnings alongside the affected content. |
| `Guided_Notes.pdf` | A4 portrait, 210 × 297 mm. Reserve 15 mm page margins and a 45 mm annotation column with a 5 mm gutter, leaving 130 mm for content. Include definitions, notation, worked examples and occasional completion prompts. End with one course-wide cheat sheet using the full printable width in two columns. |
| `Practice_Workbook.pdf` | A4 portrait with 15 mm margins. Print practice parts with IDs, givens, blank controls and the specified working space. Start a separate answer key on a fresh page after all questions. Repeat IDs and print completed targets, reasoning and rubrics. |

**Print checks.** Build question pages from an allowlist of visible fields. Withhold targets, completed grids, example mappings, accepted responses and explanations. In ordering tasks shuffle visible steps and omit dependency IDs. Keep prompts with their first working area and carry oversized work onto labelled continuation pages. Use vector diagrams, selectable text, embedded maths fonts and cues that survive greyscale. For the single cheat page, take unmarked summaries in ascending rank order, measure at a 10 pt minimum and flag overflow for editing. Verify every practice ID has exactly one key entry and that no answer appears in the question pages.
