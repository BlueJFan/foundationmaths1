--- PAGE 1 ---
Sets: what is a set?
To communicate, we sometimes need to agree on the meaning of certain
terms. If the same idea is mentioned several times in a discussion, we often
replace it with some new terminology and shorthand notation.
A set is a collection of things, any things, called its elements.
If S is a set and x is an element in S , then we write
x ∈S .
If x is not an element in S , then we write
x /∈S .
If both x ∈S and y ∈S , we often denote this fact by the shorthand notation
x, y ∈S .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
1

--- PAGE 2 ---
Describing sets by listing
To describe a set we need to describe its elements in some way.
•
The simplest way to describe a set is to explicitly name its elements.
FOR EXAMPLE: We can form a set A by collecting three ‘things’:
Cinderella, Tasmania and Tuesday.
Any set defined this way is denoted by listing its elements, separated by
commas, and surrounding the listing with braces:
A = {Cinderella, Tasmania, Tuesday} .
•
Anything can be an element of a set.
In particular, a set can be an element of another set.
FOR EXAMPLE: The set B = {x, {x, y}} has two elements:
•
one element is x ,
•
and the other element is the set {x, y} .
(So we can write x ∈B and {x, y} ∈B .)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
2

--- PAGE 3 ---
Important features of sets
The only thing that matters about a set:
what is
IN it and what is NOT IN it.
•
Repeated occurrences of elements don’t matter:
{H, E, L, L, O}, {H, H, H, E, L, L, O}, and {H, E, L, O} describe the same set
(namely, the set having four elements: the letters H, E, L, and O ).
So it is best to be economical and list everything only once: {H, E, L, O}.
•
The order of listing doesn’t matter either:
{H, E, L, O}, {E, H, L, O}, {E, H, O, L}, and {O, L, E, H}
all describe the same set.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
3

--- PAGE 4 ---
Special sets
•
The set with no elements is called the empty set. The empty set is denoted
by { } or more often by the symbol
∅
.
The empty set has no elements. So no matter what thing x denotes,
x /∈∅.
On the other hand, the empty set can be an element of another set.
FOR EXAMPLE:
∅∈{a, ∅, Joe}
or
∅∈{∅}.
•
Any set with one element is called a singleton.
FOR EXAMPLE:
{a} and {Monday} are singletons,
but {x, ∅} is not.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
4

--- PAGE 5 ---
Finite and infinite sets
Suppose we start counting the elements of a nonempty set S , one element
per second. If a point of time is reached when all the elements of S
have
been counted (we might need to have one of our descendants to finish up),
then we say that S is finite.
If the counting never stops, then S is an infinite set.
EXAMPLES OF INFINITE SETS:
Z = {. . . , −3, −2, −1, 0, 1, 2, 3, . . . }
—
integers
N = {0, 1, 2, 3, . . . }
—
natural numbers
N+ = {1, 2, 3, . . . }
—
positive natural numbers
= positive integers
odd natural numbers
Q
— the set of rational numbers:
any number that can be expressed as m
n for some integers m and n̸ = 0
R
— the set of real numbers:
they include all rational numbers, and
also irrational numbers like π,
√
2, . . .
R+ — the set of positive real numbers
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
5

--- PAGE 6 ---
Describing sets by properties: the set builder notation
Describing an infinite set by listing, using . . . , might sometimes be possible
(like we did with N), but even then a bit imprecise.
But listing, say, rational numbers can be quite tricky. Instead of listing elements,
we can describe a property that the elements of the set satisfy.
If P is a property, then the set S whose elements have property P is denoted by
S =

x | x has property P
	
.
We read this as
“S is the set of all x such that x has property P.”
Or, if we also know that all the elements in S come from a larger set A,
then we can write
S =

x ∈A | x has property P
	
.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
6

