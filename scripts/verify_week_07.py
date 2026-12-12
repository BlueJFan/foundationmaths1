"""Week 7 manuscript. Run with --write to compile, without flags to audit."""
from weekly import *
init(7,'Trees','graphs that are trees, and graphs that are not trees|basic terminology for rooted trees|important special strees|balanced trees|n-ary trees|full n-ary trees|binary search trees for linearly ordered lists|tree traversal algorithms|preorder traversal|inorder traversal|postorder traversal','Test connectivity and cycles.|Use relatives, heights and child counts to build trees.|Compare keys and trace all three traversals.|Revisit probability and graph isomorphism.')
from weekly import acts,cs,slides,base,lesson

def graph(v,edges,xy,labels=None):
    return fig(labels or list(v),[(v.index(a),v.index(b)) for a,b in edges.split()],False,xy)

def tree(spec,labels=None):
    # Each token gives a parent followed by its children in left-to-right order.
    kids={s[0]:s[1:] for s in spec.split()}
    xy={}
    def place(x,h):
        children=[place(y,h+1) for y in kids.get(x,'')]
        if children:u=(children[0]+children[-1])/2
        else:u=90*len([a for a in xy if a not in kids])
        xy[x]=(u,90*h)
        return u
    place(spec[0],0)
    v=sorted(xy)
    return graph(v,' '.join(x+y for x in kids for y in kids[x]),[xy[x] for x in v],labels)

def card(k,ns,title,idea,rule,note,trap,cue,d,caps):
    concept(k,ns,title,idea,rule,note,trap,cue,'',caps,d,6)
card('tree',[137,138],'Recognising trees','There is just one simple route between any two vertices.',
     'A tree is a connected simple graph with no simple cycles. Removing any edge disconnects it. Adding a new edge between existing vertices creates a cycle.',
     'For n vertices, count n − 1 edges and check connectivity.','An unmarked crossing is no junction. A forest can have several components.',
     'Check simple, connected and acyclic.',tree('abc'),'Start with three vertices.|Join a to b. Vertex c is still isolated.|Join c to a. All pairs have a unique simple path. Adding bc would close a triangle.')
card('kin',[139,140,141,147],'Root and relatives','Choose a root and follow branches down.',
     'Rooted isomorphisms preserve the root, edges and non-edges. The nearer endpoint of an edge is the parent, the other its child. Siblings share a parent. Childless vertices are leaves, others internal. Ancestors precede v on its root path. Descendants have v as ancestor.',
     'The subtree at v includes v, all descendants and all edges incident to those descendants.',
     'Exclude v itself from both relatives lists. Include it in its subtree.','Trace up for ancestors and down for descendants.',tree('abc bde'),
     'Choose a as root.|2~b and c share parent a.|4~d and e are children of b. Their ancestors are b and a. The subtree at b stops above the edge to a.')
card('depth',[144,145,146],'Levels and balance','Measure depth in edges from the root.',
     'The level of a vertex is its root path length. Height is the maximum level. A rooted tree of height h is balanced if all leaves are at level h or h − 1.',
     'Root level = 0.','Check every leaf, even one hanging directly from the root.','Compare the shallowest leaf with h − 1.',tree('abc bd de'),
     'The root a has depth zero.|2~b and c are one step down.|3~Reach d at level two.|4~e makes height three. Leaf c is at level one, so balance fails.')
card('full',[148,149],'Full m-ary trees','Count children at each branching point.',
     'In an m-ary tree each internal vertex has at most m children. In a full m-ary tree each has exactly m. Full binary means one left and one right child per internal vertex.',
     'With i internal vertices, full gives mi edges, mi + 1 vertices and (m − 1)i + 1 leaves.',
     'Ignore the parent edge when counting children. Balance and fullness are separate conditions.','Full gives mi + 1 vertices including the root.',tree('abc cde'),
     'Count a once as root.|2~Its two children account for two more vertices.|4~c has two children too. Two internal vertices give five vertices in total.')
card('syntax',[142,143],'Syntax trees','Work from the last operation inwards.',
     'Place the outer operator at the root. Its ordered children represent operands, recursively. A unary minus has one child. Leaves hold variables or constants.',
     'Here (−x) × y has three edges.','Use a separate leaf for each occurrence of a variable.','Split at the outer operation. Keep operand order.',tree('abc bd',list('×−yx')),
     'Multiplication combines the two expressions.|2~The first operand is negated and the second is y.|3~Attach x to unary minus. Only x changes sign.')
card('bst',[150,151,152,153,160,161],'Binary search trees','First item at the top. Compare each new item from there.',
     'For a list L with a linear order ≺, every left subtree label is smaller and every right subtree label larger than its root. Paths respect listing order. Insert at the first empty slot. Compare words left to right at the first difference, putting a proper prefix first.',
     'Successful search at level k uses k + 1 comparisons.','Count each existing key inspected, including a match. An empty slot costs no comparison.',
     'Smaller goes left. Count visited keys.',graph('abcd','ab ac cd',[(180,0),(60,95),(300,95),(220,190)],list('5287')),
     'Insert 5 first.|2 is smaller so it goes left.|8 exceeds 5 so it goes right.|7 exceeds 5 but precedes 8. It becomes the left child of 8.')
