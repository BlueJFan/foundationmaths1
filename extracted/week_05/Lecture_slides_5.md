--- PAGE 1 ---
The Monty Hall 3-door Puzzle
You have a chance to win a large prize in a game show hosted by Monty.
The prize is behind one of 3 closed doors, and the other two doors are losers,
with a goat behind each.
•
You are asked to select (but not to open yet) one of the doors.
•
Then Monty, who knows what is behind each door, does the following:
Whether or not you selected the winning door, he opens one of the other
two doors that he knows for sure is a losing door (selecting random if both
are losing doors).
•
Then he asks you whether you would like to switch doors.
Which strategy should you follow to have a better chance?
•
Should you switch doors?
•
Or stick to your original selection?
•
Or does it not matter?
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
86

--- PAGE 2 ---
Probability theory
An experiment is a procedure that yields one of a given set of possible
outcomes.
The sample space of the experiment is the set of possible outcomes:
S = {s1, s2, . . . , sn}
A probability distribution in the sample space S
is a function p assigning a
number p(si) to each possible outcome si in S (the probability of si )
such the following two conditions hold:
•
0 ≤p(si) ≤1, for every i = 1, 2, . . . , n,
•
p(s1) + p(s2) + · · · + p(sn) = 1.
FOR EXAMPLE:
the uniform distribution on S
p(si) = 1
n,
for every i = 1, 2, . . . , n.
If a fair dice is rolled, then there are six possible equally likely outcomes: 1, 2, 3, 4, 5, 6
So
p(1) = p(2) = p(3) = p(4) = p(5) = p(6) =
1
6
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
87

--- PAGE 3 ---
Probability distribution: two further examples
(1) If a fair coin is flipped, then there are two equally likely outcomes:
H (heads) and T (tails).
So
p(H) = p(T) =
1
2 .
(2) But what probabilities should we assign to these outcomes when
the coin is biased so that heads comes up twice as often as tails?
SOLUTION:
We have p(H) = 2p(T) . Since p(H) + p(T) = 1 should hold,
it follows that 2p(T) + p(T) = 3p(T) = 1 .
So
p(T) =
1
3
and
p(H) =
2
3 .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
88

--- PAGE 4 ---
Events and their probabilities
An event is a subset of the sample space, that is, a set of possible outcomes.
The probability of an event E is the sum of the probabilities
of the outcomes in E.
FOR EXAMPLE:
What is the probability that, when two fair dice are rolled,
the sum of the two numbers on them is 7 ?
By the product rule, there are a total of
6 · 6 = 36 possible outcomes,
each of them equally likely with a probability of
1
36 .
There are 6 ‘successful’ outcomes:
(1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1) .
Therefore, the probability of having 7 as the sum is
1
36 + 1
36 + 1
36 + 1
36 + 1
36 + 1
36 = 6 · 1
36 =
1
6 .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
89

--- PAGE 5 ---
Probability of events: another example
Suppose that a dice is loaded so that 3 appears twice as often as each of the
other numbers, but the other five outcomes are equally likely.
What is the probability that an odd number appears when we roll this dice?
SOLUTION:
We want to find the probability p(E) of the event E = {1, 3, 5} .
We know that
•
p(1) + p(2) + p(3) + p(4) + p(5) + p(6) = 1,
•
p(1) = p(2) = p(4) = p(5) = p(6), and
•
p(3) = 2p(1).
Therefore, p(1) = p(2) = p(4) = p(5) = p(6) =
1
7 and p(3) =
2
7 .
It follows that
p(E) = p(1) + p(3) + p(5) =
4
7 .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
90

--- PAGE 6 ---
Probability of events: yet another example
In a certain kind of lottery, people can win the top prize if they correctly choose
a set of 6 numbers out of the first 59 positive natural numbers.
What is the probability of winning the top prize?
SOLUTION:
The total number of ways to choose 6 numbers out of 59 is
59
6

= 59 · 58 · 57 · 56 · 55 · 54
1 · 2 · 3 · 4 · 5 · 6
= 45 057 474 .
Each of these outcomes is equally likely. The event W of winning the top prize
contains just one of these. Consequently,
p(W) =
1
45 057 474 ≈0.000000022 .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
91

