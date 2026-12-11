--- PAGE 1 ---
4CCS1FC1
2026
Tutorial exercises 9
9.1
Consider the following finite automaton:
> s
a
/
b
&
q
b
o
a
x
f
a
1
b
e
(a) Is the automaton deterministic or nondeterministic?
(b) Give the computation(s) of the automaton on the input strings ba, aa, ababab, ababa,
and ababb, and determine whether each string is accepted.
(c) Describe the language accepted by the automaton.
9.2
Design a DFA A such that L(A) consists of all the strings of a s and b s that contain an
even number of a’s and an odd number of b’s. Describe A by a state transition diagram, and
also with the help of a transition table.
9.3
For each of the following languages, design a deterministic finite automaton accepting
it. Describe each of the automata by a state transition diagram, and also with the help of a
transition table.
(a) all strings over {0, 1} except the empty string ε
(b) all strings over {2, 3} that begin with a 2 and end with a 3
9.4
Consider a DFA A with four states p, q, r, s such that its initial state is s and its only
favourable state is p. Fill in the missing entries in the following transition table of A such
that the language L(A) of A consists of all words over the alphabet {u, v} that contain at
least three u s:
u
v
p
q
r
s
q
Turn over
1

--- PAGE 2 ---
4CCS1FC1
2026
Tutorial exercises 9
9.5
Consider the following finite automaton:
p
a
/
b
&
q
b
o
b
x
> s
ε
8
a
&
r
b
/
a
H
d
h
a
/
a
J
t
ε
8
b
I
(a) Is the automaton deterministic or nondeterministic?
(b) Describe the automaton with the help of a transition table.
(c) For each of the following words, give all computations of the automaton on the word as
input, and determine whether the word is accepted: abb, abbbb, aabb.
9.6
Design a (deterministic or nondeterministic) finite automaton A such that L(A) consists
of all the strings of a s and b s that contain bbab as a substring.
9.7
Transform, using the subset construction, the following nondeterministic finite automa-
ton into an equivalent deterministic finite automaton:
> s
ε
/
a
/
b
&
a

p
b
x
q
a
8
a
I
2
