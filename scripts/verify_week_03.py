from weekly import *
init(3,'Functions','what is a function|f : A → B notation|domain, codomain, range|ways of describing functions|functions with multiple arguments|when a relation is a function|one-to-one|onto|bijection|inverse of a bijection|describing ℕ → ℕ functions by recursion|composition of functions|using functions to compare the size of sets, countable sets|floor, ceiling, identity and characteristic functions','Check domains and ranges.|Classify and invert maps.|Compose typed rules and compare sizes.')
from weekly import cs,slides
slides[63]=(slides[63][0],'ℕ × ℕ is countable',slides[63][2])
card=lesson_card
card('map',[45,46,47,48,52],'Functions as relations','A function f from A to B associates each element of its domain A with exactly one element of its codomain B. A list of pairs, arrows, a graph or a case rule can specify it.','f : A → B, f(x) = y','An unused target is allowed. A missing input is fatal.','Exactly one arrow leaves each input.','','Check each input once.|a goes to 1.|b may also go to 1. Unused 2 causes no problem.',figure=fig('a b 1 2','02 12',True,[(0,0),(0,120),(180,0),(180,120)]))
card('class',[53,54,55],'Range, bijection and inverse','One-to-one (injective) means distinct inputs have distinct outputs. Onto (surjective) means every target is hit. A bijection satisfies both, so reversing arrows gives its inverse.','range(f) = {f(a) ∣ a ∈ A}. If f(a)=b then f⁻¹(b)=a for a bijection.','An inverse must return a unique input for every target.','Check collisions and missing targets separately.','','Count arrows arriving at each target.|a maps to 2.|b maps to 1. Both targets receive exactly one arrow.',figure=fig('a b 1 2','03 12',True,[(0,0),(0,100),(160,0),(160,100)]),minutes=6)
card('round',[49],'Floor and ceiling','Floor returns the largest integer at most x. Ceiling returns the smallest integer at least x. Both map ℝ to ℤ.','x−1 < ⌊x⌋ ≤ x ≤ ⌈x⌉ < x+1','Truncating a negative fraction towards zero gives its ceiling.','⌊−x⌋ = −⌈x⌉ and ⌈−x⌉ = −⌊x⌋.','−2 −1.5 −1','Bracket x between neighbouring integers.|−2 is the last integer below −1.5.|−1 is the first integer above it.')
card('args',[50,51,56],'Inputs and special maps','A binary function has domain A₁ × A₂ and arity 2. A sequence is a function of its index. The identity fixes every input. A characteristic function returns 1 on the subset and 0 elsewhere.','idₐ(a)=a, fₐ ∶ S → {0,1} for A ⊆ S','The pair is one input. Index the first term by 0.','Read coordinates in order. Test membership for a characteristic function.','2 3 5','Two arguments can feed one result.|2~Both inputs feed addition.|3~The result 5 can feed the identity unchanged.',figure=fig('2 3 5 5','02 12 23',True,[(0,0),(0,100),(150,50),(300,50)]))
card('rec',[57],'Recursive functions','Give initial values, then a rule using earlier values. Factorial starts at 0! = 1! = 1. Fibonacci starts at F(0)=0, F(1)=1.','For n > 1, n! = n(n−1)! and F(n)=F(n−2)+F(n−1).','The first two Fibonacci values are different.','Write the basis before expanding the recurrence.','1 2 6','Start factorial at 1! = 1.|Multiply by 2 to get 2!.|Multiply by 3 to get 3!.')
card('comp',[58,59],'Composition','For g ∶ A → B and f ∶ B → C, f ∘ g maps A to C. FC1 requires the codomain of g to equal the domain of f.','(f ∘ g)(a) = f(g(a))','Range containment alone does not satisfy the FC1 convention.','Check the middle sets. Apply the rightmost function first.','2 5 25','Pass one output into the next function.|g adds 3, giving 5.|f squares that result to give 25.',minutes=6)
card('size',[61,62],'Size and countability','Two sets have the same size if there is a bijection between them. A countable set is finite or in bijection with ℕ.','n ↦ 2n+1 pairs ℕ with Odd.','A proper infinite subset can have the size of the whole set.','Pair every target exactly once. Include 0 in ℕ.','0 1 3','Match natural numbers with successive odd numbers.|0 goes to 1.|1 goes to 3. Subtract one and halve to reverse the map.',figure=fig('0 1 1 3','02 13',True,[(0,0),(0,90),(150,0),(150,90)]))
card('laws',[60],'Composition laws','Composition is associative when defined. Identity maps act neutrally. Composing a bijection with its inverse restores the input.','f ∘ (g ∘ h) = (f ∘ g) ∘ h','Reversing order can change a result.','Check types first.','2 3 2','Undo an operation by reversing it.|Add one to get 3.|Subtract one to recover 2.',scope='not-exam')
card('diag',[63,64],'Diagonal arguments','List ℕ × ℕ by increasing coordinate sum. For any f from ℕ to P(ℕ), D = {n ∣ n ∉ f(n)} differs from f(n) at n, so P(ℕ) is uncountable.','Index (m,n) by (m+n)(m+n+1)/2 + m.','The enumeration of pairs does not enumerate all subsets.','Distinguish pairs from subsets.','0,0 0,1 1,0','Group pairs by their sum.|After sum zero, begin sum one with (0,1).|Increase the first coordinate to finish that diagonal.',scope='not-exam')
previous('sets',1,'builder',[6],'Specify the property selecting the members.')
previous('order',2,'ord',[38,41],'Restore loops and upward comparisons.')
previous('war',2,'war',[34],'Combine the pivot column and row.')
def Q(*args,**kw):offer(*args,**kw)
for letter,s,key in zip('abc',['a1 b2 c3','a1 b2 c3 d4 d5','a1 b2 c2 d1'],'120'):
    entries=s.split();d=sum(x[0]=='d' for x in entries)
    Q('T3.1'+letter,'map','Which verdict holds for {'+', '.join('('+x+','+y+')' for x,y in entries)+'}?','Function|No value for d|Two values for d|No value for c|Two values for a',key,[f'Inputs a,b,c each appear once. d occurs {d} time(s).',f'There are {d} pairs starting at d.',f'd has {d} distinct images.','c maps to '+entries[2][1]+'.','Only (a,1) starts at a.'],'Count first coordinates a,b,c,d.|Their frequencies are 1,1,1,'+str(d)+'. A function needs four ones.',0,g='A = {a,b,c,d}, B = {1,2,3,4,5}',nums=[52])