--- PAGE 7 ---
Describing sets by properties: an example
Let Odd be the set of all odd integers. Then we can describe Odd in several
ways:
Odd = {. . . , −5, −3, −1, 1, 3, 5, . . . }
= {x | x is an odd integer}
= {x ∈Z | x is odd}
= {x | x = 2k + 1 for some integer k}
= {x | x = 2k + 1 for some k ∈Z}
We can also use more complex expressions on the left hand side of | in the set
builder notation:
Odd = {2k + 1 | k is an integer}
= {2k + 1 | k ∈Z}
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
7

--- PAGE 8 ---
Russell’s paradox
Not every property is suitable for describing sets. Here is a tricky one:
Let T be the set of all sets that are not elements of themselves:
T = {A | A is a set and A /∈A}
QUESTION:
Is T an element of T or not ?
Well, either T ∈T or T /∈T. Let us examine both cases:
•
If T ∈T, then the property we used to describe T must hold for T.
But then T /∈T. So this case is impossible.
•
If T /∈T, then the property we used to describe T does not hold for T.
So it is not the case that “T is a set and T /∈T.”
So, either it is not the case that “T is a set”, or it is not the case that “T /∈T.”
So, either T is not a set, or T ∈T.
But as T is a set, T ∈T follows. So this case is impossible as well.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
8

--- PAGE 9 ---
Describing sets by recursion
A recursive description of a set S consists of three steps:
(1) Basis step:
Specify one or more elements of S.
(2) Recursive step:
Give one or more rules to construct new elements of S from existing
elements of S.
(3) Exclusion rule:
State that S consists only of the elements that are specified by the basis
step, or generated by successive applications of the recursive step.
Nothing else is in S.
(This step is usually assumed rather than stated explicitly.)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
9

--- PAGE 10 ---
Describing sets by recursion: examples
•
The set N of natural numbers can be defined recursively:
Basis step:
0 ∈N
Recursive step:
If n ∈N then n + 1 ∈N.
•
The set Odd of odd integers can be defined recursively:
Basis step:
813 ∈Odd
Recursive step:
If n ∈Odd then n + 2 ∈Odd and n −2 ∈Odd.
•
The set A = {3k + 1 | k ∈N} can be defined recursively:
Basis step:
1 ∈A
Recursive step:
If x ∈A then x + 3 ∈A.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
10

--- PAGE 11 ---
Subsets
A set B is a subset of a set A, if every element of B is also an element of A.
Notation:
B ⊆A
So, B is a not a subset of A, if there is an element of B that is not an element of A.
Notation:
B̸ ⊆A
.
.
A
B
Venn diagram of B ⊆A
FOR EXAMPLE:
{a, c} ⊆{a, b, c, d}
{0, 1, 5} ⊆N
N ⊆Z
N ⊆N
Z̸ ⊆N
•
We always have, for every set S:
S ⊆S
∅⊆S
•
If
B ⊆A but B̸ = A, then we say that B is a proper subset of A,
and write
B ⊂A .
In other words, if B ⊂A then B is a subset of A, and
there is some element in A that is not in B.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
11

--- PAGE 12 ---
Equality of sets
Two sets are equal if they have the same elements.
We denote the fact that two sets A and B are equal by writing
A = B .
If the sets A and B are not equal, we write
A̸ = B .
FOR EXAMPLE:
{u, g, h} = {h, u, g}
{a, b, c}̸ = {a, c}
{Monday}̸ = ∅
{1, 2} = {1, 1, 1, 2, 2}
{2}̸ = {{2}}
A = B
⇐⇒
A ⊆B
and
B ⊆A
every element in A is also in B
every element in B is also in A
A̸ = B
⇐⇒
A̸ ⊆B
or
B̸ ⊆A
there is some element in A
there is some element in B
that is not in B
that is not in A
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
12

--- PAGE 13 ---
The power set of a set
The set of all subsets of a set S is called the power set of S which we denote by
P(S)
.
So P(S) = {A | A ⊆S}.
FOR EXAMPLE:
•
As for EVERY set S , we always have ∅⊆S and S ⊆S ,
we always have
∅∈P(S)
and S ∈P(S) .
•
P
 {u, v, w}

