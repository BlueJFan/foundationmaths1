--- PAGE 1 ---
4CCS1FC1
2026
Solutions to mock quiz 1
In order to obtain full marks in any multiple choice question, you must select all the correct
choices and only those. Marks will be deducted for incorrect choices. Negative marking
does not carry across questions, that is, the minimum you can obtain in any question is
zero.
Question 1.
Let
X = {a, b, c},
Y =

∅, {b}, b, c
	
,
Z =

b, (a, b)
	
.
Identify all of the sets below that are disjoint from (X × Y ) ∩Z.
[-5 marks] 2

b, c, (a, b)
	
[5 marks] 2X

(b, c), a, b
	
[-5 marks] 2

(b, c), (a, b)
	
[5 marks] 2X

a, b, {b}, c
	
Why?
X × Y =

(a, ∅), (a, {b}), (a, b), (a, c), (b, ∅), (b, {b}), (b, b), (b, c), (c, ∅), (c, {b}), (c, b), (c, c)
	
(X × Y ) ∩Z =

(a, b)
	
This one-element set has no common elements with either

(b, c), a, b
	
or

a, b, {b}, c
	
, but
it does with the other two sets.
1

--- PAGE 2 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Question 2.
Take the following relation R on the set {1, 2, 3, 4}:
R =

(1, 1), (1, 2), (1, 3), (1, 4), (2, 2), (2, 3), (2, 4), (3, 3), (4, 4)
	
.
Select all true statements about R.
[3 marks] 2X
R is reflexive.
[3 marks] 2X
R is antisymmetric.
[-10 marks] 2
R is a linear order.
[4 marks] 2X
R is transitive.
Why?
R is reflexive: (1, 1), (2, 2), (3, 3), (4, 4) are all in R.
R is antisymmetric: There is no a, b ∈{1, 2, 3, 4} such that a̸ = b and both (a, b) and (b, a)
are in R.
R is transitive: For all a, b, c ∈{1, 2, 3, 4}, if both (a, b) ∈R and (b, c) ∈R then (a, c) ∈R
as well.
R is not a linear order: say, neither (3, 4) ∈R nor (4, 3) ∈R.
Question 3.
Take the following Z →Z function:
f(z) =
 −2z,
if z is odd,
2z,
if z is even.
Select all true statements about f.
[-5 marks] 2
f is onto.
[5 marks] 2X
f is one-to-one.
[5 marks] 2X
f is not onto, and its range is the set of all even integers.
[-5 marks] 2
f is not onto, and its range is {x ∈Z | x is divisible by 4}.
Why?
f is not onto, and its range is the set of all even integers: No odd integer is of the form 2z
or −2z for any integer z. On the other hand, for every even integer k there is an integer z
with f(z) = k.
f is one-to-one, that is, for all integers x, y, if x̸ = y then f(x)̸ = f(y) because of the
following: If both x and y are even, then 2x̸ = 2y whenever x̸ = y. If both x and y are
odd, then −2x̸ = −2y whenever x̸ = y. And if one of x and y is even and the other is odd,
then one of f(x) and f(y) is divisible by 4 while the other isn’t.
2

--- PAGE 3 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Question 4.
A password is a string of length nine, each character of which is either a
letter from the set {a, b, c, d} or a digit from the set {1, 2, 3}. How many possible passwords
are there such that the letters and digits in it alternate?
Answer 145152
[10 marks]
Why? There are two cases: either the leftmost character of the password is a letter or it
is a digit. Let us first consider when it is a letter. We can choose this letter in 4 ways.
Every second character in the password should also be a letter. We can choose the letter
for the 3rd character of the password also in 4 ways, for the 5th one also in 4 ways, for
the 7th one also in 4 ways, and for the 9th one also in 4 ways, So altogether, the letters
in the password can be chosen in 4 · 4 · 4 · 4 · 4 = 45 ways. In each such password, we can
choose the digit for the 2nd character in 3 ways, for the 4th one also in 3 ways, for the
6th one also in 3 ways. and for the 8th one also in 3 ways. So altogether, the digits in
the password can be chosen in 3 · 3 · 3 · 3 = 34 ways. Therefore, by the product rule, the
number of ‘alternating’ passwords starting with a letter is 45 · 34 = 1024 · 81 = 82944.
By similar computations, the number of ‘alternating’ passwords starting with a digit is
35 · 44 = 243 · 256 = 62208.
So altogether, by the sum rule, the number of ‘alternating’ passwords is 82944+62208 =
145152.
3