small=tree('abcd bef')
card('order',[162,163,164,165],'Tree traversal','Visit each vertex once. The timing of each root changes the order.',
     'Traverse child subtrees recursively from left to right. Visit the root first in preorder, after the leftmost subtree in inorder, and last in postorder.',
     'Here preorder is abefcd, inorder ebfacd and postorder efbcda.',
     'Inorder places the root after just the first subtree even with three children. A sole child comes first.','Root first, after first subtree, or last.',small,
     'Start at a to plan an inorder visit.|3~The first child is b. Finish its subtree before visiting a.|4~e is a leaf. Visit e then b.|5~Finish with f, return to a, then visit c and d.')
previous('ind',5,'ind',[89,97],'Multiply independent probabilities, then sum disjoint outcomes.')
previous('bayes',5,'bayes',[98],'Divide the joint mass by all prediction mass.')
previous('deg',6,'deg',[115],'Sum degrees and halve to count edges.')
previous('cycle',6,'cycle',[122],'Repeat no edge. Hamiltonian covers each vertex once before closing.')
previous('iso',6,'iso',[128,130],'Preserve every pair or find a differing invariant.')

# Keep the two revision topics together on the final page.
def combine(k,others,title,cue):
    c=cs[k]
    c.update(title=title,estimatedMinutes=8)
    c['cheat']['text']=cue
    for name in others:
        add=cs.pop(name)
        c['courseRule']+=' '+add['courseRule']
        c['sourceRefs']+=add['sourceRefs']
combine('ind',['bayes'],'Weighted outcomes','Multiply along branches. Condition on all positive reports.')
combine('deg',['cycle','iso'],'Edges and cycles','Halve degree sums. Check edge reuse and preserved pairs.')
# Each authored key is checked against a predicate on the printed choice.
tests={}
def ask(i,c,prompt,labels,answers,why,predicate,reason,**kw):
    tests[i]=predicate
    if c in ('cycle','iso'):
        kw['nums']=[122] if c=='cycle' else [128,130]
        kw['trap']='Simple forbids edge reuse, even backwards.' if c=='cycle' else 'Matching degrees alone cannot prove isomorphism.'
        c='deg'
    if isinstance(labels,str):labels=labels.split('|')
    if isinstance(reason,str):reason=dict(zip(labels,reason.split('|'))).__getitem__
    q(i,c,prompt,[(s,s in answers,reason(s)) for s in labels],why,**kw)
def amount(i,c,prompt,values,right,why,calc,**kw):
    tests[i]=lambda s:arithmetic(s)==calc()
    calcq(i,c,prompt,right,values,why,**kw)
def view(d):return dict(extra=dict(figure=d))
def unpack(d):
    v={n['id']:n['label'] for n in d['nodes']}
    return list(v.values()),[(v[e['from']],v[e['to']]) for e in d['edges']]
def reach(E,a):
    seen={a}
    for _ in E:seen.update(v for e in E if seen.intersection(e) for v in e)
    return seen
def children(d):
    V,E=unpack(d)
    assert len(E)==len(V)-1 and len(reach(E,V[0]))==len(V) and len(set(y for x,y in E))==len(E)
    return {x:''.join(b for a,b in E if a==x) for x in V}
def ancestors(d,x):
    parents={b:a for a,b in unpack(d)[1]}
    result=''
    while x in parents:
        x=parents[x];result+=x
    return result
def visit(d,mode):
    kids=children(d)
    def walk(x):
        seq=[walk(y) for y in kids[x]]
        seq.insert([0,1,len(seq)][mode],x)
        return ''.join(seq)
    return walk(next(x for x in kids if not ancestors(d,x)))
def traverse(i,d,m,answer,**kw):
    name=['preorder','inorder','postorder'][m]
    rule=['Record each parent before starting its children.','Finish the first child subtree, visit its parent and then take the remaining children.','Record a parent only when all its children are done.'][m]
    choices=[answer]
    for j in [0,1,2]:
        if j!=m:choices.append(visit(d,j))
    for k in [1,len(answer)-2,2,0]:
        v=answer[:k]+answer[k+1]+answer[k]+answer[k+2:]
        if v not in choices:choices.append(v)
        if len(choices)==5:break
    def reason(s):
        if s==answer:return 'Every subtree follows the '+name+' rule.'
        j=next(k for k,x in enumerate(s) if x!=answer[k])
        return f'At visit {j+1} the rule requires {answer[j]} before {s[j]}.'
    block=''.join(x for x in answer if x=='b' or 'b' in ancestors(d,x))
    ask(i,'order',f'Which sequence gives the {name} traversal? Read one letter per visit.',choices,[answer],
        rule+f'|The subtree at b contributes {block}. Place a at position {answer.index("a")+1} and keep the other subtrees in order.',
        lambda s:s==visit(d,m),reason,nums=[162,163+m],level=2 if len(answer)>10 else 1,**view(d),**kw)

T=tree('abcd bef cgh dijk flmn hop jqr qst tu')
P=tree('abcd befg dhij eklm gn ho jpq mrs')
for m,z in enumerate(['abeflmncghopdijqsturk','eblfmnagcohpidsqutjrk','elmnfbgophcisutqrjkda']):
    traverse('T7.8('+ 'abc'[m]+')',T,m,z)
for m,z in enumerate(['abeklmrsfgncdhoijpq','kelrmsbfngacohdipjq','klrsmefngbcohipqjda']):
    traverse('P7.2('+ 'abc'[m]+')',P,m,z)