Q('T3.2','class','For father of ∶ People → People, which observations explain failure of injectivity and surjectivity?','Siblings can share a father|A childless person is missed|Every person is hit|All fathers have just one child|Multiple children give their father multiple outputs','01','Siblings supply a collision.|A childless person cannot be anyone’s father.|A childless person is missed.|Siblings disprove uniqueness.|Children are inputs in this map.','Use two siblings for equal images.|A childless target has no preimage.',nums=[53])
Q('T3.3a','class','For succ(n)=n+1 from ℕ to ℕ, select the true descriptions.','Onto|Injective|Range ℕ⁺|Hits zero|Bijective','12','Zero is missed.|Cancel 1 to recover n.|Each positive k comes from k−1.|The smallest output is 1.|Surjectivity fails.','Cancel 1 in equal outputs.|Every positive target has a predecessor but 0 does not.',0,nums=[53])
Q('T3.3b','class','For addition ℕ × ℕ → ℕ, which claims hold?','Injective|Onto|Range ℕ⁺|Distinct inputs can sum to 10|Zero is hit','134','(2,8) and (3,7) collide.|Use (n,0).|Zero is also attained.|2+8 = 3+7.|Use (0,0).','Every n is n+0.|The two pairs (2,8) and (3,7) disprove injectivity.',nums=[50,53])
rules=['n+1','2n','max(0,n−1)','⌊n/2⌋','n−1 if odd, n+1 if even','42','n']
ex=['Distinct outputs miss 0.','Doubling misses odd targets and never collides.','0 and 1 collide. Each k is hit by k+1.','2k and 2k+1 both hit k.','Swaps each consecutive even and odd pair.','All outputs coincide and 0 is missed.','The identity is bijective.']
for letter,goal,key in zip('abcd',['injective but not onto','onto but not injective','bijective and different from the identity','neither injective nor onto'],['01','23','4','5']):
    Q('T3.4'+letter,'class','Which ℕ → ℕ rules are '+goal+'?',rules,key,ex,'Check for repeated outputs and for an input hitting each k.|'+' '.join(ex[int(j)] for j in key),nums=[53,55])
aff=[(4,3),(6,-1),(6,2),(9,-4),(6,1),(4,2)]
def expr(a,b):return str(a)+'n'+('+' if b>=0 else '−')+str(abs(b))
for i,(letter,op,step) in enumerate(zip('abcd',['f ∘ f','f ∘ g','g ∘ f','g ∘ g'],['2(2n+1)+1','2(3n−1)+1','3(2n+1)−1','3(3n−1)−1'])):
    Q('T3.5'+letter,'comp','Find ('+op+')(n).',[expr(*v) for v in aff],str(i),[f'Slope {a}, constant {b}. Substitution requires {aff[i][0]} and {aff[i][1]}.' for a,b in aff],'Substitute the inner rule to get '+step+'.|Distribute and collect terms to get '+expr(*aff[i])+'.',g='On ℕ⁺, f(n)=2n+1 and g(n)=3n−1.')
