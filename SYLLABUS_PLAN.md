# Revision Studio · Syllabus plan

## Section 1: Full 11-Week Syllabus Map (Table)

**4CCS1FC1 · Foundations of Computing I.** All 77 Markdown files matched the [manifest](extracted/course_manifest.json). Weeks 1–10 have keyword sheets. Reading Week has a practice quiz with solutions. Week 11 has revision guidance, two solved mocks and a small-group tutorial. The map describes the text of the tasks. It does not reconstruct diagrams from images.

**January 2027 exam.** The [exam guide](extracted/week_11/Revision_and_2027_January_exam_paper_info.md) (pp. 1–4) specifies a two-hour closed-book KEATS quiz with ten compulsory problem-solving questions. Expect short answers and multiple choice with one or more correct options. Select all and only the correct options for full credit. Wrong choices lose marks within that question, with a floor of zero. Essays and written proofs are excluded as response formats. The table includes proofs, explanations and constructions assigned for practice.

**Reading the table.** T means tutorial, P means practice work and SGT means small-group tutorial. Slide numbers in the exclusions column follow the course-wide numbering on p. 4 of the guide. “None listed” means the guide names no additional exclusion for that week. Other lecture and exercise material can be assessed.

| Week and sources | Core topics | Question formats and examples | [not exam material] | Course definitions and notation |
|---|---|---|---|---|
| **1 · Sets**<br>[Keywords](extracted/week_01/Keywords_week_1.md) · [Slides](extracted/week_01/Lecture_slides_week_1.md) · [T 1.1–1.8](extracted/week_01/Tutorial_exercises_1.md) · [P 1.1–1.2](extracted/week_01/Practice_work_1.md) | Finite and infinite sets, number systems, listing, set builder and recursion. Subsets, power sets, union, intersection, difference, complement and set laws. | Mark membership and inclusion statements true or false. Convert between descriptions, list nested set expressions, construct counterexamples to equalities and select all valid recursive rules. | **Slide 8** — Russell’s paradox. | ℕ starts at 0 and ℕ⁺ at 1. Distinguish ∅, {∅}, ∈ and ⊆. P(A) contains all subsets of A. A̅ = U − A depends on U. Recursion implicitly excludes anything the basis and rules cannot generate. |
| **2 · Relations**<br>[Keywords](extracted/week_02/Keywords_week_2.md) · [Slides](extracted/week_02/Lecture_slides_week_2.md) · [T 2.1–2.9](extracted/week_02/Tutorial_exercises_2.md) · [P 2.1–2.2](extracted/week_02/Practice_work_2.md) · [Warshall](extracted/week_02/Warshall_s_algorithm_pseudocode.md) | Tuples, Cartesian products, binary relations, directed graphs, 0–1 matrices, transitive closure, equivalence, partial and linear orders. | List ordered pairs. Test reflexivity, irreflexivity, symmetry, antisymmetry and transitivity separately. Draw a digraph, reorder matrix axes, identify a relation from a matrix and show successive Warshall matrices. Justify equivalence or order properties and draw divisibility Hasse diagrams. | None listed. | Row i is the source and column j the destination. R∗ is the **smallest transitive extension** of R. Start with R, without automatically adding the diagonal. Hasse diagrams show covers upwards and omit loops and implied edges. |
| **3 · Functions**<br>[Keywords](extracted/week_03/Keywords_week_3.md) · [Slides](extracted/week_03/Lecture_slides_week_3.md) · [T 3.1–3.8](extracted/week_03/Tutorial_exercises_3.md) · [P 3.1–3.2](extracted/week_03/Practice_work_3.md) · [SGT](extracted/week_03/Small_group_tutorial_exercises_week_3.md) | Domain, codomain, range, multiple inputs, floor, ceiling, identity, characteristic and recursive functions. Injections, surjections, bijections, inverses, composition and countability. | Decide if a relation is a function, classify it and give its range. Construct examples with specified properties, compose and evaluate piecewise rules, invert a bijection and pair ℤ with ℕ. SGT revisits sets, Warshall, reading Hasse diagrams and enumerating equivalence relations. | **Slides 60, 63, 64** — properties of composition, countability of ℕ × ℕ and the example showing that some sets are uncountable. Computing compositions and constructing bijections remain in scope. | Each input has exactly one output. For f ∘ g, apply g first. FC1 requires the codomain of g to **equal** the domain of f. Countable includes finite sets and sets in bijection with ℕ. |
| **4 · Counting**<br>[Keywords](extracted/week_04/Keywords_week_4.md) · [Slides](extracted/week_04/Lecture_slides_week_4.md) · [T 4.1–4.9](extracted/week_04/Tutorial_exercises_4.md) · [P 4.1–4.2](extracted/week_04/Practice_work_4.md) | Sum and product rules, inclusion–exclusion, generalised pigeonhole principle, permutations, combinations, choose numbers and Pascal’s identity. | Recover a triple intersection, find the smallest guaranteed draw or seating threshold, count injections and surjections, arrange alternating rows and repeated letters, count restricted doughnut bags, committees and coin sequences. | None listed. | First decide whether order matters, then whether repeats are allowed. For k selections from n types, ordered counts are n!/(n−k)! or nᵏ. Unordered counts are C(n,k) or C(n+k−1,k), respectively without or with repeats. |
| **5 · Discrete probability**<br>[Keywords](extracted/week_05/Keywords_week_5.md) · [Slides](extracted/week_05/Lecture_slides_5.md) · [T 5.1–5.8](extracted/week_05/Tutorial_exercises_5.md) · [P 5.1–5.2](extracted/week_05/Practice_work_5.md) · [SGT](extracted/week_05/Small_group_tutorial_exercises_week_5.md) | Experiments, sample spaces, outcomes, events, uniform and weighted distributions, complements, unions, conditioning, independence, Bayes and spam filtering. | Compute card and roulette probabilities, normalise loaded dice, condition on family information, derive a complement identity, test independence, count birthday-month collisions, reverse test probabilities and select true statements. SGT revisits functions, assignments, rearrangements and pigeonhole bounds. | **Slides 86 and 105–109** — Monty Hall three-door puzzle. Conditional probability and Bayes remain in scope. | Use favourable counts divided by total counts only for equally likely outcomes. p(E ∣ F) = p(E ∩ F)/p(F) requires p(F) ≠ 0. Independence means p(E ∩ F) = p(E)p(F). Successive draws in T 5.7 are ordered. |
| **Reading Week · 2–6 Nov**<br>[Midterm practice Q1–10](extracted/reading_week_2_6_nov/Solutions_to_midterm_practice_quiz.md) | Mixed practice on Weeks 1–5. | **Q1–4** select valid recursions, non-disjoint sets, relation properties and the Warshall sequence. **Q5–6** identify g ∘ f⁻¹ and ℕ → ℕ functions. **Q7–8** enter counts for job assignments covering everyone and passwords using every letter. **Q9–10** choose a spam posterior and true dice-event statements. | No new exclusions. Apply Weeks 1–5. | “Not disjoint” requires at least one shared element. In Q9 the assumed equal prior probabilities differ from the proportions in the training data. |
| **6 · Graphs**<br>[Keywords](extracted/week_06/Keywords_week_6.md) · [Slides](extracted/week_06/Lecture_slides_week_6.md) · [T 6.1–6.10](extracted/week_06/Tutorial_exercises_6.md) · [P 6.1–6.2](extracted/week_06/Practice_work_6.md) | Graph types, degrees, adjacency matrices, paths, cycles, Hamiltonian routes, cliques, subgraphs, components, isomorphisms and invariants. | Model flight routes with direction or multiplicity. Convert graph ↔ matrix, find isolated and pendant vertices, list components, test sequences, exhibit Hamiltonian cycles and count edges of Kₙ. Enumerate nonisomorphic graphs and give a vertex bijection or a distinguishing invariant. | **T 6.9–6.10** — explaining why connectedness and containing a triangle K₃ are invariants. Using invariants remains in scope. | A **simple** path or cycle never repeats an **edge**. Vertices may repeat. Length counts edges. An undirected loop adds two to degree. Matrix entries count edges from row to column. |
| **7 · Trees**<br>[Keywords](extracted/week_07/Keywords_week_7.md) · [Slides](extracted/week_07/Lecture_slides_week_7.md) · [T 7.1–7.8](extracted/week_07/Tutorial_exercises_7.md) · [P 7.1–7.2](extracted/week_07/Practice_work_7.md) · [SGT](extracted/week_07/Small_group_tutorial_exercises_week_7.md) | Trees and rooted subtrees, relatives, levels, height, balance, full m-ary trees, syntax trees, binary search trees and traversals. | Recognise trees from drawings or matrices, name relatives, draw constrained trees or explain impossibility, encode arithmetic, insert keys, count search comparisons and list preorder, inorder and postorder. SGT revisits probability, graph construction, cycles and isomorphism. | None listed. | A tree is a connected simple graph with no simple cycles. Root level is 0. Balanced means all leaves are at height h or h−1. Internal vertices have at most m children, exactly m if full. Inorder visits the leftmost subtree, root, then remaining subtrees left to right. |
| **8 · Finite automata I**<br>[Keywords](extracted/week_08/Keywords_week_8.md) · [Slides](extracted/week_08/Lecture_slides_week_8.md) · [T 8.1–8.7](extracted/week_08/Tutorial_exercises_8.md) · [P 8.1–8.3](extracted/week_08/Practice_work_8.md) | Alphabets, words, languages, deterministic finite automata (DFAs), transition tables, state diagrams, computations and acceptance. | Compute word lengths, list shortest words, supply members and nonmembers, distinguish accepting ε from accepting only ε, convert table ↔ diagram, trace inputs, decide acceptance, test a claim and describe L(A) in English. | **T 8.7(d–e)** — describe this particular L(A) and prove the description. Parts (a–c) and other language descriptions remain in scope. | ε is the empty word, ∅ the empty language and {ε} a one-word language. A DFA has states, an alphabet, one initial state, a set of **favourable** states and exactly one next state per state/symbol pair. Acceptance depends on the state after all input is read. |
| **9 · Finite automata II**<br>[Keywords](extracted/week_09/Keywords_week_9.md) · [Slides](extracted/week_09/Lecture_slides_week_9.md) · [T 9.1–9.7](extracted/week_09/Tutorial_exercises_9.md) · [P 9.1–9.2](extracted/week_09/Practice_work_9.md) · [SGT](extracted/week_09/Small_group_tutorial_exercises_week_9.md) | Design with states as memory, pattern matching, combining machines, nondeterministic finite automata (NFAs), ε-jumps, subset construction and the motivation for minimisation. | Classify machines, list all computations and decide acceptance. Design parity, prefix, suffix, threshold or substring machines as diagrams and tables. Fill missing transitions and convert NFA → equivalent DFA. SGT revisits tree traversals, lexicographic search and language descriptions. | None listed. SGT 6(b) says “tricky” only. | An NFA may get stuck. One complete favourable run suffices. ε-jumps consume nothing. Start with the ε-closure of the initial state, then follow each symbol and close again. A subset is favourable if it contains any original favourable state. |
| **10 · Regular languages**<br>[Keywords](extracted/week_10/Keywords_week_10.md) · [Slides](extracted/week_10/Lecture_slides_week_10.md) · [T 10.1–10.9](extracted/week_10/Tutorial_exercises_10.md) · [P 10.1–10.2](extracted/week_10/Practice_work_10.md) | Recursive regular expressions, languages of expressions, Thompson’s construction, equivalence with finite automata and the existence of nonregular languages. | List all accepted words up to a length bound, decide membership, find shortest members and nonmembers, write expressions for constraints or known machines, show regularity by construction and convert expressions to automata. | No formal exclusion listed. The keyword sheet says FC1 omits Kleene’s reverse algorithm and the formal nonregularity proof. T 10.8–9 still ask for expressions from machines. | ∪ means choice, juxtaposition concatenation and ∗ zero or more repetitions. Star binds more tightly than concatenation, so (aa)∗b and aa∗b differ. ∅ and ε represent different languages. The nonregular example is aⁿbⁿ for n ≥ 0. |
| **11 · Revision**<br>[SGT 1–8](extracted/week_11/Small_group_tutorial_exercies_week_11.md) · [Mock 1](extracted/week_11/4CCS1FC1_mock_quiz_1_solutions.md) · [Mock 2](extracted/week_11/4CCS1FC1_mock_quiz_2_solutions.md) · [Exam guide](extracted/week_11/Revision_and_2027_January_exam_paper_info.md) | Whole-course mocks plus integrated automata and regular-language practice. | SGT combines parity with a final-symbol condition, traces every NFA run including ε input, determinises, designs prefix/suffix machines, shows regularity and translates machines ↔ expressions. Mocks ask for numerical counts, true statements, pairs from a Hasse diagram, graph and tree judgements, missing transitions and all equivalent automata or expressions. | No new topic exclusion. Guide p. 4 supplies the exclusions above. | Each mock has ten questions. Multiple answers can be correct and option weights vary. A wrong selection reduces only that question’s score. The worked “Why?” explanations model revision reasoning. |

