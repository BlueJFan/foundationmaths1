from weekly import *
init(5,'Discrete probability','experiment, outcome, sample space, event|probability distributions|add up the probabilities of different outcomes in the event|probability of the complementary event|uniform distribution and counting|conditional probability|independence of events|Bayes’ theorem','Build a distribution.|Compute probabilities by counting or adding weights.|Condition, test independence and reverse conditional probabilities.')
from weekly import acts,cs
C=lesson_card
C('dist',[87,88,90],'Outcomes and distributions','An experiment yields one outcome from its sample space S. A probability distribution assigns each outcome a number between 0 and 1, with total 1. An event is a subset of S.','For n equally likely outcomes, p(s)=1/n.','Relative weights must be divided by their total.','Normalise all weights before adding event probabilities.','1 2 3','A coin can give heads twice the weight of tails.|One part for tails requires two for heads.|Three parts in total give p(H)=2/3.')
C('event',[89,91],'Counting events','Add the probabilities of the distinct outcomes in E. Only for a uniform distribution may we divide the number of outcomes in E by the number in S.','E ⊆ S. Under uniformity, p(E)=|E|/|S|.','A sum of two dice is less detailed than an ordered outcome.','List equally likely outcomes before counting successes.','36 6 1/6','Two fair dice have 36 ordered outcomes.|Six pairs sum to 7.|Each contributes 1/36 so the event has probability 1/6.')
C('union',[92,93],'Complements and unions','The complement contains exactly the outcomes outside E. In a union count the overlap once.','p(Ē)=1−p(E). p(E ∪ F)=p(E)+p(F)−p(E ∩ F).','At least one fails only when none occur.','Subtract the overlap. For at least one, subtract none from one.','8 1 7','Try three independent fair flips.|Only TTT has no heads.|The other seven outcomes give at least one head.')
C('cond',[94,95,96],'Conditional probability','Given F with p(F) ≠ 0, restrict attention to F and rescale its probability to one.','p(E ∣ F)=p(E ∩ F)/p(F).','The event after the bar sets the denominator.','Keep F, then find the share also in E.','8 4 2','Start with three fair flips.|Given first heads, only four strings remain.|Consecutive heads occur in HHT and HHH. Thus 2/4 qualify.')
C('ind',[97],'Independence','Two events are independent exactly when their intersection probability is the product of their probabilities. Where defined, conditioning on one leaves the other unchanged.','p(E ∩ F)=p(E)p(F).','Disjoint events of positive probability are dependent.','Compare the actual intersection to the product.','4 2 1','Consider two independent fair flips.|Two of the four outcomes start with H.|One also ends H. Its mass 1/4 equals 1/2 × 1/2.')
tree=fig('S R D F F',[(0,1,'1/5'),(0,2,'4/5'),(1,3,'1/10'),(2,4,'1/25')],True,[(0,90),(175,0),(175,180),(360,0),(360,180)])
C('bayes',[98,99,100,101,102],'Bayes’ theorem','For evidence E of positive probability, divide the joint probability of F and E by the sum over the two possible causes F and its complement. Use defined conditionals.','p(F ∣ E) = p(E ∣ F)p(F) / [p(E ∣ F)p(F) + p(E ∣ Fᶜ)p(Fᶜ)].','A positive test rate given a condition differs from the reverse probability.','Multiply along each branch, then divide by total evidence.','','A frog can fall in rain or dry weather. Only fall branches are shown.|2~Rain R has prior 1/5 and dry weather D has 4/5.|4~Rain and a fall give 1/50. Dry and a fall give 4/125. Among falls, rain has share 5/13.',figure=tree,minutes=7)
C('spam',[103,104],'Bayesian spam filters','Estimate word frequencies within spam and legitimate mail separately. Multiply by the given priors before normalising. A false positive rejects wanted mail. A false negative misses spam.','For equal priors use a/(a+b), where a,b are within-class word rates.','Training set sizes need not be the stated class priors.','Weight each word rate by its prior and compare the posterior to the threshold.','125 130 S','The word Rolex occurs in 250 of 2000 spam messages.|Per thousand, 125 spam and 5 legitimate messages contain it.|With equal priors, spam S has probability 125/130 = 25/26, above 0.9.')
C('doors',[86,105,106,107,108,109],'Monty Hall','The host knows the prize location and always opens a different losing door, choosing randomly if both are available. Switching wins exactly when the initial choice loses.','p(switch wins)=2/3.','The host’s choice depends on the prize.','Account for the host’s knowledge.','3 1 2','Three locations are equally likely.|Staying wins in just one location.|In the other two cases switching wins.',scope='not-exam')
previous('class',3,'class',[53,55,62],'Check distinct outputs and coverage before claiming a bijection.')
previous('comp',3,'comp',[58,59],'Apply the rightmost function first.')
previous('prod',4,'prod',[69,70],'Multiply successive choice counts.')
previous('box',4,'box',[73,74],'Use a box for each possible remainder class.')
def N(id,c,p,v,opts,why,level=1,**kw):
    calcq(id,c,p,F(v),opts,why,level,trap=kw.pop('trap',why.split('|')[0]),**kw)