g='On ℤ, f(k)=k−3 for k>10 and k² otherwise. g adds 1 to odd inputs and fixes even inputs.'
Q('T3.6a','comp','Select all valid branches of g ∘ f.','k>10 even → k−2|k>10 odd → k−3|k≤10 odd → k²+1|k≤10 even → k²|k>10 odd → k−2|k≤10 odd → k²','0123','Subtracting 3 gives an odd number, then add 1.|Subtracting 3 gives an even result.|An odd square needs 1 added.|Even squares stay fixed.|11 gives 8, not 9.|1 gives 2.','For k>10 subtraction flips parity.|For k≤10 squaring preserves parity. Add 1 only to odd intermediate values.',2,g=g,nums=[48,58])
Q('T3.6b','comp','Give (g ∘ f)(−8) and (g ∘ f)(11), in order.','(65,8)|(64,9)|(64,8)|(−64,8)|(64,11)','2','64 is even.|8 is even.|Both intermediate results stay fixed.|A square is nonnegative.|Subtract 3 first.','Square −8 to get 64 and subtract 3 from 11 to get 8.|Both are even so g changes neither.',g=g)
Q('T3.7','class','On ℕ, f(x)=x−1 for odd x and x+1 for even x. Which claims justify the bijection or identify the inverse?','Each pair 2k,2k+1 swaps|Every y is hit by f(y)|f⁻¹=f|0 is fixed|1 has two preimages','012','Both branches exchange neighbours.|Applying f twice restores y.|Reversing a swap gives that swap.|0 goes to 1.|Only 0 maps to 1.','Every natural belongs to exactly one consecutive even-odd pair.|Each swap is one-to-one and onto its pair. Repeating it undoes it.',proof=True)
Q('T3.8','size','Which ℤ → ℕ bijections establish countability? Give rules for x≥0 then x<0.','2x, −2x−1|2x+1, −2x−2|x, −x|2x, −2x|2x, −2x+1','01','Evens and odds are covered separately.|Nonnegative inputs cover odds and negatives cover evens.|1 and −1 collide.|Misses 1.|Negative inputs start at 3, missing 1.','Write each negative x as −k−1 with k≥0.|Pair the two branches with 2k and 2k+1 in either order. These disjoint ranges cover ℕ exactly once.',2,proof=True)
g='On ℕ, f(n)=n−1 for n>5 and n+1 otherwise. g(n)=3n+2.'
for i,(letter,op,key,why) in enumerate(zip('abc',['f ∘ f','f ∘ g','g ∘ f'],['012','34','56'],['Split again at intermediate value 5.|5 and 6 swap twice. Other values move twice in one direction.','Solve 3n+2>5, giving n>1.|Add 1 through n=1 and subtract 1 afterwards.','Apply f at its original threshold.|Tripling the shift gives ±3 before adding 2.'])):
    Q('P3.1'+letter,'comp','Which entire branches describe '+op+'?','n≤4 → n+2|5≤n≤6 → n|n≥7 → n−2|n≤1 → 3n+3|n≥2 → 3n+1|n≤5 → 3n+5|n>5 → 3n−1',key,[('This branch follows from '+op+'. '+why.split('|')[-1]) if str(j) in key else 'This belongs to '+['f ∘ f','f ∘ g','g ∘ f'][[0,0,0,1,1,2,2][j]]+' and fails for this order.' for j in range(7)],why,2,g=g)
maps=['22333','12234','42211','12341','22222']
for i,(letter,goal,key) in enumerate(zip('abcd',['injective','non-injective','onto','non-onto with the stated range'],['0','12345','24','135'])):
    values=['Impossible']+[s+(' → {'+','.join(sorted(set(s)))+'}' if i==3 else '') for s in maps]
    Q('P3.2'+letter,'class','Which choices supply a valid '+goal+' map or correctly state impossibility? Digits give images in a,b,c,d,e order.',values,key,['Five inputs force a repeat. Both full and smaller ranges are possible.']+[f'{len(set(s))} distinct outputs. '+('All four targets occur.' if len(set(s))==4 else 'Misses '+','.join(sorted(set('1234')-set(s)))+'.') for s in maps],'Count distinct digits. Five distinct images would be needed for injectivity.|Four different digits suffice for surjectivity. The set of digits is the range.',g='A={a,b,c,d,e}, B={1,2,3,4}',nums=[53])