def relative(i,d,kind,x,correct,pool,why,level=0):
    kids=children(d)
    line=ancestors(d,x)
    target={'the root':{a for a in kids if not ancestors(d,a)},'internal':{a for a in kids if kids[a]},
            'leaves':{a for a in kids if not kids[a]},'children':set(kids[x]),'the parent':set(line[:1]),
            'siblings':set(kids.get(line[:1],''))-{x},'ancestors':set(line),'descendants':{a for a in kids if x in ancestors(d,a)},
            'in the subtree':{a for a in kids if x in ancestors(d,a) or a==x}}[kind]
    title=kind+(' of '+x if kind in ('children','the parent','siblings','ancestors','descendants') else ' at '+x if kind=='in the subtree' else '')
    def reason(s):
        if set(s)<=target:return f'{s} fits the requested role. '+why.split('|')[-1]
        y=sorted(set(s)-target)[0]
        return f'{y} fails the test. Its parent is {ancestors(d,y)[:1] or "absent"} and its children are {kids[y] or "absent"}.'
    ask(i,'kin','Identify '+title+'. Choose only groups in which every letter qualifies. Together the correct groups list the complete answer.',
        pool.split(),correct.split(),why,lambda s:set(s)<=target,reason,level=level,**view(d))
    assert set(correct.replace(' ',''))==target
for j,row in enumerate([
 ('the root','a','a','a b c d f','Look for a vertex without a parent.|Only a has no edge leading up.'),
 ('internal','a','abcd fhj qt','abcd fhj qt eg ik mn','Mark every parent.|The two easy ones to miss are q above s and t, and t above u.'),
 ('leaves','a','egik lmno prsu','egik lmno prsu qt dh fj','Cross off the nine parents.|The other twelve vertices have no child, including u below t.'),
 ('children','j','q r','q r s t u i','Follow one downward edge from j.|q and r are immediately below j.'),
 ('the parent','h','c','a b c g p','Take one edge upwards.|The edge ch ends at h from above.'),
 ('siblings','o','p','p h g i c','Find the parent h.|Its only other child is p.'),
 ('ancestors','m','f b a','f b a l n e','Trace upwards from m.|The successive parents are f, b and a.'),
 ('descendants','b','ef lmn','ef lmn b gh op','Start with the two child branches of b.|e terminates and f adds l, m and n.')]):
    relative('T7.2('+ 'abcdefgh'[j]+')',T,*row,level=int(j in (1,2,6,7)))

def sizes(i,d,prompt,items,good,why,**kw):
    counts={x:len(k) for x,k in children(d).items() if k}
    def evaluate(s):
        op,n=s.split()
        return {'full':set(counts.values())=={int(n)},'maximum':max(counts.values())==int(n),
                'distinct':len(set(counts.values()))==int(n),'internal':len(counts)==int(n)}[op]
    ask(i,'full',prompt+' “full m” means full m-ary. Maximum and distinct refer to child counts of internal vertices.',
        items,good.split('|'),why,evaluate,lambda s:s+' can be tested against the internal child counts '+', '.join(map(str,counts.values()))+' in alphabetical order.',**view(d),**kw)
sizes('T7.3',T,'Can this tree be full for any positive m? Choose the accurate findings.',
      'full 1|full 2|full 3|maximum 3|distinct 3|distinct 1','maximum 3|distinct 3',
      'Count three children at f, two at j and one at t.|No single positive m describes all internal vertices.')
# Classify each drawing independently so that the reason is assessed too.
common='1a 1c 2b 2d 3c 3e 4d 4f 5e'
def classify(i,name,d,truth,why,**kw):
    V,E=unpack(d)
    parts={frozenset(reach(E,x)) for x in V}
    cycle=len(E)>len(V)-len(parts)
    facts={'tree':len(parts)==1 and not cycle,'connected':len(parts)==1,'simple cycle present':cycle,
           'isolated vertex present':any(len(p)==1 for p in parts),'two components':len(parts)==2,'acyclic':not cycle}
    evidence=f'{len(V)} vertices, {len(E)} edges, {len(parts)} component(s). '
    def reason(s):
        if s=='tree':return why.split('|')[-1]
        if s=='isolated vertex present':return 'Singleton components contain '+(''.join(next(iter(p)) for p in parts if len(p)==1) or 'no vertices')+'.'
        if s in ('acyclic','simple cycle present'):return evidence+('An extra edge closes a cycle.' if cycle else 'No component has an edge to spare.')
        return evidence+'Reachable from '+V[0]+' are '+', '.join(sorted(reach(E,V[0])))+'.'
    ask(i,'tree',name+' — decide whether this graph is a tree. Select the true descriptions.',list(facts),truth.split('|'),
        why,facts.__getitem__,reason,**kw)
for j,extra in enumerate([' 2a',' 3b',' 2a 3b','']):
    d=graph('12345abcdef',common+extra,[(100+150*k,0) for k in range(5)]+[(25+150*k,160) for k in range(6)])
    classify('T7.1-G'+str(j+1),'G'+str(j+1),d,['tree|connected|acyclic','tree|connected|acyclic','connected|simple cycle present','two components|acyclic'][j],
        ['Follow a–2 to join the two chains.|All 11 vertices connect with ten edges, giving a tree.',
         'The edge b–3 joins the two chains.|All 11 vertices connect with ten edges, giving a tree.',
         'Trace 1,a,2,b,3,c,1.|This simple cycle rules out a tree even though all vertices connect.',
         'Starting at a reaches 1,c,3,e,5 but misses b.|The two chains are disconnected, ruling out a tree.'][j],sub='7.1',**view(d))