Q=offer
N('T5.1','event','What is the chance that a uniformly drawn card from a standard deck is an ace?','1/13','1/13|1/52|1/4|4/13|1/12','Four of the 52 cards are aces.|Reduce 4/52 to 1/13.',0)
for i,(p,v,opts,why) in enumerate([
 ('red on one spin','9/19','9/19|18/38|1/2|1/38|18/37','Keep the two neutral slots in the total.|18 of 38 are red, giving 9/19.'),
 ('black twice in succession','81/361','81/361|(18/38)^2|1/4|9/19|18/19','Both independent spins must be black.|Multiply 9/19 by itself to get 81/361.'),
 ('0 or 00','1/19','1/19|1/38|2/36|1/2|18/19','Zero and double zero are separate results.|Two of 38 slots give 1/19.'),
 ('neither 0 nor 00 in five spins','1889568/2476099','(18/19)^5|1889568/2476099|1−(18/19)^5|18/19|(1/19)^5','There are 36 allowed slots per spin.|Multiply five factors of 36/38 to get (18/19)^5.'),
 ('1 through 6 inclusive then outside that range','48/361','48/361|96/361|9/361|16/19|3/19','Respect the specified order.|Multiply 6/38 by 32/38 to get 48/361.')]):
    N('T5.2'+'abcde'[i],'event','Find the probability of '+p+'.',v,opts,why,0 if i in (0,2) else 1,g='Californian roulette. 38 equal slots, 18 red, 18 black, 0 and 00. Independent spins.',nums=[89,97] if i in (1,3,4) else [89])
g='Faces 2 and 4 each have triple the weight of each of the other four equally likely faces.'
Q('T5.3a','dist','Select the six probabilities in face order, in tenths.','1,3,1,3,1,1|1,2,1,2,2,2|3,1,3,1,1,1|1,3,1,1,1,3|1,1,1,1,3,3','0','All ten parts are correctly placed.|2 has only double the weight of 1.|Overweights 1 and 3.|Overweights 6 instead of 4.|Overweights 5 and 6.','Assign one unit to each ordinary face.|Four ordinary units plus two triples make ten. Divide each weight by ten.',g=g,nums=[90])
N('T5.3b','dist','Find p(even).','7/10','7/10|1/2|3/5|3/10|4/5','The even faces have weights 3,3,1.|Divide their sum by the total 10.',g=g,nums=[90])
N('T5.4','cond','For two children with BB,BG,GB,GG equally likely, find p(BB ∣ at least one boy).','1/3','1/3|1/2|1/4|2/3|3/4','Remove only GG from the four outcomes.|One of three remaining outcomes is BB.',nums=[94])
Q('T5.5','cond','Given p(F)≠0, which identities establish p(E ∣ F)+p(Ē ∣ F)=1?','(E ∩ F) ∪ (Ē ∩ F)=F|(E ∩ F) ∩ (Ē ∩ F)=∅|p(Ē ∣ F)=1−p(E ∣ F)|p(E ∣ F)=p(E) always|p(E ∩ F)=p(F) always','012','Distribute F over the union.|No outcome satisfies both.|Divide the two disjoint pieces by p(F).|Take E=F with probability 1/2.|Take E empty.','Split F into the disjoint parts inside and outside E.|Add their probabilities and divide by p(F). This gives 1, so subtract p(E ∣ F).',2,nums=[93,94],proof=True)
for i,(e1,e2,key,inter) in enumerate([('first T','second H','024','THT, THH'),('first T','exactly two consecutive heads, excluding HHH','03','THH'),('second T','exactly two consecutive heads, excluding HHH','15','no outcomes')]):
    Q('T5.6'+'abc'[i],'ind','For E₁ = '+e1+' and E₂ = '+e2+', which claims hold?','Independent|Dependent|p(both)=1/4|p(both)=1/8|p(E₂)=1/2|p(both)=0',key,['Compare the intersection with '+['1/4','1/8','1/8'][i]+'.','Dependence requires unequal values. They '+('differ.' if i==2 else 'agree.'),'This needs two common outcomes. There are '+str(2-i)+'.','This needs one common outcome. There are '+str(2-i)+'.','E₂ has '+('four' if i==0 else 'two')+' outcomes.','The intersection contains '+inter+'.'],'Among eight equiprobable strings, the intersection contains '+inter+'.|The product is '+['1/4','1/8','1/8'][i]+', which '+('differs from zero.' if i==2 else 'matches the intersection probability.'),g='Three fair independent flips')
