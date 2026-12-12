from weekly import *
from itertools import combinations_with_replacement
init(4,'Basic combinatorial principles','the sum rule and the inclusion-exclusion principle|the product rule|the pigeonhole principle and its generalisation|four ways of selecting items|order matters (permutations), repetition not allowed|order matters, repetition allowed|order does not matter (combinations), repetition not allowed|choose numbers, properties, Pascal’s identity|order does not matter, repetition allowed','Distinguish cases from successive choices.|Use the sharp pigeonhole bound.|Choose the right counting formula.')
C=lesson_card
C('sum',[65,66,67,68],'Sum and inclusion–exclusion','The cardinality |S| counts distinct members. Add sizes of pairwise disjoint sets. For three sets, add singles, subtract all pair intersections and restore the triple intersection.','|A ∪ B| = |A| + |B| − |A ∩ B|','Pair counts include members shared by all three sets.','Subtract pair overlaps once. Add back the triple.','8 14 11','Count each member once.|Add 8 and 6 to get 14 entries.|Three are duplicated, leaving 11 members.')
C('prod',[69,70,71,72],'The product rule','If successive tasks have fixed numbers of available choices, multiply those numbers. For n inputs and m outputs there are mⁿ functions. A subset is a sequence of in/out decisions.','n₁ × … × nₖ ways. |P(S)| = 2 raised to |S|.','Add disjoint cases only after multiplying within each case.','Multiply choices across stages. Add alternative cases.','1 3 12','Track how many partial outcomes exist.|Three first choices give three branches.|Four continuations per branch give twelve outcomes.')
C('box',[73,74,75],'Pigeonholes','With k positive boxes, k+1 objects force a collision. More generally some box contains at least ⌈n/k⌉ of n objects.','To force r in one box, use k(r−1)+1 objects.','A guarantee must survive the worst possible distribution.','Fill every box just below the target, then add one.','2 6 7','Find the largest arrangement that avoids the goal.|Three boxes each holding two accommodate six.|The seventh object forces a third in some box.')
C('perm',[76,77,81,84],'Ordered selections','Permutations distinguish positions. Without repetition the choices decrease by one after each pick. With repetition every position has n choices.','Without repeats n!/(n−k)!, with repeats nᵏ.','A first and second prize are distinct roles.','Order matters. Multiply falling factors or use nᵏ.','5 20 60','Place three different people from five in a row.|Five choices then four give 20 pairs.|Three remain for the final place, giving 60 rows.')
C('choose',[78,79,80],'Combinations and Pascal’s identity','Without repetition or order, divide the ordered count by k!. Choosing k is equivalent to leaving n−k. Pascal splits sets according to whether they contain one fixed item.','C(n,k) = n!/(k!(n−k)!) = C(n,n−k).','Pascal rows and entries start at 0.','C(n+1,k) = C(n,k−1) + C(n,k).','','Decide whether the distinguished item is in a 2-set from five.|2~Including it leaves 4 choices. Excluding it gives C(4,2)=6.|4~The disjoint cases give 10.',figure=fig('5 4 6 10','01 02 13 23',True,[(0,70),(135,0),(135,140),(270,70)]))
C('bag',[82,83,84],'Combinations with repetition','An unordered selection of k items from n types is a list of nonnegative counts summing to k. Represent items with stars and boundaries with n−1 dividers.','C(k+n−1,n−1) = C(k+n−1,k)','Adjacent dividers mean zero of that type. Reserve required items before counting the rest.','Use k stars and n−1 dividers.','4 6 15','Allocate four fruits among three types.|Two dividers bring the line length to six.|Choose two divider positions in C(6,2)=15 ways.')
C('word',[78,85],'Rearranging repeated letters','Choose positions for one letter at a time. Permuting copies of the same letter does not produce a new word.','For multiplicities a,b,c summing to n use n!/(a!b!c!).','Divide by a factorial for each repeated letter.','Choose positions from the remaining slots.','6 3 1','Try AAB.|Three labelled letters have six orders. Swapping the two As leaves three distinct words.|Fixing B last leaves just AAB.')
N=calcq
N('T4.1','sum','Of 205 students, 5 take none. CS, maths and physics have 90,110,60. CS–maths, CS–physics and maths–physics overlaps are 20,20,30. How many take all three?',10,'10|15|5|20|30','The union contains 205−5=200.|Singles minus pairs give 260−70=190. Restore the missing 10.',nums=[68])
for i,(goal,v,why) in enumerate(zip(['two socks of one colour','two black socks','at least one of each colour'],[3,14,13],['One brown and one black avoid a match.|The third must match.','Draw all twelve brown first.|Two more must be black, so take 14.','Twelve can all be brown.|A thirteenth forces the second colour.'])):
    N('T4.2'+'abc'[i],'box','What minimum blind draw guarantees '+goal+'?',v,'2|3|12|13|14',why,0,g='12 brown and 12 black socks',nums=[73])