## Section 2: Learning and review

The dashboard gives direct access to Quick Learn, Practice Questions, Spaced Review Due and Mock Exam. Exam Only is the default. Full Week includes extensions and displays their warnings. The six reusable interactions are SVG diagrams, grids, dependency-aware worked steps, matching, animated walkthroughs and active recall. Give keyboard alternatives for pointer actions and text descriptions for diagrams.

1. Open each concept with a ten-second idea in everyday English, followed by the exact FC1 course rule and notation, then an animated walkthrough and a specific exam trap. Support play, pause, back, forward and reset. Use active node IDs and zero-based edge positions in the drawing's stable edge array. A frame may light several states at once. Use revealThrough for the number of edges visible so far. Keep a caption explaining why each move follows. Use the same source order for graphs, matrices and solutions.
2. Keep guided examples separate from practice. Reveal reasoning through prediction prompts, three progressive hints and ordered dependencies. A question can have several parts with shared givens. Use a single primary response format for each part. Lock given cells. Check labelled edges with multiplicity, paths in order, sets independently of order, and function constraints independently of the sample mapping. Allow every valid dependency order. Require a rubric for work that needs self-assessment.
3. Present practice in Warmup, Exam-Level and Tricky tiers. Every solution states a final answer, two or more explicit reasoning steps, the specific wrong turn and a source to revisit. Explain failed distractors. Include all official practice and tutorial subparts and 12–15 independently verified new exam questions per compiled week. Avoid any extra writing surfaces or designated working areas.
4. Store attempts, keyword progress and review history per learner, lesson and part outside the content. Provide JSON export and import. The review bar counts due now, later today, tomorrow and the following five days in local time. These buckets do not overlap. New cards are separate. Keep optional immediate retries independent of scheduled grades.
5. Use an adapted four-button SM-2 schedule. Start with ease 2.5 and zero repetitions. Again, Hard, Good and Easy use grades 1, 3, 4 and 5. Again resets successful repetitions and schedules ten minutes. The first successful rating schedules 1, 3 or 7 calendar days respectively. For later successes multiply the previous days by 1.2, previous ease or 1.3 times previous ease respectively, round and increase by at least one day. Update ease after scheduling by adding 0.1 − (5−q) × (0.08 + (5−q) × 0.02), floored at 1.3. Always compute button labels with the same scheduler.
6. Use the Section 1 exam rules. Draw up to ten distinct eligible practice parts across the loaded or selected lessons, rotating across shuffled weeks. Allow short structured responses and single or multiple selections. Exclude worked examples, written or rubric-only tasks, proofs, unresolved scope and excluded topics. Ten compulsory questions get 120 minutes. Short banks get 12 minutes per question. The timer runs through navigation and reload. Offer a navigator, require all answers for early submission and submit unfinished work on timeout. Withhold hints, references and answers during the test. After submission show scoring, explanations and weak topics with references.

