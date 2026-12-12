"""FC1 DFA manuscript and independent checks. Use --write to publish the JSON."""
from weekly import *
init(8,'Finite automata I','preliminaries|alphabets|words (aka strings)|languages|the 5 parts of a deterministic finite automaton (DFA): input alphabet, states, initial state, favourable states, transition function|ways of representing a DFA:|by a state transition diagram|by a transition table|how a DFA works on various inputs:|the computation|accepting/rejecting a word|languages and DFAs|what is the language of a DFA|how to find the language of a DFA (only comes with practice)|the language of DFA A6 on lecture slide 187 ?',
     'Distinguish symbols, words and sets of words.|Translate between transition tables and diagrams.|Track the unread suffix and decide acceptance.|Characterise a language by what each state remembers.')
from weekly import cs,acts,slides,base,lesson
file,title,page=slides[174]
assert page.strip().splitlines()[1]=='state transition diagrams'
slides[174]=(file,title+' state transition diagrams',page)
Psol=(base/'Solutions_to_practice_work_8.md').read_text(encoding='utf8')
Tsol=(base/'Solutions_to_tutorial_exercises_8.md').read_text(encoding='utf8')
def word(s):return '' if s=='ε' else s
def show(s):return s or 'ε'
def words(abc,n):
    for k in range(n+1):
        for t in product(abc,repeat=k):yield ''.join(t)
def machine(states,cols,final,rows,xy=None):
    assert len(rows.split())==len(states) and all(len(row)==len(cols) for row in rows.split())
    edges=[dict(zip(('from','label','to'),(x,c,y))) for x,row in zip(states,rows.split()) for c,y in zip(cols,row)]
    if xy is None:xy=[(200*i,0) for i in range(len(states))]
    nodes=[dict(id=x,label=x,x=u,y=v) for x,(u,v) in zip(states,xy)]
    return dict(directed=True,nodes=nodes,edges=edges,machine=dict(kind='DFA',alphabet=list(cols),initial=states[0],favourable=list(final)),
                alt=f'Start at {states[0]}. Favourable states {final or "none"}. '+'. '.join(f"{e['from']} on {e['label']} goes to {e['to']}" for e in edges))
def data(d):
    m=d['machine'];V=[n['id'] for n in d['nodes']]
    tx={(e['from'],e['label']):e['to'] for e in d['edges']}
    assert len(tx)==len(d['edges']) and set(tx)==set(product(V,m['alphabet']))
    assert set(tx.values())<=set(V) and set(m['favourable'])<=set(V) and m['initial'] in V
    assert 'ε' not in m['alphabet'] and m['kind']=='DFA' and d['directed']
    return tx
def trace(d,w,x=None):
    tx=data(d);path=x or d['machine']['initial']
    for ch in w:path+=tx[path[-1],ch]
    return path
def accept(d,w):return trace(d,w)[-1] in d['machine']['favourable']
def walk(d,w):
    path=trace(d,w);out=[]
    for j,state in enumerate(path):
        active=[]
        if not j:cap=f'Start in {state} with {show(w)} unread.'
        else:
            active=[i for i,e in enumerate(d['edges']) if (e['from'],e['label'])==(path[j-1],w[j-1])]
            assert len(active)==1 and d['edges'][active[0]]['to']==state
            cap=f'Read {w[j-1]} in {path[j-1]}. The arrow gives ({state}, {show(w[j:])}).'
        if j==len(w):cap+=(' Accept because the final state is favourable.' if accept(d,w) else ' Reject because the final state is outside the favourable set.')
        out.append(dict(activeNodes=[state],activeEdges=active,revealThrough=len(d['edges']),caption=cap))
    return dict(figure=d,animationSteps=out)
def grid(d):
    V=[n['id'] for n in d['nodes']];cols=d['machine']['alphabet'];tx=data(d)
    return r'$\begin{array}{c|'+'c'*len(cols)+'}&'+'&'.join(cols)+r'\\\hline '+r'\\'.join(x+'&'+'&'.join(tx[x,c] for c in cols) for x in V)+r'\end{array}$'
A1=machine('sqr','ab','q','sq rq rr')
A3=machine('sqr','ab','r','qs rs rr')
A4=machine('sqr','ab','sq','qs rs rr')
A5=machine('sqrt','ab','t','qt sr tq rs',[(0,150),(200,0),(400,150),(200,300)])
A6=machine('spq','0123456789','s','spqspqspqs pqspqspqsp qspqspqspq')
# The three residue classes form a smaller input alphabet for the worked animation.
mod3=machine('spq','012','s','spq pqs qsp',[(0,210),(190,0),(380,210)])
P1=machine('sq','01','s','qq qq')
P2=machine('spqr','01','r','pq pp qr rq',[(0,0),(155,220),(245,0),(470,0)])
P3=machine('spqr','ab','q','qp pr qp rq',[(0,0),(265,0),(90,230),(355,230)])
T6=machine('sqrpt','ab','sqrp','qt qr pr pt tt',[(0,145),(180,0),(420,0),(600,145),(300,310)])
T7=machine('sqr','ab','r','qs rs rq')
def card(k,ns,title,plain,rule,notation,trap,cue,d,w,minutes=6,excluded=False):
    # Reveal the full transition relation before tracing one active edge per input.
    z=walk(d,w)
    cs[k]=dict(id=k,title=title,plainEnglish=plain,courseRule=rule,notation=[notation],watchOut=trap,sourceRefs=refs(ns,cue),
               estimatedMinutes=minutes,scope='not-exam' if excluded else 'unmarked',**z)
    if not excluded:cs[k]['cheat']=dict(rank=len(cs),text=cue)
concept('words',[167,168],'Alphabets and words','An alphabet supplies symbols. A word puts finitely many of them in order.',
        'An alphabet S is a finite set of symbols. A word or string over S is a finite sequence written without commas. Its length counts symbols. Concatenation xy writes x then y. Here x is a prefix and y a suffix of xy.',
        'ε is the empty word over any alphabet. |ε| = 0, xε = εx = x and x⁰ = ε. A power repeats the entire word.',
        'ε is not an input symbol. A word can be its own prefix and suffix.','Count symbols. Zero copies give ε.',
        'ε a ab','Begin with ε of length zero.|Append a to obtain the prefix of length one.|Append b. The result has prefix a and suffix b.',fig('ε a ab',[(0,1,'a'),(1,2,'b')]))
