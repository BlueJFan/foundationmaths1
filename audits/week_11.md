# Week 11 source and verification audit

All extracted Markdown files were read. Every source PDF page was rendered and visually inspected, including both mock solution sets, the exam guide, the Week 11 SGT sheet, and the SGT information page.

- Rendered pages inspected: 31 / 31
- Official response parts: 35
- Fresh in-scope generated questions: 24
- Worked examples: 2
- Multi-select: official 16/35 (45.7%), generated 12/24 (50.0%), full practice bank 28/59 (47.5%)
- Exhaustive selection masks checked: 2400
- Study estimate: 105 reading + 375 practice = 480 minutes; the exam limit remains 120 minutes.

## Source files and rendered page coverage

- 4CCS1FC1_mock_quiz_1_solutions.pdf (12 pages): 4CCS1FC1_mock_quiz_1_solutions.md
- 4CCS1FC1_mock_quiz_2_solutions.pdf (11 pages): 4CCS1FC1_mock_quiz_2_solutions.md
- Revision_and_2027_January_exam_paper_info.pdf (5 pages): Revision_and_2027_January_exam_paper_info.md
- Small_group_tutorial_exercies_week_11.pdf (2 pages): Small_group_tutorial_exercies_week_11.md
- Week 11 (14-18 Dec) SGTs - info and links.pdf (1 pages): Week_11_14-18_Dec_SGTs_-_info_and_links.md

## Discrepancies and resolutions

- Quiz 2 Q2 has g below e. Restored the official −10 for F and verified the upward closure against the drawing.
- Quiz 1 Q9 has only ε from r to p. Corrected the graph and the five reachable subsets in the feedback.
- The Week 11 tutorial has no supplied solution. Q5 must include the overlapping word 0101. Checked both constructions by language equivalence.
- Week 9 SGT Q6 uses diamond/square glyphs. Its official solution identifies the symbols as 3/2; the compiled automaton and regex use those aliases.
- No unresolved visual transcription uncertainty remains.

## Complete rendered-page log

- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_01.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_02.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_03.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_04.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_05.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_06.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_07.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_08.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_09.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_10.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_11.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_1_solutions/page_12.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_01.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_02.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_03.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_04.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_05.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_06.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_07.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_08.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_09.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_10.png`
- [x] `extracted/week_11/pages/4CCS1FC1_mock_quiz_2_solutions/page_11.png`
- [x] `extracted/week_11/pages/Revision_and_2027_January_exam_paper_info/page_01.png`
- [x] `extracted/week_11/pages/Revision_and_2027_January_exam_paper_info/page_02.png`
- [x] `extracted/week_11/pages/Revision_and_2027_January_exam_paper_info/page_03.png`
- [x] `extracted/week_11/pages/Revision_and_2027_January_exam_paper_info/page_04.png`
- [x] `extracted/week_11/pages/Revision_and_2027_January_exam_paper_info/page_05.png`
- [x] `extracted/week_11/pages/Small_group_tutorial_exercies_week_11/page_01.png`
- [x] `extracted/week_11/pages/Small_group_tutorial_exercies_week_11/page_02.png`
- [x] `extracted/week_11/pages/Week 11 (14-18 Dec) SGTs - info and links/page_01.png`

Mathematical checks independently rebuilt the source relations, graph properties, tree traversals, probabilities, automata, subset constructions, and regular-expression languages. Each answer option and every selection mask was checked; no answer key or explanation is included in the question pages.