## Section 3: Unified Data Contract (Lesson TypeScript Schema)

Keep this contract in sync with app/src/types/lesson.ts. All editions consume the same validated JSON. The demo is a standalone fixture, not a compiled week.

```ts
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
  | { kind: "recall"; choices?: (Item & { figure?: Drawing; marks?: number })[]
      accepted: string[] }

export type Part = StudyInfo & {
  id: ID
  prompt: string
  scope: Scope
  difficulty: Difficulty
  response: ResponseSpec
  hints: string[]
  solution: {
    finalAnswer: string
    why: string[]
    trapFeedback: string
    rubric?: string[]
  }
}
export type Lesson = StudyInfo & {
  readingMinutes: number
  practiceMinutes: number
  id: ID
  week: Week
  title: string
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
```

### Content and validation

- Use stable IDs, resolvable concept and state references, rectangular grids, consistent givens, acyclic step dependencies, exactly three hints, and verified source lists on the lesson, concepts, activities and parts. Each source list includes a lecture reference. Use the exact KEATS PDF filename, printed course-wide slide numbers, verbatim slide title and a short description of what the student will find. Use a separate record for each heading. Add tutorial or practice references using question and an empty slideNumbers array. Distinguish a generated exercise from its supporting lecture.
- Estimate active student minutes at each level. Count concepts and worked activities once in readingMinutes and practice activities once in practiceMinutes. Their sum is estimatedMinutes for the full lesson. These estimates are independent of mock time limits.
- Strings support inline LaTeX. Each automaton transition has its own edge and an explicit label. Label empty moves ε. An empty inputWord means ε. Choice answers list the full set of accepted IDs. Use explicit variants for short answers. Signed option marks sum only selected choices, floored at zero for each question separately. Defaults are +1 per correct choice and −1 per incorrect choice. Keep marks separate from recall ratings.