card('sets',[169,181],'Languages','A language collects words into a set.',
     'A language over S is a set of words over S. L(A) consists of exactly the words over the input alphabet accepted by A.',
     '∅ has size zero. {ε} has size one. The pictured binary DFA recognises {ε}.',
     'Accepting ε only requires a favourable start. Accepting just ε also requires every nonempty word to fail.',
     'ε is a word. ∅ and {ε} are different languages.',P1,'10')
card('parts',[166,170,174,177,178,179],'Five parts of a DFA','The current state stores all the memory needed for the next step.',
     'Specify finitely many states, an input alphabet, one initial state, a set of favourable states and a transition function. Every state and symbol pair has exactly one next state. Favourable states may be absent or numerous.',
     'The start arrow marks the initial state. Double circles mark favourable states. Read row q, column a as the destination of the a arrow from q.',
     'Count outgoing arrows by label. Distinct symbols can share a destination.',
     'One start. Exactly one exit per state and symbol.',A1,'ab',7)
card('run',[171,172,173,175,176],'Computations','Track the state and what remains to read.',
     'Start at the leftmost input cell in the initial state. Read one symbol, move right one cell and follow its arrow. At the first blank accept exactly when the state is favourable.',
     '(q, w) gives the current state and unread suffix. A length n word gives n + 1 configurations, including the initial pair.',
     'A loop still consumes a symbol. Reaching a favourable state early does not end the run.',
     'Only the state at (q, ε) decides.',A1,'abba')
card('find',[181,182,183],'Finding the language','Ask what every prefix reaching a particular state has in common.',
     'Experiment with words and propose a description. Test both directions. Every accepted word must fit and every rejected word must fall outside. Revise on a counterexample.',
     'For A1, s reads only a symbols so far, q follows the first b and r traps an a after b. Thus L(A1) = {aⁿbᵐ | n ≥ 0, m ≥ 1}.',
     'A few accepted examples cannot establish equality of languages.',
     'Look for a word where the rule and machine disagree.',A1,'aabb',7)
card('pattern',[184,185],'Remembering a pattern','One state remembers a pending a. Another remembers the pattern forever.',
     'In A3 the first aa reaches r. Both letters keep r favourable. A4 uses exactly the same transitions and exchanges favourable and non-favourable states, complementing the language.',
     'A3 accepts words containing aa. A4 accepts words without aa.',
     'A b in q resets the pending match, so aba does not contain aa.',
     'Complement by swapping favourable status everywhere.',A3,'abaa')
card('counts',[180,186,187],'Counting with states','A state can remember a threshold or a remainder without storing the whole count.',
     'A2 remembers how much of 25p remains and stops at zero. A5 tracks the parities of the counts of a and b. A6 tracks the digit sum modulo three.',
     'In A5 the parity pairs for (a,b) are s even/even, q odd/even, r odd/odd and t even/odd. Only t is favourable.',
     'Zero is even. Count each symbol separately. Equal word lengths can lead to different states.',
     'Each letter toggles its own parity in A5.',A5,'aba',8)
card('proof',[181,183],'Tutorial 8.7 · language and proof','Explain why the final visit to r is possible.',
     'For this particular A, L(A) = {waa(ba)ⁿ | w over {a,b}, n ∈ ℕ}. Reading aa forces r. Each ba returns r to r. Conversely, after the last aa, a successful suffix must consist of complete ba pairs.',
     'n = 0 permits stopping at the last aa.',
     'An isolated final b would leave r. Prove necessity as well as sufficiency.',
     'Test both inclusions.',T7,'aaba',7,True)

checks={}
def ask(i,k,prompt,options,correct,why,judge,reasons,**kw):
    if isinstance(options,str):options=options.split('|')
    if isinstance(reasons,str):reasons=dict(zip(options,reasons.split('|'))).__getitem__
    checks[i]=lambda ch:judge(ch['label'])
    q(i,k,prompt,[(s,s in correct,reasons(s)) for s in options],why,**kw)
def count(i,k,prompt,values,n,why,calc,**kw):
    checks[i]=lambda ch:arithmetic(ch['label'])==calc()
    calcq(i,k,prompt,n,values,why,**kw)
def select(i,k,prompt,options,correct,why,judge,reason,**kw):
    ask(i,k,prompt,options.split(),correct.split(),why,lambda s:judge(word(s)),lambda s:reason(word(s)),**kw)
def given(d):return dict(extra=dict(figure=d))
def classify(i,k,d,words,answers,why,**kw):
    def explain(w):
        path=trace(d,w)
        return f'{show(w)} follows {path}. The endpoint {path[-1]} '+('is favourable.' if accept(d,w) else 'is outside the favourable set.')
    select(i,k,'Which inputs does this DFA accept?',words,answers,why,lambda w:accept(d,w),explain,**given(d),**kw)

# Words and languages
for letter,w,n in [('a','dooGyreV',8),('b','ysaEooTsIsihT',13)]:
    count('T8.1('+letter+')','words',f'For w = {w}, compute |w|.',
          '|'.join(map(str,range(n-2,n+3))),n,f'Split after four symbols, giving {w[:4]} then {w[4:]}.|Count both repeated and capital letters. The lengths add to {n}.',
          lambda w=w:len(w),nums=[168],level=0,trap='Count positions even when adjacent letters agree.')
ask('T8.2','words','Which lists consist only of words over S = {a,b}?',
    'ε a b|aa bb ab ba|aab bab|ab ac|b 0a|aab ∅',['ε a b','aa bb ab ba','aab bab'],
    'Check each symbol against S, allowing zero symbols.|Every listed string made of a and b qualifies, including ε.',
    lambda s:all(set(word(x))<=set('ab') for x in s.split()),
    'ε needs no letter. Both single letters belong.|These exhaust the length-two words.|Both use only a and b.|c lies outside S.|0 lies outside S.|∅ denotes a set, not a word.',level=0)