offer('T4.3','box','Paris has more than 800000 inhabitants, each with 1 to 200000 hairs. Which facts establish that five share a count?','There are 200000 possible counts|Four per count allow at most 800000|At least 800001 residents occupy these boxes|There are 200001 possible counts|At least six must match','012','Zero is excluded.|Multiply by four.|The lower bound is strict.|This includes zero.|One box of five and the rest of four suffice.','Use hair counts as boxes.|Since 4 × 200000 < 800001, a fifth person must share some count.',proof=True,nums=[75])
offer('T4.4','perm','For |A|=m and |B|=n positive, which general statements count injective A → B maps?','m>n gives 0|m≤n gives n!/(n−m)!|m≤n gives C(n,m) × m!|m>n gives n^m|m≤n gives C(n,m)','012','Too few targets.|Use a fresh image at each step.|Choose targets and assign them in order.|All functions include collisions.|This forgets assignment order.','If m>n two inputs must collide.|Otherwise the m labelled inputs have n,n−1,…,n−m+1 choices.',nums=[73,77])
N('T4.5','sum','How many onto functions map a six-element set to a three-element set?',540,'540|3^6−3×2^6+3|729|189|537','Count 3^6=729 maps. Omitting each target gives 2^6 maps.|Three constant maps were subtracted twice, so restore them to get 540.',2,nums=[68,70],trap='Targets may be missed together.')
N('T4.6','perm','In how many rows can five men and five women alternate, with all ten people distinct?',28800,'28800|2×5!×5!|5!×5!|10!|2×5!','Choose which group starts.|Each group fills its five slots in 5! ways, giving 2 × 120² = 28800.',nums=[66,69,77])
for i,(goal,v,opts,why) in enumerate([
 ('all different',28,'28|8|56|720|1716','Choose six types without repetition.|Equivalently omit two, giving C(8,2)=28.'),
 ('all alike',8,'1|6|8|28|48','Choose the shared variety.|Each of eight choices fixes the whole bag.'),
 ('unrestricted',1716,'1716|C(13,7)|8^6|C(8,6)|C(14,6)','Use six items and seven separators.|Choose six item slots from thirteen, giving 1716.'),
 ('at least two varieties',1708,'1708|C(13,6)−8|1716|1688|28','Start with 1716 unrestricted bags.|Remove eight single-variety bags to get 1708.'),
 ('at least three blueberry-filled',120,'120|C(10,3)|C(9,3)|C(8,3)|C(13,3)','Reserve three blueberry donuts.|Choose three more across all eight types, giving C(10,3)=120.'),
 ('at most two blueberry-filled',1596,'1596|1716−C(10,3)|1716|1716−C(9,3)|120','Count all 1716 bags.|Remove 120 with at least three blueberry donuts to get 1596.')]):
    N('T4.7'+'abcdef'[i],'choose' if not i else 'bag','How many bags are possible under this condition — '+goal+'?',v,opts,why,0 if i<2 else 2,g='6 donuts, 8 varieties',nums=[78] if not i else [83,84])