N('T5.7a','event','Two people are sampled successively with independent uniform birth months. Find p(same month).','1/12','1/12|12/144|11/12|1/144|2/12','There are 144 ordered month pairs.|Twelve matching pairs give 1/12.')
N('T5.7b','union','Four people are sampled successively with independent uniform birth months. Find p(at least two share a month).','41/96','41/96|1−(12×11×10×9)/12^4|55/96|1/12|1/2','Count ordered lists without repetition.|Subtract 12 × 11 × 10 × 9 / 12^4 = 55/96 from 1 to obtain 41/96.',2,nums=[92,77,81])
for i,(goal,v,opts) in enumerate([
 ('infected given positive','784/1060','784/1060|196/265|98/100|8/100|276/1060'),
 ('uninfected given positive','276/1060','276/1060|3/100|92/100|784/1060|97/100'),
 ('infected given negative','16/8940','16/8940|4/2235|2/100|8/100|16/10000'),
 ('uninfected given negative','8924/8940','8924/8940|97/100|92/100|16/8940|98/100')]):
    N('T5.8'+'abcd'[i],'bayes','Find the exact probability of being '+goal+'.',v,opts,'Scale the hypothetical clinic to 10000 patients. Of 800 infected, 784 test positive. Of 9200 others, 276 test positive.|Use only the '+('1060 positives' if i<2 else '8940 negatives')+' for the denominator, giving '+v+'.',2,g='HIV exercise. 8% infected. Positive rates are 98% if infected and 3% otherwise.',nums=[98,102],trap='Use only patients with the stipulated test result.')