def shortest(letter,rule,options,good,abc,condition,limit,why):
    seq=sorted((w for w in words(abc,limit) if condition(w)),key=lambda w:(len(w),w))
    cutoff=len(seq[5])
    group={w for w in seq if len(w)<=cutoff}
    assert group=={word(w) for row in good for w in row.split()}
    def explain(row):
        for x in row.split():
            w=word(x)
            if not condition(w):return x+' fails the required block pattern. '+why.split('|')[0]
            if len(w)>cutoff:return x+f' is too long. The sixth word has length {cutoff}.'
        return f'All entries satisfy the pattern within the length limit {cutoff}.'
    ask('T8.3('+letter+')','sets','For '+rule+', choose the rows that together list the six shortest words and all ties for sixth. Each selected row must contain only qualifying words.',
        options,good,why,lambda row:all(word(x) in group for x in row.split()),explain,nums=[168,169],trap='Start exponents at zero and keep all ties.')
shortest('a','{0ⁱ1ⁱ | i ∈ ℕ}','ε 01|0011 000111|00001111 0000011111|0 1|0101 00111|000000111111',
         ['ε 01','0011 000111','00001111 0000011111'],'01',
         lambda w:w=='0'*w.count('0')+'1'*w.count('0'),10,'Use one block of zeros followed by equally many ones.|Take i from 0 to 5. Each increase adds two symbols.')