N('T4.8','word','How many different words rearrange BANANA?',60,'60|6!/(3!×2!)|C(6,3)×C(3,2)|720|120|360','Place three As in C(6,3) ways.|Choose two of the remaining three positions for N. B is forced, giving 20 × 3 = 60.')
N('T4.9a','box','At a circular table with 25 seats, what smallest occupancy forces occupied neighbours?',13,'11|12|13|14|25','Seats 2,4,…,24 allow 12 without neighbours.|Each occupied seat needs a separate empty successor to avoid adjacency. Twice 13 exceeds 25.',2)
offer('T4.9b','box','25 girls and 25 boys sit around a circle. Which steps establish that someone has two boys as neighbours?','Split seats by parity into two 25-cycles at stride two|One parity has at least 13 boys|13 boys on that cycle force a pair two seats apart|Every parity must have 13 boys|A pair in adjacent original seats always shares a neighbour','012','Stride two preserves parity and wraps after 25 steps.|Round 25/2 up.|At most 12 can avoid adjacency on a 25-cycle.|That would need 26 boys.|Distance two gives a common middle seat.','Number seats 1 to 50 and use parity as two boxes.|A parity class with at least 13 boys contains adjacent boys in its stride-two cycle. The person between them qualifies.',2,proof=True,nums=[75])
for i,(goal,v,opts,why) in enumerate([
 ('without restrictions',56,'56|8×7×6|40|20|28','Ignore the order of members.|Choose five of eight, giving 56.'),
 ('with both Mary and Peter',20,'20|C(6,3)|C(8,3)|C(6,4)|C(7,4)','Fix both named members.|Fill three places from six, giving 20.'),
 ('with neither Mary nor Peter',6,'6|8|20|30|56','Exclude both names.|Leave one of the six others out, giving 6.'),
 ('with Mary or Peter or both',50,'50|56−6|20+2×C(6,4)|30|56|20','Include all committees except those with neither.|Subtract six from 56 to obtain 50.'),
 ('with exactly one of Mary and Peter',30,'30|2×C(6,4)|56−6|20|15','Choose which named person serves.|Choose four more from six. Twice 15 gives 30.')]):
    N('P4.1'+'abcde'[i],'choose','How many committees '+goal+'?',v,opts,why,0 if i<3 else 1,g='Eight candidates include Mary and Peter. Select five.',nums=[78,79])
for i,(goal,v,opts,why) in enumerate([
 ('in total',256,'256|16|64|128|512','Each flip gives two choices.|Multiply eight factors of two to get 256.'),
 ('with exactly three heads',56,'56|C(8,5)|8×7×6|70|28','Choose three head positions.|The other five are tails, giving C(8,3)=56.'),
 ('with at least three heads',219,'219|256−1−8−28|56|220|163','Exclude zero, one and two heads.|Subtract 1+8+28 from 256 to get 219.'),
 ('with equal heads and tails',70,'70|56|140|128|35','Eight flips require four of each.|C(8,4) gives 70 sequences.')]):
    N('P4.2'+'abcd'[i],'choose' if i else 'prod','How many sequences '+goal+'?',v,opts,why,int(i!=0),g='Eight fair coin flips',nums=[78] if i else [69])
N('E4','word','Slide 85. Count the rearrangements of SUCCESS.',420,'420|840|210|5040|720','Select three S positions and then two C positions.|Place U and E in either order, giving 35 × 6 × 2 = 420.')
N('W4','bag','How many unordered selections of four fruits from three unlimited types?',15,'12|15|24|64|81','Place four stars and two dividers.|Choose two of six positions to get 15.')

