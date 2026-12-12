# 4CCS1FC1 compilation checkpoints

Original per-week compile checkpoints are listed below with the current Astra practice counts. Original checkpoint 0329ac9. Counts are response parts. AI counts exclude worked examples and extensions.

| Week | Commit | Official | Fresh AI | Multi / bank |
|---|---|---:|---:|---:|
| week_01 | 45a1a8252cf99e57f14380da3a8d76a80a17e90e | 22 | 22 | 19 / 45 |
| week_02 | 14b5ecc120041dd58f8b78ee9bc3356ddcd455ff | 22 | 24 | 19 / 47 |
| week_03 | c398a8d49d4bcf985cf088a5bfc17737a3bcbfd0 | 45 | 23 | 33 / 69 |
| week_04 | f2570220a51608930f4850b1d8559597fd42094d | 26 | 23 | 25 / 50 |
| week_05 | e982319d33005cf1face44157d8a2ef96982f359 | 36 | 24 | 29 / 61 |
| week_06 | 3f679d3c16aef8daac3e92200dcff016ac1274a2 | 23 | 22 | 24 / 48 |
| week_07 | 7d5a965ac9aed1fe4c73bc251292bd0cbf8b2984 | 42 | 24 | 30 / 66 |
| week_08 | 333406ebc404daabb91a06eef44edddd7f62277c | 31 | 24 | 22 / 55 |
| week_09 | 9c3298c5bf97337d5c3121e7f225b7a94da59ba3 | 48 | 24 | 33 / 72 |
| week_10 | 84cd72d247240958ef754f3af014c8a8d982986d | 23 | 26 | 24 / 49 |
| week_11 | 74d7361c92cf9e415a7de4a199f94623630f42db | 35 | 24 | 28 / 59 |

STATUS: ALL_COMPLETE
Later syllabus weeks outside this request — none.

NEXT_WEEK_TO_RUN: complete

Week 11 received a final print correction in the release commit: the Week 9 DFA now has distinct, readable transition paths, and repeated generated prompt text is not printed twice. Its verifier and PDFs were rerun.

## Reading Week and full-module release

- Reading Week source audit: [audits/reading_week_2_6_nov.md](audits/reading_week_2_6_nov.md). All eight rendered solution pages were inspected. It adds no unique exam rule or uncovered topic, so no lesson was added. The source's equal-prior assumption for Q9 is documented.
- Mock Exam 1 (seed 101): 10 distinct weeks, 5 multi-select questions, 107 estimated solving minutes and 6–14 options per question; Weeks 1, 2, 3, 5, 6, 7, 8, 9, 10, 11.
- Mock Exam 2 (seed 202): 10 distinct weeks, 5 multi-select questions, 106 estimated solving minutes and 6–14 options per question; Weeks 1, 2, 4, 5, 6, 7, 8, 9, 10, 11. The two calibrated selections have no overlap and together cover all 11 weeks. The solve estimates are 107 and 106 minutes. Each countdown is 120 minutes.
- Paper PDFs: [Mock Exam 1](exports/4ccs1fc1/mocks/mock_exam_1_Mock_Exam.pdf) · [Mock Exam 2](exports/4ccs1fc1/mocks/mock_exam_2_Mock_Exam.pdf). Published copies are in `app/public/downloads/4ccs1fc1/mocks/`.
- Full bundle: [13-file ZIP](exports/4ccs1fc1/mocks/4CCS1FC1_All_Weeks_Offline_Bundle.zip), with an identical public copy at `app/public/downloads/4ccs1fc1/mocks/4CCS1FC1_All_Weeks_Offline_Bundle.zip`.
- Final validation: app build with no chunk-size warning, lint, 13 Node tests, 12 Vitest tests, the full mock/bundle verifier, release parity audit, and production Chromium audits at 1440×900, 1280×720, 820×1024, and 390×844 passed. Each browser audit checked 47 offline links with zero errors. Development downloads matched exported and published bytes; the active mock showed no downloads. PDF pages and final app screenshots were visually inspected.

Source coverage and discrepancies are in audits/week_NN.md for the newly compiled weeks. Week 02 corrects the sign in Tutorial 2.7 case 4. Week 11 now agrees with the printed answer to Mock Quiz 2 Q2. The cover rises from g to e, so e has no upward path to h. Week 9 SGT diagram corrections are documented in its audit. Final build, lint, all 25 app tests, release checks, and production Chromium audits at four viewports passed; development and production downloads matched byte-for-byte. The bundle size advisory is non-fatal.

## Verified editions

The public copies are tracked. The exports directories are local copies. Named mock PDFs live in app/public/downloads/4ccs1fc1/mocks/ with matching manifests in app/src/modules/4ccs1fc1/papers/.

