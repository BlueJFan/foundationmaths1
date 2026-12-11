--- PAGE 1 ---
DFAs vs. languages
•
So far we discussed how to determine the language of a DFA.
A
;
L(A)
program
;
specification
•
There is the ‘reverse’ task:
Given a language L, design a DFA A such that the language L(A) of A is L.
L
;
A with L(A) = L
specification
;
program
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
188

--- PAGE 2 ---
Designing deterministic finite automata
Task:
Design a DFA A such that L(A) consists of
all the strings of 0 s and 1 s ending with 11.
How? creative task, needs thinking
Slogan: states = memory
(1) Determine what to remember about the input string,
while the head is reading through it, from left to right.
Assign a state to each of the possibilities:
•
state “waiting for 11”
•
state “waiting for 1”
•
state “OK at the moment”
(2) Add the transitions telling how the possibilities rearrange, and select the
initial state and the favourable states.
(3) Test the automaton.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
189

--- PAGE 3 ---
Designing deterministic finite automata (cont.)
It is sufficient to remember three ‘states’ of the string read so far:
•
The string does not end in 1. (Either it is ε or it ends in 0.)
; initial state s (“waiting for 11”)
•
The string is 1 or ends in 01.
;
state q (“waiting for 1”)
•
The string ends in 11.
;
favourable state p (“OK at the moment”)
.
.
> s
q
p
0
1
1
0
0
1
0
1
s
s
q
q
s
p
p
s
p
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
190

--- PAGE 4 ---
Designing deterministic finite automata II
Task:
Design a DFA A such that L(A) consists of all the strings of 2 s and 3 s
whose length is divisible by 3 (that is, either 0, or 3, or 6, or . . . , or 6033, . . . )
(1) Determine what to remember about the input string, while the head is
reading through it, from left to right.
Assign a state to each of the possibilities: q3n, q3n+1, q3n+2.
(2) Add the transitions telling how the possibilities rearrange, and select the
initial state and the favourable states.
(3) Test the automaton.
.
.
> q3n
q3n+1
q3n+2
2
2
2
3
3
3
2
3
q3n
q3n+1
q3n+1
q3n+1
q3n+2
q3n+2
q3n+2
q3n
q3n
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
191

--- PAGE 5 ---
Pattern matching
Task:
Design a DFA A such that L(A) consists of all the strings of a s and b s
that contain
aab
as a substring.
There are four possibilities to remember:
•
‘haven’t seen any symbols of the pattern:’
(initial) state s
•
‘have just seen an a:’ state qa
•
‘have just seen aa:’ state qaa
•
‘have just seen the entire pattern aab:’ (favourable) state qaab
.
.
>
s
qa
qaa
qaab
b
a
b
a
a
b
b
a
a
b
s
qa
s
qa
qaa
s
qaa
qaa
qaab
qaab
qaab
qaab
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
192

--- PAGE 6 ---
DFA as a theoretical model for programming
−unusual (visual), different from conventional programming languages
+ major concepts of imperative programming (e.g. sequences,
branching, loops) can be simulated
+ elegant, simple to use (visual), has a thoroughly developed theory
+ all pattern matching (=first step in WWW search engines) can be described
−limited expressive power (e.g. only constant amount of memory is
available)
What about ‘method-calling’?
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
193

--- PAGE 7 ---
Combining two automata
Task:
Design an automaton
A such that L(A) consists of all the strings of
a s and b s that have either two consecutive a s or two consecutive b s.
•
On lecture slide 184 there is a DFA A3 accepting
all the strings that have two consecutive a s.
This automaton can easily be transformed into an automaton A′
3 that
accepts all the strings that have two consecutive b s.
•
Since we already have the ‘methods’ that solve the problem for
aa s and,
respectively, bb s, an obvious idea would be to design a ‘main program’
that would just ‘call’ the given methods.
A possible solution would be to ‘combine’ the initial states of A3 and A′
3
(see next lecture slide).
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
194