for i,(c,p,v,opts,steps) in enumerate([
 ('sum','Two disjoint reading lists contain 12 and 17 books. How many distinct books?',29,'29|12×17|5|28|30','No title appears twice.|Add 12 and 17 to get 29.'),
 ('sum','Of 50 people, 28 run, 22 swim and 9 do both. How many do neither?',9,'9|50−(28+22−9)|0|41|18','The union has 28+22−9=41.|Remove 41 from 50 to leave 9.'),
 ('prod','Choose one of five starters, three mains and four desserts. How many meals?',60,'12|60|35|24|15','There are 15 starter and main pairs.|Four desserts per pair give 60.'),
 ('prod','How many maps from four inputs to three targets?',81,'81|3^4|4^3|12|24','Each input has three images to choose from.|Multiply four threes, giving 81.'),
 ('prod','Count the subsets of a seven-element set.',128,'14|49|64|128|127','Decide in or out separately.|Seven binary decisions yield 128.'),
 ('box','Smallest class forcing three students born in one month?',25,'23|24|25|36|37','Two per month can accommodate 24.|One more forces three.'),
 ('box','41 files go into 6 folders. What is the largest guaranteed lower bound for the fullest folder?',7,'6|7|8|9|41','Six per folder hold only 36.|Five folders of seven and one of six attain the bound 7.'),
 ('perm','Pick gold, silver and bronze winners among seven distinct players. No ties. How many podiums?',210,'210|7! / 4!|C(7,3)|7^3|7!','Choose among seven, then six.|Five remain for bronze, giving 210.'),
 ('perm','Four-letter codes use A,B,C,D,E with repetition. How many codes?',625,'625|120|256|1024|20','Each of four positions has five options.|Five to the fourth power gives 625.'),
 ('choose','How many unordered pairs of different students from nine?',36,'36|C(9,7)|72|81|18','Count 9 × 8 ordered pairs.|Divide by two to obtain 36.'),
 ('choose','Which expressions equal entry 3 in row 8 of Pascal’s triangle?',56,'C(7,2)+C(7,3)|C(8,5)|C(8,3)|C(7,3)|C(9,3)','Row and entry numbering start at zero.|Add 21 and 35 to obtain 56.'),
 ('bag','Five identical tokens go into four labelled boxes. Empty boxes allowed. How many distributions?',56,'56|C(8,3)|C(9,4)|4^5|C(5,4)','Separate five stars with three bars.|Choose three bar positions from eight to obtain 56.'),
 ('word','Count the rearrangements of LEVEL.',30,'30|120|60|20|10','L and E each occur twice.|Divide 120 by 2! twice to obtain 30.'),
 ('sum','Three sets have sizes 14,15,16. All pair intersections have size 5. The triple has size 2. Find the union size.',32,'32|30|28|45|40','Subtract the three pair overlaps from 45.|Restore the two triple members to obtain 32.'),
 ('prod','How many four-digit numbers begin with 3 or 81?',1100,'1100|10^3+10^2|1000|200|2000','The prefixes cannot coincide.|Three free digits or two give 1000+100=1100.'),
 ('box','How many blind draws guarantee a red ball from 9 blue, 7 green and 2 red without replacement?',17,'9|16|17|18|10','All 16 non-red balls might come first.|Draw once more to guarantee red.'),
 ('perm','How many three-digit numbers have distinct digits from 0,1,2,3,4?',48,'48|4×4×3|5×4×3|4×3×2|5^3','Exclude zero at the start.|Four first choices leave four then three, giving 48.'),
 ('choose','A team needs 2 of 5 runners and 3 of 6 swimmers from separate pools. How many teams?',200,'200|30|120|60|400','Choose runners in 10 ways and swimmers in 20.|Multiply to get 200.'),
 ('bag','Allocate 8 identical pens to 3 pupils, at least one each. Count allocations.',21,'21|C(7,2)|C(10,2)|C(8,3)|15','Reserve one pen per pupil.|Five remain with two dividers, giving 21.'),
 ('prod','How many onto maps from five inputs to two targets?',30,'30|32|25|31|20','Start with 32 binary assignments.|Remove the two constant maps to get 30.'),
 ('choose','Count length-seven bit strings with at most one 1.',8,'7|8|14|21|128','Allow one all-zero string.|Seven positions for a single 1 give eight in total.'),
 ('word','Count different rearrangements of TATTOO beginning with A.',10,'10|60|20|120|30','Fix A, leaving three Ts and two Os.|Choose two O positions from five to get 10.')],1):
    N(f'X{i:02}',c,p,v,opts,steps,0 if i<=5 else 1 if i<=13 else 2)
