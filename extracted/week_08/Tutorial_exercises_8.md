--- PAGE 1 ---
4CCS1FC1
2026
Tutorial exercises 8
8.1
For each of the strings w below, compute |w|:
(a) dooGyreV
(b) ysaEooTsIsihT
8.2
Let S = {a, b}. List some words of the language {w | w is a word over the alphabet S}.
8.3
For each language given below, list at least six of its shortest strings.
(a) {0i1i | i ∈N}.
(b)

xx | x is a word over the alphabet {0, 1}
	
.
(c) {0i1j2j3i | i, j ∈N}.
8.4
Let S = {a, b} and let X = {w | w is a word over the alphabet S}. For each language
given below, list (if you can) two words which are in the language, and two words which are
not in. (In either case, if there are no two such words, then explain why not.)
(a) {w ∈X | there is some x ∈S such that w = xxx}
(b) {w ∈X | ww = www}
(c) {w ∈X | there are some u, v ∈X such that uvw = wvu}
8.5
Is the empty set ∅a language? Is {ε} a language? Explain your answers.
8.6
Consider the following DFA:
q
b
/
a
	
r
a
%
b

> s
a
9
b
*
p
b
t
a
	
t
a
L
b
R
(a) Give a description of the automaton using a transition table.
(b) For each of the following three input strings, find the computation of the automaton on
the string, and determine if the string is accepted: aaabba, aabaab, aabbaab.
(c) Describe the language of the automaton.
Turn over
1

--- PAGE 2 ---
4CCS1FC1
2026
Tutorial exercises 8
8.7
Consider a DFA A having three states s, q, r with s being its initial state, r its only
favourable state, having input alphabet {a, b}, and having the following transition table:
a
b
s
q
s
q
r
s
r
r
q
(a) Describe A with a state transition diagram.
(b) Find the computations of A on the input strings aababa and bbaababaaa and determine
if the strings are accepted. Is it true that A accepts all strings of length ≥2 ending
with an a?
(c) For each of the following two input strings, find the computation of the automaton on
the string, and determine if the string is accepted: aabaab, bbaababb.
(d) [tricky, not exam material]
Describe L(A).
(e) [even trickier, not exam material]
Prove that the description you gave in (d) indeed describes L(A).
2