--- PAGE 7 ---
Probability of the complementary event
Let E be an event in a sample space S .
The probability of event ¯E , the complement of E in S,
is the sum of the probabilities of the outcomes not in E:
p( ¯E) = 1 −p(E)
FOR EXAMPLE:
We flip a fair coin 10 times.
What is the probability that heads comes up at least once?
Let E be the event that heads comes up at least once of the 10 flips.
Then ¯E is the event that each of the 10 times tails comes up. So
p(E) = 1 −p( ¯E) = 1 −1
210 = 1 −
1
1024 = 1023
1024 ≈0.999 .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
92

--- PAGE 8 ---
Probability of the union of events
p(E1 ∪E2) = p(E1) + p(E2) −p(E1 ∩E2)
FOR EXAMPLE:
What is the probability that a number randomly selected from
the set X = {n ∈N+ | n ≤100} is divisible by either 2 or 5 or by both (by 10 )?
•
let E1 be the event that the selected number in X is divisible by 2
•
let E2 be the event that the selected number in X is divisible by 5
•
then E1 ∩E2 is the event that it is divisible by both 2 and 5 ,
that is, it is divisible by 10
•
as |X| = 100, |E1| = 50, |E2| = 20, and |E1 ∩E2| = 10, we obtain:
p(E1 ∪E2) =
50
100 + 20
100 −10
100 =
60
100 =
3
5
= 0.6
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
93

--- PAGE 9 ---
Conditional probability
We flip a fair coin 3 times. We already know how to calculate the probability
of the event E that at least 2 heads come up in a row:
The sample space S consists of 23 = 8 outcomes, each with probability
1
8 .
3 of them is in E:
HHT, THH, HHH . So p(E) =
3
8 .
But what if the first flip comes up heads (event F
occurs), and we are asked
about the probability of E , knowing that F has already occurred?
Now the sample space is F : it consists of outcomes HHT, HTH, HTT, HHH
For an outcome in E to occur, it must belong to E ∩F : either HHT or HHH
The conditional probability of E given F is
p(E | F)
=
|E ∩F|
|F|
=
|E∩F|
|S|
|F|
|S|
=
p(E ∩F)
p(F)
IN THE EXAMPLE:
We have p(F) =
4
8 =
1
2 and p(E ∩F) =
2
8 =
1
4 . So p(E | F) =
1
4
1
2
=
1
2 .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
94

--- PAGE 10 ---
Conditional probability: another example
We throw a pair of fair dice. What is the probability that at least one dice is a 3,
given that the sum of the two dice is 5?
SOLUTION:
•
let A be the event that at least one dice is a 3
•
let B the event that the sum of the two dice is 5 , that is, B consists of the
outcomes (1, 4), (2, 3), (3, 2), (4, 1).
•
as the sample space consists of 62 = 36 equally probable outcomes,
p(B) =
4
36 =
1
9
•
the event A ∩B consists of two outcomes: (2, 3) and (3, 2) , and so
p(A ∩B) =
2
36 =
1
18
Therefore,
p(A | B) = p(A ∩B)
p(B)
=
1
18
1
9
= 1
2
Observe that the unconditional probability of A is different:
p(A) =
11
36
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
95

--- PAGE 11 ---
Conditional probability: yet another example
We flip a fair coin 3 times. What is the probability that an odd number of tails
appear, knowing that the first flip comes up tails?
SOLUTION:
•
let X be the event that an odd number of tails appear
•
let Y be the event that the first flip comes up tails
•
as the sample space consists of 23 = 8 equally probable outcomes,
p(Y ) =
4
8 =
1
2
•
the event X ∩Y consists of two outcomes: THH and TTT , and so
p(X ∩Y ) =
2
8 =
1
4
Therefore,
p(X | Y ) = p(X ∩Y )
p(Y )
=
1
4
1
2
= 1
2
Observe that this time the unconditional probability of X is the same:
p(X) =
4
8 =
1
2
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
96

--- PAGE 12 ---
Independence
When two events E and F
are independent, the occurrence of one of the
events gives no information about the probability of the other event:
p(E | F) = p(E)
or equivalently,
p(F | E) = p(F)
Using that p(E | F)
=
p(E∩F)
p(F) , we obtain that E
and F
are independent
events, whenever
p(E ∩F) = p(E) · p(F)
FOR EXAMPLE:
•
Events E and F on lecture slide 94 are not independent.
•
Events A and B on lecture slide 95 are not independent.
•
Events X and Y on lecture slide 96 are independent.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
97

--- PAGE 13 ---
Bayes’ Theorem
This might be a very useful tool when
•
E and F are events from the same sample space S
•
p(E)̸ = 0, p(F)̸ = 0
•
we can easily compute p(E | F)
•
but we want to know p(F | E)
p(F | E) =
p(E | F)p(F)
p(E | F)p(F) + p(E | ¯F)p( ¯F)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
98

