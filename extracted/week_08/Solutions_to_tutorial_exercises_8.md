--- PAGE 1 ---
4CCS1FC1
2026
Tutorial solutions 8
8.1
(a) |dooGyreV | = 8
(b) |ysaEooTsIsihT| = 13
8.2
ε, a, b, aa, bb, ab, ba, aab, bab, . . .
8.3
(a) ε, 01, 0011, 000111, 00001111, 0000011111
(b) ε, 00, 11, 0000, 1111, 0101, 1010
(c) ε, 12, 03, 0123, 0033, 1122
8.4
(a) In: aaa, bbb; Not in, e.g.: ε, ababab, aaaa
(b) The only word in the language is ε (otherwise |ww| < |www| so they cannot be equal).
(c) Every word over S is in the language: Regardless of the form of w, we can always find
words u and v such that uvw = wvu holds. Namely, u = ε and v = ε is always a good
choice, since εεw = wεε = w for every word w.
8.5
Yes, the empty set ∅and {ε} are both languages over S (whatever alphabet S is), since
∅and {ε} are both sets of words over (any alphabet) S.
8.6
(a) States: s, q, r, p, t, input alphabet: {a, b}, initial state: s, favourable states: s, q, r, p,
and the transition table is as follows:
a
b
s
q
t
q
q
r
r
p
r
p
p
t
t
t
t
(b) (s, aaabba), (q, aabba), (q, abba), (q, bba), (r, ba), (r, a), (p, ε); the string is accepted.
(s, aabaab), (q, abaab), (q, baab), (r, aab), (p, ab), (p, b), (t, ε); the string is not accepted.
(s, aabbaab), (q, abbaab), (q, bbaab), (r, baab), (r, aab), (p, ab), (p, b), (t, ε); the string is
not accepted.
1

--- PAGE 2 ---
4CCS1FC1
2026
Tutorial solutions 8
(c) The language of this automaton consists of the empty string ε and all the strings of the
form “a nonempty string of a s followed by a (possibly empty) string of b s followed by
a (possibly empty) string of a s”.
The same language a bit more formally: {ε} ∪{anbmak | n ∈N+, m ∈N, k ∈N}.
8.7
(a)
A :
> s
b

a
/ q
a
/
b
o
r
a

b
o
(b) (s, aababa), (q, ababa), (r, baba), (q, aba), (r, ba), (q, a), (r, ε); the string is accepted.
(s, bbaababaaa), (s, baababaaa), (s, aababaaa), (q, ababaaa), (r, babaaa), (q, abaaa),
(r, baaa), (q, aaa), (r, aa), (r, a), (r, ε); the string is accepted.
No, it is not true, e.g. aba is not accepted.
(c) (s, aabaab), (q, abaab), (r, baab), (q, aab), (r, ab), (r, b), (q, ε); the string is not accepted.
(s, bbaababb), (s, baababb), (s, aababb), (q, ababb), (r, babb), (q, abb), (r, bb), (q, b), (s, ε);
the string is not accepted.
(d) There can be many possible correct ways to describe L(A), here is one:
L(A) = {waa(ba)n | w is any word of a s and b s, and n ∈N}.
In other words, L(A) consists of all the strings of the following form: “take any word
of a s and b s which is followed by aa, then by any (possibly zero) number of repetitions
of ba”.
(e) There can be be many possible correct proofs, depending of course on the description
given in (d). But even for the same description, proofs might differ. In any case, we
need to prove two things: (1) Every word fitting the description is accepted by A. (2)
Every word that is accepted by A fits the description.
Here are some proofs for (1) and (2) in case of the particular description given in (d)
above:
Proof of (1): If a word fits the description then it is of the form waa(ba)n for some word
w and natural number n. After processing the symbols in w, A can be in any of its
three states. But no matter in which state A is after w, after the following aa it surely
be in state r. And being in state r, no matter how many repetitions of ba follow, the
computation ends up in r.
2

--- PAGE 3 ---
4CCS1FC1
2026
Tutorial solutions 8
Proof of (2): If a word is accepted by A, then the computation on the word must end
up in state r. To end up in state r, there must be at least one aa pattern in the word
somewhere (otherwise the computation can only loop between states s and q). Then
consider the last time the pattern aa occurs in the accepted word, and let w be the bit
before this last aa. When the word has been processed up till the end of this last aa
occurrence, the computation must be in state r. Then there are two cases: If our word
ends here, that’s good, this gives us n = 0. If not, then (i) this last occurrence of aa can
only be followed by a b –being the last aa–, and then after this b we can only have an
a (as if we had a double b then we were in state s and we again needed an aa at some
point to reach r, contradicting that we are at the last aa). On the other hand, clearly
(ii) every accepted word must end with an a. Therefore, (i) and (ii) force the next two
letters to be ba. Now there are two cases: If our word ends after this ba, that’s good,
this gives us n = 1. If not, then we continue again, like in (i) and (ii), and so on: our
word can only have ba repeated some times after the last aa, so we always find an n
such that the accepted word fits the description.
3