--- PAGE 4 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Question 5.
Bill chooses to cross the Tower Bridge on his way home from work with
probability 1
3. He arrives home by dinner 75% of the time when he chooses to cross the
Tower Bridge, and 40% of the time when he chooses not to cross it.
Select all true statements below.
[-10 marks] 2
The approximate probability that Bill chose to cross the Tower Bridge
if he doesn’t arrive home by dinner is 0.83.
[5 marks] 2X
The approximate probability that Bill chose to cross the Tower Bridge
if he doesn’t arrive home by dinner is 0.17.
[5 marks] 2X
The approximate probability that Bill chose not to cross the Tower
Bridge if he arrives home by dinner is 0.52.
[-10 marks] 2
The approximate probability that Bill chose not to cross the Tower
Bridge if he arrives home by dinner is 0.04.
Why?
Let T be the event that Bill chooses to cross the Tower Bridge on his way home
from work, and D be the event that Bill arrives home by dinner. Then:
• p(D | T) =
75
100 = 0.75, and so p( ¯D | T) = 1 −p(D | T) = 0.25.
• p(D | ¯T) =
40
100 = 0.4, and so p( ¯D | ¯T) = 1 −p(D | ¯T) = 0.6.
• p(T) =
1
3 ≈0.33, and so p( ¯T) =
2
3 ≈0.67.
Now we apply Bayes’ theorem to compute conditional probabilities.
The probability that Bill chose to cross the Tower Bridge if he doesn’t arrive home by
dinner is
p(T | ¯D) =
p( ¯D | T)p(T)
p( ¯D | T)p(T) + p( ¯D | ¯T)p( ¯T) ≈
0.25 · 0.33
0.25 · 0.33 + 0.6 · 0.67 =
0.0825
0.0825 + 0.402 = 0.0825
0.4845 ≈0.17̸ = 0.83
The probability that Bill chose not to cross the Tower Bridge if he arrives home by dinner
is
p( ¯T | D) =
p(D | ¯T)p( ¯T)
p(D | ¯T)p( ¯T) + p(D | T)p(T) ≈
0.4 · 0.67
0.4 · 0.67 + 0.75 · 0.33 =
0.268
0.268 + 0.2475 = 0.268
0.5155 ≈0.52̸ = 0.04
4

--- PAGE 5 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Question 6.
Consider the following graph G with five vertices a, b, c, d, and e:
Select all true statements about G.
[-10 marks] 2
The 4-clique K4 is a subgraph of G.
[3 marks] 2X
There is a Hamiltonian cycle in G.
[-10 marks] 2
There is a vertex of degree 4 in G.
[3 marks] 2X
(c, d, b, e, a) is a Hamiltonian path in G.
[-10 marks] 2
G is not connected.
[4 marks] 2X
There is a cycle of length 7 in G.
Why?
There are no 4 nodes in G that are all pairwise connected by edges.
Say, (a, e, b, c, d, a) is a Hamiltonian cycle in G: a simple cycle passing every vertex exactly
once.
degree(a) = degree(c) = degree(e) = 2, and degree(b) = degree(d) = 3.
(c, d, b, e, a) is a Hamiltonian path in G: a simple path passing every vertex exactly once.
G is connected: there is a path between every pair of distinct vertices.
Say, (b, e, a, d, b, c, d, b) is a cycle of length 7 in G. (It is not simple though: it contains the
edge connecting b and d twice.)
5

--- PAGE 6 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Question 7.
Consider the following rooted tree T:
Select all true statements below about T.
[-10 marks] 2
The postorder traversal of T is
q, r, s, j, k, e, l, m, f, g, b, c, n, h, o, p, i, d, a.
[5 marks] 2X
The postorder traversal of T is
q, r, s, j, k, e, f, l, m, g, b, c, n, h, o, p, i, d, a.
[-10 marks] 2
The inorder traversal of T is
q, j, r, s, e, k, b, f, l, g, m, c, a, n, h, d, o, i, p.
[5 marks] 2X
The preorder traversal of T is
a, b, e, j, q, r, s, k, f, g, l, m, c, d, h, n, i, o, p.
Why? The inorder traversal of T is
q, j, r, s, e, k, b, f, l, g, m, a, c, n, h, d, o, i, p.
6

--- PAGE 7 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Question 8.
Consider the following DFA A: It has five states, s, p, q, r and t, its initial
state is s, its favourable states are s, p, r, t, and its transition function is described by the
table
0
1
s
p
r
p
q
r
q
q
r
r
t
r
t
q
r
Select all regular expressions below that represent the language of A.
[5 marks] 2X
ε ∪0 ∪1 ∪(0 ∪1)∗(11 ∪01 ∪10)
[5 marks] 2X
(0 ∪1)∗01 ∪(0 ∪1)∗10 ∪(0 ∪1)∗11 ∪1 ∪0 ∪ε
[-5 marks] 2
(0 ∪1)∗(10 ∪01 ∪11)
[-5 marks] 2
ε ∪0 ∪1 ∪(01)∗(11 ∪01 ∪10)
Why? Here is a state transition diagram of A:
A :
> s
0
/
1

p
0
/
1

q
0