g='S = {n² ∣ n ∈ ℕ}'
Q('S1a','sets','Which lists contain five distinct members of S?','0,1,4,9,16|1,9,25,36,49|0,2,4,6,8|4,9,15,16,25|1,4,9,16,20','01','Squares from 0 through 4.|Roots 1,3,5,6,7.|2 is between 1 and 4.|15 is one below 16.|20 lies between 16 and 25.','Take integer square roots.|Check that squaring each root recovers the entry.',g=g)
Q('S1b','sets','Is {25,36,38} ⊆ S? Choose the valid reason.','Yes, all are positive|No, 38 lies between 6² and 7²|No, 25 is odd|No, 36 has two integer roots|Yes, all exceed 4','1','2 is positive but fails.|Consecutive squares leave a gap.|5² = 25.|One natural root suffices.|5 exceeds 4 and fails.','Check 25=5² and 36=6².|38 is strictly between 36 and 49.',g=g,nums=[11])
Q('S1c','sets','Which recursive descriptions generate exactly S? Use n ∈ ℕ and implicit exclusion.','Start 0, n² → (n+1)²|Start 1, n² → (n+1)²|Start 0, n → n+2|Start 0, n² → n²+2n+1|Start 0, n² → (n+2)²','03','Indices advance from 0.|Zero is lost.|Produces 2.|Expand the next square.|Misses 1.','Start at 0².|Increase the root by one. Expanding gives the same next square.',g=g,nums=[9,10])
Q('S2a','sets','Describe {4,6,8,10,12,14,16,18,20} with n ∈ ℕ.','{2n ∣ 2≤n≤10}|{2n ∣ 4≤n≤20}|{n ∣ 4≤n≤20}|{2n+4 ∣ n≤8}|{2n ∣ 2<n≤10}','03','Double 2 through 10.|Begins at 8.|Includes 5.|Starts at 4 with step 2.|Misses 4.','Use a step of two.|Check both endpoints, including equality.')
Q('S2b','sets','Which sets are exactly the positive rationals?','{m/n ∣ m,n ∈ ℕ⁺}|{m/n ∣ m,n ∈ ℤ, n≠0, m/n>0}|{m/n ∣ m ∈ ℕ, n ∈ ℕ⁺}|{m/n ∣ m,n ∈ ℤ, n>0}|{m ∣ m ∈ ℕ⁺}','01','Choose a positive numerator and denominator.|The sign condition allows two negatives.|Includes zero.|Allows −1.|Misses 1/2.','Require a nonzero denominator and positive quotient.|Both signs must agree, so positive representatives always exist.')
sets=['∅','{∅}','{Joe,b}','{Joe,{b}}','{Joe,b,∅}']
for i,(letter,formula,why) in enumerate(zip('abc',['Y ∩ Z','(X ∪ P(Y)) ∩ Z','(Z − X) ∪ Y'],['Z contains only ∅.|Neither element of Y equals ∅.','The empty set belongs to X and P(Y).|Intersecting retains exactly that member of Z.','Z is contained in X so subtraction leaves nothing.|Union with Y gives Y.'])):
    Q('S3'+letter,'sets','List '+formula+'.',sets,str(i),[why.split('|')[-1] if j==i else f'This gives {s}. The surviving members must form {sets[i]}.' for j,s in enumerate(sets)],why,g='X={Joe,{b},∅}, Y={Joe,b}, Z={∅}',nums=[[16],[13,14,16],[18,14]][i])
def pairs(s):return '{'+', '.join('('+x+','+y+')' for x,y in s)+'}'
rels=['00 22 33','00 11 20 22 23 33','00 11 12 22 23 33','00 01 10 11 22 23 32 33','00 01 02 03 11 12 13 22 23 33']
for i,s in enumerate(rels):
    r=['1 has no loop.|Only loops occur.','All loops occur. The only strict arrows leave 2.|1 and 2 are incomparable. The reverse of (2,0) is absent.','1 → 2 → 3 lacks (1,3).|All three classifications require transitivity.','Complete blocks {0,1} and {2,3} give equivalence.|The distinct elements 0 and 1 link both ways.','These are exactly the pairs x≤y.|Every pair compares, but (0,1) lacks its reverse.'][i]
    Q('S4'+'abcde'[i],'order','Which descriptions hold on {0,1,2,3}?','Partial order|Linear order|Equivalence|Reflexive|Transitive',['4','034','3','234','0134'][i],[r.split('|')[0]+' Check antisymmetry as well.','Linearity requires a partial order and all comparisons. '+r.split('|')[1],r.split('|')[0]+' Equivalence needs loops, symmetry and transitivity.',('Missing (1,1).' if not i else 'All four loops occur.'),('Missing shortcut (1,3).' if i==2 else 'No two-step shortcut is missing.')],r,g=pairs(s.split()),nums=[37,38,43])
