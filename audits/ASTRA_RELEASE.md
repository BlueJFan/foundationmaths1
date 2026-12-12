# Astra final QA, timing, accuracy and design report

Date 2026-12-12

## Release summary

The 4CCS1FC1 lesson registry retains Weeks 1–11, module-scoped progress and downloads, all previously released study tools, the closed-book rules and the 120-minute named exam limits. The Scratchpad remains absent. No official lesson part was removed to satisfy a check.

The independent disposition log records all 5,618 rows from the handoff candidates. It links each decision to the item and evidence.

## Confirmed content corrections

- Week 9 now records each complete NFA run in Tutorial 9.5(c), including the valid stop at state t before an optional final epsilon move. Tutorial 9.2, Practice 9.2(b), and dependent tree and machine items now state the target language and inputs. BST options are checked by replaying the insertion sequence. X23 identifies the relevant positions and explains the rejected input. The SGT tree estimate for S9.1(d) is four minutes to account for the diagram and its twenty options.
- Week 10 states all five constraints in Tutorial 10.5 and retains every valid tied shortest word. The verifier rebuilds the official Tutorial 10.7 automata from their solution pages and checks candidate transition tables. G10-16 and G10-24 now test separate language properties. Generated regex and automata choices use distinct constructions.
- Week 11 restores the official edge placing g below e in Mock Quiz 2 Q2 and its signed −10 mark. The upward-closure answer follows the inspected Hasse diagram. Mock Quiz 1 Q9 no longer includes an unsupported r-to-p transition, and its reachable subsets were recomputed. The SGT Q5 answer includes the overlapping word 0101. Q2 traces all NFA branches, and Q8 uses a concise, verifiable NFA description.
- Week 2 Tutorial 2.7 case 4 now uses the sign supported by its official solution.
- Reading Week questions 1–10 and all eight rendered pages were checked. Existing lesson coverage already includes its examinable methods, so the material was not duplicated in a new week. Q9 retains the source's stated equal-prior assumption.

## Candidate dispositions

The CSV log covers the full handoff inventory.

| Dossier section | Rows | Disposition |
|---|---:|---|
| B1 readability | 142 | 75 revised with plain-English cues and examples. 67 retained after review. |
| C1 feedback and duplicate labels | 592 | 345 feedback explanations rewritten, 193 concise calculations or witnesses retained, and 54 option sets checked for distinct mathematical choices. |
| C2 generated similarities | 34 | 27 pairs retained as distinct tasks. 7 pairs revised. |
| C3 references and scope | 4,846 | 2,498 references resolved through the course manifest, 1,644 printed course slide citations verified, 697 worksheet question references retained without invented slide numbers, and 7 not-exam scope cases confirmed. |
| C4 notation | 4 | All four notation findings reviewed and dispositioned. |

Across Weeks 1–11 the bank contains 353 official practice parts, 260 generated practice parts and 8 separately scoped extensions. The generated minimum is met in every week. The full practice bank has 621 parts and 3,480 options. Its 286 multi-select parts make up 46.1%.

The Week 9–11 source audit covered all 19 extracted Markdown files and all 84 manifest PNG pages, including solutions. Original PDFs were available at the course manifest's source paths and were checked there. The repository's raw_pdfs directory remains empty.

## Honest study timings

Learn includes concepts and worked examples once. Practice includes each practice part once. Weekly mock timers use the selected question estimates plus checking time.

| Week | Learn min | Practice min | Total min | Weekly mock timer |
|---:|---:|---:|---:|---:|
| 1 | 74 | 215 | 289 | 48 |
| 2 | 83 | 269 | 352 | 65 |
| 3 | 114 | 349 | 463 | 57 |
| 4 | 66 | 238 | 304 | 47 |
| 5 | 110 | 323 | 433 | 60 |
| 6 | 93 | 277 | 370 | 57 |
| 7 | 109 | 385 | 494 | 70 |
| 8 | 99 | 301 | 400 | 57 |
| 9 | 67 | 403 | 470 | 70 |
| 10 | 66 | 343 | 409 | 72 |
| 11 | 105 | 375 | 480 | 77 |

The per-item estimates, course rollups and exported PDFs were checked for parity. The updated full timing inventory is in [TIMING_AND_MOCK_SNAPSHOT.md](TIMING_AND_MOCK_SNAPSHOT.md).

## Full-module exams

Both named mocks have ten compulsory questions from ten distinct weeks, five multi-select questions, six to fourteen choices per question, and a fixed 120-minute countdown. Their estimated solving times are 107 and 106 minutes, leaving 13 and 14 minutes for checking. Each question, option and selection mask was checked from its givens in Python. The two papers have no question overlap and together cover Weeks 1–11. Neither has a proof, scope leak or worked example.

The verifiers checked 18,304 masks for Mock 1 and 18,368 for Mock 2. Fourteen new synthesis questions support the calibrated selections. The full offline bundle contains exactly eleven weekly packs and the two named mock PDFs.

## Readability, visuals and print

- The 29 highest-priority plain-English concept cues now begin with a short mental model and concrete example before the exact course rule. Dense calculations and traces use shorter steps. Question givens, key input words and option feedback were clarified where the source evidence supported it.
- Production screenshots cover Dashboard, Quick Learn, checked and unchecked Practice, Cheat Sheet, Review, mock start and results, Search, Shortcuts, Backup, and weekly downloads at 1440×900, 1280×720 and 820×1024. All 57 captures were reviewed. No browser errors were reported.
- The offline status now meets normal-text contrast in both themes. Its foreground contrast is 6.70:1 on the light surface and 8.93:1 on the dark surface. The production contrast check tests this status in both themes. Cross-out buttons are 34×34 pixels.
- The final browser run also tested a temporary second module in production. Progress stayed under each module's own storage key after switching back and forth. The fixture was removed and the final build uses only the registered FC1 module.
- Representative cover, dense question, diagram and key pages were rendered from every regenerated weekly PDF type and both named exam PDFs. Notes, workbooks, weekly mocks and full-module papers use A4 pages. Keys are separate, question pages show no answers, and the inspected pages had no clipped diagrams, raw LaTeX, split options or overlapping content.
- All eleven weekly PDF sets and offline packs were refreshed. Export, compatibility and public copies passed exact byte comparison. Week 9 was republished after its final one-minute timing adjustment. The 13-file full-module bundle was rebuilt from the refreshed packs and named papers.

## Final checks

| Check | Result |
|---|---|
| Week 1–11 mathematical verifiers | All passed, with independent answer and selection-mask checks. |
| Reading Week verifier | Passed for all 10 questions and five Warshall matrices. |
| Full-module mock verifier | Passed, zero overlap, 13 exact bundle entries. |
| Source, PDF and ZIP release audit | Passed for all weeks and paper copies. |
| Production build | Passed. Largest lesson chunk 357 kB, with no Vite chunk-size warning. |
| Oxlint | Passed. |
| Node tests | 13 passed, 0 failed. |
| Vitest | 12 passed, 0 failed. |
| Production browser audit | Passed at 1440×900, 1280×720, 820×1024 and 390×844. Each run had zero errors and checked 47 offline links. |
| Production design capture | 57 screenshots, no reported errors. |
| Production module switch test | Passed with separate persistent progress for both modules. |

The full row-level evidence is in [astra_dispositions.csv](astra_dispositions.csv), with detailed Week 9–11 coverage in [week_09.md](week_09.md), [week_10.md](week_10.md) and [week_11.md](week_11.md).
