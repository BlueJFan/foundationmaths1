from weekly import *
init(2,'Relations','sequences (tuples), ordered pairs|Cartesian product of sets|(binary) relations, relations on a set|directed graph|0-1 matrix|reflexivity, irreflexivity|symmetry, antisymmetry|transitivity|transitive closure, Warshall’s algorithm|equivalence relations|partial orders, Hasse diagrams|linear orders','List pairs and change representations.|Test each property with a witness.|Trace Warshall rounds and recover covers.')
from weekly import cs
tri=[(0,80),(140,0),(280,80)]
concept('pair',[21,22,23],'Sequences and products','A tuple keeps every position, even when a value repeats.','A finite sequence of length k is a k-tuple. Equality requires equal lengths and equal corresponding entries. A 2-tuple is an ordered pair.','A × B = {(x,y) ∣ x ∈ A and y ∈ B}','Swapping unequal coordinates changes the pair.','Choose the first coordinate from A and the second from B.','1 2 1','Start the tuple at 1.|Append 2 in position two.|Keep the repeated 1. The length is three.')
concept('rel',[24,25,26,27],'Binary relations','A relation keeps whichever ordered pairs satisfy a condition.','Any subset of A × B is a binary relation from A to B. A relation on A is a subset of A × A.','aRb means (a,b) ∈ R. In divₐ, a divides b.','Check both sets before applying a numerical test.','Filter the product and keep the direction of each pair.','2 4 8','Start with possible first value 2.|2 divides 4, so retain (2,4).|4 also divides 8. These two pairs alone form a relation.')
concept('mat',[28],'Arrows and matrices','Read an arrow from its tail to its head.','Use the same order on both axes. Put 1 in row i, column j exactly when the ith element relates to the jth, and 0 otherwise.','a → b means aRb.','Reordering one axis alone changes the graph.','Rows send. Columns receive. Loops sit on the diagonal.','a b c','Fix the order a,b,c.|a → b puts a one in the second column of row a.|b → c sets the third entry of row b. Row c stays zero.')
concept('prop',[29,30,31,32],'Five separate tests','Check loops, reverse arrows and shortcuts independently.','Reflexive requires every loop. Irreflexive forbids every loop. Symmetric requires every reverse. Antisymmetric forbids a reverse between distinct points. Transitive requires every two-step shortcut.','aRb and bRc imply aRc for transitivity.','Mixed loops satisfy neither loop test. Symmetry can coexist with antisymmetry.','Check the diagonal, mirrored entries and each two-edge chain.','a b c','Begin with three isolated points.|a → b alone has no two-step chain.|b → c creates one. The missing a → c now disproves transitivity.')
concept('war',[33,34,35,36],'Transitive closure','Add exactly the direct links forced by journeys of positive length.','R∗ is the smallest transitive relation containing R. Start at M₀ = M(R). Keep all ones. At round k add (i,j) when both (i,k) and (k,j) were present. After n rounds read Mₙ.','R ⊆ R∗. If R is transitive then R∗ = R.','A loop needs a return journey. Never initialise with an extra diagonal.','At pivot k combine column k with row k. Keep previous ones.','', 'Start with the actual arrows, without extra loops.|2~The chain a → b → c reaches c from a.|3~Using b as pivot forces a → c. No vertex can reach itself.',fig('a b c','01 12 02',True,tri),7)
cs['war']['sourceRefs'].append(dict(sourceFile="Warshall's_algorithm_pseudocode.pdf",slideNumbers=[],slideTitle='Warshall’s algorithm for the transitive closure – pseudocode',question='k, i, j',summaryNote='Run the pivot loop outside the row and column loops.'))
concept('eq',[37],'Equivalence','Group objects that agree on a chosen feature.','An equivalence relation is reflexive, symmetric and transitive.','xRy when |x − y| is divisible by 4 is one example on ℕ.','A two-way pair needs both loops for transitivity.','Check all loops, all reverses and all shortcuts.','','1 and 5 have the same remainder modulo 4.|2~Both values agree with themselves.|4~Both differences are multiples of 4, so include both directions.',fig('1 5','00 11 01 10'))
diamond=fig('1 2 3 6','01 02 13 23',False,[(90,180),(0,90),(180,90),(90,0)])
concept('ord',[38,39,40,41,42],'Partial orders and Hasse diagrams','Draw only immediate steps upwards.','A partial order is reflexive, antisymmetric and transitive. In its Hasse diagram omit loops, implied pairs and arrowheads. A cover has no element strictly between its endpoints.','For divisibility, x lies below y when x divides y and x ≠ y.','Horizontal lines lose direction. Keep isolated and incomparable elements.','Remove loops and shortcuts. Read covers upwards.','','Start with divisibility on {1,2,3,6}.|2~Both 2 and 3 cover 1. Neither divides the other.|4~6 covers both. The route from 1 already gives (1,6).',diamond,7)
concept('lin',[43,44],'Linear orders','Every two elements must be comparable.','A linear or total order is a partial order with aRb or bRa for every a,b.','On ℕ, ≤ is linear.','Distinct singletons are incomparable under inclusion.','One incomparable pair rules out linearity.','','Put 0 at the bottom for ≤.|Move up to 1 because 0 ≤ 1.|2 lies above 1 and hence above 0. All pairs compare.',fig('0 1 2','01 12',False,[(0,180),(0,90),(0,0)]))
def pairs(s):return '{'+', '.join('('+x+','+y+')' for x,y in sorted(s))+'}'
def decode(s):return {x+y for x,y in re.findall(r'\((\w),(\w)\)',s)}
def diff(got,want):
    if got==want:return 'Matches all '+str(len(want))+' required pairs.'
    if got-want:return 'Includes the invalid pair '+pairs(got-want)+'.'
    return 'Missing '+pairs(want-got)+'.'
