# Week 9 remediation

Rechecked all eight Markdown files and the 31 manifest images listed below. Also inspected the original small-group solution pages 2 and 3. The sheets use □ and ◇ where the extracted text has 2 and 3. Explicit aliases retain the trace IDs.

Tutorial 9.5(c) permits stopping at (t, ε) before the optional final jump to d. The verifier now matches each entire branch against the official solution, including all six for aabb. The three items ask for the verdict explicitly. Tutorial 9.2 and Practice 9.2(b) now state the missing target language. Tutorial 9.5(a) and the dependent tree and machine questions include their inputs. The root and BST construction no longer appear in the givens. The BST candidates encode insertion slots and are checked by replaying the sentence. X23 now identifies positions 3–6 and explains why babbb fails. X02 stays inside the stated alphabet.

The 48 official, 24 generated and two worked parts have 553 options. Learn takes an estimated 67 minutes and practice 403, including a four-minute estimate for the twenty-option SGT tree question. Total study time is 470 minutes. The weekly timer is 70 minutes. The verifier enumerated 4,966,016 masks. Visual samples covered notes 1/4/6, workbook 1/58/59 and mock 1/5/7.

## Earlier compilation record

# week_09 source coverage

The course manifest listed eight Week 9 PDFs and all eight extracted Markdown files were read. The manifest and extracted file set match. There are 43 original PDF pages across these sources and 31 rendered PNGs; every listed PNG was visually inspected, including solution pages.

## Filename and page coverage log

- `Keywords_week_9.pdf` — page 1; `extracted/week_09/Keywords_week_9.md`. No rendered image.
- `Lecture_slides_week_9.pdf` — pages 1–27; `extracted/week_09/Lecture_slides_week_9.md`. Inspected `pages/Lecture_slides_week_9/page_03.png`, `page_04.png`, `page_05.png`, `page_08.png`, `page_10.png`–`page_14.png`, `page_16.png`, `page_18.png`, `page_19.png`, and `page_21.png`–`page_26.png` (18 images).
- `Practice_work_9.pdf` — page 1; `extracted/week_09/Practice_work_9.md`; inspected `pages/Practice_work_9/page_01.png`.
- `Small_group_tutorial_exercises_week_9.pdf` — pages 1–2; `extracted/week_09/Small_group_tutorial_exercises_week_9.md`; inspected `pages/Small_group_tutorial_exercises_week_9/page_01.png` and `page_02.png`.
- `Solutions_to_practice_work_9.pdf` — page 1; `extracted/week_09/Solutions_to_practice_work_9.md`; inspected `pages/Solutions_to_practice_work_9/page_01.png`.
- `Solutions_to_small_group_tutorial_exercises_week_9.pdf` — pages 1–3; `extracted/week_09/Solutions_to_small_group_tutorial_exercises_week_9.md`; inspected `pages/Solutions_to_small_group_tutorial_exercises_week_9/page_01.png`.
- `Solutions_to_tutorial_exercises_9.pdf` — pages 1–6; `extracted/week_09/Solutions_to_tutorial_exercises_9.md`; inspected `pages/Solutions_to_tutorial_exercises_9/page_01.png`–`page_06.png`.
- `Tutorial_exercises_9.pdf` — pages 1–2; `extracted/week_09/Tutorial_exercises_9.md`; inspected `pages/Tutorial_exercises_9/page_01.png` and `page_02.png`.

The original PDFs were used to render the previously absent diagram pages `Small_group_tutorial_exercises_week_9/page_01.png` and `Solutions_to_small_group_tutorial_exercises_week_9/page_01.png`; both paths are now recorded in `extracted/course_manifest.json`. The SGT diagram was checked against its solution. No expected source file is missing.

## Source and mathematics checks

- Checked lecturer terminology and official keywords against the Week 9 keyword sheet and lecture slides. Printed slide numbers and exact headings in lesson references were checked against the extracted lecture Markdown and inspected slide images; PDF page numbers were not substituted for printed slide numbers.
- The official Tutorial Exercise, Practice Work, and Small Group Tutorial tasks and parts are represented, with question references to their original worksheet PDFs and subparts. Worked examples and every question part have source references.
- The official BST solution normalizes capitalization and punctuation in the insertion sequence (including `Old`). This is a formatting difference; the sequence and resulting tree were checked from the original solution and the choice text is treated case-insensitively. No mathematical correction was required. No remaining source uncertainty was found.
- The independent verifier reconstructs automata and traces, subset construction, tree traversals and BST results; checks official solutions, every option, partial credit and score-floor behavior; asserts source/scope/reference/estimate/animation invariants; and checks all 4,964,672 selection masks. Where an official answer is not supplied, it records and independently evaluates the result.

## Coverage and release record

- 48 official parts and 24 new AI-Generated Extra MCQs; 72 practice questions in total. The full bank has 33/72 Select ALL questions (45.8%); the generated set has 12/24 (50%). Each question is a five-or-more-option MCQ with option-specific reasoning and the required answer feedback. Estimated time is 50 minutes reading plus 271 minutes practice (321 study minutes, separate from the timed exam limit).
- `scripts/verify_week_09.py --write` passed. It independently checks all official and generated answer choices and writes `app/src/lessons/week_09.json`.
- `npm.cmd --prefix app run build`, `npm.cmd --prefix app run lint`, and `npm.cmd --prefix app test` passed (9 tests). The named mock manifests were refreshed with seeds 101 and 202 after Week 9 registration because the paper test requires named papers to cover all registered weeks. Both papers have ten distinct questions, include Weeks 1–9, and do not overlap. They are checkpoint papers and will be regenerated after Week 11 for the final full-module release.
- Production audit passed with zero errors and 38 offline links checked at each required viewport: 1440×900, 820×1024, and 390×844. The two shot-enabled audit runs also passed. Inspected Dashboard screenshots at 1440×900 and 820×1024, Week 7 Practice T7.4-M3 at both sizes, Week 7 Quick Learn W2 at 1440×900, and a checked feedback card at 1440×900. Temporary captures were removed after review.
- Exported A4 PDFs: Guided Notes (6 pages), Practice Workbook (113 pages), Mock Exam (15 pages). Inspected pages 1, 2, and 6 of Guided Notes; pages 1, 50, and 109 of the Practice Workbook; and pages 1, 4, and 12 of the Mock Exam. Reviewed the timed plan, cheat sheet, dense MCQ layouts, diagrams, separate solutions/mark scheme, page breaks, labels and slide badges. The cheat-sheet reference labels now wrap to prevent horizontal overflow.
- The offline ZIP contains exactly the three named PDFs at its root. SHA-256 checks confirmed that all three PDFs and the ZIP match across `exports/4ccs1fc1/week_09/`, `exports/week_09/`, and `app/public/downloads/4ccs1fc1/week_09/`. All four Week 9 files also downloaded from the development server with byte-identical content. The production browser audit checked the published offline URLs.

Outputs:

- `app/src/lessons/week_09.json`
- `exports/4ccs1fc1/week_09/` and `exports/week_09/`
- `app/public/downloads/4ccs1fc1/week_09/`
- `scripts/verify_week_09.py`
