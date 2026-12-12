# Revision Studio weekly compiler

For a request such as “Compile week_06”, read SYLLABUS_PLAN.md completely first. Use its course conventions, scope map, exam rules and current Lesson contract. Compile only the requested week. Follow the same workflow for week_01 through week_11 and use the applicable original lecture references for revision or mixed material.

## 1. Audit the sources

- Enumerate extracted/<week>/*.md and read every file, including all official Practice, Tutorial, small-group, keyword, lecture and Solutions material. Check extracted/course_manifest.json for expected files.
- Recursively enumerate and visually inspect EVERY rendered PNG in extracted/<week>/pages/. Include solution and correction pages. Keep a filename and page coverage log. Render missing or illegible visuals from the original PDFs when available. Never transcribe graphs, diagrams, matrices, tables or automata from OCR alone.
- Check state and vertex names, edge directions, loops, multiplicity, arrowheads, initial and favourable states, ε jumps, matrix axis order and all given values. Resolve discrepancies from the original page. Document any missing sources or remaining uncertainty.

## 2. Fix the scope and references

- Lock the lecturer's exact definitions, keyword list, notation and local conventions. Check the Week 11 exam guide and each week's slides and keywords. Preserve [not exam material] at the subpart level with scope "not-exam". Keep ambiguous items "unresolved" and out of exam modes. Separate shared activities when their scope differs. A proof extension must never enter the mock.
- Populate sourceRefs on the week, every concept, each worked example, every activity and every question part. Verify printed course-wide slide numbers and exact titles against the extracted lecture Markdown and slide images. PDF page numbers can differ. Use the exact KEATS PDF filename, slideNumbers, verbatim slideTitle and a concise summaryNote explaining what the slide teaches. Include the original tutorial or practice file and question number as an additional reference where relevant. For Week 11 or mixed revision, trace the underlying original lecture slides. Never invent slide numbers or titles.
- Set realistic estimatedMinutes for the week, concepts, activities and questions. Estimate time to understand or solve, including tracing and checking. Add concepts and worked activities once for readingMinutes and all practice activities once for practiceMinutes. Reconcile the full-week sum. Keep study time separate from the 120-minute exam limit.

## 3. Author and prove coverage

- Give each concept a short plain-English idea, courseRule, exact notation, a watchOut trap and a ranked exam cheat cue when eligible. Build accessible SVG figures and animationSteps with accurate activeNodes, activeEdges, staged reveals and live captions explaining why each move happens. Include animation steps for visual worked examples. Verify Play, Pause, Step Back, Step Forward and Reset, including paths, cycles, Hasse covers and machine branches where applicable.
- Every compiled week from week_01 through week_11 must include ALL official Practice Work, Tutorial and Small Group Tutorial questions and subparts, plus all other assigned exercises and at least 20 newly generated, independently Python-verified exam-style MCQs. Count only new in-scope practice items toward the minimum. Mix Warmup, Exam-Level and Tricky across the full keyword list and common traps.
- Every response in Quick Learn, worked examples, practice, review, mocks and PDFs is a multiple-choice question. Convert short answers, tables, mappings, traces, constructions, arguments and proofs into selections among candidate answers or reasons. Preserve the original task, givens, diagrams, numbering, scope, correct answers and solution references. Include all original choices. Keep diagrams and tables read-only. Do not require typing, drawing, matching or self-assessment.
- Supply at least five distinct plausible choices per question, typically five or six and up to eight or more where useful. Label each option by unique ID. Use “Single Answer” with radio buttons and printed circles for one accepted ID. Use “Select ALL that apply” with checkboxes and printed squares for two or more accepted IDs. Target 40–50% multi-select in both the bank and the new questions, and four or five per ten-question mock when possible. Include some with three or more correct choices.
- Include every accepted ID and a signed weight and specific explanation on every option, correct or incorrect. Preserve official weights when supplied. Otherwise assign +1 for a correct selection and −1 for a wrong selection. Sum selected weights only and floor each question at zero. Full credit requires exactly the accepted set. After checking, show the score, missed correct options, wrong selections, highlighted final answer, at least two reasoning steps, specific trap feedback, every option explanation and verified slide references. Keep answers, weights, hints and explanations off question pages and out of live mocks.
- Give each part a stable ID, origin, three progressive hints and a usable paper equivalent. Mark proof extensions mockEligible false even after conversion. Keep annotations and working boxes out of all editions.

## 4. Verify the mathematics

Write a reproducible Python verifier and run it with the local virtual environment. For example

    .\.venv\Scripts\python.exe scripts\verify_week_06.py

Independently reconstruct each graph, automaton and table. Check transcriptions and computed results against official Solutions Markdown and inspected pages. Check all sourced tasks, not just generated examples. Where no solution exists, record that and verify independently. Compute each new answer and distractor from its givens using enumeration, simulation or independent mathematics. Verify every option mathematically, including alternative valid mappings. Check all selection masks, single-answer exclusivity, partial credit and missed or wrong choices. Comparing two copies of an answer is insufficient.

Assert complete source coverage, correct scope, real slide headings and numbers, consistent estimates, resolvable IDs, rectangular grids, matching givens, acyclic dependencies, animation targets, deterministic or nondeterministic transitions as appropriate, and complete teaching solutions. Fix failures and rerun against the final JSON.

## 5. Register, render and test

Write app/src/lessons/<week>.json using app/src/types/lesson.ts. Register it in app/src/lessons/index.ts alongside existing lessons. Substitute the requested week in the following commands.

    .\.venv\Scripts\python.exe scripts\export_pdfs.py app/src/lessons/week_06.json
    .\.venv\Scripts\python.exe scripts\export_mock_exam.py app/src/lessons/week_06.json
    npm.cmd --prefix app run build
    npm.cmd --prefix app run lint
    npm.cmd --prefix app test

Publish all three A4 PDFs and <week>_Offline_Pack.zip to both exports/<week>/ and app/public/downloads/<week>/ before building. Each ZIP must contain exactly that week's three named PDFs at its root. Verify the top-of-week and mock “Offline Version Download” panel by downloading all four files in development and production, comparing bytes and checking ZIP contents. Keep downloads unavailable during an active closed-book attempt. Never use window.print() for offline access.

The mock exporter accepts multiple selected lesson paths or no paths for all registered weeks. Check all three A4 PDFs under exports/<week>/. Render at least 2–3 representative pages per PDF to PNG and inspect them visually. Include the page-one timed review plan, single final exam cheat sheet, dense question pages and separate key or mark scheme. Check diagrams, text collisions, labels, subscripts, option spacing, slide badges, and page breaks. Aim for 2–3 cards per question page. Keep exclusions last and visibly badged. Match every question ID to a single key entry. No solutions or hidden hints may reach exam pages.

Check dashboard navigation, Quick Learn, Exam Only vs Full Week, keywords, backups, the four live review intervals and queue. Test the 10-question closed-book mock, navigator, timeout, no hints before submission, zero-floor marking, detailed why and weak-topic references. Fix errors and rerun. Report coverage, generated count, source discrepancies, test results and all output paths. Never claim verification for unchecked content.