N('P5.1','bayes','8% of racers use steroids. Positive rates are 96% for users and 9% for others. Find p(user ∣ positive).','64/133','64/133|768/1596|96/100|8/100|9/100','Per 10000 racers expect 768 true and 828 false positives.|Divide 768 by their total 1596 to obtain 64/133, about 0.48.',2,nums=[98,102])
Q('P5.2','dist','Select all true statements.','X and Y are independent.|p(Y)=1/2|p(Y ∣ X)=1/3|p(X)=1/4|p(X ∩ Y)=1/4','23','Conditioning changes 3/4 to 1/3.|Y has weight 9 of 12.|Only 2 qualifies among three equal even faces.|Three units out of twelve are even.|Only 2 is shared, with mass 1/12.','Use face weights 4,1,4,1,1,1 with total 12.|X has weight 3 and Y has 9. The intersection has weight 1 so the conditional is 1/3.',g='Faces 1 and 3 each have four times the weight of each of the four remaining equally likely faces. X means even. Y means 1, 2 or 3.',nums=[90,94,97])
Q('S1a','class','Which properties hold for f(n)=n−1 from ℤ to ℤ?','Injective|Onto|Inverse adds 1|Misses 0|Range ℕ','012','Subtraction preserves distinctness.|k comes from k+1.|Adding 1 undoes subtraction.|1 maps to 0.|0 maps to −1.','Solve y=n−1 for n.|Every integer y gives the unique preimage y+1.',nums=[53,55])
Q('S1b','class','For f(n)=n²+1 from ℤ to ℤ, which statements hold?','Injective|Onto|Range {n²+1 ∣ n ∈ ℤ}|f(−2)=f(2)|Range ℕ⁺','23','Opposite inputs collide.|0 is missed.|These are exactly the outputs.|Both equal 5.|3 is positive but absent.','Opposite integers have equal squares.|The range is one above each square, excluding zero and also 3.',nums=[53])
g='On ℕ, f(n)=2^n. g(n)=5n if n>10 and 6n otherwise.'
Q('S2a','comp','Find (f ∘ f)(n).','4n|2^(2n)|2^(2^n)|2^(n+1)|2^n+2','2','At zero this gives 0.|At zero this gives 1.|The whole inner power becomes the exponent.|At two this gives 8 instead of 16.|At zero this gives 3.','Evaluate f(n)=2^n first.|Insert the entire result as the exponent of 2.',g=g)
Q('S2b','comp','Find f ∘ g. Give the n≤10 rule first, then n>10.','2^(6n), 2^(5n)|2^(5n), 2^(6n)|6×2^n, 5×2^n|12n, 10n|6^n, 5^n','0','Apply f to both outputs.|Cases reversed.|Multipliers sit outside the power.|f is exponential.|The base must remain 2.','Use g at n, so the threshold remains 10.|Raise 2 to 6n or 5n accordingly.',g=g)
Q('S2c','comp','Choose all valid branches of g ∘ f.','n≤3 → 6×2^n|n≥4 → 5×2^n|n≤10 → 6×2^n|n≥3 → 5×2^n|n≤3 → 2^(6n)','01','Up to 8 the factor is 6.|From 16 the factor is 5.|4 already crosses the threshold.|At 3 the input to g is 8.|At 0 this gives 1 instead of 6.','Solve 2^n≤10 to get n≤3.|Switch from factor 6 to 5 at n=4.',2,g=g)
Q('S2d','comp','Select all valid branches of g ∘ g.','n>10 → 25n|2≤n≤10 → 30n|n≤1 → 36n|n≤10 → 36n|n>10 → 30n','012','5n still exceeds 10.|6n now exceeds 10.|6n stays at most 10.|At 2 the second multiplier changes.|5n cannot fall below the threshold.','Use 5 twice above 10.|Else test 6n≤10. This holds through 1, then the multipliers are 6 and 5.',2,g=g)
Q('S3','class','Which bijection ℕ → {n ∈ ℕ ∣ 27 divides n} establishes countability?','n+27|27n|27(n+1)|54n|n²','1','1 maps outside the set.|Divide by 27 for the unique inverse.|Zero is missed.|27 is missed.|1 is outside the target.','Write every target as 27k.|Multiplication by 27 reaches each target once by cancellation.',proof=True,nums=[62])
for i,(goal,v,why) in enumerate([('exactly one',4,'Choose any of the four answers.'),('at most one',5,'Add the blank to the four singleton responses.'),('at most two',11,'Add one blank, four singles and C(4,2)=6 pairs.')]):
    N('S4'+'abc'[i],'prod','Ten questions have four options each. Count answer sheets allowing '+goal+' selection(s) per question.',v**10,'4^10|5^10|6^10|10^10|11^10',why+f'|Each question has {v} responses. Multiply over ten questions.',nums=[69,78])