--- PAGE 8 ---
Combining two automata (cont.)
Given:
L(A3) = all the words having two consecutive a s
L(A′
3) = all the words having two consecutive b s
Needed:
automaton A such that L(A) = L(A3) ∪L(A′
3)
.
.
> s
q1
r1
q2
r2
b
a
a
b
a
b
b
a
a
b
a
b
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
195

--- PAGE 9 ---
Nondeterminism
Observe that the state transition diagram on the previous slide no longer
represents a DFA:
•
there is more than one a-arrow leaving state s,
•
there is more than one b-arrow leaving state s.
We say that this automaton is nondeterministic:
Because, say, being in state s and reading a from the input tape,
the device now has a choice: it can choose to move either to state q1
or to state s.
In other words, the next state is not determined
by the previous state and the symbol read.
But then what does it mean that a word is accepted??
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
196

--- PAGE 10 ---
More nondeterminism
Apart from having a choice in certain situations,
there are other permitted features in nondeterministic finite automata (NFA):
•
There can be states and symbols such that no arrow labelled by that symbol
leaves the state in question: reading that symbol in that state the device
gets stuck (say, in the example below, there is no a-arrow leaving s).
•
We also allow the machine to ‘jump’ from a state to another state, without
‘consuming’ any input symbol from the tape (that is, the head does not
move when ‘jump’ happens). The allowed ‘state-jumps’ will be indicated
on the state transition diagrams by arrows labelled by the empty word ε.
.
.
> s
q
r
b
a
ε
b
a
a
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
197

--- PAGE 11 ---
Representing NFAs by transition tables
.
.
> s
q
r
b
a
ε
b
a
a
states: s, q, r
input alphabet: {a, b}
initial state: s
favourable states: s
transition table:
a
b
ε
s
–
r
q
q
s
–
–
r
q, r
q
–
Observe the differences from DFAs:
•
there can be ‘cells’ in the table containing no or more than one states
•
the table has an ε-column (for possible jumps)
An NFA can be regarded as a DFA if all cells in the ε-column are empty, and
in every other column every cell contains a single state.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
198

--- PAGE 12 ---
Acceptance of words by NFAs
In an NFA, there can be more than one computation on an input word.
Some of these may end up in a favourable state, while some others either get
stuck, or may end up in a non-favourable state.
So, what is it supposed to mean that a word is accepted by an NFA ?
A word w is accepted by NFA A if there is a computation of A on input w
that ends up in some favourable state.
•
watch out: there can be many other, ‘bad’ computations on w
•
watch out: ‘getting stuck’ in a favourable state does not mean acceptance
(ends up = all symbols of the input word have been read)
Otherwise, A rejects the input word.
So an NFA can reject an input word w because every computation on w
•
is either ‘stuck’
•
or ends up in a non-favourable state
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
199

--- PAGE 13 ---
Example: how an NFA works
.
.
> s
q
r
b
a
ε
b
a
a
a
b
ε
s
–
r
q
q
s
–
–
r
q, r
q
–
•
Computations on input baba:
(s, baba), (q, baba)
[stuck]
(s, baba), (r, aba), (r, ba), (q, a), (s, ε)
. . .





;
baba is
accepted
•
Computations on input aa:
(s, aa), (q, aa), (s, a), (q, a), (s, ε)
o
;
aa is
accepted
•
Computations on input babba:
(s, babba), (q, babba)
[stuck]
(s, babba), (r, abba), (r, bba), (q, ba)
[stuck]
(s, babba), (r, abba), (q, bba)
[stuck, no more]





;
babba is
rejected
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
200

--- PAGE 14 ---
NFA: another example
0
1
ε
s
s, p
q
p
q
p
–
–
p
–
q
–
.
.
> s
q
p
0
1
0
1
0
ε
•
Computations on input 11:
(s, 11), (q, 1)
[stuck]
(s, 11), (p, 11), (q, 1)
[stuck, no more]

