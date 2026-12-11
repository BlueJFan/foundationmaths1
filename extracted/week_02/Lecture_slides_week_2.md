--- PAGE 1 ---
Sequences
A sequence is a list of things, taken in a certain order.
To distinguish sequences from sets, we use brackets (instead of braces)
when we list the elements of a sequence:
(1, 5, 8, −2, 3)
(Cinderella, Tasmania, Tuesday)
Important features of sequences:
•
The order of listing DOES matter:
(1, 2, 3), (1, 3, 2) and
(3, 1, 2) are different sequences.
•
Repeated occurrences DO matter:
(H, E, L, L, O), (H, H, H, E, L, L, O) and (H, E, L, O) are different sequences.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
21

--- PAGE 2 ---
Tuples
Finite sequences are called tuples. A sequence with k elements is a k-tuple.
The number k is called the length of the tuple.
Two tuples are equal if they have the same length and their corresponding
elements are the same:
(x1, x2, . . . , xk) = (y1, y2, . . . , yn)
means that k = n and
x1 = y1 and x2 = y2 . . . and xk = yk.
A 2-tuple is also called an ordered pair.
(a, b) = (c, d)
means that a = c and b = d.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
22

--- PAGE 3 ---
Cartesian product of sets
The Cartesian product of sets A and B is the set
A×B = {(x, y) | x∈A and y∈B} .
A×B consists of those ordered pairs (x, y) where x∈A and y∈B.
FOR EXAMPLE:
•
Let A = {1, 2}
and
B = {a, b, c}.
Then A×B = {(1, a), (2, a), (1, b), (2, b), (1, c), (2, c)}.
•
Let A = {3, 2,
}
and
B = {∗, ◦, •}.
Then A×B = {(3, ∗), (3, ◦), (3, •), (2, ∗), (2, ◦), (2, •), (
, ∗), (
, ◦), (
, •)}.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
23

--- PAGE 4 ---
Relations
For sets A and B, a (binary) relation from A to B
is any subset
R
of the Cartesian product A×B.
(So a binary relation is a set consisting of some ordered pairs.)
We use notation
aRb
to denote that (a, b)∈R, and say that a is R-related to b.
If (a, b) /∈R, then we write a̸R b .
[Other notations:
R(a, b) for aRb, ¬R(a, b) for a̸R b]
FOR EXAMPLE:
Let P be the set of people, and C the set of football clubs in the English
Premier League. Define a relation Fan of by taking
Fan of = {(x, y)∈P ×C | x is a fan of y}.
If I am a fan of MU, but can’t stand Arsenal, then
(Agi, MU)∈Fan of
but
(Agi, Arsenal) /∈Fan of
We can also write the same things as
Agi Fan of MU
and
Agi̸ Fan of Arsenal
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
24

--- PAGE 5 ---
Relations on a set
A relation from a set A to A itself is called a relation on A.
In other words: a relation on a set A is a subset of A×A
a relation on a set A is a set consisting some ordered pairs
of elements from A
FOR EXAMPLE:
Let A be the set of all people in the class. Here are two relations on A:
R1 = {(u, v) ∈A×A | u likes v}
R2 = {(u, v) ∈A×A | u is taller than v}
Raj is 180 cm tall and likes Jill who is 165 cm. Unfortunately, Jill doesn’t like Raj.
Joe is 190 cm tall, and they don’t like each other with Jill.
Then:
( Raj , Jill ) ∈R1
( Raj , Jill ) ∈R2
( Jill , Raj ) /∈R1
( Jill , Raj ) /∈R2
( Joe , Jill ) /∈R1
( Joe , Jill ) ∈R2
( Jill , Joe ) /∈R1
( Jill , Joe ) /∈R2
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
25

--- PAGE 6 ---
Relations on a set: some more examples
Here are some relations on the set Z of integers:
•
‘smaller than’:
<
= {(x, y)∈Z×Z | x is smaller than y}
−1 is smaller than 0, so (−1, 0) ∈<
used more often:
−1 < 0
5 is smaller than 25, so (5, 25) ∈<
used more often:
5 < 25
−3 is smaller than −2, so (−3, −2) ∈<
used more often:
−3 < −2
0 is not smaller than −1, so (0, −1) /∈<
used more often:
0̸ < −1
10 is not smaller than 2, so (10, 2) /∈<
used more often:
10̸ < 2
−4 is not smaller than −4, so (−4, −4) /∈<
used more often:
−4̸ < −4
•
‘smaller than or equal to’:
≤
= {(x, y)∈Z×Z | x is smaller than or equal to y}
−1 ≤−1,
5 ≤6,
but 1̸ ≤0,
−2̸ ≤−10
< ⊂≤
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
26

