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
  machine?: { kind: "DFA" | "NFA"; alphabet: string[]; initial: ID; favourable: ID[] }
  regions?: (Item & { svgPath: string })[]
  alt: string
}
type ResponseSpec =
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

**Validation.** Require unique stable IDs, resolvable references, nonempty source lists, rectangular grids, consistent givens and acyclic proof dependencies. Require a rubric for free writing, ink and other responses with multiple valid answers that the checker cannot evaluate. For automata, state IDs reference nodes. Use one edge per transition and label ε-jumps explicitly. An empty inputWord means ε. For choice questions, accepted values are the full set of correct choice IDs. When the mock supplies signed marks, sum the selected options and floor each question at zero. Keep marks out of prompts and separate from recall grades. For short answers, use explicit variants. Keep learner responses, ink and SM-2 state outside the lesson, keyed by learner and part ID.

| Output | Content and layout |
|---|---|
| Interactive web app | Render concepts and worked examples in teaching mode. Show practice givens and controls first. Reveal hints on request and explanations after an attempt. Display scope warnings alongside the affected content. |
| `Guided_Notes.pdf` | A4 portrait, 210 × 297 mm. Reserve 15 mm page margins and a 45 mm annotation column with a 5 mm gutter, leaving 130 mm for content. Include definitions, notation, worked examples and occasional completion prompts. End with one course-wide cheat sheet using the full printable width in two columns. |
| `Practice_Workbook.pdf` | A4 portrait with 15 mm margins. Print practice parts with IDs, givens, blank controls and the specified working space. Start a separate answer key on a fresh page after all questions. Repeat IDs and print completed targets, reasoning and rubrics. |

**Print checks.** Build question pages from an allowlist of visible fields. Withhold targets, completed grids, example mappings, accepted responses and explanations. In ordering tasks shuffle visible steps and omit dependency IDs. Keep prompts with their first working area and carry oversized work onto labelled continuation pages. Use vector diagrams, selectable text, embedded maths fonts and cues that survive greyscale. For the single cheat page, take unmarked summaries in ascending rank order, measure at a 10 pt minimum and flag overflow for editing. Verify every practice ID has exactly one key entry and that no answer appears in the question pages.