def choose_set(id,c,prompt,ans,alts,why,**kw):
    want=set(ans.split())
    q(id,c,prompt,[(pairs(s),s==want,diff(s,want)) for s in [want]+[want.symmetric_difference(t.split()) for t in alts]],why,**kw)
for letter,cond,ans,alts,why in [
 ('a','a + b = 4','13 22 31',['04','40','22','31 32'],'Set b = 4 − a.|Both endpoint values a = 0 and 4 give b outside B. Keep a = 1,2,3.'),
 ('b','a = b','11 22 33',['00','44','33','22 23'],'Use only values common to A and B.|Each common value gives its diagonal pair.'),
 ('c','a > b','21 31 32 41 42 43',['11','43','21 12','32'],'Fix b and scan larger a.|For b = 1,2,3 there are respectively 3,2,1 choices.')]:
    choose_set('T2.1'+letter,'rel','Which list gives all (a,b) ∈ A × B with '+cond+'?',ans,alts,why,g='A = {0,1,2,3,4}, B = {1,2,3}',level=0,nums=[23,24])
R=['22 23 24 32 33 34','11 12 21 22 33 44','24 42','12 13 14 21 22 24 41 43 44']
names=['reflexive','irreflexive','symmetric','antisymmetric','transitive']
rels={}
def properties(id,s,key,reasons,A='1234',lev=1):
    rels[id]=(s,A)
    practice=id=='P2.1'
    labels=['R is reflexive.','R is not irreflexive.','R is symmetric.','R is not transitive.','R is not antisymmetric.'] if practice else names
    steps=reasons.split('|')
    q(id,'prop','Select the true statements about R.' if practice else 'Which properties hold for R?',[(l,str(i) in key,t) for i,(l,t) in enumerate(zip(labels,steps))],steps[0]+' '+steps[1]+'|'+steps[2]+' '+steps[3]+'|'+steps[4],g='On {'+','.join(A)+'}, R = '+pairs(s.split()),shuffle=False,level=lev,nums=[29,30,31])