order='4132'
for i,rows in enumerate(['0100 1010 0001 1000','0100 1110 0001 1100','1110 1110 0001 1110','1111 1111 0001 1111','1111 1111 1111 1111']):
    opts=[]
    for j in [-1,0,5,9,15]:
        r=list(rows.replace(' ',''))
        if j>=0:r[j]=str(1-int(r[j]))
        opts.append((matrix(order,[''.join(r[k:k+4]) for k in range(0,16,4)]),j<0,'All rows agree with the pivot history.' if j<0 else f'Entry ({order[j//4]},{order[j%4]}) must be {1-int(r[j])}.'))
    q('S5-'+str(i),'war',f'Find M{i} with both axes 4,1,3,2.',opts,'Start with the five arrows in the specified order.|'+['Row 4 targets 1. Row 1 targets 4 and 3. Rows 3 and 2 each have one target.','Through 4, add (1,1) and (2,1).','Through 1, rows 4 and 2 now reach 4,1,3.','Through 3, add target 2 to rows 4,1 and 2.','Through 2, row 3 fills as well. R∗ contains all 16 pairs.'][i],g='R = {(1,3),(1,4),(2,4),(3,2),(4,1)}',level=1 if i<2 else 2)
hasse=fig('b a c g d e f','03 13 23 34 35 36',False,[(0,200),(130,200),(260,200),(130,100),(0,0),(130,0),(260,0)])
Q('S6','order','Select all complete rows of pairs for the illustrated order. x → yz denotes (x,y),(x,z).','a → agdef|b → bgdef|c → cgdef|g → gdef|d → d|e → e|f → f|a → ag|g → gabc','0123456','a reaches g and all upper points.|b reaches g and all upper points.|c reaches g and all upper points.|g is below all three maxima.|d is maximal.|e is maximal.|f is maximal.|Omits three shortcuts.|Those neighbours are lower.','Restore seven loops and six covers.|Each of three lower points reaches all three upper points via g. There are 22 pairs.',2,extra=dict(figure=hasse),nums=[40,41])
tokens='◇□☺'
groups=['◇□☺','◇□','◇☺','□☺','','◇□ □☺','◇□ ◇☺']
opts=[]
for i,b in enumerate(groups):
    edges={x+x for x in tokens}|{x+y for t in b.split() for x,y in product(t,repeat=2)}
    opts.append((pairs(sorted(edges)),i<5,['One complete block.','Only diamond and square merge.','Only diamond and smile merge.','Only square and smile merge.','Every block is a singleton.','Diamond reaches smile via square but lacks the shortcut.','Square reaches smile via diamond but lacks the shortcut.'][i]))
q('S7','order','Select all five equivalence relations on {◇,□,☺}.',opts,'Include all loops. A link forces its reverse.|Merge none, one of three pairs, or all three. Two overlapping merges force the full relation.',level=2,nums=[37],final='Identity, the three single-pair merges and the full product.')
# New problems
Q('W3','comp','On ℕ take g(x)=x+3 and f(x)=x². Find (f ∘ g)(2).','7|10|25|16|5','2','This reverses the order.|This doubles the intermediate value.|5 squared gives 25.|This squares twice.|This stops after g.','First g(2)=5.|Then f(5)=25.')
table={}
for i,(s,m) in enumerate([('132',3),('112',3),('321',4),('121',2),('222',3),('312',3)],1):
    id=f'X{i:02}'
    if id=="X06":
        Q(id,"class","Which equations hold for the inverse of f?",
          "f⁻¹(1) = b|f⁻¹(2) = a|f⁻¹(3) = a|f⁻¹(1) = c|f⁻¹(2) = c|f⁻¹(3) = b","024",
          "b is the unique input with output 1.|The output of a is 3. To recover 2, use c.|Only a maps to 3.|c has output 2, so the inverse sends 2 to c.|Reverse the arrow from c to 2.|b maps to 1, so it cannot be the source of 3.",
          "Check that each of 1, 2 and 3 occurs once.|Reverse the three arrows to find 1 ↦ b, 2 ↦ c and 3 ↦ a.",1,
          g="f maps a, b, c to 3, 1, 2 respectively. The codomain is {1,2,3}.",nums=[53,54,55])
        continue
    table[id]=(s,m)
    labels=['Injective','Onto','Bijective','Range size 2','Range size 1','Exactly one unused target']
    r=len(set(s))
    Q(id,'class','Which statements describe the function?',labels,['012','35','05','13','4','012'][i-1],[f'{r} distinct images for three inputs.',f'{m-r} targets go unused.',f'Bijection needs {m} distinct hits and {m} inputs.',f'The distinct digits are {sorted(set(s))}.',f'The outputs contain {r} different values.',f'Subtract {r} from {m} to get {m-r}.'],f'List distinct outputs to get {r} hits.|Compare with 3 for injectivity and {m} for surjectivity.',0 if i<3 else 1,g=f'f(a),f(b),f(c) = {",".join(s)} in {{1,…,{m}}}',nums=[53])