shortest('b','{xx | x a binary word}','ε 00 11|0000 1111|0101 1010|01 10|0011 1100|000000',
         ['ε 00 11','0000 1111','0101 1010'],'01',lambda w:w[:len(w)//2]==w[len(w)//2:],4,
         'Split each candidate into identical halves.|Double ε, then 0 and 1, then 00,01,10,11. Four words tie at length four.')
shortest('c','{0ⁱ1ʲ2ʲ3ⁱ | i,j ∈ ℕ}','ε 12 03|0123 0033 1122|0012 1233|0213 0312|001233|00 33',
         ['ε 12 03','0123 0033 1122'],'0123',lambda w:list(w)==sorted(w) and w.count('0')==w.count('3') and w.count('1')==w.count('2'),4,
         'Match the outer counts and the inner counts separately.|Use i+j equal to zero, one or two. These give one, two and three words respectively.')
X='Let X be all words over S = {a,b}.'
select('T8.4(a)','sets','Which w in X satisfy w = xxx for a single symbol x in S? The unselected words should supply at least two nonmembers.',
       'aaa bbb ε ababab aaaa aba','aaa bbb','Try the two choices a and b for x.|Only aaa and bbb result. For instance ε and aaaa have the wrong lengths.',
       lambda w:w in {x*3 for x in 'ab'},lambda w:f'{show(w)} has length {len(w)} and {len(set(w))} distinct symbols. Require three positions and one symbol.',
       g=X,nums=[167,168],trap='x is a single symbol here.',level=0)
select('T8.4(b)','sets','Choose every member of {w ∈ X | ww = www}. Can there be two members? Use the other choices as nonmembers.',
       'ε a b ab aa bab','ε','Equality forces 2|w| = 3|w|, hence |w| = 0.|Only ε works, so two members are impossible. Both a and b fail.',
       lambda w:2*w==3*w,lambda w:f'The lengths are {2*len(w)} and {3*len(w)}. '+('They differ.' if w else 'Both words are empty.'),g=X,nums=[168,169])
def witness(statement):
    # Treat w as a formal variable in the free monoid. Equal symbolic
    # products give an identity under every substitution for w.
    if statement.startswith('u'):
        u,v=('W','W') if '= w' in statement else ('','') if 'ε' in statement else ('a','b')
        return u+v+'W'=='W'+v+u
    if statement.startswith('All'):return witness('u = v = ε')
    # a and ε witness failure of each restricted classification.
    w='a' if statement.startswith('Only') else ''
    return not (''+''+w==w+''+'')
ask('T8.4(c)','sets','For which w ∈ X do some u,v ∈ X satisfy uvw = wvu? Choose every correct conclusion or universal witness.',
    'All words, so two nonmembers are impossible|u = v = ε always works|u = v = w always works|Only ε works|Exactly a and b work|u = a, v = b always works',
    ['All words, so two nonmembers are impossible','u = v = ε always works','u = v = w always works'],
    'Choose both witnesses empty. Then both sides reduce to w.|Every word qualifies, including a and b. There are no nonmembers. Taking u = v = w also works.',
    witness,
    'The empty witnesses work for arbitrary w.|Both sides become w.|Both sides become www.|a is also a member.|ε also qualifies.|At ε this gives ab versus ba.',g=X,level=2,nums=[168,169])
ask('T8.5','sets','Are ∅ and {ε} languages over any alphabet S? Choose the true classifications and reasons.',
    '∅ is a language|{ε} is a language|Both are sets of words|∅ contains ε|{ε} has size zero|ε must be a letter in S',
    ['∅ is a language','{ε} is a language','Both are sets of words'],
    'A language is any set of words over S. The empty set has no invalid element.|The only element of {ε} is a word over every S.',
    lambda s:dict(zip(['∅ is a language','{ε} is a language','Both are sets of words','∅ contains ε','{ε} has size zero','ε must be a letter in S'],
        [set()<=set(words('ab',0)),{''}<=set(words('',0)),all(x<={''} for x in (set(),{''})),'' in set(),len({''})==0,'ε' in 'ab']))[s],
    'No member violates the alphabet.|The empty sequence qualifies.|Both satisfy the set definition.|The empty set has no element.|It has one member.|No input letter represents the empty sequence.',nums=[167,169],level=0)

# Acceptance of ε versus recognition of its singleton language.
def singleton(d):
    tx=data(d);m=d['machine']
    after={tx[m['initial'],c] for c in m['alphabet']}
    for _ in d['nodes']:after|={tx[x,c] for x in after for c in m['alphabet']}
    return accept(d,'') and not after.intersection(m['favourable'])
def empty(i,only):
    rows=['qq qq','ss qq','qs qq','qq sq','qq qq','qq qq']
    finals=['s','s','s','s','q','sq']
    ds=[machine('sq','01',f,r) for f,r in zip(finals,rows)]
    labels=[r+' · F = {'+', '.join(f)+'}' for r,f in zip(rows,finals)]
    def judge(s):
        d=ds[labels.index(s)]
        return singleton(d) if only else accept(d,'')
    if only:
        why='The start must be favourable. Send both first symbols to a non-favourable state.|Two loops there prevent every nonempty word from returning, so this DFA exists.'
        whyopts='Every nonempty input ends at q.|0 stays at s.|1 stays at s.|00 returns to s.|ε already fails.|Both states accept.'
    else:
        why='The empty computation consists of (s, ε).|Any DFA with s favourable accepts ε, regardless of its outgoing arrows.'
        whyopts='s accepts before either arrow fires.|s accepts even with both loops.|s accepts before the first 0 or 1.|s accepts without needing to return.|Only q is favourable.|Both states are favourable, including s.'
    ask(i,'sets','Which binary DFAs '+('accept exactly {ε}?' if only else 'accept ε?')+' Start at s. The two pairs give destinations on 0,1 from s then q. F lists favourable states.',
        labels,[labels[0]] if only else labels[:4]+labels[5:],why,judge,whyopts,sub='8.1',nums=[177,179,181])
empty('P8.1-accept',False)
empty('P8.1-only',True)
def tabtask(i,d,answer):
    m=d['machine'];V=''.join(n['id'] for n in d['nodes']);cols=''.join(m['alphabet'])
    cells=list(product(V,cols))
    options=[answer]
    for pos in [0,3,4,len(cells)-1]:
        chars=list(answer.replace(' ',''))
        chars[pos]=V[(V.index(chars[pos])+1)%len(V)]
        options.append(' '.join(''.join(chars[j:j+2]) for j in range(0,len(chars),2)))
    def error(s):
        for (x,c),v in zip(cells,s.replace(' ',''),strict=True):
            if data(d)[x,c]!=v:return f'Row {x} on {c} leads to {data(d)[x,c]}, not {v}.'
    ask(i,'parts',f'Which transition table matches? Rows follow {", ".join(V)}. Each pair gives the columns {cols[0]} then {cols[1]}. Start at s, favourable set '+ '{'+', '.join(m['favourable'])+'}.',
        options,[answer],f'Read outgoing labels in column order. The first row gives {answer[:2]}.|Fill each remaining row, writing the current state again for a loop. In order the rows are {answer}.',
        lambda s:error(s) is None,lambda s:error(s) or 'All origin and label pairs reach the stated destinations.',nums=[174,179],**given(d))
tabtask('P8.2(a)',P2,'pq pp qr rq')
tabtask('T8.6(a)',T6,'qt qr pr pt tt')
t7info='Start s. Only r is favourable. '+grid(T7)
def diagram():
    options=[]
    for j,r in enumerate(['qs rs rq','qs rq rq','qs rs rr','ss rs rq','qs qs rq']):
        d=machine('sqr','ab','r',r)
        reason=['Each row becomes the corresponding pair of arrows.','q on b should reset to s.','r on b must return to q.','s on a must enter q.','q on a must reach r.'][j]
        options.append(('Diagram '+str(j+1),j==0,reason,d))
    checks['T8.7(a)']=lambda ch:data(ch['figure'])==data(T7) and ch['figure']['machine']==T7['machine']
    q('T8.7(a)','parts','Which state transition diagram represents this table?',options,
      'Draw the b loop at s and a loop at r.|On a, s goes to q and q to r. On b, r goes to q and q to s.',g=t7info,nums=[174,179])
diagram()

def taskrun(i,d,w,expected,yes,**kw):
    # Official path, disposition and suffixes come from the printed computations.
    result='accept' if yes else 'reject'
    def verdict(b):return 'accept' if b else 'reject'
    pairs=', '.join(f'({v}, {show(w[k:])})' for k,v in enumerate(expected))
    assert len(expected)==len(w)+1
    if i[0] in 'PT':
        source=Psol if i.startswith('P') else Tsol
        runtext=''.join(source.split()).split(pairs.replace(' ',''),1)
        assert len(runtext)==2 and ('notaccepted' not in runtext[1][:30])==yes,(i,pairs)
    variants=[(expected,result),(expected,verdict(not yes))]
    states=[n['id'] for n in d['nodes']]
    for pos in [1,len(w)//2+1,len(w)]:
        changed=states[(states.index(expected[pos])+1)%len(states)]
        pth=expected[:pos]+changed+expected[pos+1:]
        variants.append((pth,verdict(pth[-1] in d['machine']['favourable'])))
    labels=list(dict.fromkeys(x+' · '+y for x,y in variants))
    def judge(s):return s==trace(d,w)+' · '+verdict(accept(d,w))
    def detail(s):
        path,v=s.split(' · ')
        for j,(x,y) in enumerate(zip(expected,path)):
            if x!=y:return f'Step {j} reads {w[j-1]} at {expected[j-1]}. That leads to {x}, not {y}.'
        return f'The path ends at {expected[-1]} with no input left. The decision must be {result}.'
    t=d is T7
    ask(i,'run',f'Input {w}. Choose the complete state sequence and decision. Include the start, then one state per symbol.',
        labels,[labels[0]],f'Start with the whole word. Remove one leading symbol per arrow.|{pairs}.|The endpoint {expected[-1]} gives the decision {result}.',
        judge,detail,g=t7info if t else '',extra=None if t else walk(d,w),nums=[172,175] if not t else [175,179],
        level=2 if len(w)>7 else 1,**kw)
for i,d,inputs in [
 ('P8.2(b)',P2,[('01101','sppppp',False),('1010101','sqqrrqqr',True),('1100111','sqrrrqrq',False)]),
 ('T8.6(b)',T6,[('aaabba','sqqqrrp',True),('aabaab','sqqrppt',False),('aabbaab','sqqrrppt',False)]),
 ('T8.7(b)',T7,[('aababa','sqrqrqr',True),('bbaababaaa','sssqrqrqrrr',True)]),
 ('T8.7(c)',T7,[('aabaab','sqrqrrq',False),('bbaababb','sssqrqrqs',False)])]:
    for j,(w,seq,b) in enumerate(inputs,1):taskrun(i+'-'+str(j),d,w,seq,b,sub=i[1:])
select('T8.7(b)-claim','run','Which words refute the claim that every word of length at least two ending in a is accepted?',
       'aba ba bba aa aaba a bb','aba ba bba',
       'Keep only words of length at least two ending in a.|For example aba follows s,q,s,q and ends outside r. One such witness disproves the claim.',
       lambda w:len(w)>=2 and w.endswith('a') and not accept(T7,w),
       lambda w:f'{w} follows {trace(T7,w)}. '+('The premise fails.' if len(w)<2 or not w.endswith('a') else 'It is accepted.' if accept(T7,w) else 'It meets the premise but is rejected.'),
       g=t7info,sub='8.7(b)',nums=[179,183])

# Prove proposed languages by exhaustive reachability in the product of the
# printed machine and an independently specified summary of the input prefix.
def equivalent(d,start,update,good):
    tx=data(d);m=d['machine'];pending=[(m['initial'],start)];seen=set()
    while pending:
        v,r=pending.pop()
        if (v,r) in seen:continue
        seen.add((v,r))
        if (v in m['favourable'])!=bool(good(r)):return False
        for c in m['alphabet']:pending.append((tx[v,c],update(r,c)))
    return True
def blocks(t,c):
    if t=='!':return t
    t=t if t.endswith(c) else t+c
    return t if len(t)<=3 else '!'
def suffix(t,c):
    # Track the longest prefix of aa which is a suffix, plus the status
    # of a previous aa followed by complete ba pairs or one pending b.
    last_a,done,pending=t
    return (c=='a',c=='a' and (last_a or pending),done and c=='b')
models={
 'P8.2(c)':(P2,('',0),lambda t,c:(t[0] or c,(t[1]+int(c))%2),lambda t:t==('1',0)),
 'P8.3':(P3,(False,0),lambda t,c:(True,(t[1]+(c=='b'))%3),lambda t:t==(True,0)),
 'T8.6(c)':(T6,'',blocks,lambda t:t in ('','a','ab','aba')),
 'T8.7(d)':(T7,(False,False,False),suffix,lambda t:t[1]),
 'W2':(A6,0,lambda r,c:(10*r+int(c))%3,lambda r:r==0)}
def language(i,options,predicates,keys,why,**kw):
    d,start,step,good=models[i];assert equivalent(d,start,step,good)
    extra=given(d) if d is not T7 and d is not A6 else {}
    rows=options.split('|')
    assert len(rows)==len(predicates)
    # For each false description give a concrete separating input.
    # True descriptions are equivalent restatements of the invariant above.
    witnesses={}
    for s,fn in zip(rows,predicates):
        witnesses[s]=next((w for w in words(d['machine']['alphabet'],3 if d is A6 else 7) if accept(d,w)!=bool(fn(w))),None)
    def explain(s):
        w=witnesses[s]
        if w is None:return why.split('|')[-1]
        return f'{show(w)} ends at {trace(d,w)[-1]}. The machine '+('accepts it but this rule excludes it.' if accept(d,w) else 'rejects it but this rule includes it.')
    ask(i,'proof' if d is T7 else 'counts' if d is A6 else 'find',
        'Which descriptions give exactly L(A)?',rows,[rows[j] for j in keys],why,
        lambda s:witnesses[s] is None,explain,level=2,trap={
            'P8.2(c)':'Distinguish the count after the first 1 from the total count.',
            'P8.3':'Zero b symbols are allowed but ε stays at s.',
            'T8.6(c)':'Test ε and an initial b separately.',
            'T8.7(d)':'The last aa matters. An arbitrary tail can destroy acceptance.',
            'W2':'A favourable start includes ε even though it has no digits.'}[i],**extra,**kw)
language('P8.2(c)','Starts with 1, then an odd number of further 1s|Starts with 1 and has an even total of 1s|Any even number of 1s|Starts with 1 and has an odd total of 1s|Starts and ends with 1',
         [lambda w:w.startswith('1') and w[1:].count('1')%2,lambda w:w.startswith('1') and w.count('1')%2==0,
          lambda w:w.count('1')%2==0,lambda w:w.startswith('1') and w.count('1')%2,lambda w:w.startswith('1') and w.endswith('1')],[0,1],
         'An initial 0 traps the run at p. A first 1 enters q.|Zeros then preserve the state. An odd number of additional ones ends at r, giving an even total.')
language('P8.3','Nonempty with b count divisible by 3|All words with b count divisible by 3|Exactly three b symbols|Nonempty with length divisible by 3|Nonempty with a count divisible by 3',
         [lambda w:w and w.count('b')%3==0,lambda w:w.count('b')%3==0,lambda w:w.count('b')==3,lambda w:w and len(w)%3==0,lambda w:w and w.count('a')%3==0],[0],
         's rejects ε. A first a enters q and a first b enters p.|After that a preserves the residue and b cycles q,p,r,q. Only residue zero at q accepts.')
def matches(pattern):return lambda w:re.fullmatch(pattern,w) is not None
language('T8.6(c)','ε or one or more a, then zero or more b, then zero or more a|ε or starts with a and has at most one block of b|All words starting with a|All words with at most one block of b|Only nonempty words with three nonempty blocks a,b,a',
         [matches('(|a+b*a*)'),lambda w:not w or w.startswith('a') and len(re.findall('b+',w))<=1,matches('a.*'),matches('a*b*a*'),matches('a+b+a+')],[0,1],
         's accepts ε but an initial b reaches t. A leading a enters q.|One b block may follow, then a final a block. A second b block enters the rejecting trap.')
language('T8.7(d)','Arbitrary prefix then aa then zero or more ba pairs|Any word ending in a|All words containing aa|Only words ending in aa|Arbitrary prefix then aa then one or more ba pairs',
         list(map(matches,['.*aa(ba)*','.*a','.*aa.*','.*aa','.*aa(ba)+'])),[0],
         'Reading aa from any state sets r. Each ba then goes via q back to r.|An accepted word needs aa and can only finish with complete ba pairs after its last aa.',
         g=t7info,proof=True)
def proofclaims():
    tx=data(T7)
    # In the absence of aa, explore all (state,last letter) pairs.
    def avoid(x,last):
        seen=set();todo=[(x,last)]
        while todo:
            v,b=todo.pop()
            if (v,b) in seen:continue
            seen.add((v,b))
            todo.extend((tx[v,c],c) for c in 'ab' if b+c!='aa')
        return {v for v,b in seen}
    tests=[all(trace(T7,'aa',x)[-1]=='r' for x in 'sqr'),trace(T7,'ba','r')[-1]=='r',
           'r' not in avoid('s',''),tx['r','b']=='q' and tx['q','a']=='r' and 'r' not in avoid(tx['q','b'],'b'),
           tx['r','b']=='r',trace(T7,'bb','r')[-1]=='r']
    items=['aa forces r from every state','ba takes r back to r','A run from s avoiding aa never reaches r',
           'After the last aa, each nonempty successful continuation must start with ba','A final b can keep r','bb takes r back to r']
    ask('T8.7(e)','proof','Select the valid steps proving both inclusions for L(A) = {waa(ba)ⁿ | w over {a,b}, n ∈ ℕ}.',
        items,items[:4],'For sufficiency, aa forces r and each ba restores it.|For necessity, avoiding aa from s confines the run to s and q. Consider the last aa.|At r either stop or read b to q. Stopping there fails and another b resets to s, requiring a later aa. Thus a must follow. Repeat until the suffix is empty.',
        lambda s:tests[items.index(s)],
        's goes through q and the other starts also reach r.|The route is r,q,r.|Only s and q remain reachable.|A further a immediately after aa contradicts last occurrence. After b the next letter must restore r.|b sends r to q.|bb gives r,q,s.',
        g=t7info,level=2,minutes=9,proof=True)
proofclaims()

# The worked prompts include the tables because the player opens after submission.
def tabletext(d):
    return 'Start s. Favourable '+', '.join(d['machine']['favourable'])+'. '+grid(d)
select('W1','run','For lecture A1, which inputs are accepted?',
       'abba aabb bbaaa bbb ε','aabb bbb','Start in s. A b enters q and another b stays there.|An a from q sends the run permanently to r. Only aabb and bbb finish at q.',
       lambda w:accept(A1,w),lambda w:f'The states are {trace(A1,w)}. Only q is favourable.',nums=[175,176,182],g=tabletext(A1),extra=walk(A1,'aabb'))
language('W2','Digit sum divisible by three, including ε|Nonempty decimal multiples of three only|Length divisible by three|Ends in 0, 3, 6 or 9|Digit sum has remainder one',
         [lambda w:sum(map(int,w))%3==0,lambda w:w and int(w)%3==0,lambda w:len(w)%3==0,lambda w:w.endswith(tuple('0369')),lambda w:sum(map(int,w))%3==1],
         [0],'Track residues s = 0, p = 1, q = 2. Each digit adds its residue. For example 472 becomes 112 in the reduced diagram.|Since 10 has remainder one, nonempty multiples of three qualify, including leading zeros. The empty sum is zero too.',
         nums=[181,183,187],g='A6 · '+tabletext(A6)+' Diagram labels show digit residues.',extra=walk(mod3,'112'))
# A5 experiments from the lecturer, verified separately from the fresh set.
select('W3','counts','In A5, which of these experiments finish at a favourable state?',
       'abbabbabaa abbaabbabaa abbababbabaa babbababbabaa babbababbabba','abbaabbabaa babbababbabaa',
       'Count a and b separately from even/even at s.|Only even a and odd b reaches t. Each input toggles one coordinate.',
       lambda w:accept(A5,w),lambda w:f'{w.count("a")} a and {w.count("b")} b finish in {trace(A5,w)[-1]}. Only t is favourable.',
       nums=[186],level=2,g=tabletext(A5),extra=walk(A5,'abbaabbabaa'))

# Fresh exam practice
count('X01','words','Let x = 101 and y = 00. Find |x²εy³|.','5|10|11|12|13',12,
      'Make two copies of 101 and three of 00.|The empty middle adds nothing, so the length is 6 + 6.',lambda:len('101'*2+''+'00'*3),level=0)
def ends(i,w,prefix,options,answers):
    side='prefixes' if prefix else 'suffixes'
    def judge(x):return w.startswith(x) if prefix else w.endswith(x)
    def detail(x):
        edge=w[:len(x)] if prefix else w[len(w)-len(x):]
        return f'The required {len(x)}-symbol segment is {show(edge)}. '+('It matches.' if x==edge else f'{x} differs.')
    select(i,'words',f'Which are {side} of {w}?',options,answers,
           'Fix the '+('left' if prefix else 'right')+' end and vary the cut.|Allow cuts at both boundaries. The qualifying choices are '+', '.join(answers.split())+'.',
           judge,detail,nums=[168],level=0)
ends('X02','tartan',True,'ε tar tartan art tan tat','ε tar tartan')
ends('X03','00101',False,'01 101 10 00 001 011','01 101')
ask('X04','words','For x = ba and y = a, which word equals (xy)²x⁰?',
    'baabaa|baba|baabaaba|bbaa|aabaab',['baabaa'],
    'Concatenate x then y to form baa.|Repeat the whole block twice and append ε.',
    lambda w:w==('ba'+'a')*2+'ba'*0,
    'Both blocks read baa.|This repeats x alone.|This adds one extra x.|The a positions are misplaced.|Each block would be aab.',level=0)
select('X05','sets','Which binary words equal xx for some word x of length three?',
       '010010 101101 000000 001100 011110 0101','010010 101101 000000',
       'Require exactly six positions.|Compare the first and last triples letter by letter.',
       lambda w:w in {''.join(x)*2 for x in product('01',repeat=3)},
       lambda w:f'The split gives {w[:3]} and {w[3:]}. Require two identical triples.',nums=[168,169])
count('X06','sets','How many distinct words over {a,b} have length at most three?',
      '7|8|12|14|15',15,'Include ε before counting the nonempty lengths.|The four levels give 1 + 2 + 4 + 8 words.',lambda:len(set(words('ab',3))),nums=[167,169])
count('X07','parts','A DFA has six states, two favourable states and three input symbols. How many transition table cells must be filled, excluding headers?',
      '6|9|12|18|36',18,'Use one row per state, including both favourable ones.|Six rows times three columns give eighteen cells.',lambda:len(set(product(range(6),'abc'))),level=0,nums=[177,179])
def repairs():
    labels=['q on 1 to s','q on 1 to q','s on 1 to q','q on 0 to s','s on 0 to s']
    def valid(s):
        v,_,c,_,z=s.split()
        edges=[('s','0','s'),('s','1','q'),('q','0','s'),(v,c,z)]
        return Counter((a,b) for a,b,_ in edges)==Counter(product('sq','01'))
    ask('X08','parts','States s,q over {0,1} start at s with q favourable. Existing arrows are s on 0 to s, s on 1 to q, q on 0 to s. Which single additions complete a DFA?',
        labels,labels[:2],'List the four required state and label pairs.|Only q on 1 is absent. Either destination is permitted.',
        valid,'This fills the gap with a return.|This fills the gap with a loop.|s already has a 1 exit.|q already has a 0 exit.|s already has a 0 exit.',nums=[178])
repairs()
count('X09','parts','Fix three states, their start and all transitions. How many choices are possible for the favourable set?',
      '3|6|7|8|9',8,'Each state may be favourable or not.|Three independent binary decisions give eight sets, including ∅.',lambda:len(list(product([False,True],repeat=3))),nums=[177],trap='Include the empty and full sets.')
count('X10','run','A one-state binary DFA processes 010010. How many configurations occur in the computation, counting the initial one?',
      '1|5|6|7|8',7,'Each loop consumes a symbol and changes the unread suffix.|Six moves produce seven configurations including the start.',lambda:len(trace(machine('s','01','s','ss'),'010010')),level=0,nums=[172,175])
taskrun('X11',A3,'babaa','ssqsqr',True)
taskrun('X12',A4,'abaabb','sqsqrrr',False)
classify('X13','find',A1,'abbb b aab abba ε aaa','abbb b aab','The first b is required to reach q.|Afterwards any a takes the run to the trap r.',nums=[182])
classify('X14','counts',A5,'b aab ababa aabbb ε ab','b aab aabbb','From s toggle the a and b parities separately.|t means even a and odd b.',nums=[186],level=2)
def coins(s):
    return [int(x[:-1]) for x in s.split()] if s!='ε' else []
def cash(s):
    due=25
    for c in coins(s):due=max(0,due-c)
    return due
ask('X15','counts','A2 starts 25p short and accepts once the inserted 5p, 10p and 20p coins total at least 25p. Which words are accepted?',
    '5p 20p|10p 10p 10p|20p 20p|5p 10p 5p|20p|ε',['5p 20p','10p 10p 10p','20p 20p'],
    'Add the coin values, keeping zero due once payment is complete.|Totals of 25p, 30p and 40p all meet the threshold.',
    lambda s:cash(s)==0,lambda s:f'The total is {sum(coins(s))}p, leaving {cash(s)}p due.',nums=[180],trap='Overpayment still reaches the zero state.')
count('X16','counts','A2 accepts coin sequences totalling at least 25p. How many ordered two-coin words over {5p,10p,20p} are accepted?',
      '3|4|5|6|9',5,'At least one coin must be 20p.|Three words begin with 20p. Two more end with it and start smaller.',
      lambda:sum(a+b>=25 for a,b in product((5,10,20),repeat=2)),level=2,nums=[180],trap='Count 20p followed by 20p just once.')
def decimal(i,prompt,labels,answers,why,conv,**kw):
    def reason(s):
        w=conv(s);path=trace(A6,w)
        return f'{show(w)} gives digit sum {sum(map(int,w))} and ends at {path[-1]}. '+('s accepts.' if path[-1]=='s' else 'Only s accepts.')
    select(i,'counts',prompt,labels,answers,why,lambda s:accept(A6,conv(s)),reason,g='A6 · '+tabletext(A6),nums=[187],trap='Use the running residue, including zero for the empty digit sum.',**kw)
decimal('X17','Which single digits can complete 47 to an accepted three-digit word?',
        '0 1 3 4 7 8','1 4 7','The prefix sum is 11, with remainder two.|A digit of remainder one brings the total to a multiple of three.',lambda x:'47'+x)
decimal('X18','Which inputs are accepted, allowing leading zeros?',
        'ε 0006 7011 124 23 41','ε 0006 7011','Track the digit sum modulo three from zero.|An empty sum, six and nine all have residue zero.',lambda x:x)
ask('X19','counts','Starting at s in A6, which state sequence includes the start and all moves on 5814?',
    'sqpqs|sqqps|sqpqp|spqps|sqpqq',['sqpqs'],
    'Digits 5 and 8 give running sums 5 and 13, hence q then p.|Sums 14 and 18 give q then s.',
    lambda s:s==trace(A6,'5814'),'The running residues are 0,2,1,2,0.|q on 8 goes to p.|q on 4 goes to s.|s on 5 goes to q.|The last letter changes q to s.',g=tabletext(A6),nums=[187])
select('X20','pattern','An engineer swaps every favourable and non-favourable state in A3 without changing transitions. Which words does the new machine accept?',
       'ε aba bbab aa baab aaaa','ε aba bbab',
       'The given A3 recognises words containing aa.|Complementing all state statuses accepts precisely the words without aa.',
       lambda w:accept(A4,w),lambda w:f'A3 ends at {trace(A3,w)[-1]} which becomes '+('favourable.' if 'aa' not in w else 'non-favourable.'),**given(A3),nums=[184,185])
count('X21','pattern','How many words of length four over {a,b} contain aa?',
      '4|5|7|8|12',8,'There are 16 words. Count those avoiding aa by last letter.|Five avoiders end in b and three end in a. Subtract those eight.',
      lambda:sum(accept(A3,''.join(w)) for w in product('ab',repeat=4)),level=2,trap='Overlapping occurrences in aaa count as one accepted word.',nums=[184,185])
count('X22','find','How many length-five words does the depicted DFA accept?',
      '4|5|6|10|16',5,'There must be at least one b and no a after a b.|The initial run of a symbols can have length zero through four. Each length fixes the word.',
      lambda:sum(accept(A1,''.join(w)) for w in product('ab',repeat=5)),level=2,**given(A1),nums=[182])

# Cross-check source tables as columns and independently reconstruct all
# drawn transition relations by grouping incoming arrows by destination.
def verify_table(d,source):
    V=[n['id'] for n in d['nodes']]
    cols=d['machine']['alphabet']
    rows=readmatrix(grid(d))
    assert len(rows)==len(V) and all(len(r)==len(cols) for r in rows)
    tokens=cols+[t for v,row in zip(V,rows) for t in (v,*row)]
    assert '\n'.join(tokens) in source
verify_table(P2,Psol)
verify_table(T6,Tsol)
verify_table(T7,(base/'Tutorial_exercises_8.md').read_text(encoding='utf8'))
verify_table(A1,slides[179][2])
verify_table(A6,slides[187][2])
def check_edges(d,initial,final,incoming):
    assert d['machine']['initial']==initial and set(d['machine']['favourable'])==set(final)
    assert data(d)=={(v,c):dest for dest,edges in incoming.items() for v,c in edges.split()}
check_edges(P1,'s','s',{'q':'s0 s1 q0 q1'})
check_edges(P2,'s','r',{'p':'s0 p0 p1','q':'s1 q0 r1','r':'q1 r0'})
check_edges(P3,'s','q',{'q':'sa qa rb','p':'sb qb pa','r':'pb ra'})
check_edges(T6,'s','sqrp',{'q':'sa qa','r':'qb rb','p':'ra pa','t':'sb pb ta tb'})
check_edges(T7,'s','r',{'s':'sb qb','q':'sa rb','r':'qa ra'})
assert singleton(P1)
assert equivalent(A1,0,lambda x,c:(0 if c=='a' else 1) if x==0 else 1 if x==1 and c=='b' else 2,lambda x:x==1)
for d,b in [(A3,True),(A4,False)]:
    assert equivalent(d,('',False),lambda x,c:(c,x[1] or x[0]+c=='aa'),lambda x:x[1]==b)
assert equivalent(A5,(0,0),lambda t,c:((t[0]+(c=='a'))%2,(t[1]+(c=='b'))%2),lambda t:t==(0,1))
assert [trace(A5,w)[-1] for w in 'abbabbabaa abbaabbabaa abbababbabaa babbababbabaa babbababbabba'.split()]==list('rtstq')
assert all(data(A6)[v,str(c)]==data(mod3)[v,str(c%3)] for v,c in product('spq',range(10)))
assert [len(w) for w in ['dooGyreV','ysaEooTsIsihT']]==[8,13]
notes={
166:'Finite control supports pattern matching and spell checking.',167:'Build finite strings from a finite alphabet, including the empty word.',
168:'Count symbols and concatenate ordered blocks. Zero copies give ε.',169:'A language is a set of words over an alphabet.',
170:'A finite control uses a fixed amount of memory.',171:'Start at the left edge with the initial state active.',
172:'Read one character per move and decide at the first blank.',173:'Each input receives one yes or no decision.',
174:'Read the incoming start marker, double circles and labelled arrows.',175:'Trace abba and aabb by recording the unread suffix.',
176:'Compare nonempty runs with the zero-move computation on ε.',177:'Specify states, alphabet, start, favourable set and transition function.',
178:'Every state has exactly one outgoing edge for each symbol.',179:'Cross a state row with a symbol column to read the next state.',
180:'Track the amount still due after each coin, down to zero.',181:'Collect all accepted inputs to obtain L(A).',
182:'A1 allows initial a symbols and requires a nonempty b block.',183:'Test a language proposal on accepted and rejected inputs.',
184:'A3 detects consecutive a symbols.',185:'A4 complements A3 by changing the favourable states.',
186:'A5 uses four states to track two parities.',187:'Compare the three repeating rows of the decimal transition table.'}
def verify(i,a,p,ch):
    outside=i in ('T8.7(d)','T8.7(e)')
    assert p['scope']==('not-exam' if outside else 'unmarked')
    assert p['mockEligible']==(not outside and i[0]!='W')
    if i[0] in 'PT':
        assert p['sourceRefs'][0]['question']==i[1:].split('-')[0]
        assert p['sourceRefs'][1]['sourceFile'].startswith('Solutions')
    if 'figure' in ch:data(ch['figure'])
    return checks[i](ch)
for item in [*cs.values(),*acts,*[a['parts'][0] for a in acts]]:
    for r in item['sourceRefs']:
        if r['slideNumbers']:r['summaryNote']=notes[r['slideNumbers'][0]]
    if 'machine' in item.get('figure',{}):
        d=item['figure'];data(d)
        last=d['machine']['initial']
        for step in item.get('animationSteps',[]):
            for j in step['activeEdges']:
                edge=d['edges'][j]
                assert edge['from']==last and [edge['to']]==step['activeNodes']
                last=edge['to']
expected='''P8.1-accept P8.1-only P8.2(a) P8.2(b)-1 P8.2(b)-2 P8.2(b)-3 P8.2(c) P8.3
T8.1(a) T8.1(b) T8.2 T8.3(a) T8.3(b) T8.3(c) T8.4(a) T8.4(b) T8.4(c) T8.5
T8.6(a) T8.6(b)-1 T8.6(b)-2 T8.6(b)-3 T8.6(c) T8.7(a) T8.7(b)-1 T8.7(b)-2 T8.7(b)-claim T8.7(c)-1 T8.7(c)-2 T8.7(d) T8.7(e)'''
acts.sort(key=lambda a:(a['parts'][0]['scope']!='unmarked','WTPX'.index(a['parts'][0]['id'][0]),a['parts'][0]['id']))
finish(expected,verify)