### week_01
- [exports/4ccs1fc1/week_01/week_01_Guided_Notes.pdf](exports/4ccs1fc1/week_01/week_01_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_01/week_01_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_01/week_01_Guided_Notes.pdf) · [exports/week_01/week_01_Guided_Notes.pdf](exports/week_01/week_01_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_01/week_01_Mock_Exam.pdf](exports/4ccs1fc1/week_01/week_01_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_01/week_01_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_01/week_01_Mock_Exam.pdf) · [exports/week_01/week_01_Mock_Exam.pdf](exports/week_01/week_01_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_01/week_01_Offline_Pack.zip](exports/4ccs1fc1/week_01/week_01_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_01/week_01_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_01/week_01_Offline_Pack.zip) · [exports/week_01/week_01_Offline_Pack.zip](exports/week_01/week_01_Offline_Pack.zip)
- [exports/4ccs1fc1/week_01/week_01_Practice_Workbook.pdf](exports/4ccs1fc1/week_01/week_01_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_01/week_01_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_01/week_01_Practice_Workbook.pdf) · [exports/week_01/week_01_Practice_Workbook.pdf](exports/week_01/week_01_Practice_Workbook.pdf)

### week_02
- [exports/4ccs1fc1/week_02/week_02_Guided_Notes.pdf](exports/4ccs1fc1/week_02/week_02_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_02/week_02_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_02/week_02_Guided_Notes.pdf) · [exports/week_02/week_02_Guided_Notes.pdf](exports/week_02/week_02_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_02/week_02_Mock_Exam.pdf](exports/4ccs1fc1/week_02/week_02_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_02/week_02_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_02/week_02_Mock_Exam.pdf) · [exports/week_02/week_02_Mock_Exam.pdf](exports/week_02/week_02_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_02/week_02_Offline_Pack.zip](exports/4ccs1fc1/week_02/week_02_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_02/week_02_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_02/week_02_Offline_Pack.zip) · [exports/week_02/week_02_Offline_Pack.zip](exports/week_02/week_02_Offline_Pack.zip)
- [exports/4ccs1fc1/week_02/week_02_Practice_Workbook.pdf](exports/4ccs1fc1/week_02/week_02_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_02/week_02_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_02/week_02_Practice_Workbook.pdf) · [exports/week_02/week_02_Practice_Workbook.pdf](exports/week_02/week_02_Practice_Workbook.pdf)

### week_03
- [exports/4ccs1fc1/week_03/week_03_Guided_Notes.pdf](exports/4ccs1fc1/week_03/week_03_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_03/week_03_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_03/week_03_Guided_Notes.pdf) · [exports/week_03/week_03_Guided_Notes.pdf](exports/week_03/week_03_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_03/week_03_Mock_Exam.pdf](exports/4ccs1fc1/week_03/week_03_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_03/week_03_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_03/week_03_Mock_Exam.pdf) · [exports/week_03/week_03_Mock_Exam.pdf](exports/week_03/week_03_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_03/week_03_Offline_Pack.zip](exports/4ccs1fc1/week_03/week_03_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_03/week_03_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_03/week_03_Offline_Pack.zip) · [exports/week_03/week_03_Offline_Pack.zip](exports/week_03/week_03_Offline_Pack.zip)
- [exports/4ccs1fc1/week_03/week_03_Practice_Workbook.pdf](exports/4ccs1fc1/week_03/week_03_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_03/week_03_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_03/week_03_Practice_Workbook.pdf) · [exports/week_03/week_03_Practice_Workbook.pdf](exports/week_03/week_03_Practice_Workbook.pdf)

### week_04
- [exports/4ccs1fc1/week_04/week_04_Guided_Notes.pdf](exports/4ccs1fc1/week_04/week_04_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_04/week_04_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_04/week_04_Guided_Notes.pdf) · [exports/week_04/week_04_Guided_Notes.pdf](exports/week_04/week_04_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_04/week_04_Mock_Exam.pdf](exports/4ccs1fc1/week_04/week_04_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_04/week_04_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_04/week_04_Mock_Exam.pdf) · [exports/week_04/week_04_Mock_Exam.pdf](exports/week_04/week_04_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_04/week_04_Offline_Pack.zip](exports/4ccs1fc1/week_04/week_04_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_04/week_04_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_04/week_04_Offline_Pack.zip) · [exports/week_04/week_04_Offline_Pack.zip](exports/week_04/week_04_Offline_Pack.zip)
- [exports/4ccs1fc1/week_04/week_04_Practice_Workbook.pdf](exports/4ccs1fc1/week_04/week_04_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_04/week_04_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_04/week_04_Practice_Workbook.pdf) · [exports/week_04/week_04_Practice_Workbook.pdf](exports/week_04/week_04_Practice_Workbook.pdf)