N('S5a','prod','Three distinct jobs each go to exactly one of five employees. Repeats and idle employees allowed. Count assignments.',125,'125|5!|3^5|60|15','There are five choices for each labelled job.|Multiply three fives to obtain 125.')
N('S5b','prod','Six distinct jobs each go to exactly one of five employees. Everyone must get work. Count assignments.',1800,'1800|C(6,2)×5×4!|5^6|6!|5×4!','One employee must get two jobs. Choose the pair and its recipient.|Permute the four remaining workers over the four jobs for 15 × 5 × 24 = 1800.',2,nums=[73,77,78])
N('S6','prod','Count the different rearrangements of EVERGREEN.',7560,'7560|9!/(4!×2!)|9!|9!/4!|9!/(3!×2!)','Four Es and two Rs are indistinguishable within their groups.|Divide 9! by 4! × 2! to obtain 7560.',nums=[85])
N('S7a','box','Smallest M forcing two distinct members of any M-element set of naturals to differ by a multiple of 5?',6,'4|5|6|7|10','The numbers 1 through 5 occupy different remainder classes.|A sixth forces a repeated remainder.',nums=[73,74])
N('S7b','box','Smallest M forcing two members of any M-element set of naturals to have sum or difference divisible by 1000?',502,'500|501|502|1000|1001','Pair complementary residues, keeping 0 and 500 separate. This gives 499+2 boxes.|0 through 500 avoid a qualifying pair. A 502nd forces equal or complementary remainders.',2,nums=[73,74])

