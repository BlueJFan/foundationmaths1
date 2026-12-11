--- PAGE 1 ---
4CCS1FC1
2026
Small group tutorial solutions
Week 3
1
(a) There can be different solutions. Here are the 5 smallest elements of S: 0, 1, 4, 9, 16.
(b) No. There is no n ∈N such that n2 = 38. Thus, 38 /∈S, and so {25, 36, 38}̸ ⊆S.
(c) There can be different good solutions, here is one:
Basis step: 0 ∈S
Recursive step:
If n2 ∈S then (n + 1)2 ∈S.
2
There can be different good solutions, not just the given ones.
(a) {2n | n ∈N and 2 ≤n ≤10}.
(b)
 m
n | m, n ∈Z, n̸ = 0, m
n > 0
	
or
 m
n | m, n ∈N+	
.
3
(a) Y ∩Z = ∅.
(b) P(Y ) = {∅, {Joe}, {b}, {Joe, b}}, so X ∪P(Y ) = {Joe, ∅, {Joe}, {b}, {Joe, b}}, and so
(X ∪P(Y )) ∩Z = {∅}.
(c) Z −X = ∅, so (Z −X) ∪Y = Y = {Joe, b}.
4
(a) It is not reflexive ((1, 1) is not in the relation), so it is not a partial order, it is not a
linear order, and it is not an equivalence relation.
(b) It is reflexive, transitive, and antisymmetric, so it is a partial order. It is not a linear
order, as neither (1, 2) nor (2, 1) is in the relation. And it is not symmetric (say, (2, 0)
is in the relation, but (0, 2) isn’t), so it is not an equivalence relation.
(c) It is not transitive ((1, 2) and (2, 3) are in the relation, but (1, 3) isn’t), so it is not a
partial order, it is not a linear order, and it is not an equivalence relation.
(d) It is not antisymmetric (say, both (0, 1) and (1, 0) are in the relation), so it it is not a
partial order, and it is not a linear order. It is reflexive, transitive, and symmetric, so
it is an equivalence relation.
(e) It is reflexive, transitive, and antisymmetric, so it is a partial order. It is also a linear
order, as for any two numbers m, n from {0, 1, 2, 3}, we have that either (m, n) or (n, m)
is in the relation. It is not symmetric (say, (0, 1) is in the relation, but (1, 0) isn’t), so
it is not an equivalence relation.
1

--- PAGE 2 ---
4CCS1FC1
2026
Small group tutorial solutions
Week 3
5
The matrix of R is:
M0 =


0
1
0
0
1
0
1
0
0
0
0
1
1
0
0
0


Applying Warshall’s algorithm to M0:


0
1
0
0
1
1
1
0
0
0
0
1
1
1
0
0

→


1
1
1
0
1
1
1
0
0
0
0
1
1
1
1
0

→


1
1
1
1
1
1
1
1
0
0
0
1
1
1
1
1

→


1
1
1
1
1
1
1
1
1
1
1
1
1
1
1
1


M1
M2
M3
M4 = matrix of R∗
R∗= {1, 2, 3, 4} × {1, 2, 3, 4}
= all possible ordered pairs over {1, 2, 3, 4}.
6
{(a, a), (b, b), (c, c), (d, d), (e, e), (f, f), (g, g), (a, g), (a, d), (a, e), (a, f),
(b, g), (b, d), (b, e), (b, f), (c, g), (c, d), (c, e), (c, f), (g, d), (g, e), (g, f)}.
7
R1 = A × A =

(3, 3), (3, 2), (3,
), (2, 3), (2, 2), (2,
), (
, 3), (
, 2), (
,
)
	
,
R2 =

(3, 3), (2, 2), (2,
), (
, 2), (
,
)
	
,
R3 =

(3, 3), (3,
), (2, 2), (
, 3), (
,
)
	
,
R4 =

(3, 3), (3, 2), (2, 2), (2, 3), (
,
)
	
,
R5 =

(3, 3), (2, 2), (
,
)
	
.
2