### week_05
- [exports/4ccs1fc1/week_05/week_05_Guided_Notes.pdf](exports/4ccs1fc1/week_05/week_05_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_05/week_05_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_05/week_05_Guided_Notes.pdf) · [exports/week_05/week_05_Guided_Notes.pdf](exports/week_05/week_05_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_05/week_05_Mock_Exam.pdf](exports/4ccs1fc1/week_05/week_05_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_05/week_05_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_05/week_05_Mock_Exam.pdf) · [exports/week_05/week_05_Mock_Exam.pdf](exports/week_05/week_05_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_05/week_05_Offline_Pack.zip](exports/4ccs1fc1/week_05/week_05_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_05/week_05_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_05/week_05_Offline_Pack.zip) · [exports/week_05/week_05_Offline_Pack.zip](exports/week_05/week_05_Offline_Pack.zip)
- [exports/4ccs1fc1/week_05/week_05_Practice_Workbook.pdf](exports/4ccs1fc1/week_05/week_05_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_05/week_05_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_05/week_05_Practice_Workbook.pdf) · [exports/week_05/week_05_Practice_Workbook.pdf](exports/week_05/week_05_Practice_Workbook.pdf)

### week_06
- [exports/4ccs1fc1/week_06/week_06_Guided_Notes.pdf](exports/4ccs1fc1/week_06/week_06_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_06/week_06_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_06/week_06_Guided_Notes.pdf) · [exports/week_06/week_06_Guided_Notes.pdf](exports/week_06/week_06_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_06/week_06_Mock_Exam.pdf](exports/4ccs1fc1/week_06/week_06_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_06/week_06_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_06/week_06_Mock_Exam.pdf) · [exports/week_06/week_06_Mock_Exam.pdf](exports/week_06/week_06_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_06/week_06_Offline_Pack.zip](exports/4ccs1fc1/week_06/week_06_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_06/week_06_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_06/week_06_Offline_Pack.zip) · [exports/week_06/week_06_Offline_Pack.zip](exports/week_06/week_06_Offline_Pack.zip)
- [exports/4ccs1fc1/week_06/week_06_Practice_Workbook.pdf](exports/4ccs1fc1/week_06/week_06_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_06/week_06_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_06/week_06_Practice_Workbook.pdf) · [exports/week_06/week_06_Practice_Workbook.pdf](exports/week_06/week_06_Practice_Workbook.pdf)

### week_07
- [exports/4ccs1fc1/week_07/week_07_Guided_Notes.pdf](exports/4ccs1fc1/week_07/week_07_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_07/week_07_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_07/week_07_Guided_Notes.pdf) · [exports/week_07/week_07_Guided_Notes.pdf](exports/week_07/week_07_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_07/week_07_Mock_Exam.pdf](exports/4ccs1fc1/week_07/week_07_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_07/week_07_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_07/week_07_Mock_Exam.pdf) · [exports/week_07/week_07_Mock_Exam.pdf](exports/week_07/week_07_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_07/week_07_Offline_Pack.zip](exports/4ccs1fc1/week_07/week_07_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_07/week_07_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_07/week_07_Offline_Pack.zip) · [exports/week_07/week_07_Offline_Pack.zip](exports/week_07/week_07_Offline_Pack.zip)
- [exports/4ccs1fc1/week_07/week_07_Practice_Workbook.pdf](exports/4ccs1fc1/week_07/week_07_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_07/week_07_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_07/week_07_Practice_Workbook.pdf) · [exports/week_07/week_07_Practice_Workbook.pdf](exports/week_07/week_07_Practice_Workbook.pdf)

### week_08
- [exports/4ccs1fc1/week_08/week_08_Guided_Notes.pdf](exports/4ccs1fc1/week_08/week_08_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_08/week_08_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_08/week_08_Guided_Notes.pdf) · [exports/week_08/week_08_Guided_Notes.pdf](exports/week_08/week_08_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_08/week_08_Mock_Exam.pdf](exports/4ccs1fc1/week_08/week_08_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_08/week_08_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_08/week_08_Mock_Exam.pdf) · [exports/week_08/week_08_Mock_Exam.pdf](exports/week_08/week_08_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_08/week_08_Offline_Pack.zip](exports/4ccs1fc1/week_08/week_08_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_08/week_08_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_08/week_08_Offline_Pack.zip) · [exports/week_08/week_08_Offline_Pack.zip](exports/week_08/week_08_Offline_Pack.zip)
- [exports/4ccs1fc1/week_08/week_08_Practice_Workbook.pdf](exports/4ccs1fc1/week_08/week_08_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_08/week_08_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_08/week_08_Practice_Workbook.pdf) · [exports/week_08/week_08_Practice_Workbook.pdf](exports/week_08/week_08_Practice_Workbook.pdf)