for i,(x,fun) in enumerate([(-2.4,'floor'),(-3.2,'ceiling'),(4.1,'floor'),(7,'ceiling')],7):
    v=[-3,-3,4,7][i-7]
    integer(f'X{i:02}','round',f'Find the {fun} of {x}.',[v,v+1,v-1,-v,0],f'Locate {x} between {floor(x)} and {ceil(x)} inclusive.|Take the '+('lower' if fun=='floor' else 'upper')+f' bound, {v}.',0)
integer('X11','rec','Find F(8) for Fibonacci with F(0)=0 and F(1)=1.',[21,13,34,8,55],'Add consecutive terms to reach F(6)=8 and F(7)=13.|Add 8 and 13 to get 21.')
integer('X12','rec','Find 5! / 3!.',[20,2,60,120,10],'Expand 5! as 5 × 4 × 3!.|Cancel 3! to obtain 20.')
integer('X13','args','h(x,y)=2x−y on ℤ × ℤ. Find h(−2,5).',[-9,1,9,12,-7],'Double the first coordinate to get −4.|Subtract 5 to get −9.')
integer('X14','args','Use index 0 for the first term of (7,2,8,4,9). Find f(3).',[4,7,2,8,9],'Index the entries from 0 to 4.|Index 3 selects the fourth value, 4.',0)
Q('X15','args','For A={1,4} ⊆ ℕ, which x give characteristic value 1?','0|1|2|3|4','14','0 is absent.|1 belongs.|2 is absent.|3 is absent.|4 belongs.','Test membership in A.|Only 1 and 4 belong.',0)
Q('X16','map','Which rules define ℕ → ℕ functions?','n−1|n²|n/2|⌊n/2⌋|2n+3','134','At 0 the output is negative.|Every natural square is natural.|1 gives a fraction.|Rounding down stays nonnegative.|Every output is positive integral.','Test zero and odd inputs.|Check that every remaining expression gives a unique nonnegative integer.',2)
Q('X17','comp','A,B,C distinct. f ∶ A → B, g ∶ B → C, h ∶ C → A. Which exist?','g ∘ f|f ∘ g|h ∘ g|f ∘ h|h ∘ f','023','B matches B.|C differs from A.|C matches C.|A matches A.|B differs from C.','Read the right-hand arrow first.|Compare its target set to the next source set.',2)
integer('X18','comp','On ℤ let g(x)=2−x, f(x)=3x². Find (f ∘ g)(5).',[27,-73,-27,9,147],'Evaluate 2−5=−3.|Square −3 before multiplying by 3 to obtain 27.',2)
integer('X19','class','f ∶ ℤ → ℤ, f(n)=7−n. Find f⁻¹(−5).',[12,-12,2,-2,5],'Solve 7−n=−5.|Rearranging gives n=12.',nums=[55])
Q('X20','size','Which rules are bijections from ℕ to the even naturals?','2n|2n+2|n|4n|2⌊n/2⌋','0','Each even target halves uniquely.|Zero is missed.|1 is odd.|2 is missed.|0 and 1 collide.','Include 0 among the targets.|Only doubling gives each even number a unique preimage.',2)
Q('X21','map','Which relations on {0,1} are functions?','{(0,0)}|{(0,1),(1,1)}|{(0,0),(0,1)}|∅|{(0,1),(1,0)}','14','Input 1 missing.|Both hit 1.|Input 0 splits.|Neither input occurs.|Each has a unique image.','Require both first coordinates.|Reject repeated first coordinates with different outputs.')
Q('X22','args','On A={2,4,6}, which lists in increasing input order give idₐ?','246|642|264|426|624','0','All inputs stay fixed.|2 goes to 6.|4 goes to 6.|2 goes to 4.|2 goes to 6.','The identity fixes every input.|Read off 2,4,6 unchanged.',0)
Q('E3','diag','In the diagonal listing, which index corresponds to (2,1)?','3|4|5|7|8','4','Sum two starts here.|Still sum two.|End of sum two.|First coordinate 1.|First coordinate 2 on diagonal three.','Three earlier diagonals use 1+2+3 indices.|Add 2 to the starting index 6.',2)

notes={6:'Describe a set using a membership condition.',9:'Start with the basis and close under the rules.',10:'Advance from the basis by repeated steps.',11:'A single missing element disproves inclusion.',13:'Form the set of all subsets.',14:'Keep members of either operand.',16:'Keep only members common to both sets.',18:'Remove all members of the second set.',37:'Check reflexivity, symmetry and transitivity.',38:'Check reflexivity, antisymmetry and transitivity.',40:'Omit loops and implied pairs.',41:'Read Hasse covers upwards.',43:'Check every pair for comparability.',48:'Use the case matching the current input.',50:'Use ordered pairs as arguments.',53:'Check distinct images and coverage of the codomain.',55:'Reverse a bijection to obtain its inverse.'}
from weekly import acts
for a in acts:
    for ref in a['sourceRefs']:
        for n in ref['slideNumbers']:
            if n in notes:ref['summaryNote']=notes[n]