data=[
('event','Two fair dice. Find the chance of sum 9.','1/9','1/9|1/18|1/6|1/12|5/36','Pairs start with 3,4,5 or 6.|Four out of 36 give 1/9.'),
('dist','A coin has heads three times as likely as tails. Find p(T).','1/4','1/4|1/3|3/4|1/2|2/3','Use three units for H and one for T.|The tail unit is one of four.'),
('union','Four independent fair flips. Find p(at least one tail).','15/16','15/16|1−1/16|1/16|1/4|3/4','Only HHHH fails.|Subtract 1/16 from one.'),
('event','A uniform integer from 1 through 20 is chosen. Find p(multiple of 3).','3/10','3/10|1/3|7/20|1/5|3/20','There are six positive multiples through 18.|Divide 6 by 20.'),
('dist','Weights for A,B,C are 2,3,5. Find p(A or C).','7/10','7/10|3/10|1/2|2/3|1/5','A and C have combined weight 7.|The total is 10, giving 7/10.'),
('event','Three fair flips. Find p(exactly two tails).','3/8','3/8|1/2|1/4|1/8|5/8','Choose the single head position.|Three of eight outcomes qualify.'),
('union','Uniform draw from 1 through 30. Find p(divisible by 2 or 3).','2/3','2/3|(15+10−5)/30|5/6|1/2|1/6','Multiples of 6 were counted twice.|15+10−5 gives 20 of 30.'),
('cond','Given a sum of 8 on two fair dice, find p(a double).','1/5','1/5|1/6|1/36|5/36|1/4','First die values 2 through 6 are possible.|Only (4,4) qualifies among five.'),
('cond','Three fair flips. Given at least one head, find p(exactly one head).','3/7','3/7|3/(8−1)|3/8|1/7|1/2','Exclude TTT, leaving seven outcomes.|Three possible head positions give 3/7.'),
('ind','Independent E,F have probabilities 2/5 and 3/4. Find p(both).','3/10','3/10|2/5|3/4|1/5|1/10','Independence allows multiplication.|2/5 times 3/4 gives 6/20.'),
('ind','Independent E,F each have probability 1/3. Find p(either or both).','5/9','5/9|1−(2/3)^2|2/3|1/9|4/9','Subtract the independent intersection from the sum.|2/3−1/9 gives 5/9.'),
('dist','A die gives face 6 weight 5 and each other face weight 1. Find p(odd).','3/10','3/10|1/2|3/5|1/10|7/10','All three odd faces have unit weight.|Divide 3 by the ten total units.'),
('event','Draw two cards uniformly without replacement from a standard deck. Find p(two aces).','1/221','1/221|4/52×3/51|1/169|1/13|2/13','Four aces are available first and three remain.|Multiply 4/52 by 3/51 for 1/221.'),
('bayes','Choose either box equally. Red fractions are 1/4 in A and 3/4 in B. Given red, find p(A).','1/4','1/4|1/2|3/4|1/8|1/3','The prior weights cancel.|A contributes one of four red units.'),
('spam','Spam prior 1/5. A word occurs in half of spam and 1/8 of legitimate mail. Find p(spam given word).','1/2','1/2|1/8|1/5|4/5|1/10','Spam and legitimate mail each contribute 1/10.|Divide 1/10 by 2/10 to obtain 1/2.'),
('cond','For uniform 1 to 12, given an even number, find p(divisible by 4).','1/2','1/2|1/3|1/4|2/3|3/4','Restrict to the six even numbers.|4,8,12 account for half.'),
('union','A fair die is rolled twice independently. Find p(at least one six).','11/36','11/36|1−(5/6)^2|1/3|1/36|25/36','Five faces avoid six on each roll.|Subtract 25/36 from one.'),
('bayes','A supplies 3/4 of items and B the remainder. Defect rates are 1/10 and 3/10 respectively. Find p(B given defective).','1/2','1/2|1/4|3/4|3/10|3/40','Both suppliers contribute defect mass 3/40.|B accounts for half the defects.'),
('event','Three independent uniform birth months. Find p(all different).','55/72','55/72|17/72|11/12|5/6|1/12','Allow 12,11,10 choices successively.|Divide their product by 12 cubed.'),
('spam','Equal spam and legitimate priors. A word appears in 8 of 40 spam and 2 of 80 legitimate messages. Find p(spam given word).','8/9','8/9|(8/40)/(8/40+2/80)|4/5|1/5|1/9','Use the two rates 1/5 and 1/40.|The ratio is 8 to 1, giving 8/9.')]
for i,(c,p,v,opts,why) in enumerate(data,1):N(f'X{i:02}',c,p,v,opts,why,0 if i<6 else 1 if i<13 else 2)
Q('X21','ind','On a fair die, E means even and F means at most 4. Which claims hold?','p(E)=1/2|p(F)=2/3|Independent|Disjoint|p(E ∩ F)=1/6','012','Three faces are even.|Four faces qualify.|The product equals 2/6.|2 and 4 are shared.|There are two shared faces.','Count E, F and their intersection as 3,4,2.|The product 1/2 × 2/3 equals 2/6.')
Q('X22','dist','Which ordered triples are probability distributions?','(0,1,0)|(1/3,1/3,1/3)|(1/2,1/2,1/2)|(−1,1,1)|(0,0,0)','01','Concentrated mass is allowed.|Uniform mass totals one.|Total exceeds one.|Negative probability.|No mass assigned.','Check every entry lies in [0,1].|Retain exactly the triples summing to one.',0)
N('W5','bayes','A frog falls with probability 1/10 in rain and 1/25 in dry weather. Rain has probability 1/5. Find p(rain given fall).','5/13','5/13|1/5|1/10|4/5|8/13','The two joint masses are 1/50 and 4/125.|Scale to 5 and 8 units. Rain accounts for 5 of 13.',nums=[98,99])
N('E5','doors','Three doors, one uniform prize. The informed host opens a different losing door, uniformly if free to choose. Find the win probability on switching.','2/3','2/3|1/3|1/2|1/6|5/6','A switch wins precisely when the first pick loses.|Two of three initial locations give a win.',nums=[86,105])
notes={53:'Check distinct images and coverage.',55:'Invert a bijection.',58:'Check types before composing.',59:'Apply the inner function first.',62:'Pair every member uniquely with a natural.',69:'Multiply stage counts.',70:'Choose a target for each input.',73:'Force two objects into one box.',74:'Group integers by remainder.',77:'Count ordered selections without replacement.',78:'Ignore permutation order.',81:'Allow every symbol at each position.',85:'Place repeated letters by choosing positions.',86:'The host always reveals a losing door.',87:'Normalise probability mass on a sample space.',88:'Solve for the bias using relative frequencies.',89:'Add masses of the outcomes in an event.',90:'Weight each die face separately.',91:'Count uniform lottery subsets.',92:'Subtract the complement probability from one.',93:'Remove duplicated intersection mass.',94:'Rescale the event intersection by the given event.',95:'Filter ordered dice pairs by their sum.',96:'Restrict coin strings by a known first flip.',97:'Compare joint mass to the product.',98:'Divide the relevant branch mass by total evidence.',99:'Combine wet and dry branches for a fall.',100:'Choose a box before a ball.',101:'Update box probabilities after observing red.',102:'Account for false positives in a posterior.',103:'Distinguish false positives and false negatives.',104:'Weight word frequencies by class priors.',105:'Sum the winning switch branches.',106:'Condition on the opened door.',107:'Apply Bayes to an initial loss.',108:'Compute the host’s conditional choices.',109:'Compare winning probabilities after the reveal.'}
for a in [*acts,*cs.values()]:
    for r in a['sourceRefs']:
        for n in r['slideNumbers']:r['summaryNote']=notes[n]