### week_09
- [exports/4ccs1fc1/week_09/week_09_Guided_Notes.pdf](exports/4ccs1fc1/week_09/week_09_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_09/week_09_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_09/week_09_Guided_Notes.pdf) · [exports/week_09/week_09_Guided_Notes.pdf](exports/week_09/week_09_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_09/week_09_Practice_Workbook.pdf](exports/4ccs1fc1/week_09/week_09_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_09/week_09_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_09/week_09_Practice_Workbook.pdf) · [exports/week_09/week_09_Practice_Workbook.pdf](exports/week_09/week_09_Practice_Workbook.pdf)
- [exports/4ccs1fc1/week_09/week_09_Mock_Exam.pdf](exports/4ccs1fc1/week_09/week_09_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_09/week_09_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_09/week_09_Mock_Exam.pdf) · [exports/week_09/week_09_Mock_Exam.pdf](exports/week_09/week_09_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_09/week_09_Offline_Pack.zip](exports/4ccs1fc1/week_09/week_09_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_09/week_09_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_09/week_09_Offline_Pack.zip) · [exports/week_09/week_09_Offline_Pack.zip](exports/week_09/week_09_Offline_Pack.zip)

### week_10
- [exports/4ccs1fc1/week_10/week_10_Guided_Notes.pdf](exports/4ccs1fc1/week_10/week_10_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_10/week_10_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_10/week_10_Guided_Notes.pdf) · [exports/week_10/week_10_Guided_Notes.pdf](exports/week_10/week_10_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_10/week_10_Practice_Workbook.pdf](exports/4ccs1fc1/week_10/week_10_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_10/week_10_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_10/week_10_Practice_Workbook.pdf) · [exports/week_10/week_10_Practice_Workbook.pdf](exports/week_10/week_10_Practice_Workbook.pdf)
- [exports/4ccs1fc1/week_10/week_10_Mock_Exam.pdf](exports/4ccs1fc1/week_10/week_10_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_10/week_10_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_10/week_10_Mock_Exam.pdf) · [exports/week_10/week_10_Mock_Exam.pdf](exports/week_10/week_10_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_10/week_10_Offline_Pack.zip](exports/4ccs1fc1/week_10/week_10_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_10/week_10_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_10/week_10_Offline_Pack.zip) · [exports/week_10/week_10_Offline_Pack.zip](exports/week_10/week_10_Offline_Pack.zip)

### week_11
- [exports/4ccs1fc1/week_11/week_11_Guided_Notes.pdf](exports/4ccs1fc1/week_11/week_11_Guided_Notes.pdf) · [app/public/downloads/4ccs1fc1/week_11/week_11_Guided_Notes.pdf](app/public/downloads/4ccs1fc1/week_11/week_11_Guided_Notes.pdf) · [exports/week_11/week_11_Guided_Notes.pdf](exports/week_11/week_11_Guided_Notes.pdf)
- [exports/4ccs1fc1/week_11/week_11_Practice_Workbook.pdf](exports/4ccs1fc1/week_11/week_11_Practice_Workbook.pdf) · [app/public/downloads/4ccs1fc1/week_11/week_11_Practice_Workbook.pdf](app/public/downloads/4ccs1fc1/week_11/week_11_Practice_Workbook.pdf) · [exports/week_11/week_11_Practice_Workbook.pdf](exports/week_11/week_11_Practice_Workbook.pdf)
- [exports/4ccs1fc1/week_11/week_11_Mock_Exam.pdf](exports/4ccs1fc1/week_11/week_11_Mock_Exam.pdf) · [app/public/downloads/4ccs1fc1/week_11/week_11_Mock_Exam.pdf](app/public/downloads/4ccs1fc1/week_11/week_11_Mock_Exam.pdf) · [exports/week_11/week_11_Mock_Exam.pdf](exports/week_11/week_11_Mock_Exam.pdf)
- [exports/4ccs1fc1/week_11/week_11_Offline_Pack.zip](exports/4ccs1fc1/week_11/week_11_Offline_Pack.zip) · [app/public/downloads/4ccs1fc1/week_11/week_11_Offline_Pack.zip](app/public/downloads/4ccs1fc1/week_11/week_11_Offline_Pack.zip) · [exports/week_11/week_11_Offline_Pack.zip](exports/week_11/week_11_Offline_Pack.zip)


## Astra final report

See [audits/ASTRA_RELEASE.md](audits/ASTRA_RELEASE.md) for the current timing table, confirmed corrections, audit dispositions, mock metrics, PDF refreshes, visual review, and final gate results.