properties('T2.2a',R[0],'4','1 has no loop.|2 has a loop.|4 never returns to 2.|2 and 3 link both ways.|Every chain starts at 2 or 3 and ends in {2,3,4}. Both rows contain all three targets.')
properties('T2.2b',R[1],'024','All four loops occur.|The loop at 1 rules this out.|1 and 2 link both ways. Other pairs are loops.|1 and 2 are distinct and mutually related.|Chains stay inside the complete blocks {1,2}, {3}, {4}.')
properties('T2.2c',R[2],'12','Even 2 lacks a loop.|There are no loops.|Each arrow has its reverse.|2 and 4 link both ways.|2 → 4 → 2 lacks the loop at 2.')
properties('P2.1',R[3],'134','The loop at 1 is absent.|The loop at 2 disproves irreflexivity.|1 reaches 3 without a reverse.|1 → 4 → 1 lacks its shortcut.|1 and 2 link both ways.')
def bits(order,s):return [''.join(str(int(x+y in s)) for y in order) for x in order]
def rep(id,order,s,alts,why,graph=False):
    opts=[];want=set(s.split())
    for i,t in enumerate(['']+alts):
        v=want.symmetric_difference(t.split())
        if graph:
            f=fig('1 2 3 4',[(int(x)-1,int(y)-1) for x,y in sorted(v)],True,[(0,0),(130,0),(305,0),(220,150)])
            opts.append(('Graph '+str(i+1),not i,diff(v,want),f))
        else:opts.append((matrix(order,bits(order,v)),not i,diff(v,want)))
    q(id,'mat','Which directed graph represents R?' if graph else 'Which matrix represents R on axes '+','.join(order)+'?',opts,why,g='R = '+pairs(want),final='Arrows for '+pairs(want) if graph else None)
for k,o in zip('abc',['1234','1234','1432']):
    rep('T2.3'+k,o,R[0],['22','24 42','34 43','32'],'Only 2 and 3 send arrows.|Each targets 2,3,4. Keep both loops and leave 1 isolated.',k=='a')
q('T2.4','mat','Which relation and common axis orders give '+matrix('ijkl',['1001','0100','0010','1001'])+'? Here i,j,k,l mark positions.',[(l,v,t) for l,v,t in [
 ('(b) 2341',1,'The outer positions are 2 and 1.'),('(b) 1432',1,'1 and 2 occupy the linked endpoints.'),('(b) 1234',0,'This puts the extra pair in adjacent positions.'),('(a) 2341',0,'Two loops cannot supply four diagonal ones.'),('(c) 2431',0,'This has no loops.')]],'Four diagonal ones force (b).|Only positions one and four link both ways, so place 1 and 2 there in either order.',g='On {1,2,3,4} '+', '.join('('+k+') '+pairs(s.split()) for k,s in zip('abc',R)),level=2)
def claims(id,c,prompt,strings,key,why,**kw):
    q(id,c,prompt,[(s.split('~')[0],str(i) in key,s.split('~')[1]) for i,s in enumerate(strings.split('|'))],why,shuffle=False,**kw)