for key,cue in zip(('dist','event','union','cond','ind','bayes','spam','class','comp','prod','box'),('Divide weights by total weight.','Uniform only ∙ |E| / |S|.','Subtract overlap once.','p(E ∣ F)=p(E ∩ F)/p(F).','Joint = product of marginals.','Joint mass / evidence mass.','Apply priors to word rates.','Check hits and collisions.','Rightmost rule first.','Multiply successive counts.','Group complementary residues.')):
    cs[key]['cheat']['text']=cue
# Independent finite models and exact rational arithmetic
def prob(S,pred,cond=lambda x:True):
    trials=[x for x in S if cond(x)]
    return F(sum(int(pred(x)) for x in trials),len(trials))
def power(seq,n):return list(product(seq,repeat=n))
die=range(1,7);dice=power(die,2);flips=power('HT',3);wheel=range(38)
deck=list(product(range(13),range(4)))
def test(rate,sens,fp,positive=True,has=True):
    # integer cohort with 100 repetitions of each prior unit
    return prob(product(range(100),repeat=2),lambda t:(t[0]<rate)==has,lambda t:(t[1]<(sens if t[0]<rate else fp))==positive)
ans={'T5.1':prob(deck,lambda t:t[0]==0),'T5.2a':prob(wheel,lambda x:x<18),'T5.2b':prob(power(wheel,2),lambda t:all(18<=x<36 for x in t)),'T5.2c':prob(wheel,lambda x:x>=36),'T5.2d':F(prod(len(range(36)) for _ in range(5)),38**5),'T5.2e':prob(power(wheel,2),lambda t:t[0]<6<=t[1]),'T5.3b':prob([1,2,2,2,3,4,4,4,5,6],lambda x:x%2==0),'T5.4':prob(power('BG',2),lambda t:t==('B','B'),lambda t:'B' in t),'P5.1':test(8,96,9),'W5':test(20,10,4),'E5':prob(range(3),lambda prize:prize!=0)}
for j,k in enumerate('abcd'):ans['T5.8'+k]=test(8,98,3,j<2,j%2==0)
for k,n in [('a',2),('b',4)]:ans['T5.7'+k]=prob(power(range(12),n),lambda t:len(set(t))<n)
for j,k in enumerate('abc'):
    ans['S4'+k]=sum(1 for m in power(range(2),4) if [sum(m)==1,sum(m)<=1,sum(m)<=2][j])**10