### Print outputs

All editions use full-width A4 portrait pages with 15 mm margins, selectable text, embedded KaTeX fonts and inline SVG. Use compact time and slide badges, greyscale-safe contrast and measured page breaks.

- Guided Notes open with total reading and practice estimates and a four-stage plan with date and tick slots. Use Day 1 learn and warmups (~25m), Day 3 rapid recall (~10m), Day 7 mixed exam questions (~15m) and pre-exam cheat sheet and weak spots (~10m). Finish with one two-column exam cheat page. Keep only unmarked ranked cues in ascending rank order with formulae, mini-diagrams and slide numbers. Keep at least 10 pt type and flag overflow.
- The Practice Workbook is a Question Bank & Detailed Solutions guide. Group by Warmup Checks, Exam-Style Problems, Tricky / Edge Cases and separate excluded extensions last. Aim for two or three complete cards per question page. Show IDs, difficulty, time and exact references. Leave only editable responses empty. Separate options and repeat grid headers. Do not insert blank work boxes or note margins.
- Mock Exam papers include the time limit, compulsory question count, instructions and numbered tasks. Keep supporting slide references in the mark scheme to preserve closed-book conditions.
- Use an allowlist of visible question fields. Hide targets, completed grids, sample mappings, accepted answers, explanations and implicit hints. Shuffle ordering tasks and omit dependency IDs. Begin the answer key or mark scheme on a fresh page. Match every ID exactly once and include the highlighted answer, step-by-step why, trap feedback, rubric where relevant and the exact slide reference. Check rendered pages, including alignment, breaks, mathematical labels and SVG arrowheads.