for j,(rows,edges,truth,why) in enumerate([
 ('00101 00011 10010 01100 11000','ac ae bd be cd','connected|simple cycle present','Read one triangular half.|a,c,d,b,e,a closes a cycle so this is no tree.'),
 ('01000 10101 01010 00100 01000','ab bc be cd','tree|connected|acyclic','Trace a,b,c,d and attach e to b.|Four edges connect all five with no cycle, giving a tree.'),
 ('01000 10100 01010 00100 00000','ab bc cd','two components|isolated vertex present|acyclic','The final row and column vanish.|e is isolated from the path a,b,c,d so this is no tree.')]):
    d=graph('abcde',edges,[(0,0),(150,0),(0,150),(150,150),(75,75)])
    grid=matrix('abcde',rows.split())
    assert readmatrix(grid)==[''.join(str(int(a+b in edges.split() or b+a in edges.split())) for b in 'abcde') for a in 'abcde']
    classify('T7.4-M'+str(j+1),'M'+str(j+1),d,truth,why,g=grid,sub='7.4',nums=[137,119])

def bound(i,c,prompt,values,b,why,calc,**kw):
    amount(i,c,prompt,values,b,why,calc,**kw)
    acts[-1]['parts'][0]['solution']['finalAnswer']+=' · Impossible under the stated constraints.'
bound('P7.1(a)','full','A full binary tree is requested with 15 leaves, all at depth 4. What exact leaf count does the depth condition force?',
      '8|15|16|30|31',16,'No early leaf is allowed, so each of levels 0 to 3 branches twice per vertex.|The fourth level has 2⁴ = 16 leaves. Fifteen is impossible.',lambda:len(list(product('LR',repeat=4))))
bound('P7.1(b)','depth','Can height 4 and at most three children per vertex accommodate 122 vertices? Find the sharp maximum.',
      '81|120|121|122|243',121,'Fill each level, including the root, up to depth four.|1 + 3 + 9 + 27 + 81 = 121, one short of 122.',lambda:sum(len(list(product('abc',repeat=h))) for h in range(5)))
bound('T7.5(b)','full','Test the request for nine leaves in a full binary tree of height 3. What is the greatest possible number?',
      '4|6|7|8|9|15',8,'Replacing an early leaf by two children increases the count until depth three.|Eight binary routes exhaust the capacity, so nine leaves are impossible.',lambda:len(list(product('LR',repeat=3))))

def profile(code):
    pending=[0];leaves=[];internal=[]
    for digit in code:
        h=pending.pop(0);n=int(digit)
        if n:internal.append(n);pending.extend([h+1]*n)
        else:leaves.append(h)
    leaves.extend(pending)
    return internal,leaves
def construct(i,request,options,answers,check,why):
    def reason(s):
        I,L=profile(s)
        return f'{len(I)} internal vertices have child counts {", ".join(map(str,I))}. The {len(L)} leaves span levels {min(L)} to {max(L)}.'
    ask(i,'full','Choose valid constructions for '+request+'.',options.split(),answers.split(),why,
        lambda s:check(*profile(s)),reason,g='Read each digit as a child count in breadth-first order, left to right from the root. All remaining vertices are leaves.',level=2,nums=[146,148,149])
construct('P7.1(c)','a balanced binary tree of height 3 with four internal vertices',
          '212002 2222 222 2022 22222 21202','212002 2222 21202',
          lambda I,L:max(I)<=2 and len(I)==4 and max(L)==3 and min(L)>=2,
          'Expand the queue level by level. In 212002 the left child has one child, the right has two.|Only the last grandchild branches again. Leaves at levels two and three meet the balance test. Moving that branch or filling the other side can also work.')
construct('T7.5(a)','a full binary tree with four internal vertices and five leaves',
          '2220002 2222 222 212002 22222 22022','2220002 2222 22022',
          lambda I,L:I==[2]*4 and len(L)==5,
          'Every branching digit must be 2.|Four such digits create eight children. Including the root gives nine vertices and five leaves.')
construct('T7.5(c)','a full binary tree of height 4 with nine leaves',
          '22222222 2222222 2222222002 222222222 22212222','22222222 2222222002',
          lambda I,L:set(I)=={2} and max(L)==4 and len(L)==9,
          'Start with eight leaves at depth three.|Expanding any one produces two children at depth four, giving nine leaves in all.')
# Syntax trees in prefix notation. Distinct unary and binary arities fix every edge.
def parse(s):
    it=iter(s.split())
    def rec():
        op=next(it)
        return (op,*(rec() for _ in range({'−':1,'+':2,'×':2,'/':2}.get(op,0))))
    t=rec();assert not list(it)
    return t
def syntax(i,expr,labels,target,reasons,why):
    ask(i,'syntax','Which tree represents '+expr+'? Give the nodes in preorder. Each − has one child, each other operator two.',
        labels,[labels.split('|')[0]],why,lambda s:parse(s)==target,reasons)
syntax('T7.6','((−x) × (y/(−x))) + (−y)',
       '+ × − x / y − x − y|+ × x / y − x − y|× − x + / y − x − y|+ × − x / − x y − y|− + × − x / y − x y',
       ('+',('×',('−',('x',)),('/',('y',),('−',('x',)))),('−',('y',))),
       'The plus joins a product and a negated y.|The first x has lost its minus.|The last operation would be multiplication.|The numerator and denominator are reversed.|This negates the entire sum.',
       'Split the outer plus into a product and −y.|The product starts with −x. Its other child is division with y above −x in the fraction.')
