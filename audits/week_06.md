# week_06 source coverage

Manifest matched. Reviewed Markdown and the listed PNGs. Other pages rendered from the original PDFs.

- extracted/week_06/Keywords_week_6.md (pages 1–1)
- extracted/week_06/Lecture_slides_week_6.md (pages 1–27)
  - extracted/week_06/pages/Lecture_slides_week_6/page_01.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_02.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_03.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_04.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_05.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_07.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_09.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_11.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_12.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_13.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_14.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_16.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_17.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_21.png
  - extracted/week_06/pages/Lecture_slides_week_6/page_24.png
- extracted/week_06/Practice_work_6.md (pages 1–1)
- extracted/week_06/Solutions_to_practice_work_6.md (pages 1–1)
- extracted/week_06/Solutions_to_tutorial_exercises_6.md (pages 1–4)
  - extracted/week_06/pages/Solutions_to_tutorial_exercises_6/page_01.png
  - extracted/week_06/pages/Solutions_to_tutorial_exercises_6/page_02.png
- extracted/week_06/Tutorial_exercises_6.md (pages 1–2)
  - extracted/week_06/pages/Tutorial_exercises_6/page_02.png

## Verification notes

- The manifest contains no Small Group Tutorial for this week. Practice 6.1(a–d), 6.2 and Tutorials 6.1–6.10 give 23 scored official parts. The three lecture exercises on slides 131, 133 and 134 are separate from the 22 fresh items. The proof tasks 6.9 and 6.10 are [Not Exam Material] and excluded from mocks.
- The Tutorial 6.1 solutions allow alternative interpretations. The questions specify the interpretation shown on the solutions page. Count six serviced unordered pairs, twenty individual undirected flights or nine distinct directed routes. The multigraph retains multiplicity. The labels explain how to read the city names and edges.
- Practice 6.1 has a marked vertex v₇ between v₂ and v₅. The sequence in (c) repeats a vertex but uses six distinct edges, satisfying the slide 122 simple-cycle criterion. Alternative correct bijections on Practice 6.2 and Tutorial 6.5 are accepted.
- Tutorial 6.6 has just one triangle ADE on the left and two disjoint triangles on the right. In Tutorial 6.8, 1 and 3 are adjacent and t and y are not. Lettered and numbered vertices are retained. Some layouts are spaced differently to keep strokes apart.
- Verification uses independent neighbour lists, edge multisets, reachability, permutation enumeration, matrix comparison and direct counting in scripts/verify_week_06.py. The two general proof arguments lift arbitrary vertex pairs or transport three distinct vertices through a bijection. Exhaustive four-vertex checks supplement the arguments and supply counterexamples to the distractors.

