# Reading Week source audit

## Source and page coverage

- Source: `Solutions_to_midterm_practice_quiz.pdf`, 8 pages, from `C:\Users\webit\Downloads\4CCS1FC1 Foundations of Computing 1(26~27 SEM1 000001)\Reading week (2-6 Nov)\Solutions_to_midterm_practice_quiz.pdf`.
- Read the complete extracted Markdown at `extracted/reading_week_2_6_nov/Solutions_to_midterm_practice_quiz.md`.
- The course manifest originally listed only page 8. Rendered pages 1-7 from the available original PDF and registered all eight page images in `extracted/course_manifest.json`.
- Visually inspected page_01.png through page_08.png. This includes the Warshall matrix sequences, set and relation givens, piecewise function definitions, counting statements, and probability calculations. No diagrams were present; the matrices and all printed answer marks were checked from the PDF images.

## Coverage and interpretation

The source reviews recursive sets, power sets and Cartesian products, relation properties, Warshall transitive closure, function inverses and composition, functions defined by relations, onto assignment counting, inclusion-exclusion, Bayes' theorem, and independence. These topics are covered in the existing Weeks 1-6 lessons and the Week 11 mixed-revision bank. The source adds no distinct examinable topic or uncovered exam rule, so no duplicate lesson or change to Weeks 1-8 was needed. Existing Week 11 instructions already state that all and only correct options must be selected and that question scores floor at zero.

## Independent source checks and notes

- Q1: with N including 0, the recursive description starts at -2 and adds 3; checked against the printed solution.
- Q2: P(A) intersect C is {{3},{3,4}}, and A minus B is {2}; the target product has two ordered pairs. The two marked non-disjoint choices each contain one of them.
- Q3: R is reflexive, transitive and antisymmetric, but not symmetric or total; both marked descriptions are correct.
- Q4: the accepted matrix sequence uses vertex order 3,4,2,1. Matrix rows/columns and each Warshall update were inspected against the original image.
- Q5: f inverse maps even x to x-3 and odd x to x+1; composing with g(x)=x^2 gives the marked piecewise expression.
- Q6: y=2x and x=y/3 each define exactly one natural-number output for every natural-number input; the other two relations fail totality or uniqueness.
- Q7: onto assignments of five distinct jobs to four people have one doubled person, giving choose(5,2)*4*3!=240.
- Q8: inclusion-exclusion and the disjoint count by number of x symbols both give 150.
- Q9: the prompt explicitly sets equal prior probabilities despite the training corpus class counts. Using priors 1/2 and likelihoods 0.1 and 0.02 gives posterior 5/6.
- Q10: the five outcomes in B and the single outcome in A intersecting B give P(B)=5/36, P(A intersect B)=1/36, and P(A|B)=1/5. The events are dependent; the printed solution is correct.

The Q8 solution has a duplicated "no not use" phrase in its prose. This is an editorial typo and does not affect the verified count.

## Astra release check

Reread the Markdown and inspected all eight page images. Run `scripts/verify_reading_week.py` for the independent reconstruction. Q5 has a minor slip in the prose about the even input case. The displayed rule and the calculation correctly subtract one. No additional exam topic was missing. The new PivotTrace, ReverseMap, AccessCodes and FilterRates exercises apply the methods from questions 4, 5, 8 and 9 to different data. In particular FilterRates states its own incoming prior.