--- PAGE 7 ---
Relations on a set: some more examples II
•
Some relations on the set N of natural numbers:
•
‘smaller than’:
<
= {(x, y)∈N×N | x is smaller than y}
•
‘smaller than or equal to’:
≤
= {(x, y)∈N×N | x is smaller than or equal to y}
•
‘divisibility’ on N:
divN = {(x, y)∈N×N | x divides y}
(5, 25) ∈divN,
(−3, 12) /∈divN,
(10, 1000) ∈divN,
(0, 4) /∈divN,
(4, 0) ∈divN,
(6, 3) /∈divN, (1, 15)∈divN, . . .
•
‘divisibility’ on A = {1, 3, 5, 7, 35}:
divA = {(x, y)∈A×A | x divides y}
= {(1, 1), (3, 3), (5, 5), (7, 7), (35, 35), (1, 3), (1, 5), (1, 7), (1, 35), (5, 35), (7, 35)}
•
‘subset’ is a relation on the power set P(S) of any set S:
⊆S
=

(A, B) ∈P(S)×P(S) | A is a subset of B
	
=

(A, B) | A, B ⊆S, A ⊆B
	
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
27

--- PAGE 8 ---
Representing relations
FOR EXAMPLE:
Let A = {1, 2, 3, 4} and take the following relation R on A :
R =