# Check candidates against definitions, independently of their option marks.
def relation(A,r):
    refl=all((x,x) in r for x in A)
    sym=all((y,x) in r for x,y in r)
    anti=all((y,x) not in r for x,y in r if x!=y)
    trans=all((x,w) in r for x,y in r for z,w in r if y==z)
    po=refl and trans and anti
    return [po,po and all((x,y) in r or (y,x) in r for x,y in product(A,repeat=2)),refl and sym and trans,refl,trans]
D=list(product(tokens,repeat=2))
equivs=[r for mask in product((0,1),repeat=9) if relation(tokens,r:={e for e,z in zip(D,mask) if z})[2]]
assert len(equivs)==5
def oracle(id,a,p,ch):
    i=option_index(ch);v=ch['label'];j=ord(id[-1])-97
    if id.startswith('T3.1'):
        s=re.findall(r'\(([abcd]),(\d)\)',p['prompt'])
        b=Counter(x for x,y in s)
        return [all(b[x]==1 for x in 'abcd'),b['d']==0,b['d']==2,b['c']==0,b['a']==2][i]
    if id=='T3.2':
        # Witness family with siblings and a childless person.
        family={'a':'c','b':'c','c':'d','d':'e','e':'f'}
        return [family['a']==family['b'],'a' not in family.values(),set(family)<=set(family.values()),max(Counter(family.values()).values())==1,len({family['c']})>1][i]
    if id=='T3.3a':
        # y=n+1 has the unique integer solution y-1, natural iff y>=1.
        return [0-1>=0,1!=0,0+1==1,0-1>=0,0-1>=0][i]
    if id=='T3.3b':
        return [2+8!=3+7,all(n+0==n for n in range(12)),0+0>0,2+8==3+7,0+0==0][i]
    if id.startswith('T3.4'):
        # The two parity branches are arithmetic progressions. Determine coverage
        # and collisions from first terms and steps, including constant tails.
        fn=lambda n:[n+1,2*n,max(0,n-1),n//2,n+(-1 if n%2 else 1),42,n][i]
        starts=[fn(2),fn(3)];d=fn(4)-fn(2)
        def mult(y):return [fn(0),fn(1)].count(y)+sum((y>=b and (y-b)%d==0) if d else 2*(y==b) for b in starts)
        counts=[mult(y) for y in range(max(starts)+d+1)]
        inj=max(counts)<=1;onto=min(counts)>0 and d>0
        return [inj and not onto,onto and not inj,inj and onto and fn(0)!=0,not inj and not onto][j]
    if id.startswith('T3.5'):
        f=lambda n:2*n+1;g=lambda n:3*n-1
        # two values determine an affine expression
        return all(aff[i][0]*x+aff[i][1]==[f(f(x)),f(g(x)),g(f(x)),g(g(x))][j] for x in (1,2))
    if id.startswith('T3.6'):
        def gf(x):
            y=x-3 if x>10 else x*x
            return y+y%2
        if j:return tuple(map(int,re.findall('-?\\d+',v.replace('−','-'))))==(gf(-8),gf(11))
        # degree <=2 per branch. Three distinct test points suffice.
        return all(gf(x)==[x-2,x-3,x*x+1,x*x,x-2,x*x][i] for x in range(-8,20) if [x>10 and not x%2,x>10 and x%2,x<=10 and x%2,x<=10 and not x%2,x>10 and x%2,x<=10 and x%2][i])
    if id=='T3.7':
        swap=lambda n:n^1
        return [swap(0)==1 and swap(1)==0,all(swap(swap(n))==n for n in (0,1)),[swap(1),swap(0)]==[0,1],swap(0)==0,sum(swap(n)==1 for n in (0,1))==2][i]
    if id=='T3.8':
        starts=[(0,1),(1,0),(0,1),(0,2),(0,3)][i]
        return set(starts)=={0,1} and i!=2 # |x| has step 1 on each ray and collides
    if id.startswith('P3.1'):
        f=lambda n:n+1 if n<=5 else n-1;g=lambda n:3*n+2
        # Includes each breakpoint, and two points beyond the final affine break.
        return all([f(f(x)),f(g(x)),g(f(x))][j]==[x+2,x,x-2,3*x+3,3*x+1,3*x+5,3*x-1][i] for x in range(11) if [x<=4,x in (5,6),x>=7,x<=1,x>=2,x<=5,x>5][i])
    if id.startswith('P3.2'):
        def ok(t):return [len(set(t))==5,len(set(t))<5,len(set(t))==4,len(set(t))<4][j]
        if not i:return not any(ok(t) for t in product('1234',repeat=5))
        return ok(v[:5]) and (j!=3 or set(v[:5])==set(re.findall(r'\d',v[5:])))
    if id=='S1a':return all(isqrt(x)**2==x for x in map(int,v.split(',')))
    if id=='S1b':return [all(isqrt(k)**2==k for k in [25,36,38]),36<38<49,isqrt(25)**2!=25,isqrt(36)**2!=36,isqrt(38)**2==38][i]
    if id=='S1c':
        return all([n*n,(n+1)**2,2*n,n*n,4*n*n][i]==n*n for n in (0,1,2))
    if id=='S2a':return set([range(4,21,2),range(8,41,2),range(4,21),[2*n+4 for n in range(9)],range(6,21,2)][i])==set(range(4,21,2))
    if id=='S2b':
        # Reduce sign patterns and test fractional versus integral representatives.
        return all([m*n>0,F(m,n)>0,m*n>=0,True,F(m,n).denominator==1 and F(m,n)>0][i]==(F(m,n)>0) for m,n in product(range(-2,3),repeat=2) if n)
    if id.startswith('S3'):
        z=frozenset();b=frozenset('b');X={'Joe',b,z};Y={'Joe','b'};Z={z}
        P={frozenset(s) for k in range(3) for s in combinations(Y,k)}
        return [set(),Z,Y,{'Joe',b},Y|Z][i]==[Y&Z,(X|P)&Z,(Z-X)|Y][j]
    if id.startswith('S4'):return relation('0123',set(re.findall(r'\((\d),(\d)\)',a['givens'])))[i]
    if id.startswith('S5'):
        r={(1,3),(1,4),(2,4),(3,2),(4,1)}
        for k in [4,1,3,2][:int(id[-1])]:r|={(x,y) for x,z in r for w,y in r if z==k==w}
        return readmatrix(v)==[''.join(str(int((x,y) in r)) for y in [4,1,3,2]) for x in [4,1,3,2]]
    if id=='S6':
        f=a['figure'];nodes=[n['label'] for n in f['nodes']]
        r={(nodes[int(e['from'])],nodes[int(e['to'])]) for e in f['edges']}
        assert r=={('g',x) for x in 'def'}|{(x,'g') for x in 'abc'}
        r|={(x,z) for x,y in r for w,z in r if y==w}
        return set(v.split()[-1])=={v[0]}|{y for x,y in r if x==v[0]}
    if id=='S7':return set(re.findall(r'\((.),(.)\)',v)) in equivs
    if id=="X06":
        x,y=re.fullmatch(r"f⁻¹\((\d)\) = ([abc])",v).groups()
        return dict(zip("abc","312"))[y]==x
    if id in table:
        s,m=table[id];r=len(set(s))
        return [r==3,r==m,r==m==3,r==2,r==1,m-r==1][i]
    if id in ('X07','X08','X09','X10'):
        x=F(p['prompt'].split()[-1][:-1])
        return int(v)<=x<int(v)+1 if 'floor' in p['prompt'] else int(v)-1<x<=int(v)
    if id=='X11':return int(v)==sum(comb(7-k,k) for k in range(4))
    if id=='X12':return int(v)==factorial(5)//factorial(3)
    if id=='X13':return int(v)==2*(-2)-5
    if id=='X14':return int(v)==[7,2,8,4,9][3]
    if id=='X15':return int(v) in {1,4}
    if id=='X16':return all((z:=[n-1,n*n,F(n,2),n//2,2*n+3][i])>=0 and int(z)==z for n in (0,1,2))
    if id=='X17':
        types={'f':'AB','g':'BC','h':'CA'}
        return types[v[0]][0]==types[v[-1]][1]
    if id=='X18':return int(v)==3*(2-5)**2
    if id=='X19':return 7-int(v)==-5
    if id=='X20':
        # Doubling has inverse y/2. Others have a collision or a missed/odd value.
        vals=[[2*n,2*n+2,n,4*n,2*(n//2)][i] for n in range(4)]
        return len(set(vals))==4 and {0,2}<=set(vals) and all(x%2==0 for x in vals)
    if id=='X21':return sorted(re.findall(r'\((\d),',v))==['0','1']
    if id=='X22':return all(x==int(y) for x,y in zip([2,4,6],v))
    if id=='W3':return int(v)==(2+3)**2
    if id=='E3':return int(v)==[(a,n-a) for n in range(4) for a in range(n+1)].index((2,1))
    raise ValueError(id)
finish('T3.1a T3.1b T3.1c T3.2 T3.3a T3.3b T3.4a T3.4b T3.4c T3.4d T3.5a T3.5b T3.5c T3.5d T3.6a T3.6b T3.7 T3.8 P3.1a P3.1b P3.1c P3.2a P3.2b P3.2c P3.2d S1a S1b S1c S2a S2b S3a S3b S3c S4a S4b S4c S4d S4e S5-0 S5-1 S5-2 S5-3 S5-4 S6 S7',oracle)