from weekly import acts,cs
feedback={
'T4.1':'Use the 200 students in the union, then restore the triple overlap.',
'T4.2a':'Two different colours can delay a match only until draw three.',
'T4.2b':'Allow twelve brown draws before the two black ones.',
'T4.2c':'A single colour can fill the first twelve draws.',
'T4.6':'There are two starting patterns and two independent internal orders.',
'T4.7a':'With six distinct varieties, specify the omitted pair.',
'T4.7b':'One variety determines the whole bag.',
'T4.7c':'Order is irrelevant and repeats require seven dividers.',
'T4.7d':'Exclude exactly the eight bags of one variety.',
'T4.7e':'The three free choices may still include blueberry.',
'T4.7f':'Subtract bags containing three or more blueberry donuts.',
'T4.9a':'Twelve can alternate with gaps but thirteen cannot.',
'P4.1a':'Committee members have no assigned roles.',
'P4.1b':'Two fixed names leave three vacancies and six candidates.',
'P4.1c':'Exclude both before filling all five places.',
'P4.1d':'Discard only the committees missing both candidates.',
'P4.1e':'The chosen name has two possibilities. Do not include both.',
'P4.2b':'Only the set of head positions matters.',
'P4.2c':'The complement includes zero, one and two heads.',
'P4.2d':'Selecting the four heads fixes the tails.'}
notes={65:'Cardinality counts distinct members.',66:'Add disjoint alternatives.',67:'Subtract the intersection of two sets.',68:'Restore the common triple after subtracting pairs.',69:'Multiply successive choice counts.',70:'Choose a target independently at each input.',71:'Encode a subset with in/out choices.',72:'Multiply within each prefix case, then add.',73:'More objects than boxes force a collision.',74:'Use remainders as boxes.',75:'Round average occupancy upwards.',76:'Distinguish order and repetition.',77:'Count sequences of distinct choices.',78:'Divide out the ordering of a subset.',79:'Choosing and omitting give complementary counts.',80:'Split subsets by inclusion of a fixed member.',81:'Use a fixed alphabet at each position.',82:'Represent types by compartments.',83:'Choose positions for dividers.',84:'Compare the four selection rules.',85:'Choose positions for repeated letters.'}
for a in acts:
    p=a['parts'][0];s=p['solution']
    for r in a['sourceRefs']:
        for n in r['slideNumbers']:r['summaryNote']=notes[n]
    if p['id'] in feedback or p['id'].startswith('X'):
        s['trapFeedback']=feedback.get(p['id'],s['why'][0]+' '+s['why'][1])
        for ch in p['response']['choices']:
            if ch['marks']<0:
                v=arithmetic(ch['label'])
                target=next(arithmetic(x['label']) for x in p['response']['choices'] if x['marks']>0)
                ch['explanation']=(f"The expression gives {v}. " if str(v)!=ch['label'] else '')+compare(v,target)+' '+feedback.get(p['id'],s['why'][0])
# Enumeration independent of the count expressions in the answer choices.
def cycle_capacity(n):
    states={(b,b):b for b in (0,1)}
    for _ in range(n-1):
        nxt={}
        for (first,last),score in states.items():
            for b in range(2-last):nxt[first,b]=max(nxt.get((first,b),0),score+b)
        states=nxt
    return max(v for (first,last),v in states.items() if not(first and last))
