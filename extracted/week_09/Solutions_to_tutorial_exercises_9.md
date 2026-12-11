--- PAGE 1 ---
4CCS1FC1
2026
Tutorial solutions 9
9.1
(a) It is deterministic.
(b) (s, ba), (f, a), (f, ε); the string is accepted.
(s, aa), (q, a), (f, ε); the string is accepted.
(s, ababab), (q, babab), (s, abab), (q, bab), (s, ab), (q, b), (s, ε); the string is not accepted.
(s, ababa), (q, baba), (s, aba), (q, ba), (s, a), (q, ε); the string is not accepted.
(s, ababb), (q, babb), (s, abb), (q, bb), (s, b), (f, ε); the string is accepted.
(c) The language consists of all the strings of a s and b s that either start with a b, or contain
two consecutive a s, or two consecutive b s.
9.2
There can be many possible solutions. But in any case, the states should represent the
‘states of mind’ of the automaton corresponding to the parities (odd or even) of the numbers
of a s and b s ‘seen so far’. For example, let’s use the following notation: ea = even number of
a s, eb = even number of b s, oa = odd number of a s, ob = odd number of b s. Then there are
4 states: eaeb, eaob, oaeb, and oaob, with eaob being the only favourable state. Remember that
0 is an even number, so the empty word ε contains an even number of a’s and an even number
of b’s. Thus, eaeb is the initial state. Here is the transition table of a possible solution:
a
b
eaeb
oaeb
eaob
eaob
oaob
eaeb
oaeb
eaeb
oaob
oaob
eaob
oaeb
And here is the same DFA by a state transition diagram (see also lecture slide 186):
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
1

--- PAGE 2 ---
4CCS1FC1
2026
Tutorial solutions 9
9.3
In each case, there are several possible solutions. Here are some:
(a) By a state transition diagram:
> s
0
/
1
/ q
0
	
1
I
States: s, q, initial state: s, favourable states: q,
transition table:
0
1
s
q
q
q
q
q
(b) By a state transition diagram:
q
2
	
3
/ r
2
o
3

> s
2
9
3
% p
2
	
3
I
States: p, q, r, s, initial state: s, favourable states: r,
transition table:
2
3
p
p
p
q
q
r
r
q
r
s
q
p
9.4
The solution is:
u
v
p
p
p
q
r
q
r
p
r
s
q
s
2

--- PAGE 3 ---
4CCS1FC1
2026
Tutorial solutions 9
Why? One way of finding the solution is to design a 4-state DFA for the task. The states
should represent the ‘states of mind’ of the automaton corresponding to what the number of
u’s it has ‘seen so far’ (s0 = no u’s so far, s1 = one u so far, s2 = two u’s so far, s3 = three
or more u’s so far):
> s0
u
/
v
	
s1
u
/
v
	
s2
u
/
v
	
s3
v
	
u
I
So s0 must be the initial state s, s1 must be q, and s3 must be the only favourable state p.
Then s2 must be r.
Another way is to do it step by step. We have:
> s
u
/ q
There might be various ways to continue. Say,
• The u-arrow from q must go to r:
– It cannot go to s, otherwise the word uuu would end up in q, and so it wouldn’t
be accepted (as the only favourable state is p);
– it cannot go to q, otherwise the word uuu would end up in q, and so it wouldn’t
be accepted;
– it cannot go to p, otherwise the word uu would end up in p, and so it would be
accepted.
> s
u
/ q
u
/ r
• Then the u-arrow from r must go to p:
– It cannot go to s, otherwise the word uuu would end up in s, and so it wouldn’t
be accepted.
– It cannot go to q, otherwise the word uuu would end up in q, and so it wouldn’t
be accepted.
– It cannot go to r, otherwise the word uuu would end up in r, and so it wouldn’t
be accepted.
> s
u
/ q
u
/ r
u
/ p
3

--- PAGE 4 ---
4CCS1FC1
2026
Tutorial solutions 9
• Then the u-arrow from p must go to p, as the word uuuu should be accepted.
> s
u
/ q
u
/ r
u
/ p
u
I
• Then the v-arrow from s must go to s:
– It cannot go to q, otherwise the word vuu would end up in p, and so it would be
accepted.
– It cannot go to r, otherwise the word vu would end up in p, and so it would be
accepted.
– It cannot go to p, otherwise the word v would end up in p, and so it would be
accepted.
> s
u
/
v

q
u
/ r
u
/ p
u
I
• Then the v-arrow from q must go to q:
– It cannot go to s, otherwise the word uvuu would end up in r, and so it wouldn’t
be accepted.
– It cannot go to r, otherwise the word uvu would end up in p, and so it would be
accepted.
– It cannot go to p, otherwise the word uv would end up in p, and so it would be
accepted.
> s
u
/
v

q
u
/
v
	
r
u
/ p
u
I
• Then the v-arrow from r must go to r:
– It cannot go to s, otherwise the word uuvu would end up in q, and so it wouldn’t
be accepted.
– It cannot go to q, otherwise the word uuvu would end up in r, and so it would be
accepted.
– It cannot go to p, otherwise the word uuv would end up in p, and so it would be
accepted.
> s
u
/
v

q
u
/
v
	
r
u
/
v

p
u
I
4

--- PAGE 5 ---
4CCS1FC1
2026
Tutorial solutions 9
• Finally, the v-arrow from p must go to p, as the word uuuv should be accepted:
> s
u
/
v

q
u
/
v
	
r
u
/
v

p
u
I
v
	
9.5
(a) It is nondeterministic.
(b) States: s, p, q, r, d, h, t, initial state: s, favourable state: d,
transition table:
a
b
ε
s
h
–
p
p
q
r
–
q
–
p, r
–
r
r
d
–
d
–
–
–
h
h, t
–
–
t
–
t
d
(c) abb is accepted. A corresponding computation on input abb is:
(s, abb), (p, abb), (q, bb), (r, b), (d, ε)
Other computations on input abb:
(s, abb), (p, abb), (q, bb), (p, b), (r, ε)
(s, abb), (h, bb) – stuck
abbbb is rejected.
Computations on input abbbb:
(s, abbbb), (p, abbbb), (q, bbbb), (r, bbb), (d, bb) – stuck
(s, abbbb), (p, abbbb), (q, bbbb), (p, bbb), (r, bb), (d, b) – stuck
(s, abbbb), (h, bbbb) – stuck
aabb is accepted. A corresponding computation on input aabb is:
(s, aabb), (h, abb), (t, bb), (t, b), (t, ε), (d, ε)
(After reaching the end of the input word, the automaton may or may not perform
available ε-jumps.)
5

--- PAGE 6 ---
4CCS1FC1
2026
Tutorial solutions 9
Other computations on input aabb:
(s, aabb), (h, abb), (t, bb), (t, b), (t, ε)
(s, aabb), (h, abb), (t, bb), (d, bb) – stuck
(s, aabb), (h, abb), (t, bb), (t, b), (d, b) – stuck
(s, aabb), (h, abb), (h, bb) – stuck
(s, aabb), (p, aabb), (q, abb) – stuck
9.6
There are many possible solutions, here is a deterministic and a nondeterministic one:
> s
a
H
b
/ p
b
/
a
c
q
a
/
b
I
r
b
/
a
w
u
a

b
H
> s
a

b
H
b
/ p
b
/ q
a
/ r
b
/ u
a

b
H
9.7
The equivalent deterministic finite automaton is the following:
> {s, p}
a

b
/ {q}
b
a
/ {p, q}
b
o
a

∅
a
(
b
S
6
