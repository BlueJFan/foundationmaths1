# Revision Studio weekly compiler

When asked to compile a week, for example “Compile week_06”, follow this sequence from the repository root. Compile only the requested material. Read SYLLABUS_PLAN.md completely first. It defines the Lesson schema, six widgets, scope rules, course conventions and paper formats.

## 1. Inspect every source

- Locate the requested folder under extracted/. Read every Markdown file in it, including slides, keywords, tutorials, practice, small-group tutorials, solutions and any corrections. Check the manifest for missing sources.
- Enumerate every PNG in extracted/<week>/pages/ recursively. Open and visually inspect each page, including all solution pages. Keep a coverage log by filename and page. Use enlarged crops when labels are unclear. Never rely on OCR alone for diagrams, matrices, tables, graphs or automata.
- Cross-check vertex and state labels, direction, parallel edges, loops, favourable and initial states, epsilon transitions, matrix orientation, axis order and any handwritten marks against the rendered pages. Resolve disagreements from the original sources. Flag any remaining ambiguity explicitly.

## 2. Lock conventions and scope

- Record course-exact definitions, notation, keyword list and exceptions from that week's slides and keywords. Check the exam exclusions in SYLLABUS_PLAN.md and the Week 11 exam guide. Preserve subpart-level exclusions. Use scope "not-exam" for [not exam material] and "unresolved" for genuine uncertainty. Keep proof extensions out of Exam Only and all mocks. Separate activities when shared givens or concepts have different scopes.
- Map all practice and tutorial subparts to stable IDs, sources with real Markdown paths and headings, a primary response format, grading method and paper equivalent. Use concept titles for the keywords checklist. Include the course conventions and exam traps, ranked cheat summaries, worked steps with reasons and dependencies, three progressively stronger hints, and appropriate writing space. Provide text alternatives for drawings and rubrics for ink, original arguments and any task that cannot be checked automatically.
- Generate 6–8 fresh exam-style problems per week. Follow the two-hour, closed-book format of ten compulsory problem-solving questions. Use short answers or one or more correct options. Never ask for an essay or written proof in exam practice. Include explicit accepted short-answer variants. List every correct choice ID. Preserve signed option weights where given and floor marks at zero separately for each question.

## 3. Verify mathematically

Write and run a reproducible Python verifier for the week using the virtual environment, for example

    .\.venv\Scripts\python.exe scripts\verify_week_06.py

- Independently reconstruct every transcribed graph, automaton and table. Compare the computed properties, transitions, matrices and results with the official Solutions Markdown files and inspected solution images. Check all sourced subparts against the solutions. Document cases where no official answer is supplied and verify independently.
- Recompute every generated answer from its givens, including distractors, alternative valid mappings and partial-credit rules. Use independent mathematics, enumeration or simulation. Assert the results against the actual records. A comparison of two copies of the same answer is insufficient.
- Require stable unique IDs, valid references and nonempty sources, consistent givens, rectangular grids, valid machine transitions, acyclic dependencies, rubrics, correct scope and three hint tiers. Correct failures and rerun. Report unresolved discrepancies instead of claiming verification.

## 4. Register and print

Write app/src/lessons/<week>.json using the exact app/src/types/lesson.ts contract. Register it in app/src/lessons/index.ts without dropping other lessons. Rerun the verifier on the final data. For week_06 run

    .\.venv\Scripts\python.exe scripts\export_pdfs.py app/src/lessons/week_06.json

Substitute the requested slug throughout. Inspect both PDFs in exports/<week>/. Render at least 2–3 representative pages to PNG, including a diagram-heavy page, a workbook page and an answer or cheat page. Check the rendered images visually for clipped labels, missing arrows, broken maths, split questions, bad page breaks and inadequate annotation space. Confirm A4 portrait, the single final ranked cheat sheet at 10 pt minimum, blank editable cells, no answer leakage and exactly one matching key entry per practice ID on separate answer pages. Fix any issues and re-export.

## 5. Build and report

Run the production build and resolve all TypeScript and Vite errors.

    npm --prefix app run build

Use npm.cmd on Windows when PowerShell blocks npm.ps1. Check Exam Only, Full Week, mock eligibility, keyboard controls and saved review state in the browser. Report source coverage, generated question count, verification results, both PDFs and any unresolved issues. Never mark an unchecked week complete.