--- PAGE 14 ---
Applying Bayes’ Theorem: An example
A frog’s climbing out of a well is affected by the weather. When it rains, he falls
back down the well with a probability of
1
10. In dry weather, he only falls back
down with probability of
1
25. The probability of rain is 1
5.
If we know that the frog fell back, what is the probability that it was a rainy day?
SOLUTION:
Let
F
be the event that the frog fell back, and
R
be the event that it was a rainy day.
We want to find p(R | F) .
•
p(R) = 1
5
p( ¯R) = 1 −1
5 = 4
5
p(R | F) =
p(F | R)p(R)
p(F | R)p(R) + p(F | ¯R)p( ¯R) =
•
p(F | R) =
1
10
p(F | ¯R) =
1
25
1
10 · 1
5
1
10 · 1
5 + 1
25 · 4
5
=
1
50
1
50 +
4
125
=
25
1250
25
1250 +
40
1250
= 5
13


PPPPP
P
R
¯R


PPPPP
P


PPPPP
P
F
¯F
F
¯F
1
5
1
10
4
5
1
25
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
99

--- PAGE 15 ---
Applying Bayes’ Theorem: Example 2
There are two boxes, Box1 and Box2 .
•
Box1 contains 2 green balls and 7 red balls
•
Box2 contains 4 green balls and 3 red balls
Bob is blindfolded, and selects a ball
•
by randomly choosing one of the boxes first,
•
then randomly choosing a ball from it.
If we know that Bob has selected a red ball, what is the probability that
he selected a ball from Box1 ?
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
100

--- PAGE 16 ---
Applying Bayes’ Theorem: Example 2 (cont.)
If we know that Bob has selected a red ball, what is the probability that
he selected a ball from Box1 ?
SOLUTION:
Let
R
be the event that Bob has chosen a red ball, and
F
be the event that Bob has chosen a ball from Box1.
We want to find p(F | R) .
•
p(R | F) = 7
9.
as Box1 contains 2 green balls and 7 red balls
•
¯F : is the event that Bob has chosen a ball from Box2.
Then p(F) = p( ¯F) =
1
2.
•
p(R | ¯F) = 3
7.
as Box2 contains 4 green balls and 3 red balls
Then by Bayes’ Theorem:
p(F | R) =
7
9 · 1
2
7
9 · 1
2 + 3
7 · 1
2
=
7
9
49+27
63
=
7
9
76
63
= 49
76 ≈
0.645
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
101

--- PAGE 17 ---
Applying Bayes’ Theorem: Example 3
Suppose that 1 person in 100 000 has a particular rare disease for which there
is a quite accurate diagnostic test:
•
It is correct 99% of the time when given to someone with the disease.
•
It is correct 99.5% of the time when given to someone who does not have
the disease.
What is the probability that someone who tests positive for the disease actually
has the disease?
SOLUTION:
Let D
be the event that a person has the disease, and T
be
the event that a person tests positive for the disease.
•
p(T | D) = 0.99
•
p( ¯T | ¯D) = 0.995, so p(T | ¯D)
Ex.5.5
=
1 −p( ¯T | ¯D) = 1 −0.995 = 0.005
•
p(D) =
1
100 000 = 0.00001, so p( ¯D) = 1 −0.00001 = 0.99999
•
p(D | T) =
0.99 · 0.00001
0.99 · 0.00001 + 0.005 · 0.99999 ≈0.002
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
102

--- PAGE 18 ---
Bayesian spam filters
A Bayesian spam filter uses information about previously seen e-mail messages
to guess whether an incoming e-mail is spam. It looks for occurrences of
particular words in messages. For a word w , the probability that w appears in
a spam message is estimated by determining
•
the number of times w appears in a message from a large set of messages
known to be spam, and
•
the number of times w appears in a large set of messages that are
known not to be spam.
Unfortunately, spam filters sometimes fail to identify a spam message as spam:
this is called a false negative. And they sometimes identify a message that is
not spam as spam: this is called a false positive.
When testing for spam, it is important to minimise false positives, because
filtering out wanted e-mail is much worse than letting some spam through.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
103

