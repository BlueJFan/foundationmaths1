# Week 1 · Sets

All seven Markdown files match the Week 1 manifest. The nine PNGs below were inspected from `extracted/week_01/pages/<file stem>/`. Additional renders came from the original PDFs listed in the manifest.

| Source stem | Markdown pages read | Supplied PNGs inspected | Additional PDF pages inspected |
| --- | --- | --- | --- |
| Keywords_week_1 | 1 | — | 1 |
| Lecture_slides_week_1 | 1–20 | page_01.png, page_08.png, page_11.png, page_12.png, page_13.png | 2–7, 9–10, 14–20 |
| Module_introduction | 1–16 | page_06.png, page_07.png, page_09.png, page_10.png | 15 |
| Practice_work_1 | 1 | — | 1 |
| Solutions_to_practice_work_1 | 1 | — | 1 |
| Tutorial_exercises_1 | 1–2 | — | 1–2 |
| Solutions_to_tutorial_exercises_1 | 1–3 | — | 1–3 |

The printed lecture numbers agree with PDF pages 1–20. The visuals on slides 11, 14, 16, 18 and 19 show containment, both circles, the overlap, the left-only region and the area inside U outside A respectively. No graphs, automata, matrices, Hasse diagrams or truth tables occur. Module introduction i7 schedules the first small group for Week 3. No Week 1 source is missing.

## Scope and corrections

The January exam guide in Week 11 was checked on pages 1–5. Page 4 excludes only slide 8 for this week. Russell’s paradox and X08 are labelled accordingly. Every former written task now presents candidate answers or reasons as an MCQ. T1.8 preserves options (a)–(f) as one selection. T1.8-explain covers the accompanying reasoning separately and stays out of timed mocks. No unresolved items remain.

- Slide 20 loses overbars in the text extraction. The PDF confirms double complementation and the full left-hand bars in both De Morgan laws. Practice 1.2 puts bars on B on the left and A on the right.
- Tutorial solutions 1.8 page 2 attributes the bound w < 7 to U. It follows from V.
- On page 3, 4k + 2 < 7 gives k ≤ 1 for integer k. The value k = 1 yields 6 and is then excluded as a multiple of 3. The correct options remain (a), (b) and (c). Checking one complete block of length 12 and its downward translations avoids both slips.

## Coverage and checks

The bank has 18 tutorial responses (1.1a–d, 1.2a–c, 1.3a–b, 1.4a–b, 1.5, 1.6a–c, 1.7, 1.8 selection and explanation), four practice responses (1.1a–c, 1.2), 20 new exam questions (N01–N20 across three tiers) and one excluded extension. Two worked examples sit outside the bank. The 49 reading minutes include both examples. The 137 practice minutes include all 43 bank responses.

The verifier pins the audited source text and question inputs separately from the computed keys. It checks the supplied model responses and mathematical criteria for alternatives. All 45 questions have five or six choices and every option has its own explanation. The verifier checks all 242 options. The bank contains 18 multi-select questions, including nine of the 20 generated questions. The browser check uses a fresh profile, an offline build and simulated clock advances for review and timeout.

| Export under `exports/week_01/` | Pages | Final rendered samples checked |
| --- | --- | --- |
| week_01_Guided_Notes.pdf | 7 | 1, 6, 7 including plan, diagrams, worked steps, exclusion and cheat sheet |
| week_01_Practice_Workbook.pdf | 39 | 12, 16, 33 including single and multiple selections, the exclusion and option reasoning |
| week_01_Mock_Exam.pdf | 9 | 1, 3, 5 including instructions, options and scheme |

All question pages have two or three cards. Extracted PDF text matched all 43 workbook IDs and 10 mock numbers in order to a single key entry each. Workbook solutions start on page 17 and the mock scheme starts on page 5. Regenerating the mock shuffles the sample and can change pagination.

Both exporters publish the same files and week_01_Offline_Pack.zip to exports/week_01/ and app/public/downloads/week_01/. Browser checks against Vite and the production build downloaded all four files from the week and mock views, compared the bytes with both folders and checked all three ZIP entries. Downloads remain hidden during timed attempts.

The MCQ version keeps earlier progress under its original browser storage key. It carries over keyword progress, attempt counts and review schedules. Old answer selections and correctness flags do not apply to the new choices. A timed session started on the old version cannot resume under the new marking scheme.
