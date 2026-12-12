# week_07 source coverage

Manifest matched. Reviewed Markdown and the listed PNGs. Other pages rendered from the original PDFs.

- extracted/week_07/Keywords_week_7.md (pages 1–1)
- extracted/week_07/Lecture_slides_week_7.md (pages 1–29)
  - extracted/week_07/pages/Lecture_slides_week_7/page_11.png
  - extracted/week_07/pages/Lecture_slides_week_7/page_18.png
- extracted/week_07/Practice_work_7.md (pages 1–1)
- extracted/week_07/Small_group_tutorial_exercises_week_7.md (pages 1–2)
  - extracted/week_07/pages/Small_group_tutorial_exercises_week_7/page_02.png
- extracted/week_07/Solutions_to_practice_work_7.md (pages 1–1)
- extracted/week_07/Solutions_to_small_group_tutorial_exercises_week_7.md (pages 1–2)
  - extracted/week_07/pages/Solutions_to_small_group_tutorial_exercises_week_7/page_01.png
  - extracted/week_07/pages/Solutions_to_small_group_tutorial_exercises_week_7/page_02.png
- extracted/week_07/Solutions_to_tutorial_exercises_7.md (pages 1–3)
- extracted/week_07/Tutorial_exercises_7.md (pages 1–2)

## Verification notes

- The eight sources cover Practice 7.1–7.2 (6 parts), Tutorial 7.1–7.8 (26 parts) and Small Group 1–6 (10 parts). Each G in 7.1 and M in 7.4 has its own decision, 7.7 includes construction before both searches, and SGT 5 separates cycle enumeration from Hamiltonian selection. All are examinable under the January guide. The 22 new problems exclude the three worked examples on slides 154–161.
- The keyword sheet prints “important special strees”. The keyword list keeps this spelling. Slide 148 uses m where the keywords use n. Slide 141 and the answers to 7.2 exclude the vertex itself from ancestors and descendants. Slide 147 includes it in its subtree.
- Tutorial 7.1 has nine common edges. G1 adds a–2, G2 adds b–3, G3 adds both and G4 neither. Crossings are unmarked. Tutorial 7.4 follows the solutions’ a,b,c,d,e axes. The zero row and column of M3 isolate e. The adjacency matrices and both ordered trees were checked against enlarged originals.
- Construction choices encode trees with breadth-first child counts, preorder operator arities or indexed search links. Valid alternatives earn credit. The depth-four condition in Practice 7.1(a) forces 16 leaves. Practice 7.1(b) allows at most 121 vertices. The apparent 24 and 30 in the text extraction have superscripts in the original. No mathematical correction to a supplied answer was needed.
- SGT 1 uses independence as in the solution. SGT 4 permits parallel edges. The doubled outer rungs are retained. For SGT 5, rotations and reversals agree, but the two ways through the triangles at a differ. The verifier finds eight cycles and one Hamiltonian cycle. For SGT 6 it enumerates bijections and checks the length-four invariant. Earlier lecture pages inspected for these tasks and matrices were slides 89, 97, 98, 115, 119, 122, 128 and 130.
- scripts/verify_week_07.py recomputes choices, including all six printed traversal sequences, and checks 3,072 selection masks. There are 30 multiple-answer problems in 64 practice parts and 10 in 22 new items. Reading takes an estimated 70 minutes and practice 265. The weekly mock has four multiple-answer questions.
- Inspected Guided Notes pp. 1, 2, 9, Practice Workbook pp. 1, 2, 11, 25, 30, 32 and Mock Exam pp. 1, 2, 6. Checked all three A4 editions, separate keys, root-only ZIP, development and production downloads, controls, review, backup and mock behaviour. The refreshed module papers cover all seven registered weeks.
