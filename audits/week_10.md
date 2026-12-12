# Week 10 remediation

The six manuscripts and 22 images agree on the task coverage. The printed alphabet for 10.2 and 10.5 is □ and ◇. The keywords and slide 238 exclude the reverse algorithm. T10.8 and 10.9 still ask for expressions.

All five T10.5 conditions are now explicit. Shortest triples include all valid ties. The generated equivalence choices use alternative constructions instead of cosmetic parentheses. G10-16 tests both endpoints and G10-24 combines even parity with a fixed suffix. The two flagged pairs originally had different languages. The revisions address repetitive practice.

The verifier reconstructs the solution-page NFAs for T10.7(a–c), re-parses displayed candidate tables and performs product searches. It covers the generated G10-01 through G10-24 range explicitly. The verifier checks 49 practice parts and 1,632 selection masks. Together with two worked examples, the lesson has 263 options across its response parts. Learn takes an estimated 66 minutes, practice 343 and the weekly mock 72. Samples included notes 1/4/7, workbook 1/9/25/47 and mock 1/4/5. The shared answer separator was corrected and both affected packs reissued.

## Earlier compilation record

# Week 10 audit — Regular languages

## Source audit and visual coverage

The course manifest lists and all six extracted Markdown files were read: `Keywords_week_10.pdf`, `Lecture_slides_week_10.pdf`, `Practice_work_10.pdf`, `Solutions_to_practice_work_10.pdf`, `Solutions_to_tutorial_exercises_10.pdf`, and `Tutorial_exercises_10.pdf`. The source PDFs total 33 pages. There is no Week 10 Small Group Tutorial source.

All 22 PNGs present recursively under `extracted/week_10/pages/` were visually inspected, including practice, tutorial, and both solution sources. Coverage log:

- Lecture slides: `page_06.png`–`page_09.png`, `page_11.png`, and `page_14.png`–`page_24.png` (16 pages).
- Practice work: `page_01.png`.
- Practice solutions: `page_01.png`.
- Tutorial exercises: `page_01.png`–`page_02.png`.
- Tutorial solutions: `page_01.png`–`page_02.png`.

The inspected source page images are registered in `extracted/course_manifest.json`. Tutorial PDF glyphs for square and diamond are visible in the originals but OCR rendered them as digits 2 and 3; the alphabet was taken from the page images. T10.4(a) was resolved from its rendered page as `a*aabb*`. The DFA and NFA in T10.8 and T10.9 and the solution NFA for P10.2 were reconstructed from the original pages. There is no remaining source uncertainty.

## Scope, slide references, and coverage

The Week 10 keywords and course scope were checked against the syllabus and the Week 11 exam guide. The reverse Kleene-algorithm topic and formal proof that a language is nonregular are separately marked `not-exam`; they do not enter exam practice. Printed slide numbers 215–240 and their exact headings were checked against lecture Markdown and source images. Formula headings on slides 234–235 were checked visually where OCR separated the formula from the heading.

The lesson contains all 23 official parts, 24 new in-scope AI-generated practice questions, and 2 guided worked examples. The 47-item practice bank has 23 Select-All items (48.9%); official items have 12/23 and fresh items 11/24. The new set exceeds the required 20-question minimum. Estimated reading time is 68 minutes, practice time 235 minutes, and total study time 303 minutes; these are separate from the 120-minute mock limit. References, stable IDs, origins, scope, hints, paper equivalents, option feedback, and per-option weights are recorded in the lesson.

## Independent mathematics verification

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe scripts\verify_week_10.py
```

The verifier passed on the final lesson. It checks the source coverage and page manifest, scope and slide headings, response estimates and IDs, all answer sets, option weights and selection scoring. Regex choices are checked with independently constructed Thompson NFAs and language-equivalence products; bounded-language and shortest-word options are enumerated. DFA determinization/minimization and product-state checks verify source machines against the lesson figures. P10.2's solution NFA is compared against the target expression, and official solution examples are checked. Where an official solution is absent, the result is reconstructed and verified independently.

## Editions and rendering

The exported A4 editions contain 7 Guided Notes pages, 73 Practice Workbook pages, and 15 Mock Exam pages. Representative pages from each PDF were rendered and inspected, including the timed plan, final cheat sheet, dense DFA option tables, question pages, and answer key. Formulas, symbols, matrices, option boxes, slide badges, page breaks, and solution separation were legible without clipping or collisions.

The offline ZIP contains exactly these three PDFs at its root: `week_10_Guided_Notes.pdf`, `week_10_Practice_Workbook.pdf`, and `week_10_Mock_Exam.pdf`. The three PDFs and ZIP were byte-compared across the module export, compatibility export, and public download folders. Weekly downloads and a named mock were downloaded successfully in the existing development server and a local production preview; all returned 200 and matched the published bytes.

## Application and production checks

- `npm.cmd --prefix app run build`: passed (the existing bundle-size advisory is non-fatal).
- `npm.cmd --prefix app run lint`: passed.
- `npm.cmd --prefix app test`: 9 passed, 0 failed.
- `scripts/audit_site.py` at 1440×900, 820×1024, and 390×844: all three production runs completed with zero errors; each checked 42 offline links.
- Screenshot runs at 1440×900 and 820×1024 also completed with zero errors. Dashboard, Week 7 Practice T7.4-M3, Week 7 Quick Learn W2, and checked feedback captures were inspected.
- Named mocks `mock_exam_1` (seed 101) and `mock_exam_2` (seed 202) each contain 10 distinct eligible questions, have no overlap with each other, and cover Weeks 1–10. Their lesson manifests and published PDFs were refreshed together.

## Output paths

- Lesson: `app/src/lessons/week_10.json`
- Verifier: `scripts/verify_week_10.py`
- Machine-readable audit: `audits/week_10.json`
- Registered module lesson: `app/src/modules/4ccs1fc1/module.json`
- Module PDFs and ZIP: `exports/4ccs1fc1/week_10/`
- Compatibility PDFs and ZIP: `exports/week_10/`
- Published PDFs and ZIP: `app/public/downloads/4ccs1fc1/week_10/`
- Refreshed named paper manifests: `app/src/modules/4ccs1fc1/papers/`
- Refreshed named mock PDFs: `exports/4ccs1fc1/mocks/` and `app/public/downloads/4ccs1fc1/mocks/`