(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (2, 2), (2, 4), (3, 3)
	
.
Then R can be represented by ‘points and arrows’:
directed graph
u
u
u
u
▶
▶
◀
-

?
ZZZ
~



=
4
3
2
1
Or, by a 0-1 matrix:
1
2
3
4
2
4
1
3
4
3
1
2
1
2
3
4


1
1
1
1
1
1
0
1
0
0
1
0
0
0
0
0


2
4
1
3


1
1
1
0
0
0
0
0
1
1
1
1
0
0
0
1


4
3
1
2


0
0
0
0
0
1
0
0
1
1
1
1
1
0
1
1


we can choose any order of listing of the set A, but we must choose the same
order both from left-to-right and from top-to-bottom
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
28

--- PAGE 9 ---
Properties of relations
•
A relation R on a set A is called reflexive,
if (a, a)∈R for every element a∈A.
FOR EXAMPLE:
•
reflexive:
≤, ≥, =, ‘divisibility’ on N+
R1 = {(1, 1), (1, 2), (3, 1), (2, 2), (3, 3)} on {1, 2, 3}
•
not reflexive:
R2 = {(1, 1), (1, 2), (3, 1), (3, 3)} on {1, 2, 3}
•
A relation R on a set A is called irreflexive,
if (a, a) /∈R for every element a∈A.
FOR EXAMPLE:
<, >,̸ = on N or on Z
R3 = {(1, 2), (1, 3), (2, 1), (3, 2)} on {1, 2, 3}
Irreflexive is more than just ‘not reflexive’ !
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
29

--- PAGE 10 ---
Properties of relations (cont.)
•
A relation R on a set A is called symmetric, if for all elements a, b∈A,
(b, a)∈R whenever (a, b)∈R.
FOR EXAMPLE:
•
symmetric:
R1 = {(1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (3, 3)} on {1, 2, 3}
R2 = {(1, 1), (2, 2), (3, 3)} on {1, 2, 3}
{(x, y)∈N×N | x −y is divisible by 3}
on N
•
not symmetric:
R3 = {(1, 1), (1, 2), (2, 1), (3, 1), (3, 3)} on {1, 2, 3}
•
A relation R on a set A is called antisymmetric, if
(a, b) and (b, a) cannot be both in R unless a = b.
(It does NOT mean that (a, a) should be in R !)
FOR EXAMPLE:
<, >, ≤, ≥on N, Z, Q, or R
R4 = {(1, 1), (1, 3), (2, 3), (3, 3)} on {1, 2, 3}
R2 above
Symmetric and antisymmetric are not opposites !
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
30

--- PAGE 11 ---
Properties of relations (cont.)
A relation R on a set A is called transitive, if the following hold,
for all elements a, b, c∈A:
if both (a, b)∈R and (b, c)∈R, then (a, c)∈R.
In the directed graph representing R :
R is transitive, if every two-step journey along arrows can be done in one step.
FOR EXAMPLE:
v
v
v
v
-
-
-
◀
x
y
z
w
not transitive
v
v
v
v
-
-
-
◀
◀
x
y
z
w
still not transitive
v
v
v
v
-
-
-
◀
◀
◀
x
y
z
w
transitive
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
31

--- PAGE 12 ---
Transitive relations: more examples and non-examples
•
Transitive:
<, >, ≤, ≥on N, Z, Q, or R
R1 = {(1, 1), (1, 2), (1, 3), (1, 4), (2, 2), (2, 3), (2, 4), (3, 3), (3, 4), (4, 4)}
R2 = {(3, 4)}
(both R1 and R2 on {1, 2, 3, 4})
•
Not transitive:
R3 = {(1, 1), (1, 2), (2, 1), (2, 2), (3, 4), (4, 1), (4, 4)}
R4 = {(1, 1), (1, 2), (2, 1)}
R5 = {(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (3, 3), (4, 1), (4, 4)}
(all R3, R4, R5 on {1, 2, 3, 4})
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
32

--- PAGE 13 ---
Transitive closure
•
Let R be a relation on a set A.
The transitive closure of R is the smallest transitive relation on A containing R.
•
We denote the transitive closure of R by
R∗
.
•
(If R is already transitive, then R∗= R.)
FOR EXAMPLE:
R :
v
v
v
v
-
-
-
◀
x
y
z
w
R∗:
v
v
v
v
-
-
-
◀
◀
◀
x
y
z
w
•
Given R, we can define R∗recursively:
Basis step:
R ⊆R∗
(the pairs in R are all in R∗)
Recursive step:
If (a, b)∈R∗and (b, c)∈R∗then (a, c)∈R∗.
(we add the missing pairs step-by-step)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
33

--- PAGE 14 ---
Computing the transitive closure: Warshall’s algorithm
An algorithm is a finite sequence of precise step-by-step instructions.
Warshall’s algorithm computes the matrix of the transitive closure R∗of R.
•
Given a relation R on a set A with n elements, we begin with its n×n matrix M0 .
(any order of listing A is fine)
•
There are n rounds.
In each round, we turn the previous matrix to a new matrix:
M0
round 1
;
M1
round 2
;
M2
round 3
;
. . .
round n
;
Mn
Mn
is the matrix of the transitive closure R∗of R.
•
1st rule.
we never change a 1 to 0
•
2nd rule.
rule for changing some 0 s to 1 s:



	



	
kth column
kth row




Mk−1
;
round k




Mk
i
j
0 →1
↓
1
j
1
1
k
i
k
1
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
34

--- PAGE 15 ---
Warshall’s algorithm: an example
Let
R be a relation on {a, b, c, d}:
R = {(a, d), (b, a), (b, c), (c, a), (c, d), (d, c)}
As {a, b, c, d} has 4 elements, n = 4. The matrix of R is the 4 × 4 matrix
M0 =


0
0
0
1
1
0
1
0
1
0
0
1
0
0
1
0


(here the chosen order of listing is a, b, c, d)
There will be 4 rounds.
Round 1.



	



	
1st column
1st row 

0
0
0
1
1
0
1
0
1
0
0
1
0
0
1
0


M0
;
round 1


0
0
0
1
1
0
1
1
1
0
0
1
0
0
1
0


M1
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
35

--- PAGE 16 ---
Warshall’s algorithm: an example (cont.)
Round 2.



	



	


0
0
0
1
1
0
1
1
1
0
0
1
0
0
1
0


M1 =
;
round 2


0
0
0
1
1
0
1
1
1
0
0
1
0
0
1
0

= M2 (no change)
Round 3.



	



	


0
0
0
1
1
0
1
1
1
0
0
1
0
0
1
0


M2 =
;
round 3


0
0
0
1
1
0
1
1
1
0
0
1
1
0
1
1

= M3
Round 4.



	



	


0
0
0
1
1
0
1
1
1
0
0
1
1
0
1
1


M3 =
;
round 4


1
0
1
1
1
0
1
1
1
0
1
1
1
0
1
1

= M4
R∗= {(a, a), (a, c), (a, d), (b, a), (b, c), (b, d), (c, a), (c, c), (c, d), (d, a), (d, c), (d, d)}
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
36

--- PAGE 17 ---
Equivalence relations
A relation R on a set A is called an equivalence relation if it is
•
reflexive,
•
symmetric, and
•
transitive.
FOR EXAMPLE:
•
= on any set,
•

(x, y)∈N×N | |x −y| is divisible by 4
	
on N
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
37

--- PAGE 18 ---
Partial orders
A relation R on a set A is called a partial order if it is
•
reflexive,
•
antisymmetric, and
•
transitive.
FOR EXAMPLE:
•
≤, ≥, and ‘divisibility’ on N+
•
the subset relation ⊆S on the power set P(S) of any set S
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
38

--- PAGE 19 ---
Representing partial orders: Hasse diagrams
If we know that a relation is a partial order, then there is a more ‘economical’
way of representing it than by a directed graph.
Say, take the ‘divisibility’ relation on the set {1, 2, 3, 5, 10, 11, 15, 25}:
{(1, 1), (1, 2), (1, 3), (1, 5), (1, 10), (1, 11), (1, 15), (1, 25), (2, 2), (2, 10), (3, 3),
(3, 15), (5, 5), (5, 10), (5, 15), (5, 25), (10, 10), (11, 11), (15, 15), (25, 25)}
As this is a relation, it can be represented by a directed graph:
v
v
v
v
v
v
v
v
▶
▶
▶
▶
◀
◀
◀
◀
-
-
?
?
6

@
@
@
@
R
@
@
@
@
R
    	
    	
HHHHHHHHH
j
◀
3
1
5
10
11
15
25
2
But we can do better, using our knowledge while drawing.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
39

--- PAGE 20 ---
Constructing Hasse diagrams (cont.)
As partial orders are always reflexive, a loop is always present at every point.
So by removing these loops we don’t lose info:
v
v
v
v
v
v
v
v
-
-
?
?
6

@
@
@
@
R
@
@
@
@
R
    	
    	
HHHHHHHHH
j
◀
3
1
5
10
11
15
25
2
Partial orders are always transitive. Say, if
v
v
v
-
-
1
5
10
is part of our
diagram, then we know that we must also have
v
v
v
-
-
◀
1
5
10
So we don’t lose info by indicating only ‘one-step’ arrows, and removing the
rest:
v
v
v
v
v
v
v
v
-
-
?
6

@
@
@
@
R
    	
    	
HHHHHHHHH
j
3
1
5
10
11
15
25
2
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
40

--- PAGE 21 ---
Constructing Hasse diagrams (cont.)
Partial orders are always antisymmetric.
This means that between any two
points there can be an arrow one way only, NOT both. So we can rearrange
the points such that all the arrows ‘point’ from a lower position ‘upwards’:
u
1
u
u
u
u
11
5
2
3
u
u
u
15
25
10
Q
Q
Q
Q
Q
Q
k


3
A
A
AAK









A
A
AAK
A
A
AAK
6
So we don’t lose info by removing the arrow-heads, and using lines instead:
u
1
u
u
u
u
11
5
2
3
u
u
u
15
25
10
Q
Q
Q
Q
Q
Q

A
A
A
A









A
A
A
A
A
A
A
A
Hasse diagram
of the ‘divisibility’ relation
on {1, 2, 3, 5, 10, 11, 15, 25}
(Overall shape does not matter, but WATCH OUT: ‘horizontal’ lines are NO GOOD!)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
41

--- PAGE 22 ---
Hasse diagrams: another example
The Hasse diagram of the ‘subset’ relation on the power set P({x, y, z}) of {x, y, z}:
v
v
v
v
v
v
v
v
                @
@
@
@
@
@
@
@
@
@
@
@
@
@
@
@
                @
@
@
@
@
@
@
@
@
@
@
@
@
@
@
@
∅
{y}
{x}
{z}
{x, y}
{y, z}
{x, z}
{x, y, z}
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
42

--- PAGE 23 ---
Linear orders
A relation R on a set A is called a linear order (or total order) if
•
R is a partial order, and
•
for all a, b∈A, either (a, b)∈R or (b, a)∈R
(that is, every pair of elements from A is in R this way or the other).
The name ‘linear’ comes from the fact that the Hasse diagram of a linear order
is always a line.
FOR EXAMPLE:
•
≤on N:
•
≥on Z:
r
r
r
ppp
0
1
2
r
r
r
ppp
ppp
1
0
−1
•
BUT:
‘divisibility’ and ‘subset’ are partial orders, but NOT linear orders
(see previous two lecture slides)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
43

--- PAGE 24 ---
Exercise 2.1
Let S be a set with more than one element.
Show that ⊆S is not a linear order on P(S).
SOLUTION:
If S has more than one element, then there are at least two different elements
in S , let’s call them x and y. Then:
•
x∈S, so {x}⊆S , and so {x}∈P(S) .
•
y∈S, so {y}⊆S , and so {y}∈P(S) .
•
Neither {x}⊆{y} nor {y}⊆{x} holds, as x and y are different.
So {x} and {y} are two elements in P(S) such that neither
{x} ⊆{y} nor
{y}⊆{x}, and so
 {x}, {y}

/∈⊆S and
 {y}, {x}

/∈⊆S .
Therefore, ⊆S is not a linear order.
(Check the Hasse diagram on lecture slide 42. It is not a line.)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
44
