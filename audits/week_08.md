# week_08 source coverage

Manifest matched. Reviewed Markdown and the listed PNGs. Other pages rendered from the original PDFs.

- extracted/week_08/Keywords_week_8.md (pages 1–1)
- extracted/week_08/Lecture_slides_week_8.md (pages 1–22)
  - extracted/week_08/pages/Lecture_slides_week_8/page_05.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_06.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_08.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_09.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_10.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_11.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_12.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_13.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_14.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_15.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_16.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_17.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_19.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_20.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_21.png
  - extracted/week_08/pages/Lecture_slides_week_8/page_22.png
- extracted/week_08/Practice_work_8.md (pages 1–1)
  - extracted/week_08/pages/Practice_work_8/page_01.png
- extracted/week_08/Solutions_to_practice_work_8.md (pages 1–1)
  - extracted/week_08/pages/Solutions_to_practice_work_8/page_01.png
- extracted/week_08/Solutions_to_tutorial_exercises_8.md (pages 1–3)
  - extracted/week_08/pages/Solutions_to_tutorial_exercises_8/page_01.png
- extracted/week_08/Tutorial_exercises_8.md (pages 1–2)
  - extracted/week_08/pages/Tutorial_exercises_8/page_01.png
  - extracted/week_08/pages/Tutorial_exercises_8/page_02.png

## Verification notes

- Six files, 21 extracted PNGs and nine additional PDF pages match the manifest. There is no Small Group Tutorial in Week 8. Practice 8.1–8.3 gives eight parts and Tutorial 8.1–8.7 gives 23. Practice 8.1 separates accepting ε from recognising {ε}. Each input has a separate trace. The claim in Tutorial 8.7(b) has its own counterexample selection.
- The guide and sheet agree. Only Tutorial 8.7(d) and (e) are [Not Exam Material]. Their activities and concept stay outside Exam Only, the cheat sheet and mock papers. The description and its two proof directions use the last occurrence of aa. Parts (a)–(c) remain examinable.
- Slide 174 has a two-line heading. The reference joins the printed lines. The five machines from the worksheets were checked against enlarged original drawings or tables. Preserve the order s,p,q,r in Practice 8.2, s,q,r,p,t in Tutorial 8.6 and s,q,r in Tutorial 8.7. A state string includes the start, so the input fixes every unread suffix. All ten computations and verdicts match the supplied solutions. Practice 8.3 rejects ε even though it accepts nonempty strings of a symbols alone. No answer correction was needed.
- Tutorial 8.3(b) includes all seven words through the tie at length four. In 8.4(c), u = v = w is another universal witness alongside the supplied empty witnesses. Practice 8.2(c) counts an odd number of ones after the leading one, hence an even total.
- The keyword question on slide 187 has no supplied answer. Its full decimal table is reproduced. The worked animation groups digits by remainder, with all 30 transitions checked against that grouping. Reading digit d changes residue r to (10r + d) mod 3. The favourable start includes ε and leading zeros are allowed.
- scripts/verify_week_08.py checks the finite products of state machines with independent descriptions of prefix properties, finds separating words for distractors, reconstructs transitions by destination, checks the solution suffixes and tests 2,528 response masks. The 53 practice parts include 22 multi-select. The 22 fresh problems include ten multi-select. Three worked examples are separate. Full-week time is 68 minutes reading plus 217 practice. The ten-question mock has five multi-select.
- Inspected final Guided Notes pp. 1, 2, 6, 8, 9, Practice Workbook pp. 1, 2, 7, 9–12, 21–23, 25, 26 and Mock Exam pp. 1, 2, 4, 5. The DFA renderer separates paired loop arrowheads and routes lower loops away from incoming arrows. Checked A4 sizing, key separation, ZIP contents, byte-identical downloads, development and production browser workflows and both refreshed named papers. Each named paper covers eight weeks and they share no questions.