;
11 is
rejected
•
Computations on input 00:
(s, 00), (s, 0), (s, ε)
(s, 00), (s, 0), (s, ε), (p, ε)
(s, 00), (s, 0), (p, ε)
(s, 00), (s, 0), (p, 0)
[stuck]
(s, 00), (p, 0)
[stuck]
(s, 00), (p, 00)
[stuck, no more]

















;
00 is
rejected
•
Computations on input 001:
(s, 001), (s, 01), (s, 1), (q, ε)
. . .

;
001 is
accepted
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
201

--- PAGE 15 ---
NFAs: what the whole fuss is about?
•
Nondeterminism can be viewed as a kind of parallel computation model
wherein several ‘processes’ can be running concurrently (‘threads’).
•
We will see:
Nondeterministic finite automata are much easier to design than
deterministic ones.
•
We will also see:
Whatever can be done by a nondeterministic finite automaton, it can
also be done (though usually in a bit more complicated way) by a
deterministic one. In other words, nondeterminism does not increase
the computational power of finite automata.
•
NFAs are used in hardware (chip) design:
•
Given a task, an NFA is designed.
•
Then this NFA is turned to a DFA doing the same thing.
•
Then the resulting DFA is ‘minimised’.
•
The obtained minimal DFA is hard-wired.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
202

--- PAGE 16 ---
Pattern matching revisited
Task:
Design a finite automaton A such that L(A) consists of all the strings of
a s and b s that contain
aab
as a substring.
.
.
>
b
a
a
a
b
b
a
u
x
y
z
a
b
ε
u
u, x
u
–
x
y
–
–
y
–
z
–
z
z
z
–
•
Given the same task, it is much easier to design an NFA than a DFA for it:
We don’t have to worry about all computations. We just need to ensure that
•
if a word should be accepted,
then there is at least one ‘good’ computation for it
•
if a word should be rejected, then there is no ‘good’ computation for it
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
203

--- PAGE 17 ---
Equivalence of DFAs and NFAs
•
And it really does not matter:
We will now see that every NFA can be turned to a DFA
accepting precisely the same words.
Two automata A and A′ that accept the same language are said to be
equivalent.
For every NFA A , there is a DFA A′ equivalent to A .
Moreover, there is a ‘mechanical method’ (an algorithm) that carries out this
conversion from a nondeterministic automaton to its deterministic equivalent:
; the ‘Subset Construction’
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
204

--- PAGE 18 ---
The Subset Construction: turning NFAs to equivalent DFAs
Task: Given an NFA
.
.
> s
q
r
b
a
ε
b
a
a
turn it to an equivalent DFA (deterministic !)
•
watch out: in a DFA no choice, no ‘getting stuck’, no ε-jumps are allowed
Things to define:
•
new states ?
•
new initial state ?
•
new favourable states ?
•
new transitions (arrows) ?
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
205

--- PAGE 19 ---
Subset construction: the new states
.
.
> s
q
r
b
a
ε
b
a
a
NFA:
•
new states: named after subsets of the original NFA’s states
•
new initial state: the set containing the original NFA’s initial state,
plus all states that are reachable from it by some ε-jumps
•
new favourable states: those subsets that contain at least one of the
original NFA’s favourable states
.
.
 ∅
{s}
{r}
{s, r}
{q}
{s, q}
{q, r}
{s, q, r}
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
206

--- PAGE 20 ---
Subset construction: the new transition function
RECALL: Being in a state and reading an input symbol, the transition function
tells the automaton’s next state.
And the new states are named after subsets of the ‘old’ states now.
General rule:








-
P
?
x
↑
for each symbol x
in the input alphabet
the set of all those states that are reachable
from some state in the set P
• either by an x-arrow,
• or by an x-arrow followed by possibly
one or more ε-jumps
(‘first ε-jump(s) then x-arrow’ – not needed)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
207

