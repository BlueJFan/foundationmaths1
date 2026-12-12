# Full-module mock exams and bundle audit

Date: 2026-12-12

## Paper selection

Both named papers are generated from the 11 registered 4CCS1FC1 lesson files with fixed seeds. Each has ten compulsory, in-scope MCQs, draws from ten distinct weeks, includes no written proofs, and has a separate full mark scheme with step-by-step reasoning and slide references.

| Paper | Seed | Week coverage | Multi-select |
|---|---:|---|---:|
| Mock Exam 1 | 101 | 1, 2, 3, 5, 6, 7, 8, 9, 10, 11 | 5/10 |
| Mock Exam 2 | 202 | 1, 2, 4, 5, 6, 7, 8, 9, 10, 11 | 5/10 |

Both papers take 107 and 106 estimated solving minutes, respectively, with six to fourteen answer options per question and fixed 120-minute countdowns. The papers have zero question overlap. Their combined week distribution is Weeks 3 and 4 once each and every other week twice. Mock 2 excludes all 69 Week 3 part IDs while preserving seed 202; this selects Week 4 for the one-week gap and yields complete balanced coverage across the pair.

## Verification

`scripts/verify_full_module_mocks.py` checks registered-week coverage, question eligibility and option weights, ten questions per paper, seed values, paper balance, no overlap, four or five multi-select questions, timed cover text, separation and count of all ten worked solutions, A4 dimensions, exact weekly ZIP contents, and equality of public/exported bytes. `scripts/check_fc1_papers.py week_11` checks the named papers' displayed question order and marking information. The app test suite verifies paper resolution and no overlap between the two named papers.

The week 11 correction in `scripts/verify_week_11.py` fixes the argument that supplies the Week 9 source DFA's state positions. The layout places the middle state above the direct initial-to-favourable transition so that all three transition paths and their labels remain readable. Generated activity headings also omit givens that exactly repeat the prompt.

## Published files and browser checks

- `exports/4ccs1fc1/mocks/mock_exam_1_Mock_Exam.pdf` — 13 A4 pages.
- `exports/4ccs1fc1/mocks/mock_exam_2_Mock_Exam.pdf` — 15 A4 pages.
- `exports/4ccs1fc1/mocks/4CCS1FC1_All_Weeks_Offline_Bundle.zip` — exactly 13 root files: eleven weekly offline ZIPs and the two mock PDFs.
- Matching public files are in `app/public/downloads/4ccs1fc1/mocks/`.

Representative cover, dense question, automaton, and mark-scheme pages from both papers were rendered and visually reviewed. The final Chromium audits passed at 1440×900, 1280×720, 820×1024, and 390×844 with zero errors and 47 successful offline links per run. Development checks downloaded the four Week 11 files, both named mock PDFs, and the bundle; response bytes matched the exports and published files. The Week 11 ZIP contained exactly its three PDFs, the full bundle contained 13 entries, and an active timed mock exposed no download links.
