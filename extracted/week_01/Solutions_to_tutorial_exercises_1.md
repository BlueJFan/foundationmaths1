--- PAGE 1 ---
4CCS1FC1
2026
Tutorial solutions 1
1.1
(a) True.
(b) False.
(c) True.
(d) True.
1.2
(a) {20, 21, 22, 23, 24, 25}.
(b) {−7, −3, 1, 5}.
(c) {E, X, A, M, C, O, I, T}.
1.3
There can be several different solutions, here are some.
(a) {x | x ∈N and 0 < x < 32}.
(b) {n2 | n ∈N and 1 ≤n ≤7}.
1.4
There can be several different solutions, here are some:
(a) {2n | n ∈N and n > 0}.
(b) Let us denote our set by Even+. Then:
Basis step:
2 ∈Even+.
Recursive step:
If n ∈Even+ then n + 2 ∈Even+.
1.5
There can be several different solutions, here is one:
Basis step:
−625 ∈A.
Recursive step:
If n ∈A then n + 2 ∈A and n −2 ∈A.
1.6
(a) {3, 5}.
(b) {{3, 5}}.
(c) {1, 5, 6, {3, 5}}.
1

--- PAGE 2 ---
4CCS1FC1
2026
Tutorial solutions 1
1.7
There can be many possible solutions, here is one:
Let A = {1}, B = {1, 2} and C = {3, 4}. Then A ∩B = {1} and so (A ∩B) ∪C = {1, 3, 4}.
On the other hand, B ∪C = {1, 2, 3, 4}, and so A ∩(B ∪C) = {1}. And {1, 3, 4}̸ = {1} as,
for example, 3 ∈{1, 3, 4} but 3 /∈{1}.
1.8
The correct answers: (a), (b), (c). Here are some explanations:
W is the set of all integers for which properties (i)–(iii) below all hold:
(i) the remainder when divided by 4 is 2 (that is, an element of U),
(ii) smaller than 7 (that is, an element of V ),
(iii) not divisible by 3 (that is, not an element of {3z | z ∈Z}).
We can describe (a part of) this infinite set W by listing as
W = {2, −2, −10, −14, −22, −26, −34, −38, . . . }.
(d) W and {0, 2} are not disjoint, as 2 is an element in both.
(e) This recursive definition is incorrect because, say −2 ∈W but −2 −4 = −6 is not in
W, as −6 ∈{3z | z ∈Z}.
(f) This is incorrect because any correct recursive step describing W must contain rules
of the form ‘if some something is in W then something is in W’.
(a) Here is a detailed explanation (other explanations might also be possible).
1. Everything described by the steps is in W:
– Basis step: 2 ∈W because
∗2 = 4 · 0 + 2 ; 2 ∈U,
∗2 < 7 ; 2 ∈V ,
∗2 is not divisible by 3 ; 2 /∈{3z | z ∈Z}.
– Basis step: −2 ∈W because
∗−2 = 4 · (−1) + 2 ; −2 ∈U,
∗−2 < 7 ; −2 ∈V ,
∗−2 is not divisible by 3 ; −2 /∈{3z | z ∈Z}.
– Recursive step: If w ∈W then w −12 ∈W because of the following:
If w ∈W then w ∈U, w ∈V , and w /∈{3z | z ∈Z}, and
∗if w ∈U ; w = 4k + 2 for some k ∈Z ; w −12 = 4k + 2 −12 = 4k −10 =
(4k −12) + 2 = 4(k −3) + 2 ; w −12 ∈U,
∗if w ∈U ; w < 7 ; w −12 < 7 −12 < 7 ; w −12 ∈V ,
∗if w /∈{3z | z ∈Z} ; w −12 /∈{3z | z ∈Z} because of the following indirect
argument: Suppose on the contrary that w −12 = 3z for some z ∈Z. Then
w = 3z + 12 = 3(z + 4). As z + 4 ∈Z, it follows that w ∈{3z | z ∈Z},
contradicting our assumption.
2

--- PAGE 3 ---
4CCS1FC1
2026
Tutorial solutions 1
2. Only those things that are specified by the Basis step, or obtained by successive appli-
cations of the Recursive step are in W (meaning, nothing else):
Take some w ∈W. Then w = 4k + 2 for some k ∈Z. Let’s see what k can be. As
w = 4k + 2 < 7, k ≤0 must hold. Also, as w = 4k + 2 = (3k + 3) + (k −1) is not
divisible by 3, k −1 must not be divisible by 3, and so there must exist z ∈Z with z ≤0
such that either k = 3z or k = 3z −1. Let’s see these two cases:
– z ∈Z, z ≤0, and k = 3z.
Then w = 4k + 2 = 4 · 3z + 2 = 12z + 2, and these w can be obtained either by
the Basis step (when z = 0 and w = 2), or by successive (−z-many) applications
of the Recursive step to 2.
– z ∈Z, z ≤0, and k = 3z −1.
Then w = 4k +2 = 4·(3z −1)+2 = 12z −2, and these w can be obtained either by
the Basis step (when z = 0 and w = −2), or by successive (−z-many) applications
of the Recursive step to −2.
3