--- PAGE 21 ---
Example: computing the new transition function
NFA:
.
.
> s
q
r
b
a
ε
b
a
a
In a DFA every state must have
one a-arrow out
and
one b-arrow out.
We begin with the new initial state, and compute where these two arrows go from it:
Transition table format:
State transition diagram format:
a
b
{s, q}
{s, q}
{r}
.
> {s,q}
{r}
a
b
WHY?
Let’s apply the general rule of the previous lecture slide:
•
from s we cannot reach anything by an a-arrow
•
from q we can reach
s
by an a-arrow
•
from q we can reach
q
by an a-arrow followed by an ε-jump
So altogether, the a-arrow from state {s, q} goes to state {s, q} (itself).
•
from s we can reach
r
by a b-arrow
•
from q we cannot reach anything by a b-arrow
So altogether, the b-arrow from state {s, q} goes to state {r}.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
208

--- PAGE 22 ---
Example: computing the new transition function (cont.)
NFA:
.
.
> s
q
r
b
a
ε
b
a
a
Next, for every obtained new state, we compute where the a-arrow and the
b-arrow goes from it. We do this until there are no newly obtained states.
Transition table format:
State transition diagram format:
a
b
{s, q}
{s, q}
{r}
{r}
{q, r}
{q}
.
.
>
{s,q}
{r}
{q,r}
{q}
a
b
a
b
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
209

--- PAGE 23 ---
Example: computing the new transition function (cont.)
NFA:
.
.
> s
q
r
b
a
ε
b
a
a
Next, for every obtained new state, we compute where the a-arrow and the
b-arrow goes from it. We do this until there are no newly obtained states.
Transition table format:
State transition diagram format:
a
b
{s, q}
{s, q}
{r}
{r}
{q, r}
{q}
{q, r}
{s, q, r}
{q}
{q}
{s, q}
∅
.
.
>
{s,q}
{r}
{q,r}
{q}
∅
{s,q,r}
a
b
a
b
a
b
a
b
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
210

--- PAGE 24 ---
Example: computing the new transition function (last step)
NFA:
.
.
> s
q
r
b
a
ε
b
a
a
Next, for every obtained new state, we compute where the a-arrow and the
b-arrow goes from it. We do this until there are no newly obtained states.
Transition table format:
State transition diagram format:
a
b
{s, q}
{s, q}
{r}
{r}
{q, r}
{q}
{q, r}
{s, q, r}
{q}
{q}
{s, q}
∅
{s, q, r}
{s, q, r}
{q, r}
∅
∅
∅
.
.
 {s,q}
{r}
{q,r}
{q}
∅
{s,q,r}
a
b
a
b
a
b
a
b
a
b
a
b
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
211

--- PAGE 25 ---
Subset construction example: the result
NFA:
.
.
> s
q
r
b
a
ε
b
a
a
DFA:
.
.
 ∅
{r}
{q}
{s, q}
{q, r}
{s, q, r}
a
b
b
b
b
a
a
a
b
a
b
a
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
212

--- PAGE 26 ---
Subset construction example: the result’s transition table
NFA:
.
.
> s
q
r
b
a
ε
b
a
a
a
b
ε
s
–
r
q
q
s
–
–
r
q, r
q
–
DFA:
initial state: {s, q}
favourable states: {s, q}, {s, q, r}
a
b
{s, q}
{s, q}
{r}
{r}
{q, r}
{q}
{q, r}
{s, q, r}
{q}
{q}
{s, q}
∅
{s, q, r}
{s, q, r}
{q, r}
∅
∅
∅
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
213

--- PAGE 27 ---
State minimisation problem
An important field where finite automata are being used is hardware design:
some components of hardware (chips) are based on simulating DFAs.
•
Given a task, an NFA is designed (since it is easier to design than a DFA).
•
Then this NFA is turned to a DFA doing the same thing
(using the subset construction).
However, the number of states of the resulting DFA may increase
significantly:
2number of states of the original NFA
at the worst case
•
Next, the resulting DFA is ‘minimised’, to obtain a DFA that has the minimum
possible number of states for the given task.
(There are various methods for doing this, see recommended literature).
•
Finally, the obtained minimal DFA is hard-wired.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
214