def bst(seq):
    # Recursive partition by first pivot, independent of insertion traces.
    if not seq:return {}
    v=seq[0];left=[x for x in seq if x<v];right=[x for x in seq if x>v]
    return {v:(next(iter(left),None),next(iter(right),None)),**bst(left),**bst(right)}
def comparisons(seq,x):
    B=bst(seq);v=seq[0];n=0
    while v!=None:
        n+=1
        if v==x:break
        v=B[v][int(x>v)]
    return n
def search(i,seq,x,n,path,**kw):
    amount(i,'bst',f'How many comparisons to locate or add {x}?','1|2|3|4|5|6',n,
        'Start at the first listed key. Take the smaller side left and larger side right.|Compare '+path+'.',
        lambda:comparisons(seq,x),g='Insert in order · '+', '.join(map(str,seq)),**kw)
L=[15,627,410,3,512,626]
def build(i,seq,labels,key,why,**kw):
    def errors(s):
        B=bst(seq)
        return [edge for edge in s.split() if B[seq[int(edge[0])-1]][int(edge[1]=='R')]!=seq[int(edge[2])-1]]
    ask(i,'bst','Which edges build the search tree? Number the items from 1 in list order. For example 1L2 puts item 2 left of item 1.',
        labels,[key],why,lambda s:not errors(s) and len(set(s.split()))==len(seq)-1,
        lambda s:('The first misplaced link is '+errors(s)[0]+'. '+why.split('|')[-1]) if errors(s) else 'Each item follows all its ancestor comparisons.',
        g='Insert · '+', '.join(map(str,seq)),**kw)
build('T7.7',L,'1R2 2L3 1L4 3R5 5R6|1R2 2L3 1L4 3R5 2R6|1R2 2L3 3L4 3R5 5R6|1R2 2L3 1L4 3L5 5R6|1R2 2R3 1L4 3R5 5R6',
      '1R2 2L3 1L4 3R5 5R6','15 gets 3 on its left and 627 on its right.|410 goes left of 627. From 410 go right to 512 and right again to 626.',nums=[152,153])
search('T7.7(a)',L,512,4,'15, 627, 410 and 512 to find the match',nums=[153,160])
search('T7.7(b)',L,408,3,'15, 627 and 410. Its empty left slot takes 408',nums=[153,161])
words='mathematics physics geography zoology meteorology geology psychology'.split()
build('W1',words,'1R2 1L3 2R4 2L5 3R6 4L7|1R2 1L3 2R4 2L5 3L6 4L7|1R2 1L3 2R4 2L5 3R6 4R7|1R2 1L3 2R4 3R5 3L6 4L7|1R2 1L3 2L4 2R5 3R6 4L7',
      '1R2 1L3 2R4 2L5 3R6 4L7','Compare first differing letters. Geography precedes mathematics, and geology follows geography.|Physics has meteorology on the left and zoology on the right. Psychology falls between physics and zoology.',
      nums=[151,154,159],extra=frames(graph('1234567','12 13 24 25 36 47',[(250,0),(420,100),(80,100),(520,200),(320,200),(180,200),(440,300)]),
      'Use list positions. Item 1 is the root.|Physics follows mathematics.|Geography comes earlier.|Zoology follows physics.|Meteorology lies between items 1 and 2.|Geology follows geography at their fourth letter.|Psychology follows physics but precedes zoology.'))
search('W2',words,'meteorology',3,'mathematics, physics and meteorology to find a match',nums=[160],
       extra=frames(graph('125','12 25',[(0,0),(110,90),(25,180)]),'Compare list item 1. The second letter sends us right.|Item 2 starts with p, so go left.|Item 5 matches. Include that comparison.'))
search('W3',words,'chemistry',2,'mathematics and geography. Both send chemistry left, into a free slot',nums=[161],
       extra=frames(graph('13C','13 3C',[(180,0),(90,90),(0,180)]),'Compare with item 1. c precedes m.|Compare with item 3. c precedes g.|The left slot is empty. Insert chemistry (C) without comparing again.'))
# Small-group revision
amount('S1','ind','Two independent dice give extra weight to 4 on the first and 3 on the second. Each favoured face has probability 2/7 and each other face 1/7. Find p(sum = 7).',
       '6/49|8/49|9/49|1/6|10/49',F(9,49),
       'List (1,6) through (6,1). Only (4,3) uses the two heavy faces.|Five pairs contribute 1/49 each and (4,3) contributes 4/49.',
       lambda:sum(F((1+(a==4))*(1+(b==3)),49) for a,b in product(range(1,7),repeat=2) if a+b==7),
       trap='The six pairs have unequal weights.')
for letter,boy,choices,exact in [('a',50,'1/32|1/16|1/10|31/32|5/32',F(1,32)),('b',51,'(49/100)^5|(51/100)^5|(49/100)^4|1/32|1−(49/100)^5',F(282475249,10**10))]:
    amount('S2('+letter+')','ind',f'Five independent births each give a boy with probability {boy}%. What is the probability of no boy?',
           choices,exact,f'All five must be girls. Each has probability {100-boy}/100.|Multiply that probability five times to get {float(exact):.9f}.',
           lambda b=boy:sum(prod(F(b if y else 100-b,100) for y in x) for x in product([0,1],repeat=5) if not any(x)),nums=[97],trap='No boy means every birth is a girl.',level=0)
amount('S3','ind','A phone maker succeeds with 60% of products. A report predicts success for 70% of successes and 40% of failures. Given a positive prediction, find the success probability.',
       '21/29|7/10|3/5|21/50|8/29',F(21,29),
       'Of 100 products expect 42 true positive reports and 16 false positives.|Condition on the 58 positives. The desired fraction is 42/58.',
       lambda:F(60*70,60*70+40*40),nums=[98],trap='Reverse the conditioning. Count false positives in the denominator.')