1
r
1
(
0

t
1
O
0
G
The language L(A) of A is ”all strings of 0 s and 1 s that do not end with 00”.
So, say, 0 is in L(A), but it does not follow the pattern (0 ∪1)∗(10 ∪01 ∪11).
Say, 111 is in L(A), but it does not follow the pattern ε ∪0 ∪1 ∪(01)∗(11 ∪01 ∪10).
7

--- PAGE 8 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Question 9.
Transform, using the subset construction, the following nondeterministic
finite automaton into an equivalent deterministic finite automaton.
> s
a
/
ε

b

p
b
o
b

a

q
b
/ r
ε
O
Identify the result from the following options:
[10 marks] 2X
None of the other three options.
[-5 marks] 2
> {s, q}
b
/
a

{s, p, q, r}
b

a

{s, p, q}
a
(
b
6
{p}
a
/
b
6
{p, r}
b
h
a
N
[-5 marks] 2
> {s}
a
'
b

{p, r}
a

b

{p}
b
'
a
7
{s, q}
b
/
a
7
{p, q}
a
O
b
N
8

--- PAGE 9 ---
4CCS1FC1
2026
Solutions to mock quiz 1
[-5 marks] 2
> {s, q}
a
/
b

{p}
b
v
a

{s, p, q, r}
a
/
b
N
{p, r}
b
o
a
N
Why? The result is:
> {s, q}
b
/
a

{s, p, q, r}
b

a

{s, p, q}
a
(
b
6
{p}
a
/
b
6
{p, r}
b
h
a
N
9

--- PAGE 10 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Question 10.
Consider a DFA A with four states p, q, r, s such that its initial state is
s and its only favourable state is p. Fill in the missing entries in the following transition
table of A such that the language L(A) of A consists of all words over the alphabet {a, b}
that contain an even number of a’s and an odd number of b’s:
a
b
p
q
r
s
q
Answer:
a
b
p
r [2 marks]
s [2 marks]
q
s [1 mark]
r [1 mark]
r
p [2 marks]
q [1 mark]
s
q
p [1 mark]
Why?
One way of finding the solution is to design a 4-state DFA for the task. The states
should represent the ‘states of mind’ of the automaton corresponding to the parities of the
numbers of a s and b s ‘seen so far’ (ea = even number of a s, eb = even number of b s, oa =
odd number of a s, ob = odd number of b s):
> eaeb
b
/
a

eaob
a

b
o
oaeb
b
/
a
O
oaob
a
O
b
o
Remember, 0 is an even number, so ε contains an even number of a’s and an even number
of b’s. So eaeb must be s and eaob must be p, then oaeb must be q, and so oaob must be r.
(See also lecture slide 186, and 9.2 in Tutorial exercises 9.)
10

--- PAGE 11 ---
4CCS1FC1
2026
Solutions to mock quiz 1
Another way is to do it step by step. There might be various ways. Say,
– the b-arrow from s: must go to p, as the word b should be accepted
> s
b
/
a

p
q
r
– then the a-arrow from p: can’t go to s, as the word bab shouldn’t be accepted; can’t
go to p, as the word ba shouldn’t be accepted; can’t go to q, as the DFA should be
able to distinguish between a and ba (as aa should be rejected, while baa should be
accepted), so it must go to r
> s
b
/
a

p
a

q
r
– then the a-arrow from r: must go to p, as the word baa should be accepted
> s
b
/
a

p
a

q
r
a
O
– then the b-arrow from p: can’t go to p, as the word bb shouldn’t be accepted; can’t
go to q, as the DFA should be able to distinguish between a and bb (as ab should be
rejected, while bbb should be accepted), can’t go to r, as bba shouldn’t be accepted;
so it must go to s
> s
b
/
a

p
a

b
o
q
r
a
O
11

--- PAGE 12 ---
4CCS1FC1
2026
Solutions to mock quiz 1
– then the a-arrow from q: can’t go to p, as the word aa shouldn’t be accepted; can’t
go to q, as the DFA should be able to distinguish between a and aa (as ab should be
rejected, while aab should be accepted), can’t go to r, as the word aaa shouldn’t be
accepted; so it must go to s
> s
b
/
a

p
a

b
o
q
a
O
r
a
O
– then the b-arrow from q: can’t go to s, as the word abb shouldn’t be accepted; can’t go
to p, as the word ab shouldn’t be accepted; can’t go to q, as the word abab shouldn’t
be accepted; so it must go to r
> s
b
/
a

p
a

b
o
q
a
O
b
/ r
a
O
– finally, the b-arrow from r: can’t go to s, as the word babb shouldn’t be accepted;
can’t go to p, as the word bab shouldn’t be accepted; can’t go to r, as the word baba
shouldn’t be accepted; so it must go to q
> s
b
/
a

p
a

b
o
q
b
/
a
O
r
a
O
b
o
12