ans.update(S5a=len(power(range(5),3)),S5b=sum(len(set(t))==5 for t in power(range(5),6)),S6=len(set(permutations('EVERGREEN'))),S7a=1+len(set(x%5 for x in range(100))),S7b=1+len({frozenset([x,(-x)%1000]) for x in range(1000)}))
assert all((a+b)%1000 and (a-b)%1000 for a,b in combinations(range(501),2))
xs=[prob(dice,lambda t:sum(t)==9),prob('HHHT',lambda x:x=='T'),prob(power('HT',4),lambda t:'T' in t),prob(range(1,21),lambda x:x%3==0),prob('AABBBCCCCC',lambda x:x!='B'),prob(flips,lambda t:t.count('T')==2),prob(range(1,31),lambda x:x%2==0 or x%3==0),prob(dice,lambda t:t[0]==t[1],lambda t:sum(t)==8),prob(flips,lambda t:t.count('H')==1,lambda t:'H' in t),prob(product(range(5),range(4)),lambda t:t[0]<2 and t[1]<3),prob(power(range(3),2),lambda t:0 in t),prob('1234566666',lambda x:int(x)%2),prob(permutations(deck,2),lambda t:t[0][0]==t[1][0]==0),test(50,25,75),F(4,4+4),prob(range(1,13),lambda x:x%4==0,lambda x:x%2==0),prob(dice,lambda t:6 in t),test(25,30,10),prob(power(range(12),3),lambda t:len(set(t))==3),F(16,16+2)]
ans.update({f'X{i:02}':x for i,x in enumerate(xs,1)})
def oracle(id,a,p,ch):
    i=option_index(ch);v=ch['label']
    if id in ans:return arithmetic(v)==ans[id]
    if id=='T5.3a':
        w=list(map(int,v.split(',')));return sum(w)==10 and w[0]==w[2]==w[4]==w[5] and w[1]==w[3]==3*w[0]
    if id=='T5.5':
        # All membership truth assignments. Conditional identity follows by additivity.
        return all([((e and f) or (not e and f))==f,not(e and f and not e),int(not e)+int(e)==1,1==F(1,2),e and f==f][i] for e,f in product([False,True],repeat=2))
    if id.startswith('T5.6'):
        e={s for s in flips if s[int(id[-1]=='c')]=='T'}
        t={s for s in flips if (s[1]=='H' if id.endswith('a') else 'HH' in ''.join(s) and s.count('H')==2)}
        b=len(t&e);ind=b*8==len(e)*len(t)
        return [ind,not ind,b==2,b==1,len(t)==4,b==0][i]
    if id=='P5.2':
        s='111123333456';x=lambda v:v in '246';y=lambda v:v in '123'
        return [prob(s,y,x)==prob(s,y),prob(s,y)==F(1,2),prob(s,y,x)==F(1,3),prob(s,x)==F(1,4),prob(s,lambda z:x(z) and y(z))==F(1,4)][i]
    if id=='S1a':
        f=lambda n:n-1
        return [f(1)-f(0)!=0,all(f(k+1)==k for k in [-1,0,1]),f(0)+1==0,f(1)!=0,f(0)>=0][i]
    if id=='S1b':
        r={n*n+1 for n in range(-5,6)}
        return [len(r)==11,0 in r,r=={k*k+1 for k in range(6)},(-2)**2==2**2,3 in r][i]
    if id.startswith('S2'):
        f=lambda n:2**n;g=lambda n:(5 if n>10 else 6)*n
        # Check both sides of every breakpoint and the coefficients on the tail.
        for n in range(13):
            if id=='S2a':ok=f(f(n))==[4*n,2**(2*n),2**(2**n),2**(n+1),2**n+2][i]
            if id=='S2b':
                b=5 if n>10 else 6
                ok=f(g(n))==[2**(b*n),2**((11-b)*n),b*f(n),2*b*n,b**n][i]
            if id=='S2c':ok=not [n<=3,n>=4,n<=10,n>=3,n<=3][i] or g(f(n))==[6*f(n),5*f(n),6*f(n),5*f(n),2**(6*n)][i]
            if id=='S2d':ok=not [n>10,2<=n<=10,n<=1,n<=10,n>10][i] or g(g(n))==[25,30,36,36,30][i]*n
            if not ok:return False
        return True
    if id=='S3':
        # Increasing candidates must enumerate multiples in increasing order.
        return all([n+27,27*n,27*(n+1),54*n,n*n][i]==27*n for n in (0,1,2))
    if id=='X21':
        x={2,4,6};y={1,2,3,4}
        return [len(x)==3,len(y)==4,len(x&y)*6==len(x)*len(y),not x&y,len(x&y)==1][i]
    if id=='X22':
        t=list(map(F,v[1:-1].replace('−','-').split(',')))
        return min(t)>=0 and sum(t)==1
    raise ValueError(id)
finish('T5.1 T5.2a T5.2b T5.2c T5.2d T5.2e T5.3a T5.3b T5.4 T5.5 T5.6a T5.6b T5.6c T5.7a T5.7b T5.8a T5.8b T5.8c T5.8d P5.1 P5.2 S1a S1b S2a S2b S2c S2d S3 S4a S4b S4c S5a S5b S6 S7a S7b',oracle)