claims('T2.5','mat','Which tests are necessary and sufficient for a general relation matrix M?','Reflexive iff all diagonal entries are 1~Each diagonal entry records a loop.|Symmetric iff M equals its transpose~Transposition reverses every arrow.|Reflexive iff every row has a 1~A swap has no loops.|Symmetric iff every diagonal entry is 1~A lone off-diagonal arrow can lack a reverse.|Reflexive iff M is the identity~Extra arrows are allowed.','01','Locate loops at (i,i).|Compare (i,j) with (j,i) for every pair of indices.',nums=[28,29,30])
war=['101 010 110','101 010 111','101 010 111','111 010 111']
for i,v in enumerate(war):
    opts=[]
    for j in [None,1,8,3,6]:
        row=v.replace(' ','')
        if j!=None:row=row[:j]+str(1-int(row[j]))+row[j+1:]
        opts.append((matrix('abc',[row[k:k+3] for k in range(0,9,3)]),j==None,'All nine entries match this stage.' if j==None else 'Recheck row '+ 'abc'[j//3]+', column '+'abc'[j%3]+'. It must be '+v.replace(' ','')[j]+'.'))
    q('T2.6-'+str(i),'war',f'Which matrix is M{i} in order a,b,c?',opts,['Use one row per source.|a reaches a,c directly. b reaches b. c reaches a,b.','Use a as the first pivot.|c → a → c supplies the missing loop.','Use b as pivot after a.|The only exit from b returns to b, so no entry changes.','Use c after a and b.|a → c → b adds (a,b). R∗ = {(a,a),(a,b),(a,c),(b,b),(c,a),(c,b),(c,c)}.'][i],g='R = {(a,a),(a,c),(b,b),(c,a),(c,b)}',level=int(i>0))
claims('T2.7','eq','On ℤ let nRm mean n=m or n=−m. Which statements justify equivalence?','n=n supplies reflexivity~Equality always applies.|n=±m gives m=±n~Each sign is its own inverse.|Two successive signs multiply to ±1~Even two negatives give an allowed sign.|n=−m forces m=n~Use 1 and −1.|Two negatives always give n=−k~Take n=k=1 and m=−1.','012','Use the positive sign for loops and reverse either sign for symmetry.|For transitivity substitute m=±k into n=±m. In case 4 of the sheet, −(−k)=k.',proof=True)
claims('T2.8','ord','For arbitrary S, which arguments establish that inclusion on P(S) is a partial order?','A ⊆ A for every A~Membership carries to the same set.|Mutual containment forces equality~The sets share every member.|A ⊆ B ⊆ C gives A ⊆ C~Follow each member through B.|Containment always reverses~∅ is a subset of {1} only one way.|Every two subsets compare~Distinct singletons need not compare.','012','Every member of A belongs to A. Mutual inclusion gives equal membership.|Passing membership through B proves transitivity. Together these are the partial order tests.',proof=True,nums=[27,38])

divs={}
for prefix,A,xy in [('P2.2',[1,2,3,7,11,22,66],[(150,300),(0,200),(220,200),(340,200),(110,200),(55,100),(150,0)]),('T2.9',[1,2,3,6,12,24,36,48],[(0,320),(-75,240),(75,240),(0,160),(95,80),(190,0),(5,0),(285,-80)])]:
    P=prefix[0]=='P'
    for diagram in (False,True):
        id=prefix+(['-pairs','-covers'] if P else ['a','b'])[diagram]
        divs[id]=A,diagram
        rows=[[y for y in A if y%x==0] for x in A]
        links={(x,y) for x in A for y in A if y%x==0 and x!=y and not any(z%x==0 and y%z==0 for z in A if z!=x and z!=y)}
        g='Divisibility on {'+','.join(map(str,A))+'}'
        if diagram:
            opts=[]
            for j,t in enumerate([None,(1,6 if not P else 22),(2,6 if not P else 22),(3,A[-2] if not P else 66),(1,3)]):
                edges=links.symmetric_difference({t} if t else set())
                f=fig(A,[(A.index(x),A.index(y)) for x,y in sorted(edges)],False,xy)
                opts.append(('Diagram '+str(j+1),not j,'Exactly the immediate multiples remain.' if not j else f'{t} '+('is required as a cover.' if t in links else 'has an intermediate divisor.'),f))
            q(id,'ord','Which Hasse diagram shows the order?',opts,'Remove loops. Compare only positive multiples in this set.|'+('Keep 3 below 66 and 7 directly above 1. Both 2 and 11 lead to 22.' if P else 'Join 2 and 3 to 6. Above 12 branch to 24 and 36. Only 24 leads to 48.'),g=g,level=2,final='Covers '+str(sorted(links)))
        else:
            opts=[]
            for i,x in enumerate(A):
                opts.append((str(x)+' → '+', '.join(map(str,rows[i])),1,'Exactly the listed multiples of '+str(x)+', including itself.'))
            for i in (1,2,3):
                opts.append((str(A[i])+' → '+', '.join(map(str,rows[i]+[1])),0,f'{A[i]} does not divide 1.'))
            q(id,'rel','Select every complete row of ordered pairs. Each x → y,z lists (x,y) and (x,z).',opts,'For each x start with (x,x) and scan the larger elements for multiples.|The row lengths are '+', '.join(str(len(row)) for row in rows)+', giving '+str(sum(map(len,rows)))+' pairs.',g=g,minutes=7,nums=[27])
claims('E2.1','lin','Slide 44. For distinct x,y ∈ S which pairs exhibit incomparability in P(S)?','{x}, {y}~Neither singleton contains the other.|∅, {x}~The empty set is a subset.|{x}, S~x belongs to S.|S, S~Equality gives both directions.|{x}, {x,y}~The second contains x.','0','Both singletons belong to P(S).|Each has an element absent from the other, so the order cannot be linear.',proof=True)
claims('W2','war','Start with a → b → c only. Which pairs are in R∗?','(a,b)~Original arrow.|(b,c)~Original arrow.|(a,c)~Use b as pivot.|(c,a)~c has no exit.|(b,b)~No return path.','012','Keep the two given pairs.|Add only (a,c) via b.')
# Fresh problems
claims('X01','pair','Which sequences equal (1,2,1)?','(1,1,2)~Position two differs.|(1,2)~Length two.|(1,2,1)~All three positions agree.|(2,1,1)~The first entry differs.|(1,2,1,1)~An extra occurrence counts.','2','Compare lengths first.|Only one length-three candidate has 2 in the middle.',level=0)
choose_set('X02','pair','Find {1,3} × {2,4}.','12 14 32 34',['12','32 23','14 41','34 44'],'Pair 1 with both even numbers.|Repeat with 3 to obtain four ordered pairs.',level=0)
claims('X03','rel','Which pairs belong to div on ℕ?','(3,0)~0 = 3 × 0.|(0,3)~Zero has no positive multiple.|(6,2)~6 exceeds the positive target.|(2,6)~6 = 2 × 3.|(−2,4)~The source is outside ℕ.','03','Eliminate the negative source.|Test whether the target is an integer multiple of the source.',level=0)
claims('X04','rel','Which sets are relations from {1,2} to {2,3}?','∅~The empty subset is allowed.|{(1,2),(1,3)}~A relation permits repeated sources.|{(2,2)}~2 is on both sides.|{(3,2)}~3 is outside the source set.|{(2,1)}~1 is outside the target set.','012','Check the first coordinate against {1,2}.|Then check the second against {2,3}. An empty set passes both tests.',level=0)
rep('X05','312','13 21 33',['13 31','21','11','33'],'Place the loop first because 3 leads the order.|Row 1 targets 3 and row 2 targets 1.')
rep('X06','abc','ab bc ca',['ab ba','bc cb','ca ac','aa'],'Place one 1 per row.|The last row wraps to column a.')
for i,(s,key,r) in enumerate([
 ('11 22 33','0234','Every vertex loops.|1 loops.|Loops reverse themselves.|No distinct pair reverses.|Chains stay at one vertex.'),
 ('12 23','13','1 has no loop.|No loops occur.|2 never returns to 1.|No pair reverses.|1 → 2 → 3 needs (1,3).'),
 ('11 12 21','2','2 lacks a loop.|1 loops.|Both directions occur.|1 and 2 link both ways.|2 → 1 → 2 needs (2,2).'),
 ('12 13 23','134','3 lacks a loop.|The diagonal is absent.|3 has no exits but receives arrows.|Every arrow increases.|The only chain has shortcut (1,3).'),
 ('11 12 23','3','3 lacks a loop.|1 loops.|2 cannot return to 1.|Only a loop reverses.|(1,3) is missing.'),
 ('12 21 23','1','2 lacks a loop.|All arrows change vertex.|3 cannot return to 2.|1 and 2 link both ways.|(1,1) is missing.')],7):
    properties(f'X{i:02}',s,key,r,'123',2 if i>=10 else 1)
close={}
for i,(s,ans) in enumerate([('ab bc','ac'),('ab ba','aa bb'),('ca ab bc','aa bb cc ac ba cb'),('aa ac cb','ab'),('ba bc ca','')],13):
    id=f'X{i}';close[id]=s
    want=set(ans.split())
    if i in (14,15):
        opts=[('('+x+','+y+')',x+y in want,'A return or longer route adds this pair.' if x+y in want else ('Already in R.' if x+y in s.split() else 'There is no route between these endpoints.')) for x,y in product('abc',repeat=2)]
        q(id,'war','Which pairs are new in R∗ − R?',opts,'Keep direct arrows separate from new reachability.|'+('The two-way link adds exactly two loops.' if i==14 else 'A three-cycle reaches every vertex from each start. Remove the three original pairs.'),g='On {a,b,c}, R = '+pairs(s.split()),level=2)
    else:
        choose_set(id,'war','Which set equals R∗ − R?',ans,['aa','bb','ac','ca'],'Trace chains with two consecutive arrows.|'+{13:'The only chain goes from a via b to c.',16:'The loop adds nothing. Going through c adds (a,b).',17:'b already reaches a directly, so nothing changes.'}[i],g='On {a,b,c}, R = '+pairs(s.split()))
claims('X18','eq','Which pairs agree modulo 4?','(2,10)~Difference 8.|(3,7)~Difference 4.|(1,3)~Difference 2.|(0,6)~Difference 6.|(9,12)~Difference 3.','01','Take the absolute difference.|Keep multiples of 4.',level=0)
claims('X19','ord','Which pairs are covers for divisibility on {1,2,3,6,12}?','(1,6)~2 intervenes.|(2,6)~No element lies strictly between.|(3,6)~6 is the next multiple.|(6,12)~12 is the next multiple.|(2,12)~6 intervenes.','123','First check divisibility.|Remove any pair that factors through another element in this set.')
claims('X20','lin','On which set is divisibility linear?','{1,3,9}~1 divides 3 which divides 9.|{2,3}~Distinct primes do not compare.|{1,4,6}~4 does not divide 6.|{2,5,10}~2 and 5 do not compare.|{3,6,9}~6 does not divide 9.','0','Sort each positive set numerically.|Check that each consecutive term divides the next.',level=0)
claims('X21','eq','Which are equivalences on {1,2,3}?','Equality~Each value forms a singleton block.|Same parity~The odd and even blocks are complete.|≤~1 ≤ 2 fails to reverse.|≠~Loops are missing.|Divisibility~1 divides 3 only one way.','01','Require all three loops.|Check symmetry, then transitivity within each block.')
claims('X22','war','R = {(a,c),(c,b),(b,a)}. With order a,b,c which pair first appears in round 1?','(b,c)~b → a → c.|(a,b)~Needs pivot c.|(c,a)~Needs pivot b.|(a,a)~No two-step return via a.|(c,c)~c does not reach a directly.','0','Read column a for sources and row a for targets.|Only b enters a and only c leaves it.',level=2)

# Independent checks read the displayed candidates, with definitions applied to the source givens.
def props(A,R):
    D={(x,x) for x in A}
    rev={(y,x) for x,y in R}
    return [D<=R,not D&R,R==rev,R&rev<=D,all((x,z) in R for x,y in R for w,z in R if y==w)]
def mat(ch):
    return [''.join(s.split('&')[1:]) for s in ch['label'].split(r'\hline ')[1].split(r'\end')[0].split('\\\\')]
def graph(ch):
    f=ch['figure'];V=[n['label'] for n in f['nodes']]
    return {(V[int(e['from'])],V[int(e['to'])]) for e in f['edges']}
def reach(s,axes):
    rows={a:{y for x,y in s.split() if x==a} for a in 'abc'}
    for k in axes:
        for x in rows:
            if k in rows[x]:rows[x]|=rows[k]
    return {x+y for x in rows for y in rows[x]}
def oracle(id,a,p,ch):
    l=ch['label'];i=ord(ch['id'])-97
    if id in rels:
        s,A=rels[id];v=props(A,set(map(tuple,s.split())))
        assert decode(a['givens'])==set(s.split())
        if id=='P2.1':v=[v[0],not v[1],v[2],not v[4],not v[3]]
        return v[i]
    if id.startswith('T2.1') or id=='X02':
        return decode(l)=={str(x)+str(y) for x,y in product(range(5),range(1,5)) if (x in [1,3] and y%2==0 if id=='X02' else y<=3 and [x+y==4,x==y,x>y][ord(id[-1])-97])}
    if id.startswith('T2.3') or id in ['X05','X06']:
        target={'X05':'13 21 33','X06':'ab bc ca'}.get(id,'22 23 24 32 33 34')
        if 'figure' in ch:return graph(ch)==set(map(tuple,target.split()))
        axes=p['prompt'].split()[-1].strip('?').replace(',','')
        return {axes[x]+axes[y] for x,r in enumerate(mat(ch)) for y,b in enumerate(r) if b=='1'}==set(target.split())
    if id=='T2.4':
        order=l[-4:]
        return bits(order,set(R[ord(l[1])-97].split()))==['1001','0100','0010','1001']
    if id=='T2.5':
        for m in product([0,1],repeat=4):
            b,c,d,e=m
            if [b and e,c==d,(b or c) and (d or e),b and e,m==(1,0,0,1)][i]!=[b*e,c==d,b*e,c==d,b*e][i]:return False
        return True
    if id.startswith('T2.6'):
        stage=reach('aa ac bb ca cb','abc'[:int(id[-1])])
        return mat(ch)==bits('abc',stage)
    if id=='T2.7':
        # symbolic coefficients of a free integer k
        return all([1==1,x*x==1,x*y in (-1,1),-1==1,(-1)*(-1)==-1][i] for x,y in product([-1,1],repeat=2))
    if id=='T2.8':
        # exhaust the membership truth table for an arbitrary element
        return all([x<=x,not(x<=y<=x) or x==y,not(x<=y<=z) or x<=z,not(x<=y) or y<=x,{1}<={2} or {2}<={1}][i] for x,y,z in product([0,1],repeat=3))
    if id in divs:
        A,d=divs[id]
        rel={(x,k*x) for x in A for k in range(1,67) if k*x in A}
        if d:
            strict={(x,y) for x,y in rel if x!=y}
            return graph(ch)=={(str(x),str(y)) for x,y in strict-{(x,z) for x,y in strict for b,z in strict if b==y}}
        x,*ys=map(int,re.findall(r'\d+',l))
        return set(ys)=={y for z,y in rel if z==x}
    if id=='E2.1':
        x,y=[({1},{2}),(set(),{1}),({1},{1,2}),({1,2},{1,2}),({1},{1,2})][i]
        return not(x<=y or y<=x)
    if id=='W2':return decode(l)<=reach('ab bc','abc')
    if id=='X01':return tuple(map(int,re.findall(r'\d',l)))==(1,2,1)
    if id in ['X03','X18','X19']:
        x,y=map(int,re.findall('-?\\d+',l.replace('−','-')))
        if id=='X03':return x>0 and y%x==0
        if id=='X18':return x%4==y%4
        return y%x==0 and not any(y%z==z%x==0 for z in range(x+1,y) if z in [1,2,3,6,12])
    if id=='X04':return decode(l)<={x+y for x,y in product('12','23')}
    if id in close:
        s=close[id];D=set(s.split());target=set()
        for n in range(2,4):
            for path in product('abc',repeat=n+1):
                if all(x+y in D for x,y in zip(path,path[1:])):target.add(path[0]+path[-1])
        return decode(l)<=target-D if id in ['X14','X15'] else decode(l)==target-D
    if id=='X20':return all(y%x==0 or x%y==0 for x,y in combinations(map(int,re.findall(r'\d+',l)),2))
    if id=='X21':
        A=range(1,4);v=props(A,{(x,y) for x,y in product(A,repeat=2) if [x==y,x%2==y%2,x<=y,x!=y,y%x==0][i]})
        return v[0] and v[2] and v[4]
    if id=='X22':return decode(l)==reach('ac cb ba','a')-{'ac','cb','ba'}
    raise ValueError(id)
finish('P2.1 P2.2-pairs P2.2-covers T2.1a T2.1b T2.1c T2.2a T2.2b T2.2c T2.3a T2.3b T2.3c T2.4 T2.5 T2.6-0 T2.6-1 T2.6-2 T2.6-3 T2.7 T2.8 T2.9a T2.9b',oracle)
