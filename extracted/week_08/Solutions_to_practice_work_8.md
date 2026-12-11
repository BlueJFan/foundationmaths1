--- PAGE 1 ---
4CCS1FC1
2026
Practice work solutions 8
8.1
Any automaton whose initial state is a favourable state accepts the word ε.
For example, the following automaton is such that its language is {ε} (that is, the only
word it accepts is ε):
> s
0
/
1
/ q
0
	
1
I
8.2
(a) States: s, p, q, r, input alphabet: {0, 1}, initial state: s, favourable states: r, and the
transition table is as follows:
0
1
s
p
q
p
p
p
q
q
r
r
r
q
(b) (s, 01101), (p, 1101), (p, 101), (p, 01), (p, 1), (p, ε), not accepted.
(s, 1010101), (q, 010101), (q, 10101), (r, 0101), (r, 101), (q, 01), (q, 1), (r, ε), accepted.
(s, 1100111), (q, 100111), (r, 00111), (r, 0111), (r, 111), (q, 11), (r, 1), (q, ε), not accepted.
(c) The language consists of all strings of 0 s and 1 s that start with a 1, followed by any
word containing an odd number of 1 s.
8.3
The language of A consists of all non-empty strings of a s and b s in which the number
of b s is divisible by 3.