candidates=['ab bc de ef ad ad be cf cf','ad ae af bd be bf cd ce cf','ab bc de ef ad be cf','ab bc cd de ef fa','ab bc de ef ad ad be cf be']
def construction(i,goal,options,why,check):
    def degrees(s):return [s.count(x) for x in 'abcdef']
    ask(i,'deg','Which undirected graphs on a,b,c,d,e,f have '+goal+'? Each pair is an edge. Keep repetitions.',
        options,options[:2],why,lambda s:check(degrees(s)),lambda s:f'{len(s.split())} edges give degrees '+', '.join(map(str,degrees(s)))+'.')
construction('S4(a)','degree 3 everywhere',candidates,
             'Six degrees of three require nine edges.|The ladder with doubled outer rungs works. Joining each of a,b,c to all of d,e,f works too.',lambda D:D==[3]*6)
construction('S4(b)','four edges',['ad be cf bc','ab cd ef af','ad be cf','ab bc cd de ef','ad be cf bc ef'],
             'The six vertices may form separate components.|For example ad and the chain e,b,c,f give one plus three edges.',lambda D:sum(D)==8)
bound('S4(c)','deg','Could four undirected edges give four vertices of degrees 1, 2, 3, 4? How many edges does that degree sum require?',
      '3|4|5|6|10',5,'Add the degrees to get ten incident ends.|Every edge contributes two, so five edges would be required instead of four.',lambda:sum(range(1,5))//2)
cyclegraph=graph('abcde','ab bc ca cd da ae ed',[(100,155),(0,80),(100,0),(255,0),(255,155)])
def canon(s):
    s=s[:-1]
    return min(x[j:]+x[:j] for x in [s,s[::-1]] for j in range(len(x)))
def enumerate_cycles(d):
    V,E=unpack(d);found=set()
    def follow(s,unused):
        if len(s)>1 and s[-1]==s[0]:found.add(canon(s))
        for edge in unused:
            if s[-1] in edge:follow(s+next(x for x in edge if x!=s[-1]),unused-{edge})
    for v in V:follow(v,set(E))
    return found
cycles=enumerate_cycles(cyclegraph)
official='abca adca aeda badcb caedc baedcb bcadeab bcaedab'.split()
assert len(cycles)==8 and cycles==set(map(canon,official))
ask('S5-all','cycle','Which rows consist entirely of simple cycles? Together the valid rows list every distinct cycle up to rotation and reversal.',
    ['abca adca aeda','badcb caedc','baedcb','bcadeab bcaedab','abcdaea','acbadeca'],
    ['abca adca aeda','badcb caedc','baedcb','bcadeab bcaedab'],
    'Follow unused edges until the start is reached, allowing an intermediate return before continuing.|There are three triangles, two four-edge cycles and one five-edge cycle. The two orders through the triangles sharing a produce distinct six-edge cycles.',
    lambda s:all(x[0]==x[-1] and canon(x) in cycles for x in s.split()),
    'Three distinct triangles close.|Both use four different edges.|All five vertices occur once before closure.|a repeats but no edge repeats.|ae is traversed twice.|ec is missing and ac repeats.',
    level=2,sub='5',**view(cyclegraph))
ask('S5-H','cycle','Which cycle is Hamiltonian?','abca|badcb|caedc|baedcb|bcadeab|bcaedab',['baedcb'],
    'Ignore the closing copy of the start.|Only b,a,e,d,c contains the five vertices exactly once.',
    lambda s:canon(s) in cycles and sorted(s[:-1])==list('abcde'),
    'd and e are missed.|e is missed.|b is missed.|All five occur once before b closes.|a repeats before closure.|a is used twice inside the cycle.',sub='5',**view(cyclegraph))
iso=['ab bc cd ag gh hd ge ef fh be cf','12 28 87 71 13 24 75 34 46 65 53','ts sy yx xt tz sw xu zw wu uv vz']
def isos(v,w,e,f):
    target={frozenset(p) for p in f.split()}
    for perm in permutations(w):
        mapping=dict(zip(v,perm))
        if {frozenset(map(mapping.get,p)) for p in e.split()}==target:yield ''.join(perm)
valid=set(isos('abcdefgh','12345678',*iso[:2]))
assert '64283157' in valid and not any(isos('abcdefgh','xyzwvuts',iso[0],iso[2]))
def four(e):
    deg2=[x for x in set(e.replace(' ','')) if e.count(x)==2]
    a,b=deg2;pool={a}
    for _ in range(4):pool={y for p in e.split() for x,y in (p,p[::-1]) if x in pool}
    return b in pool
assert list(map(four,iso))==[False,False,True]
def triples():
    f=dict(nodes=[],edges=[],directed=False,alt='')
    for j,(V,E) in enumerate(zip(['ghefabcd','12345678','tszwvuxy'],iso)):
        xy=[(0,0),(240,0),(75,80),(165,80),(75,170),(165,170),(0,250),(240,250)]
        if j==0:V='ghefabcd';xy=[(0,0),(240,0),(80,120),(160,120),(0,250),(80,250),(160,250),(240,250)]
        g=graph(V,E,[(x+j*330,y) for x,y in xy])
        for n in g['nodes']:n['id']=str(j)+n['id']
        for e in g['edges']:
            for k in ['from','to']:e[k]=str(j)+e[k]
        f['nodes']+=g['nodes'];f['edges']+=g['edges'];f['alt']+=f' G{j+1}. '+g['alt']
    return f
ask('S6','iso','Which statements identify the matching pair and distinguish the third? A digit string lists the images of a through h in order.',
    'G1 → G2 via 64283157|G1 → G2 via 62483157|G1 → G2 via 64281357|Only G3 has a length-four path between its degree-two vertices|G2 and G3 are isomorphic',
    ['G1 → G2 via 64283157','Only G3 has a length-four path between its degree-two vertices'],
    'Map a through h to 6,4,2,8,3,1,5,7. The eleven edges give eleven distinct target edges, exhausting G2.|G3 has v,u,w,s,y. Four steps from a in G1 cannot reach d, so G3 is the odd one out.',
    lambda s:s[-8:] in valid if 'via' in s else (list(map(four,iso))==[False,False,True] if s.startswith('Only') else four(iso[1])==four(iso[2])),
    'All edges and non-edges agree.|ab would map to missing 62.|be would map to missing 41.|The degree-two endpoints v and y are joined via u,w,s.|The length-four property distinguishes them.',
    level=2,minutes=9,g='Left to right · G1, G2, G3. Edges in each graph are '+ ' / '.join(iso)+'.',**view(triples()))

# Fresh questions
D=tree('abcd bef dg ehi gj')
relative('X01',D,'in the subtree','b','b ef hi','b ef hi a dg cj','Include b itself.|e and f lie below it, and e contributes h and i.',1)
relative('X02',D,'siblings','i','h','a h f e g','Find the parent e.|Only h shares that parent.')
relative('X03',D,'ancestors','j','a d g','a d g b c e','Walk upwards from j.|The route is j,g,d,a. Exclude the starting vertex.')
sizes('X04',D,'Which counts are accurate?','maximum 3|maximum 2|full 3|internal 5|distinct 3|internal 6','maximum 3|internal 5|distinct 3',
      'a has three children. b and e have two, d and g one.|Five internal vertices realise three different positive child counts.')
def depthq(i,d):
    L={v:len(ancestors(d,v)) for v,k in children(d).items() if not k}
    ask(i,'depth','Which leaves prevent this tree from being balanced?','c|f|h|i|j',['c'],
        'The longest routes end at h,i,j on level three.|Only c falls below level two.',lambda s:L[s]<max(L.values())-1,
        lambda s:f'{s} is on level {L[s]}. The allowed levels are two and three.',**view(d))
depthq('X05',D)
for j,s in enumerate(['abehifcdgj','heibfacjgd','hiefbcjgda']):traverse(f'X0{6+j}',D,j,s)
amount('X09','full','A full 4-ary tree has seven internal vertices. How many leaves?',
       '21|22|28|29|4×7+1−7',22,'Seven parents account for 28 children.|Add the root, then subtract seven internal vertices.',lambda:1+sum(4-1 for _ in range(7)))
amount('X10','full','A full ternary tree has 46 vertices. How many internal vertices?',
       '14|15|16|23|31',15,'Each non-root occurs as one child.|Partition 45 children into groups of three.',lambda:next(i for i in range(46) if 1+3*i==46),level=0)
amount('X11','depth','What is the maximum total vertex count for a binary tree of height five?',
       '31|32|62|63|2^6−1',63,'Fill all six levels starting with level zero.|The level counts 1,2,4,8,16,32 sum to 63.',lambda:sum(2**i for i in range(6)))
amount('X12','full','Which expressions count edges in a full five-ary tree with 8 internal vertices?',
       '5×8|41−1|40|41|32|33',40,'Each child has one incoming parent edge.|Eight parents contribute five such edges each.',lambda:len(list(product(range(8),range(5)))),level=0)
search('X13',[20,7,24,12,9,18],9,4,'20, 7, 12 and 9 for a match',nums=[160])
search('X14',['pin','pine','pie','pit','pint'],'pink',4,'pin, pine, pit and pint before reaching an empty left slot',nums=[151,161],level=2)
build('X15',['rise','rip','riser','rim','river'],'1L2 1R3 2L4 3R5|1L2 1R3 2L4 3L5|1L2 1R3 2R4 3R5|1L2 2R3 2L4 3R5|1R2 1L3 2L4 3R5','1L2 1R3 2L4 3R5',
      'rip precedes rise, which is a proper prefix of riser.|rim precedes rip and river follows riser.',nums=[151,153],level=2)
syntax('X16','−((p + q)/r)','− / + p q r|/ − + p q r|− + p / q r|− / r + p q|/ + p q − r',
       ('−',('/',('+',('p',),('q',)),('r',))),
       'The entire quotient is negated.|Only the numerator is negated.|Addition replaces division below the minus.|The fraction is inverted.|Only the denominator is negated.',
       'Put unary minus at the top with division as its only child.|The numerator subtree adds p and q. The other child is r. Equivalent values need not give the same tree.')
for i,E,truth,why in [
    ('X17','ab bc ca de','two components|simple cycle present','a,b,c close a triangle. d and e form a separate pair.|Four edges on five vertices do not ensure connectivity.'),
    ('X18','ab ac ad ae','connected|tree|acyclic','Every leaf reaches the centre a.|There is no way back without reusing an edge, so the star is a tree.')]:
    classify(i,'Five vertices',graph('abcde',E,[(120,120),(0,0),(240,0),(0,240),(240,240)]),truth,why,level=0)
ask('X19','tree','Which single edge deletions leave a tree?','ab|ac|bc|cd|de',['ab','ac','bc'],
    'Find triangle abc. All three of its edges have an alternate route.|Removing one opens the triangle while keeping the tail attached.',
    lambda s:len(reach([e for e in 'ab ac bc cd de'.split() if e!=s],'a'))==5,
    'a reaches b via c.|a reaches c via b.|b reaches c via a.|The tail d,e breaks away.|e becomes isolated.',**view(graph('abcde','ab ac bc cd de',[(0,0),(0,160),(140,80),(270,80),(400,80)])))
ask('X20','depth','A chain has 13 vertices. Which heights can result from choosing its root?',
    '5|6|9|12|13',['6','9','12'],'Number vertices 0 through 12. At position k the farther end is max(k,12 − k).|The middle gives six and an end gives twelve. Each intermediate distance occurs.',
    lambda s:int(s) in {max(abs(i-j) for i in range(13)) for j in range(13)},
    'Even the centre needs six.|Root at position six.|Root at position three.|Choose an end.|A path cannot exceed twelve edges.',level=2)
amount('X21','order','In the illustrated postorder, which visit number belongs to b? Start at 1.',
       '1|3|4|5|6',5,'b heads the leftmost subtree, so that subtree completes first.|h,i,e,f precede b, making it fifth.',lambda:visit(D,2).index('b')+1,**view(D))
amount('X22','kin','How many rooted isomorphisms take the tree shown to itself? Ignore left-to-right placement.',
       '1|2|4|6|8',2,'Fix a and distinguish its children by their child counts.|b and c are fixed. Only the two leaves under b can swap.',lambda:sum(p[0]=='a' for p in isos('abcde','abcde','ab ac bd be','ab ac bd be')),**view(tree('abc bde')),nums=[139],level=2)
def verify(i,a,p,ch):
    assert p['scope']=='unmarked' and p['mockEligible']==(p['origin']!='worked')
    if p['origin']=='official':
        assert p['sourceRefs'][0]['question']==i[1:].split('-')[0] and p['sourceRefs'][1]['sourceFile'].startswith('Solutions')
    return tests[i](ch['label'])
# Cross-check the printed permutations in both solution files against the reconstructed trees.
for d,key in [(T,'tutorial_exercises'),(P,'practice_work')]:
    sol=(base/f'Solutions_to_{key}_7.md').read_text(encoding='utf8')
    for j in range(3):assert ', '.join(visit(d,j)) in sol
assert children(P)==dict(zip('abcdefghijklmnopqrs',['bcd','efg','','hij','klm','','n','o','','pq','','','rs','','','','','','']))
assert children(T)==dict(zip('abcdefghijklmnopqrstu',['bcd','ef','gh','ijk','','lmn','','op','','qr','','','','','','','st','','','u','']))
expected='T7.1-G1 T7.1-G2 T7.1-G3 T7.1-G4 T7.3 T7.4-M1 T7.4-M2 T7.4-M3 T7.6 T7.7 T7.7(a) T7.7(b) S1 S2(a) S2(b) S3 S4(a) S4(b) S4(c) S5-all S5-H S6'
for prefix,n in [('P7.1',3),('P7.2',3),('T7.2',8),('T7.5',3),('T7.8',3)]:
    expected+=' '+' '.join(prefix+'('+letter+')' for letter in 'abcdefgh'[:n])
acts.sort(key=lambda a:('WTPSX'.index(a['parts'][0]['id'][0]),a['parts'][0]['id']))
notes={
89:'Add the probabilities of distinct event outcomes.',97:'Multiply the probabilities of independent events.',
98:'Use both branches of the evidence when reversing a conditional probability.',
115:'Each undirected edge contributes two ends to the degree sum.',
119:'Read row i as source and column j as destination.',
122:'A simple cycle closes without reusing an edge. Hamiltonian cycles cover every vertex once.',
128:'Test a bijection on edges and non-edges.',130:'An invariant survives every isomorphism.',
137:'Connectivity and absence of simple cycles give a unique simple path.',
138:'Compare the connected trees with cyclic or disconnected drawings.',
139:'Choose a root and preserve it when testing rooted isomorphism.',
140:'Identify relatives by tracing parent and child edges.',
141:'The worked family tree excludes a vertex from its own ancestors.',
142:'Trees can model syntax, search and decisions.',143:'Make each operand a subtree below its operator.',
144:'Count edges from the root, starting at zero.',145:'Take the maximum vertex level.',
146:'Test every leaf against the last two levels.',147:'A subtree includes its own root and all descendants.',
148:'Distinguish at most m from exactly m children.',149:'Count one root plus m children per internal vertex.',
150:'A list can have a linear order without being sorted.',151:'Compare words at the first difference or by proper prefix.',
152:'Check all left and right subtree keys against the pivot.',153:'Insert by comparing from the root until a slot is free.',
154:'The first two words establish the root and its right child.',159:'Insert psychology below zoology after three comparisons.',
160:'A successful search counts the final match.',161:'Stop comparing at the last occupied position.',
162:'Apply the same visit rule recursively to every subtree.',163:'Visit the parent before its children.',
164:'Visit the root immediately after the leftmost subtree.',165:'Finish all child subtrees before the parent.'}
for obj in [*cs.values(),*acts,*[a['parts'][0] for a in acts]]:
    for ref in obj['sourceRefs']:
        if ref['slideNumbers']:ref['summaryNote']=notes[ref['slideNumbers'][0]]

finish(expected,verify)