--- PAGE 19 ---
Bayesian spam filters: an example
Suppose we have found that the word “Rolex” occurs in 250 of 2000 messages
known to be spam, and in 5 of 1000 messages known not to be spam.
Estimate the probability that an incoming message containing the word “Rolex”
is spam, assuming that it is equally likely that an incoming message is spam or
not spam. If our threshold for rejecting a message as spam is 0.9 , will we reject
this message?
SOLUTION:
Let S be the event that an incoming message is spam, and R be
the event that the message contains the word “Rolex”. Then:
•
p(R | S) =
250
2000 = 0.125
•
p(R | ¯S) =
5
1000 = 0.005
•
p(S) = p( ¯S) = 0.5
•
p(S | R) =
0.125 · 0.5
0.125 · 0.5 + 0.005 · 0.5 =
0.125
0.13
≈0.962
As 0.962 > 0.9 , we would reject the message as spam.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
104

--- PAGE 20 ---
The 3-door puzzle revisited: conditional probability directly
You selected a door: let’s call it
door1. Then Monty opened another door:
      @
@
@
@
@
@
door1
door2
door3


PPPPP
P
door2
door3
door3
door2
1
3
1
3
1
3
1
2
1
2
1
1
1
3 · 1
2 = 1
6
1
3 · 1
2 = 1
6
1
3 · 1 = 1
3
1
3 · 1 = 1
3
Prize
location:
Monty
opens:
Overall
probability:
What you get if you
stick:
prize
prize
goat
goat
switch:
goat
goat
prize
prize
As
1
3 + 1
3 = 2
3 > 1
3 = 1
6 + 1
6, you’ll have a better chance if you switch
from door1 to the door Monty did not open.
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
105

--- PAGE 21 ---
The 3-door puzzle revisited: using Bayes theorem
•
You selected a door: let’s call it
door1
•
Then Monty opened another door: let’s call it
door2
•
Let’s call the remaining 3rd door door3
Consider the following events:
W1:
door1 is the winning door
W2:
door2 is the winning door
W3:
door3 is the winning door
M2:
Monty opened door2
We are interested in
p(W1 | M2) :
•
if p(W1 | M2) >
1
2 then you should switch from door1 to door3
•
if p(W1 | M2) <
1
2 then you should stick to door1
•
and if p(W1 | M2) =
1
2 then it doesn’t matter
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
106

--- PAGE 22 ---
The 3-door puzzle revisited: using Bayes theorem (cont.)
We want to use Bayes’ theorem to compute p(W1 | M2) :
p(W1 | M2) =
p(M2 | W1) · p(W1)
p(M2 | W1) · p(W1) + p(M2 | W1) · p(W1)
So we need to compute:
•
p(W1)
•
p(W1)
•
p(M2 | W1)
•
p(M2 | W1)
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
107

--- PAGE 23 ---
The 3-door puzzle revisited: using Bayes theorem (cont.)
•
p(W1) = p(W2) = p(W3) =
1
3
These are the 3 different outcomes and they are equally likely.
•
p(W1) = 1 −p(W1) = 1 −1
3 =
2
3
•
p(M2 | W1) =
1
2
If your selected door1 is the winning one, then Monty opens randomly one of the
other two doors.
•
p(M2 | W1) = p(M2 ∩W1)
p(W1)
p(M2 ∩W1) = p
 M2 ∩(W2 ∪W3)

= p
 (M2 ∩W2) ∪(M2 ∩W3)

= p(M2 ∩W3)
p(M2 ∩W3) = p(M2 | W3) · p(W3) = 1 · 1
3 =
1
3
p(M2 | W3) = 1 because if door3 is the winning door and you selected
door1 , then Monty surely opens door2 (as he never opens the winning
door).
;
p(M2 | W1) = p(M2 ∩W1)
p(W1)
=
1
3
2
3
=
1
2
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
108

--- PAGE 24 ---
The 3-door puzzle revisited: the conclusion by Bayes’ theorem
So we have:
p(W1) =
1
3
p(W1) =
2
3
p(M2 | W1) =
1
2
p(M2 | W1) =
1
2
Now we can apply Bayes’ theorem:
p(W1 | M2) =
p(M2 | W1) · p(W1)
p(M2 | W1) · p(W1) + p(M2 | W1) · p(W1)
=
1
2 · 2
3
1
2 · 2
3 + 1
2 · 1
3
=
2
6
3
6
=
2
3
Therefore:
p(W 1 | M2) =
2
3
>
1
2
So you’ll have a better chance if you switch from
door1 to door3 .
4CCS1FC1 – Foundations of Computing I
©A. Kurucz,
King’s College London
109