def size(it):return sum(1 for _ in it)
def words(s):return len(set(permutations(s)))
def bags(k,n):return combinations_with_replacement(range(n),k)
def onto(n,m):return size(t for t in product(range(m),repeat=n) if len(set(t))==m)
def union(singles,pair,t):return sum(x-(pair[i]+pair[(i+1)%3])+t for i,x in enumerate(singles))+sum(x-t for x in pair)+t
socks=list(product(range(13),repeat=2))
answers={'T4.1':next(t for t in range(21) if union([90,110,60],[20,20,30],t)==200),'T4.5':onto(6,3),'T4.6':size((a,b,start) for a in permutations(range(5)) for b in permutations(range(5)) for start in 'MW'),'T4.8':words('BANANA'),'T4.9a':cycle_capacity(25)+1,'E4':words('SUCCESS'),'W4':size(bags(4,3))}
for i,k in enumerate('abc'):
    answers['T4.2'+k]=1+max(x+y for x,y in socks if [max(x,y)<2,y<2,min(x,y)<1][i])
for i,k in enumerate('abcdef'):
    answers['T4.7'+k]=size(t for t in bags(6,8) if [len(set(t))==6,len(set(t))==1,True,len(set(t))>=2,t.count(0)>=3,t.count(0)<=2][i])
for i,k in enumerate('abcde'):
    answers['P4.1'+k]=size(t for t in combinations(range(8),5) if (m:=len(set(t)&{0,1}))>=0 and [True,m==2,m==0,m>=1,m==1][i])
for i,k in enumerate('abcd'):
    answers['P4.2'+k]=size(t for t in product([0,1],repeat=8) if [True,sum(t)==3,sum(t)>=3,sum(t)==4][i])
values=[len(set(range(12))|set(range(12,29))),len(set(range(50))-set(range(28))-set(range(19,41))),size(product(range(5),range(3),range(4))),size(product(range(3),repeat=4)),size(product(range(2),repeat=7)),next(x for x in range(40) if ceil(x/12)>=3),next(v for v in range(42) if v*6>=41),size(permutations(range(7),3)),size(product('ABCDE',repeat=4)),size(combinations(range(9),2)),size(combinations(range(8),3)),size(bags(5,4)),words('LEVEL'),union([14,15,16],[5,5,5],2),size(n for n in range(1000,10000) if str(n).startswith(('3','81'))),1+max(b+g for b in range(10) for g in range(8)),size(t for t in permutations('01234',3) if t[0]!='0'),size(product(combinations(range(5),2),combinations(range(6),3))),size(t for t in bags(8,3) if len(set(t))==3),onto(5,2),size(t for t in product([0,1],repeat=7) if sum(t)<=1),words('TTTOO')]
answers.update({f'X{i:02}':v for i,v in enumerate(values,1)})
def oracle(id,a,p,ch):
    i=option_index(ch)
    if id=='T4.3':
        k=len(range(1,200001))
        return [k==200000,k*4==800000,800000+1==800001,k==200001,800001>5*k][i]
    if id=='T4.4':
        # An injection selects a target subset and a permutation, or equivalently
        # a sequence of m distinct targets. Test alternatives on all small sizes.
        return all(size(t for t in product(range(n),repeat=m) if len(set(t))==m)==[0,perm(n,m),comb(n,m)*factorial(m),n**m,comb(n,m)][i] for n,m in product(range(1,6),repeat=2) if (m>n)==(i in (0,3)))
    if id=='T4.9b':
        ring=range(50)
        return [len({2*j%50 for j in ring})==25,min(max(t,25-t) for t in range(26))>=13,cycle_capacity(25)<13,25>=26,bool({49,1}&{0,2})][i]
    return arithmetic(ch['label'])==answers[id]
finish('T4.1 T4.2a T4.2b T4.2c T4.3 T4.4 T4.5 T4.6 T4.7a T4.7b T4.7c T4.7d T4.7e T4.7f T4.8 T4.9a T4.9b P4.1a P4.1b P4.1c P4.1d P4.1e P4.2a P4.2b P4.2c P4.2d',oracle)