=

∅, {u}, {v}, {w}, {u, v}, {u, w}, {v, w}, {u, v, w}
	
WATCH OUT!
{∅} /∈P
 {u, v, w}

•
P
 {Joe, Tuesday}

=

∅, {Joe}, {Tuesday}, {Joe, Tuesday}
	
•
P(N) = {X | X ⊆N}.
So, say,
{453, 11, 5} ∈P(N), {81, 2} ∈P(N), ∅∈P(N),
but {3, −1} /∈P(N), {5
2, 23} /∈P(N), {∅} /∈P(N).
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
13

--- PAGE 14 ---
Set operations: union
The union of sets A and B is the set
A ∪B = {x | x ∈A (inclusive) or x ∈B}
.
A ∪B consists of those elements that are either in A, or in B, or in both.
.
.
A
B
Venn diagram of A ∪B
FOR EXAMPLE:
A = {4, 7, 8}
and
B = {10, 4, 9} .
Then
A ∪B = {4, 7, 8, 9, 10} .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
14

--- PAGE 15 ---
Properties of union
•
A ∪∅= A
—
identity law
•
A ∪B = B ∪A
—
commutative law
•
(A ∪B) ∪C = A ∪(B ∪C)
—
associative law
So we can meaningfully write, say, A ∪B ∪C ∪D ∪E
or
n[
i=1
Ai.
•
A ∪A = A
—
idempotent law
•
A ⊆B
iff
A ∪B = B
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
15

--- PAGE 16 ---
Set operations: intersection
The intersection of sets A and B is the set
A ∩B = {x | x ∈A and x ∈B}
.
A ∩B consists of those elements that are both in A and in B.
.
.
A
B
Venn diagram of A ∩B
FOR EXAMPLE:
A = {4, 7, 8}
and
B = {10, 4, 9} .
Then
A ∩B = {4} .
If A ∩B = ∅, then A and B are called disjoint.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
16

--- PAGE 17 ---
Properties of intersection and union
•
A ∩∅= ∅
—
domination law
•
A ∩B = B ∩A
—
commutative law
•
(A ∩B) ∩C = A ∩(B ∩C)
—
associative law
So we can meaningfully write, say, A ∩B ∩C ∩D ∩E
or
n\
i=1
Ai.
•
A ∩A = A
—
idempotent law
•
A ⊆B
iff
A ∩B = A
•
distributive laws:
A ∩(B ∪C) = (A ∩B) ∪(A ∩C)
A ∪(B ∩C) = (A ∪B) ∩(A ∪C)
•
BUT WATCH OUT!
often
A ∩(B ∪C)̸ = (A ∩B) ∪C
So writing A ∩B ∪C might NOT make sense!
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
17

--- PAGE 18 ---
Set operations: difference
The difference of sets A and B is the set
A −B = {x | x ∈A and x /∈B}
.
A −B consists of those elements that are in A but not in B.
A −B is also called the complement of B with respect to A.
.
.
A
B
Venn diagram of A −B
FOR EXAMPLE:
A = {4, 7, 8}
and
B = {10, 4, 9} .
Then
A −B = {7, 8}
and
B −A = {10, 9} .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
18

--- PAGE 19 ---
Set operations: (absolute) complement
In certain contexts we may consider all sets under consideration as being
subsets of some given universal set U
Given a universal set U and A ⊆U, the complement of A (w.r.t. U) is the set
¯A = U −A = {x ∈U | x /∈A}
.
.
.
A
U
Venn diagram of
¯A
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
19

--- PAGE 20 ---
More properties of set operations
•
complementation laws:
A ∪¯A = U
A ∩¯A = ∅
¯A = A
¯U = ∅
¯∅= U
•
De Morgan’s laws:
A ∪B = ¯A ∩¯B
A ∩B = ¯A ∪¯B
•
A −B = A ∩¯B
•
A ⊆B
iff
¯B ⊆¯A
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
20
