"""Week 9 FC1 manuscript and independent finite-automaton/tree checks."""
from weekly import *
from collections import deque

init(
    9,
    'Finite automata II',
    'languages and DFAs|what is the language of a DFA|how to find the language of a DFA|given a language, design a DFA A with L(A) equal to that language|designing DFAs: states = memory|nondeterministic finite automata (NFAs)|nondeterministic features: choice, jumps and getting stuck|NFAs can have zero or more computations on the same input word|when an NFA accepts or rejects an input word|designing NFAs|the Subset Construction algorithm turning an NFA into an equivalent DFA',
    'Choose states that remember exactly the prefix information needed for future decisions.|Design and test deterministic machines for suffixes, lengths and substrings.|Trace every NFA computation and decide acceptance by complete favourable runs.|Apply epsilon closure and subset construction to obtain an equivalent DFA.|Refresh rooted-tree terminology, lexicographic search and traversal orders.'
)

from weekly import cs, acts, slides, base, lesson, oracles
P = (base/'Practice_work_9.md').read_text(encoding='utf8')
PS = (base/'Solutions_to_practice_work_9.md').read_text(encoding='utf8')
T = (base/'Tutorial_exercises_9.md').read_text(encoding='utf8')
TS = (base/'Solutions_to_tutorial_exercises_9.md').read_text(encoding='utf8')
S = (base/'Small_group_tutorial_exercises_week_9.md').read_text(encoding='utf8')
SS = (base/'Solutions_to_small_group_tutorial_exercises_week_9.md').read_text(encoding='utf8')
def word(x): return '' if x=='ε' else x
def show(x): return x or 'ε'

def dfa(states, alphabet, trans, initial, final, xy=None, labels=None):
    states=(states.split() if ' ' in states else list(states)) if isinstance(states,str) else list(states)
    alphabet=list(alphabet); final=[final] if isinstance(final,str) else list(final)
    if xy is None: xy=[(i*180,0) for i in range(len(states))]
    labels=labels or {x:x for x in states}
    nodes=[dict(id=x,label=labels[x],x=xy[i][0],y=xy[i][1]) for i,x in enumerate(states)]
    edges=[dict(from_=a,to=b,label=c) for (a,c),b in trans.items()]
    edges=[{'from':e['from_'],'to':e['to'],'label':e['label']} for e in edges]
    return dict(directed=True,nodes=nodes,edges=edges,
        machine=dict(kind='DFA',alphabet=alphabet,initial=initial,favourable=list(final)),
        alt=f'DFA over {{{", ".join(alphabet)}}}. Initial state {labels[initial]}; favourable states {", ".join(labels[x] for x in final) or "none"}.')

def nfa(states, alphabet, trans, initial, final, xy=None, labels=None):
    states=(states.split() if ' ' in states else list(states)) if isinstance(states,str) else list(states)
    alphabet=list(alphabet); final=[final] if isinstance(final,str) else list(final)
    if xy is None: xy=[(i*180,0) for i in range(len(states))]
    labels=labels or {x:x for x in states}
    nodes=[dict(id=x,label=labels[x],x=xy[i][0],y=xy[i][1]) for i,(x) in enumerate(states)]
    edges=[]
    for (a,c),dest in trans.items():
        for b in dest:
            edges.append(dict(from_=a,to=b,label=c))
    edges=[{'from':e['from_'],'to':e['to'],'label':e['label']} for e in edges]
    return dict(directed=True,nodes=nodes,edges=edges,
        machine=dict(kind='NFA',alphabet=alphabet,initial=initial,favourable=list(final)),
        alt=f'NFA over {{{", ".join(alphabet)}}}. Initial state {labels[initial]}; favourable states {", ".join(labels[x] for x in final) or "none"}.')

def transitions(d):
    return {(e['from'],e['label']):e['to'] for e in d['edges']}
def nfa_transitions(d):
    out={}
    for e in d['edges']:out.setdefault((e['from'],e['label']),set()).add(e['to'])
    return out
def dfa_trace(d,w):
    tx=transitions(d); s=d['machine']['initial']; path=[s]
    for c in w: s=tx[s,c]; path.append(s)
    return path
def dfa_accept(d,w): return dfa_trace(d,w)[-1] in d['machine']['favourable']
def epsilon_closure(d, states):
    tx=nfa_transitions(d); out=set(states); todo=list(states)
    while todo:
        s=todo.pop()
        for q in tx.get((s,'ε'),[]):
            if q not in out: out.add(q); todo.append(q)
    return frozenset(out)
def nfa_step(d, states, c):
    tx=nfa_transitions(d)
    moved={q for s in states for q in tx.get((s,c),[])}
    return epsilon_closure(d,moved)
def nfa_run_states(d,w):
    states=epsilon_closure(d,{d['machine']['initial']})
    seen=[states]
    for c in w: states=nfa_step(d,states,c); seen.append(states)
    return seen
def nfa_accept(d,w):
    return bool(set(d['machine']['favourable']) & set(nfa_run_states(d,w)[-1]))
def all_runs(d,w):
    tx=nfa_transitions(d); start=(d['machine']['initial'],0)
    out=[]; stack=[(start,())]
    while stack:
        (state,i),path=stack.pop()
        path=path+((state,i),)
        outgoing=[]
        for (s,c),dest in tx.items():
            if s==state and ((c=='ε') or (i<len(w) and c==w[i])):
                j=i if c=='ε' else i+1
                for v in sorted(dest): outgoing.append((v,j,c))
        if not outgoing or i == len(w):
            out.append(path)
        if outgoing:
            for v,j,c in reversed(outgoing):
                # All Week 9 source NFAs are epsilon-acyclic; the path guard
                # also prevents a malformed epsilon cycle from looping forever.
                if c=='ε' and (v,j) in path:
                    continue
                stack.append(((v,j),path))
    return out
def subset_dfa(nd):
    alpha=nd['machine']['alphabet']
    state_order={n['id']:i for i,n in enumerate(nd['nodes'])}
    start=epsilon_closure(nd,{nd['machine']['initial']})
    todo=deque([start]); seen={start}; tx={}
    while todo:
        q=todo.popleft()
        for c in alpha:
            dest=nfa_step(nd,q,c); tx[(q,c)]=dest
            if dest not in seen: seen.add(dest);todo.append(dest)
    names={q:('{'+','.join(sorted(q,key=state_order.get))+'}' if q else '∅') for q in seen}
    order=[start]+sorted((q for q in seen if q!=start),key=lambda z:(len(z),tuple(sorted(z,key=state_order.get))))
    outtx={(names[a],c):names[b] for (a,c),b in tx.items()}
    return dfa([names[q] for q in order],alpha,outtx,names[start],
        [names[q] for q in order if set(q)&set(nd['machine']['favourable'])],
        [(i*190,(i%2)*115) for i in range(len(order))]), names

def independent_subset_model(nd):
    """Second, direct set-based reconstruction independent of subset_dfa()."""
    states=[n['id'] for n in nd['nodes']];order={s:i for i,s in enumerate(states)}
    alpha=list(nd['machine']['alphabet']);edges=nfa_transitions(nd)
    eps={s:set(edges.get((s,'ε'),set())) for s in states}
    def close(seed):
        result=set(seed);todo=list(seed)
        while todo:
            v=todo.pop()
            for w in eps[v]-result:result.add(w);todo.append(w)
        return frozenset(result)
    def name(q):return '{'+','.join(sorted(q,key=order.get))+'}' if q else '∅'
    start=close({nd['machine']['initial']});queue=[start];seen={start};table={}
    while queue:
        current=queue.pop(0)
        for symbol in alpha:
            moved=set()
            for state in current:moved.update(edges.get((state,symbol),set()))
            dest=close(moved);table[(name(current),symbol)]=name(dest)
            if dest not in seen:seen.add(dest);queue.append(dest)
    finals={name(q) for q in seen if set(q)&set(nd['machine']['favourable'])}
    return name(start),finals,table,{name(q) for q in seen}

def equivalent_dfas(left,right):
    if left['machine']['alphabet']!=right['machine']['alphabet']:return False
    alpha=left['machine']['alphabet'];lt=transitions(left);rt=transitions(right)
    start=(left['machine']['initial'],right['machine']['initial']);todo=[start];seen={start}
    while todo:
        a,b=todo.pop()
        if ((a in left['machine']['favourable']) != (b in right['machine']['favourable'])):return False
        for c in alpha:
            pair=(lt[a,c],rt[b,c])
            if pair not in seen:seen.add(pair);todo.append(pair)
    return True

def pattern_matcher(patterns,alphabet):
    prefixes={''}
    for p in patterns:
        prefixes.update(p[:i] for i in range(1,len(p)))
    ordered=sorted(prefixes,key=lambda x:(len(x),x))
    ids={p:'m'+str(i) for i,p in enumerate(ordered)}
    states=[*ids.values(),'F'];tx={}
    for p,state in ids.items():
        for c in alphabet:
            candidate=p+c
            if any(candidate.endswith(target) for target in patterns):dest='F'
            else:
                suffix=max((x for x in prefixes if candidate.endswith(x)),key=len)
                dest=ids[suffix]
            tx[(state,c)]=dest
    for c in alphabet:tx[('F',c)]='F'
    return dfa(states,alphabet,tx,ids[''],['F'])

def same_pattern_language(machine,patterns):
    target=pattern_matcher(patterns,machine['machine']['alphabet'])
    return equivalent_automata(machine,target)

def automaton_active(machine,state):
    if machine['machine']['kind']=='DFA':return frozenset(state if isinstance(state,(set,frozenset)) else {state})
    return epsilon_closure(machine,state)

def automaton_step(machine,active,symbol):
    if machine['machine']['kind']=='DFA':
        return frozenset({transitions(machine)[(next(iter(active)),symbol)]})
    return nfa_step(machine,active,symbol)

def equivalent_automata(left,right):
    """Exact product search for DFA/NFA language equivalence."""
    alpha=left['machine']['alphabet']
    if alpha!=right['machine']['alphabet']:return False
    a0=automaton_active(left,{left['machine']['initial']})
    b0=automaton_active(right,{right['machine']['initial']})
    todo=[(a0,b0)];seen=set(todo)
    lf=set(left['machine']['favourable']);rf=set(right['machine']['favourable'])
    while todo:
        a,b=todo.pop()
        if bool(set(a)&lf)!=bool(set(b)&rf):return False
        for c in alpha:
            pair=(automaton_step(left,a,c),automaton_step(right,b,c))
            if pair not in seen:seen.add(pair);todo.append(pair)
    return True

def substring_nfa(patterns,alphabet):
    """Construct the standard search-and-guess NFA for one or more patterns."""
    trans={};states=['s','f'];final='f'
    def edge(src,sym,dst):trans.setdefault((src,sym),[]).append(dst)
    for c in alphabet:edge('s',c,'s')
    next_id=0
    for p in patterns:
        prev='s'
        for i,c in enumerate(p):
            state=final if i==len(p)-1 else f'p{next_id}_{i+1}'
            if state!=final:next_id+=1;states.append(state)
            edge(prev,c,state);prev=state
    for c in alphabet:edge(final,c,final)
    return nfa(states,alphabet,trans,'s',final)

def parse_machine_description(text,alphabet):
    """Turn the finite transition prose used in the answer options into a machine."""
    import re
    kind='NFA' if text.startswith('NFA:') else 'DFA'
    if 'after any b, move directly' in text:
        return dfa('su',alphabet,{('s','a'):'s',('s','b'):'u',('u','a'):'u',('u','b'):'u'},'s','u')
    edges=re.findall(r'(\w+)-([ab])→(\w+)',text)
    states=['s','p','q','r','u']
    if 'on a it branches to p' in text:edges.append(('s','a','p'))
    if 'branches on b to p' in text:edges.append(('s','b','p'))
    if 's loops on a;' in text:edges.append(('s','a','s'))
    loop_single=re.findall(r'(\w+) loops on ([ab])(?:\.|;)',text)
    edges.extend((state,symbol,state) for state,symbol in loop_single)
    loop_matches=re.findall(r'(\w+) loops on ([ab])(?: and |,)([ab])',text)
    for state,a,b in loop_matches:edges.extend([(state,a,state),(state,b,state)])
    if not edges:return None
    if kind=='NFA':
        tx={}
        for a,c,b in edges:tx.setdefault((a,c),[]).append(b)
        return nfa(states,alphabet,tx,'s','u')
    tx={(a,c):b for a,c,b in edges}
    if 'all other transitions reject' in text:
        states.append('d')
        for q in list(states):
            for c in alphabet:tx.setdefault((q,c),'d')
        tx[('d','a')]='d';tx[('d','b')]='d'
    if any((q,c) not in tx for q in states for c in alphabet):return None
    return dfa(states,alphabet,tx,'s','u')

def regex_nfa(pattern,alphabet):
    """Thompson construction for the literal/union/concatenation/star subset used here."""
    from re import _parser,_constants
    parsed=_parser.parse(pattern,0);states=[];trans={};serial=0
    def fresh():
        nonlocal serial
        value=f'r{serial}';serial+=1;states.append(value);return value
    def edge(a,symbol,b):trans.setdefault((a,symbol),[]).append(b)
    def compile_seq(seq):
        start=fresh();current=start
        for op,arg in seq:
            if op is _constants.LITERAL:
                nxt=fresh();edge(current,chr(arg),nxt);current=nxt
            elif op is _constants.IN:
                nxt=fresh()
                for member,value in arg:
                    if member is not _constants.LITERAL:raise ValueError((op,arg,pattern))
                    edge(current,chr(value),nxt)
                current=nxt
            elif op is _constants.SUBPATTERN:
                substart,subend=compile_seq(arg[-1]);edge(current,'ε',substart);nxt=fresh();edge(subend,'ε',nxt);current=nxt
            elif op is _constants.BRANCH:
                nxt=fresh();join=fresh()
                for branch in arg[1]:
                    bs,be=compile_seq(branch);edge(nxt,'ε',bs);edge(be,'ε',join)
                edge(current,'ε',nxt);after=fresh();edge(join,'ε',after);current=after
            elif op is _constants.MAX_REPEAT:
                minimum,maximum,sub=arg
                if minimum!=0 or maximum!=_constants.MAXREPEAT:raise ValueError(pattern)
                rs,re=compile_seq(sub);after=fresh();edge(current,'ε',after);edge(current,'ε',rs)
                edge(re,'ε',rs);edge(re,'ε',after);current=after
            else:raise ValueError((op,arg,pattern))
        return start,current
    start,end=compile_seq(parsed)
    return nfa(states,alphabet,trans,start,end)

def suffix_machine(pattern,alphabet):
    prefixes=['']+[pattern[:i] for i in range(1,len(pattern)+1)]
    names={p:f'q{i}' for i,p in enumerate(prefixes)};tx={}
    for p,state in names.items():
        for c in alphabet:
            candidate=p+c
            suffix=max((x for x in prefixes if candidate.endswith(x)),key=len)
            tx[(state,c)]=names[suffix]
    return dfa(list(names.values()),alphabet,tx,names[''],names[pattern])

def equivalent_to_predicate(machine,alphabet,predicate,max_length):
    # Enumerate all words up to the product-state bound for these finite-memory
    # predicates. This also catches a shortest distinguishing counterexample.
    accepts=nfa_accept if machine['machine']['kind']=='NFA' else dfa_accept
    return all(accepts(machine,''.join(w))==predicate(''.join(w))
        for n in range(max_length+1) for w in product(alphabet,repeat=n))

def cell_claim(label,machine):
    import re
    m=re.fullmatch(r'(\S+) on (\S+) goes to (.+)\.',label)
    if m:
        state,symbol,dest=m.groups()
        actual=(nfa_transitions(machine).get((state,symbol),set())
                if machine['machine']['kind']=='NFA' else
                ({transitions(machine)[(state,symbol)]} if (state,symbol) in transitions(machine) else set()))
        if dest.startswith('{') and dest.endswith('}'):
            claimed=set(dest[1:-1].split(',')) if dest[1:-1] else set()
        else:claimed={dest}
        return actual==claimed
    m=re.fullmatch(r'(\S+) on (\S+) has no destination\.',label)
    if m:
        state,symbol=m.groups()
        return not nfa_transitions(machine).get((state,symbol),set()) if machine['machine']['kind']=='NFA' else (state,symbol) not in transitions(machine)
    return None

def subset_claim(label, nd, converted):
    """Evaluate a prose subset-construction claim against a computed DFA."""
    import re
    start,finals,table,reachable=independent_subset_model(nd)
    m=re.fullmatch(r'(?:The DFA start state is|The initial subset is) (.+)\.',label)
    if m:return m[1]==start
    if label=='The initial state is {s}; ε-closure adds no other state.':
        return epsilon_closure(nd,{nd['machine']['initial']})==frozenset({nd['machine']['initial']})
    m=re.fullmatch(r'The favourable subsets are (.+)\.',label)
    if m:
        claimed=set(re.findall(r'\{[^}]+\}|∅',m[1]))
        return claimed==finals
    m=re.fullmatch(r'Only subsets containing (\w+) are favourable\.',label)
    if m:
        old_final=set(nd['machine']['favourable'])
        state=m[1]
        return all((state in subset.strip('{}').split(',')) ==
                   bool(set(subset.strip('{}').split(','))&old_final)
                   for subset in reachable)
    m=re.fullmatch(r'(.+) on (\S+) goes to (.+)\.',label)
    if m:
        state,symbol,dest=m.groups()
        claimed=parse_subset_label(dest)
        return state in {s for s,_ in table} and table.get((state,symbol))==('∅' if claimed==frozenset() else '{'+','.join(sorted(claimed,key=lambda q:next((i for i,n in enumerate(nd['nodes']) if n['id']==q),999)))+'}')
    m=re.fullmatch(r'(.+) on (\S+) has no destination\.',label)
    if m:return False
    m=re.fullmatch(r'(.+) is favourable because it contains (\w+)\.',label)
    if m:
        subset,member=m.groups()
        return (member in subset.strip('{}').split(',')) == (subset in finals)
    if label=='The empty subset is favourable.':return '∅' in finals
    if label=='Every subset is favourable.':return reachable<=finals
    if label=='∅ loops to itself on both a and b.' or label=='∅ loops on a and b.':
        return all(table.get(('∅',c))=='∅' for c in nd['machine']['alphabet'])
    if label=='The empty subset is a legitimate subset-construction state.':
        return '∅' in reachable
    if label=='The empty subset represents that no NFA state is currently reachable.':return True
    if label=='A DFA transition may be missing from the empty subset.':
        empty=next((n['id'] for n in converted['nodes'] if n['label']=='∅'),None)
        return any(('∅',c) not in table for c in nd['machine']['alphabet'])
    return None

def valid_dfa_trace_claim(label,machine,expected_word):
    """Check every displayed configuration, consumed symbol and verdict."""
    import re
    cfgs=re.findall(r'\(([^,()]+),\s*([^()]*)\)',label)
    if not cfgs:return False
    configs=[(s.strip(),word(rem.strip())) for s,rem in cfgs]
    if configs[0]!=(machine['machine']['initial'],expected_word):return False
    tx=transitions(machine)
    for (s,rem),(t,next_rem) in zip(configs,configs[1:]):
        if len(rem)==len(next_rem):
            return False
        elif len(rem)==len(next_rem)+1:
            if rem[1:]!=next_rem or tx.get((s,rem[0]))!=t:return False
        else:return False
    end,unread=configs[-1]
    if unread:return False
    accepted=end in machine['machine']['favourable']
    verdict='accepted' if accepted else 'rejected'
    if label.endswith(f'{expected_word or "ε"} is {verdict}.'):return True
    m=re.search(r'the final state is (favourable|not favourable)\.',label)
    return bool(m) and (m[1]=='favourable')==accepted

def valid_nfa_run_claim(label,machine,w):
    """Reconstruct a displayed NFA branch and validate each labelled edge."""
    import re
    configs=re.findall(r'\(([^,()]+),\s*([^()]*)\)',label)
    if not configs:return False
    path=[(s.strip(),word(rem.strip())) for s,rem in configs]
    if path[0]!=(machine['machine']['initial'],w):return False
    tx=nfa_transitions(machine)
    for (s,rem),(t,next_rem) in zip(path,path[1:]):
        if rem==next_rem:
            if t not in tx.get((s,'ε'),set()):return False
        elif len(rem)==len(next_rem)+1 and rem[1:]==next_rem:
            if t not in tx.get((s,rem[0]),set()):return False
        else:return False
    state,unread=path[-1]
    terminal=label.split('→')[-1].strip()
    if terminal.startswith('stuck with '):
        return terminal==f'stuck with {unread} unread' and not any(
            dest for (src,sym),dest in tx.items() if src==state and
            (sym=='ε' or (unread and sym==unread[0])))
    if unread:return False
    if terminal=='complete and favourable':return state in machine['machine']['favourable']
    if terminal=='complete but non-favourable':return state not in machine['machine']['favourable']
    return False

def tree_relations(nodes,edges,root):
    children={x:[] for x in nodes}; parent={x:None for x in nodes}
    for a,b in edges:
        children[a].append(b);parent[b]=a
    level={root:0}; todo=[root]
    for v in todo:
        for c in children[v]:level[c]=level[v]+1;todo.append(c)
    return children,parent,level

def bst_from_insertion(values):
    """Build a lexical BST from a sequence, returning parent and side maps."""
    parent={values[0]:None};side={values[0]:None}
    children={values[0]:{}}
    for value in values[1:]:
        cur=values[0]
        while True:
            direction='left' if value<cur else 'right'
            if direction not in children[cur]:
                children[cur][direction]=value;parent[value]=cur;side[value]=direction;children[value]={}
                break
            cur=children[cur][direction]
    return parent,side,children

def bst_search_count(root,children,key):
    count=0;cur=root
    while cur is not None:
        count+=1
        if key==cur:return count
        cur=children[cur].get('left' if key<cur else 'right')
    return count

def tree_traversals(root,children):
    def pre(v):return [v]+sum((pre(x) for x in children[v]),[])
    def post(v):return sum((post(x) for x in children[v]),[])+[v]
    def ino(v):
        ch=children[v]
        if not ch:return [v]
        return ino(ch[0])+[v]+sum((ino(x) for x in ch[1:]),[])
    return pre(root),ino(root),post(root)

def draw_steps(f, edge_groups, captions):
    steps=[]; reveal=0
    for group,cap in zip(edge_groups,captions):
        reveal=max(reveal,max(group,default=-1)+1)
        steps.append(dict(caption=cap,activeNodes=sorted({x for j in group for x in (f['edges'][j]['from'],f['edges'][j]['to'])}) or [f['nodes'][0]['id']],
                          activeEdges=list(group),revealThrough=reveal))
    if not steps or steps[-1]['revealThrough']<len(f['edges']):
        steps.append(dict(caption='All transitions are now visible; follow one labelled edge for each input symbol.',
                          activeNodes=[n['id'] for n in f['nodes']],activeEdges=[],revealThrough=len(f['edges'])))
    return dict(figure=f,animationSteps=steps)
def machine_steps(d):
    return draw_steps(d,[[i] for i in range(len(d['edges']))],
        [f'Read {e.get("label","ε")} in {e["from"]}; the diagram sends the computation to {e["to"]}.'
         for e in d['edges']])

def concept9(id, nums, title, plain, rule, notation, trap, cue, d, minutes=6, scope='unmarked'):
    edges=d['edges']; groups=[]; caps=[]
    for j,e in enumerate(edges):
        groups.append([j]); caps.append(f'When the machine is in {e["from"]}, reading {e.get("label","ε")} follows the arrow to {e["to"]}.')
    info=draw_steps(d,groups,caps)
    cs[id]=dict(id=id,title=title,plainEnglish=plain,courseRule=rule,notation=[notation],
        watchOut=trap,sourceRefs=refs(nums,cue),estimatedMinutes=minutes,
        scope=scope,**info)
    if scope=='unmarked':cs[id]['cheat']=dict(text=cue,rank=len(cs))

def ask(id,c,prompt,options,correct,why,reasons,judge,*,level=1,sub=None,nums=None,minutes=None,givens='',extra=None,proof=False,trap=None):
    labels=list(options)
    if isinstance(correct,str): correct={correct}
    correct=set(correct)
    assert len(labels)>=5 and len(labels)==len(set(labels)) and correct and correct<set(labels),(id,labels,correct)
    rs=list(reasons)
    assert len(rs)==len(labels),(id,len(rs),len(labels))
    opts=[(label,label in correct,reason) for label,reason in zip(labels,rs)]
    q(id,c,prompt,opts,why,level=level,sub=sub,nums=nums,minutes=minutes,
      g=givens,extra=extra,trap=trap,shuffle=False)
    oracles[id]=lambda pid,activity,part,ch: bool(judge(ch['label']))

def assert_option(id,label,expected):
    if label!=expected:return False
    return True

# Exact source wording and source coverage checks happen before serialization.
assert 'contain either 111 or 101 as a substring' in P
assert 'all the strings of a s and b s that contain bbab as a substring' in T
assert 'Which vertices are children of j?' in S and 'None, j is a leaf.' in SS
assert 'The language consists of all strings over the alphabet {0, 1} apart from ε and 1' in SS

# Course diagrams transcribed from the inspected lecture pages.
end11=dfa('sqp','01',{('s','0'):'s',('s','1'):'q',('q','0'):'s',('q','1'):'p',('p','0'):'s',('p','1'):'p'},'s','p',
          [(0,0),(180,0),(360,0)])
mod3=dfa('rst','23',{('r','2'):'s',('r','3'):'s',('s','2'):'t',('s','3'):'t',('t','2'):'r',('t','3'):'r'},'r','r',
          [(0,0),(180,0),(360,0)],{'r':'q3n','s':'q3n+1','t':'q3n+2'})
aab=dfa('saxt','ab',{('s','a'):'a',('s','b'):'s',('a','a'):'x',('a','b'):'s',('x','a'):'x',('x','b'):'t',('t','a'):'t',('t','b'):'t'},'s','t',
        [(0,0),(180,0),(360,0),(540,0)],{'s':'s','a':'qa','x':'qaa','t':'qaab'})
parity=dfa('EE OE EO OO','ab',{
    ('EE','a'):'OE',('EE','b'):'EO',('OE','a'):'EE',('OE','b'):'OO',
    ('EO','a'):'OO',('EO','b'):'EE',('OO','a'):'EO',('OO','b'):'OE'
},'EE','EO',[(0,0),(180,0),(0,180),(180,180)],{'EE':'even a, even b','OE':'odd a, even b','EO':'even a, odd b','OO':'odd a, odd b'})
nfa_example=nfa('sqr','ab',{('s','a'):[],('s','b'):['r'],('s','ε'):['q'],('q','a'):['s'],('r','a'):['q','r'],('r','b'):['q']},'s','s',
    [(0,0),(180,0),(360,0)])
# The slide-198/199 picture has s--b-->r, s--epsilon-->q, q--a-->s,
# r--a-->q and r, and r--b-->q.

concept9('memory',[189,190,191],'States remember the useful past',
    'A state is a compact memory of the part of the word already read.',
    'For a language ending in 11, remember whether the processed prefix ends in no 1, one relevant 1, or 11. For length divisible by 3, remember the length residue.',
    'For suffix 11: s means no trailing 1, q means one trailing 1, p means trailing 11. The initial state is s and p is favourable.',
    'A state records only the relevant suffix or residue, not the whole input.',
    'Choose state meanings first; then fill every state-symbol transition.',end11,7)
concept9('substring',[189,192],'Remember a pending substring',
    'Track the longest suffix seen so far that is also a prefix of the target pattern.',
    'For aab, s has no useful prefix, qa has a pending a, qaa has a pending aa, and qaab has found the substring and remains favourable.',
    'States s, qa, qaa, qaab correspond to progress 0, 1, 2, and complete.',
    'After a mismatch, retain any overlapping suffix that could begin a new match.',
    'Update the remembered pattern prefix after each symbol.',aab,7)
concept9('nfa',[196,197,198,199,200],'Nondeterministic choices and acceptance',
    'An NFA can follow several paths, and one complete favourable path is enough.',
    'An NFA may have multiple destinations, no destination, or an ε-jump. It accepts w if some computation reads all of w and ends in a favourable state.',
    'ε consumes no symbol. A configuration is (state, unread suffix).',
    'Getting stuck in a favourable state before the unread suffix is empty is not acceptance.',
    'Search for one complete favourable run; other bad runs do not cancel it.',nfa_example,8)
concept9('subset',[205,206,207,208,209,210,211,212,213],
    'Subset construction makes every NFA choice explicit',
    'A DFA state stores all NFA states that could currently be active.',
    'Begin with the ε-closure of the NFA start. For each symbol, collect all destinations and then take their ε-closure. Mark a subset favourable when it contains an original favourable state.',
    'δD(P,x) = ε-closure({q : q is reachable from some p in P by x}); the initial subset is ε-closure({s}).',
    'Close again after each consumed symbol. The empty subset is a valid dead state.',
    'Move all active states together, then apply ε-closure.',subset_dfa(nfa_example)[0],10)
concept9('tree_review',[140,141,150,151,152,160,161,162,163,164,165],
    'Read rooted trees and search paths',
    'Parent links determine ancestry; a search tree compares each new word along one path.',
    'A rooted tree has one root. Internal vertices have children; leaves do not. In a binary search tree, smaller keys go left and larger keys go right. FC1 inorder for a general rooted tree visits the leftmost subtree, root, then the remaining subtrees left to right.',
    'Preorder is root then subtrees; postorder is subtrees then root. Lexicographic comparison is character-by-character.',
    'Do not treat every tree as binary when applying the FC1 inorder convention.',
    'Keep the source child order when traversing.',fig('a b c d',[(0,1),(0,2),(0,3)],xy=[(200,0),(0,140),(200,140),(400,140)]),8)

# Visual worked examples use the same state diagrams that appear in the lectures.
def trace_frames(d,w):
    path=dfa_trace(d,w); steps=[]; tx=transitions(d)
    for i,state in enumerate(path):
        active=[]
        if i:
            active=[j for j,e in enumerate(d['edges']) if e['from']==path[i-1] and e.get('label')==w[i-1] and e['to']==state]
        left=show(w[i:])
        caption=(f'Start in {state} with {left} unread.' if not i else
                 f'Read {w[i-1]} in {path[i-1]}; the state remembers {state}, with {left} unread.')
        if i==len(w): caption+=(' The final state is favourable, so accept.' if state in d['machine']['favourable'] else ' The final state is not favourable, so reject.')
        steps.append(dict(caption=caption,activeNodes=[state],activeEdges=active,revealThrough=len(d['edges'])))
    return dict(figure=d,animationSteps=steps)

def worked(id,c,prompt,options,correct,why,reasons,judge,d,word_in,givens,nums,trap=None):
    extra=trace_frames(d,word_in)
    ask(id,c,prompt,options,correct,why,reasons,judge,level=1,minutes=5,
        givens=givens,extra=extra,nums=nums,trap=trap)

worked('W1','memory','For the lecture DFA for binary strings ending in 11, which inputs are accepted?',
    ['ε','0','11','1011','110'],{'11','1011'},
    'The state records the last two relevant bits.|Only inputs ending in 11 finish at p.',
    ['The empty input ends at s.','The input ends at s.','The input ends in 11 and finishes at p.','The input ends in 11 and finishes at p.','The input ends in 10 and finishes at s.'],
    lambda x:dfa_accept(end11,word(x)),end11,'1011','Lecture example: states remember the suffix needed to decide whether the processed word ends with 11.',[190,189])
worked('W2','substring','For the DFA matching aab, which words have reached its favourable state?',
    ['aab','baab','aba','aa','ε'],{'aab','baab'},
    'Follow the pending prefix after each symbol.|The machine becomes favourable when the full substring aab has appeared.',
    ['The final aab completes the pattern.','The final three symbols are aab.','The longest matched prefix is only a.','The machine has seen aa but no following b.','No symbol has been read.'],
    lambda x:dfa_accept(aab,word(x)),aab,'baab','Lecture example: a DFA that remembers progress through the substring aab.',[192])

# Tutorial 9.1: the diagram has s-a->q, s-b->f, q-a->f, q-b->s,
# with both labelled loops on the favourable state f.
t91=dfa('sqf','ab',{('s','a'):'q',('s','b'):'f',('q','a'):'f',('q','b'):'s',('f','a'):'f',('f','b'):'f'},'s','f',
        [(0,0),(190,0),(380,0)])
ask('T9.1(a)','nfa','Is the pictured machine deterministic or nondeterministic?',
    ['It is deterministic.',
     'It is nondeterministic because f has loops on two symbols.',
     'It is nondeterministic because s has two outgoing arrows.',
     'It is nondeterministic because it has a favourable state.',
     'It is nondeterministic because transitions lead to different states.'],
    {'It is deterministic.'},
    'Inspect each state and each input symbol separately.|The transitions on s, q and f each have exactly one destination for a and one for b.',
    ['Every state has exactly one outgoing transition for each of a and b.',
     'A loop on two different symbols does not create a choice for one input symbol.',
     'The two outgoing arrows from s have different labels.',
     'Determinism depends on each individual state-symbol pair.',
     'A favourable state indicates acceptance only.'],
    lambda x:x=='It is deterministic.' and all(
        len([e for e in t91['edges'] if e['from']==s and e.get('label')==c])==1
        for s in ('s','q','f') for c in ('a','b')),
    level=0,sub='9.1(a)',nums=[178],minutes=2,givens='States s and q are single; f is favourable. Arrows are s-a→q, s-b→f, q-a→f, q-b→s, and f loops on a and b.',
    extra=machine_steps(t91))

def t91_claims(w):
    path=dfa_trace(t91,w); accepted=path[-1] in t91['machine']['favourable']
    configs=', '.join(f'({s}, {show(w[i:])})' for i,s in enumerate(path))
    verdict='accepted' if accepted else 'rejected'
    correct=f'({configs}); {show(w)} is {verdict}.'
    wrong_final='q' if path[-1]=='f' else 'f'
    wrong_path=path[:-1]+[wrong_final]
    badconfigs=', '.join(f'({s}, {show(w[i:])})' for i,s in enumerate(wrong_path))
    opts=[correct,
      f'({badconfigs}); {show(w)} is {verdict}.',
      f'({configs}); {show(w)} is '+('rejected.' if accepted else 'accepted.'),
      f'Only the final configuration ({path[-1]}, ε) is shown; {show(w)} is {verdict}.',
      f'Trace omitting the initial configuration: {", ".join(f"({s}, {show(w[i:])})" for i,s in enumerate(path[1:],1))}; {show(w)} is {verdict}.']
    reasons=[
      'The state sequence is computed from the unique outgoing edge for each symbol, and the verdict uses the final state.',
      'The final state in this trace conflicts with the transition reached by the last symbol.',
      'The trace is correct, but the verdict reverses whether the endpoint is favourable.',
      'A final state alone omits the required computation and cannot establish the requested trace.',
      'This formatting skips or corrupts a configuration; the full trace must include every consumed symbol.']
    ask('T9.1(b)-'+w,'nfa',
        f'For input {show(w)}, which option shows the complete computation from the initial state and the correct verdict?',
        opts,{correct},
        'Start in s and follow one uniquely determined arrow for each symbol.|Read the whole word; only the final state f is favourable.',
        reasons,lambda x:valid_dfa_trace_claim(x,t91,w),level=1,sub='9.1(b)',nums=[199],minutes=3,
        givens='The transition diagram in Tutorial Exercise 9.1 is the read-only input.',
        extra=trace_frames(t91,w))
for _w in ['ba','aa','ababab','ababa','ababb']: t91_claims(_w)
lang91=['Words over {a,b} that start with b or contain aa or bb.',
        'All words starting with b.',
        'All words containing aa.',
        'All words containing bb.',
        'All nonempty words over {a,b}.']
def t91_language_claim(label):
    def candidate(w):
        if label==lang91[0]:return w.startswith('b') or 'aa' in w or 'bb' in w
        if label==lang91[1]:return w.startswith('b')
        if label==lang91[2]:return 'aa' in w
        if label==lang91[3]:return 'bb' in w
        return bool(w)
    # The claim recognizers are finite-memory properties; the product of the
    # three-state source DFA and each small recognizer has fewer than 20 states.
    return all(dfa_accept(t91,''.join(w))==candidate(''.join(w))
        for n in range(12) for w in product('ab',repeat=n))
good91={lang91[0]}
ask('T9.1(c)','nfa','Select every true description of the language accepted by the pictured machine.',
    lang91,good91,
    'A b in s or an a in q reaches f.|Once f is reached, the remaining suffix cannot undo acceptance.',
    ['This rule exactly matches the source transition graph.',
     'This omits words accepted after a repeated a.',
     'This omits words accepted after a repeated b.',
     'This omits words accepted after an aa substring.',
     'The empty word is not in the nonempty-word language.'],
    t91_language_claim,level=1,sub='9.1(c)',nums=[199],minutes=4,
    givens='A computation is accepted only after every input symbol has been read.',
    extra=machine_steps(t91))

# Tutorial 9.2: parity of a and b counts. Choose the correct state meanings,
# start/favourable states and each transition in a complete DFA specification.
parity_claims=[
 ('State EE means even a-count and even b-count.',True),
 ('State OE means odd a-count and even b-count.',True),
 ('State EO means even a-count and odd b-count.',True),
 ('State OO means odd a-count and odd b-count.',True),
 ('The initial state is EE and the sole favourable state is EO.',True),
 ('EE on a goes to OE.',True),('EE on b goes to EO.',True),
 ('OE on a goes to EE.',True),('OE on b goes to OO.',True),
 ('EO on a goes to OO.',True),('EO on b goes to EE.',True),
 ('OO on a goes to EO.',True),('OO on b goes to OE.',True),
 ('The initial state is EO because the empty word has an odd number of b symbols.',False),
 ('OO on b goes to EE.',False),('OE on a goes to EO.',False),
 ('Every state is favourable because every word has a parity.',False)]
labels92=[x for x,_ in parity_claims];good92={x for x,v in parity_claims if v}
def parity_claim(label):
    import re
    m=re.fullmatch(r'State (EE|EO|OE|OO) means (even|odd) a-count and (even|odd) b-count\.',label)
    if m:return (m[1][0]=='E')==(m[2]=='even') and (m[1][1]=='E')==(m[3]=='even')
    if label=='The initial state is EE and the sole favourable state is EO.':
        return parity['machine']['initial']=='EE' and parity['machine']['favourable']==['EO']
    m=re.fullmatch(r'(EE|EO|OE|OO) on ([ab]) goes to (EE|EO|OE|OO)\.',label)
    if m:
        state,symbol,dest=m.groups();bits=list(state);pos=0 if symbol=='a' else 1
        bits[pos]='O' if bits[pos]=='E' else 'E'
        return ''.join(bits)==dest and transitions(parity)[(state,symbol)]==dest
    if label=='Every state is favourable because every word has a parity.':
        return len(parity['machine']['favourable'])==4
    return False
ask('T9.2','memory','Select the state meanings and transitions for a DFA that accepts exactly words with an even number of a’s and an odd number of b’s.',
    labels92,good92,
    'The empty word has even counts of both symbols, so begin at EE.|Each a toggles only the first parity and each b toggles only the second; accept even a and odd b.',
    [ ('This gives the required meaning of the first state.' if v else 'The stated parity meaning is inconsistent with its label.')
      for _,v in parity_claims],
    parity_claim,level=1,sub='9.2',nums=[186],minutes=7,
    givens='Alphabet {a,b}. The first letter of each state records a parity, the second b parity. E means even and O means odd.')

# Tutorial 9.3(a): nonempty binary strings.
t93a=dfa('sq','01',{('s','0'):'q',('s','1'):'q',('q','0'):'q',('q','1'):'q'},'s','q',[(0,0),(190,0)])
facts93a=[
 ('s is the initial, non-favourable state.',True),('q is favourable.',True),
 ('s on 0 goes to q.',True),('s on 1 goes to q.',True),
 ('q loops on 0 and on 1.',True),('ε is rejected.',True),
 ('Every nonempty input is accepted.',True),
 ('s is favourable.',False),('q on 0 returns to s.',False),
 ('A one-symbol input is rejected.',False),('The alphabet contains ε as a symbol.',False)]
g93a={x for x,v in facts93a if v}
def claim93a(label):
    if label=='s is the initial, non-favourable state.':
        return t93a['machine']['initial']=='s' and 's' not in t93a['machine']['favourable']
    if label=='q is favourable.':return 'q' in t93a['machine']['favourable']
    if label.startswith(('s on ','q on ')):return cell_claim(label,t93a)
    if label=='q loops on 0 and on 1.':
        return all(transitions(t93a)[('q',c)]=='q' for c in '01')
    if label=='ε is rejected.':return not dfa_accept(t93a,'')
    if label=='Every nonempty input is accepted.':
        return all(dfa_accept(t93a,''.join(w)) for n in range(1,5) for w in product('01',repeat=n))
    if label=='s is favourable.':return 's' in t93a['machine']['favourable']
    if label=='q on 0 returns to s.':return transitions(t93a)[('q','0')]=='s'
    if label=='A one-symbol input is rejected.':return any(not dfa_accept(t93a,c) for c in '01')
    if label=='The alphabet contains ε as a symbol.':return 'ε' in t93a['machine']['alphabet']
    return False
ask('T9.3(a)','memory','For the language of all binary strings except ε, select every fact that specifies the correct DFA.',
    [x for x,_ in facts93a],g93a,
    'The start must reject before any input is read.|After one symbol, move to a favourable state that remains favourable.',
    ['The start is the only state reached on zero input.',
     'At least one input symbol is required.',
     'Both first symbols must leave the initial state.',
     'The same transition handles either first symbol.',
     'Once nonempty, every continuation stays accepted.',
     'The initial state is non-favourable, so ε is rejected.',
     'Every nonempty word reaches q and stays there.',
     'That would accept ε.',
     'The machine would accept only after a new prefix pattern.',
     'Both 0 and 1 reach q and are accepted.',
     'ε is the empty word, not an alphabet symbol.'],
    claim93a,level=0,sub='9.3(a)',nums=[177,179],minutes=4,
    givens='Use two states, s for the empty prefix and q for a nonempty prefix.')

# Tutorial 9.3(b): begin with 2 and end with 3.
t93b=dfa('sqrd','23',{('s','2'):'q',('s','3'):'d',('q','2'):'q',('q','3'):'r',
 ('r','2'):'q',('r','3'):'r',('d','2'):'d',('d','3'):'d'},'s','r',
 [(0,120),(180,0),(360,120),(0,280)])
facts93b=[
 ('s is the initial state and r is favourable.',True),
 ('s on 2 goes to q; s on 3 goes to a rejecting trap d.',True),
 ('q on 2 stays q; q on 3 goes to r.',True),
 ('r on 2 goes to q; r on 3 stays r.',True),
 ('d loops on both 2 and 3.',True),
 ('The one-symbol word 2 is rejected.',True),
 ('The word 23 is accepted.',True),
 ('s on 3 goes directly to r.',False),('r on 2 stays at r.',False),
 ('q on 3 goes to d.',False),('The empty word is accepted.',False),
 ('Any word ending in 3 is accepted, even if it starts with 3.',False)]
g93b={x for x,v in facts93b if v}
def claim93b(label):
    import re
    if ';' in label and ' on ' in label:
        pieces=[piece.strip() for piece in label.split(';')]
        return all(claim93b(piece if piece.endswith('.') else piece+'.') for piece in pieces)
    m=re.fullmatch(r'(\w+) on ([23]) (?:goes to (?:a rejecting trap )?|stays(?: at)? )?(\w+)\.',label)
    if m:return cell_claim(f'{m[1]} on {m[2]} goes to {m[3]}.',t93b)
    m=re.fullmatch(r'(\w+) loops on both 2 and 3\.',label)
    if m:return all(transitions(t93b).get((m[1],c))==m[1] for c in '23')
    if label=='s is the initial state and r is favourable.':
        return t93b['machine']['initial']=='s' and t93b['machine']['favourable']==['r']
    if label=='The one-symbol word 2 is rejected.':return not dfa_accept(t93b,'2')
    if label=='The word 23 is accepted.':return dfa_accept(t93b,'23')
    if label=='The empty word is accepted.':return dfa_accept(t93b,'')
    if label=='Any word ending in 3 is accepted, even if it starts with 3.':
        return all(dfa_accept(t93b,''.join(w)) for n in range(1,5)
                   for w in product('23',repeat=n) if w[-1]=='3')
    return False
ask('T9.3(b)','memory','For strings over {2,3} that begin with 2 and end with 3, select all facts that specify the correct DFA.',
    [x for x,_ in facts93b],g93b,
    'Track whether the required first 2 has appeared, then remember the latest symbol for the ending condition.|A wrong first symbol enters a permanent trap.',
    ['The start must wait for the required leading 2; the accepting state means the most recent symbol was 3.',
     'A leading 3 can never be repaired.',
     'After a valid first 2, this loop preserves the valid prefix.',
     'Reading 3 makes the string acceptable at that point.',
     'A later 2 removes the ending-3 status.',
     'A leading 2 alone does not end in 3.',
     'The word 23 meets both conditions.',
     'A leading 3 violates the required prefix.',
     'After a 2, the current word no longer ends in 3.',
     'The transition 3 from q should reach the accepting state.',
     'No symbol has been read, so the prefix requirement fails.',
     'Both the first and last symbol conditions must hold.'],
    claim93b,level=1,sub='9.3(b)',nums=[189],minutes=5,
    givens='Use 2 for □ and 3 for ◇. Start in s. Use d as the trap, q for a valid prefix ending in 2 and r for a valid prefix ending in 3.')

# Tutorial 9.4: all words with at least three u symbols.
t94=dfa('pqrs','uv',{('p','u'):'p',('p','v'):'p',('q','u'):'r',('q','v'):'q',
 ('r','u'):'p',('r','v'):'r',('s','u'):'q',('s','v'):'s'},'s','p',
 [(540,0),(360,0),(180,0),(0,0)])
facts94=[
 ('p on u goes to p.',True),('p on v goes to p.',True),
 ('q on u goes to r.',True),('q on v goes to q.',True),
 ('r on u goes to p.',True),('r on v goes to r.',True),
 ('s on u goes to q.',True),('s on v goes to s.',True),
 ('s is the initial state; p alone is favourable.',True),
 ('q on u goes to p.',False),('r on u goes to q.',False),
 ('p on v goes to q.',False),('The initial state is p.',False)]
g94={x for x,v in facts94 if v}
def claim94(label):
    if label.startswith(('p on ','q on ','r on ','s on ')):return cell_claim(label,t94)
    if label=='s is the initial state; p alone is favourable.':
        return t94['machine']['initial']=='s' and t94['machine']['favourable']==['p']
    return False
ask('T9.4','memory','Complete the transition table so that exactly words with at least three u symbols are accepted. Select all correct remaining entries and state conditions.',
    [x for x,_ in facts94],g94,
    'Use s, q, r, p to remember zero, one, two, and at least three u symbols.|A v leaves the count unchanged; a third u reaches p and p remains accepting.',
    ['Once three u symbols have appeared, additional symbols preserve acceptance.',
     'The count is already at least three in p.',
     'This advances from one u to two.',
     'A v does not change the count of u symbols.',
     'A third u reaches the accepting threshold.',
     'A v does not change the count of u symbols.',
     'This is the given transition from s on u.',
     'A v keeps the zero-u state unchanged.',
     'This skips a required count state.',
     'The one-u state must advance to r, not p.',
     'The two-u state must advance to p on u.',
     'This fails to count at least three u symbols.',
     'The given start is s; p is the accepting threshold.'],
    claim94,level=1,sub='9.4',nums=[177,179],minutes=6,
    givens='States p,q,r,s; initial state s; sole favourable state p; s on u goes to q.')

# Tutorial 9.5: exact NFA table from the inspected original diagram/solution.
t95=nfa('spqrdht','ab',{
 ('s','a'):['h'],('s','ε'):['p'],
 ('p','a'):['q'],('p','b'):['r'],
 ('q','b'):['p','r'],
 ('r','a'):['r'],('r','b'):['d'],
 ('h','a'):['h','t'],('t','b'):['t'],('t','ε'):['d']
},'s','d',[(0,150),(180,20),(360,120),(520,220),(180,300),(390,300),(660,170)])
ask('T9.5(a)','nfa','Is the pictured machine deterministic or nondeterministic? Select the correct classification and reasons.',
    ['It is nondeterministic: s has an ε-jump and h has two a-destinations.',
     'It is deterministic because every state has an outgoing a-arrow.',
     'It is an NFA because q on b has two possible destinations.',
     'It is deterministic: an ε-arrow does not count as a transition.',
     'It is an NFA because its accepting state d has no outgoing arrows.'],
    {'It is nondeterministic: s has an ε-jump and h has two a-destinations.',
     'It is an NFA because q on b has two possible destinations.',
     'It is an NFA because its accepting state d has no outgoing arrows.'},
    'Check whether a state-symbol pair has zero, one, or multiple destinations, and whether ε-jumps occur.|Both the ε-jump and multiple same-symbol transitions violate DFA rules.',
    ['An ε-jump and multiple a or b destinations are allowed only in an NFA.',
     'DFA transitions must be unique for every state-symbol pair; h on a has two.',
     'The q,b cell contains both p and r.',
     'ε-jumps are part of NFA nondeterminism.',
     'The NFA definition permits an accepting state with no outgoing transitions; a DFA requires a destination for each symbol.'],
    lambda x: (
      x.startswith('It is nondeterministic:') and
      bool(nfa_transitions(t95).get(('s','ε'))) and len(nfa_transitions(t95).get(('h','a'),set()))>1
      or x.startswith('It is an NFA because q') and len(nfa_transitions(t95).get(('q','b'),set()))>1
      or x.startswith('It is an NFA because its accepting state') and
         all(not nfa_transitions(t95).get(('d',c),set()) for c in t95['machine']['alphabet'])
    ),
    level=0,sub='9.5(a)',nums=[196,197,198],minutes=3,
    givens='The input alphabet is {a,b}; d is the only favourable state.')

entries95=[
 ('s on a goes to {h}.',{'h'}),('s on b has no destination.',set()),('s on ε goes to {p}.',{'p'}),
 ('p on a goes to {q}.',{'q'}),('p on b goes to {r}.',{'r'}),
 ('q on a has no destination.',set()),('q on b goes to {p,r}.',{'p','r'}),
 ('r on a goes to {r}.',{'r'}),('r on b goes to {d}.',{'d'}),
 ('d has no outgoing transitions.',set()),('h on a goes to {h,t}.',{'h','t'}),
 ('h on b has no destination.',set()),('t on a has no destination.',set()),
 ('t on b goes to {t}.',{'t'}),('t on ε goes to {d}.',{'d'}),
 ('s on a goes to {p}.',{'p'}),('q on b goes only to {p}.',{'p'}),
 ('r on b goes to {r}.',{'r'}),('h on a goes only to {h}.',{'h'}),
 ('d on ε goes to {s}.',{'s'})]
good95={x for x,ds in entries95[:15]}
ask('T9.5(b)','nfa','Describe the pictured NFA as a transition table. Select all correct cell entries (including empty cells).',
    [x for x,_ in entries95],good95,
    'Read each arrow by its source, label and destination; list multiple arrows in the same cell.|The ε column contains s→p and t→d; a and b cells may be empty or contain several states.',
    [f'The diagram has {", ".join(sorted(ds)) if ds else "no"} destination(s) in this cell.' for _,ds in entries95],
    lambda x: (cell_claim(x,t95) if cell_claim(x,t95) is not None else
               x=='d has no outgoing transitions.' and
               all(not nfa_transitions(t95).get(('d',c),set()) for c in ('a','b'))),
    level=1,sub='9.5(b)',nums=[198],minutes=6,
    givens='States s,p,q,r,d,h,t; alphabet {a,b}; s is initial and d is favourable.',
    extra=machine_steps(t95))

def nfa_computation_choices(id,w):
    runs=all_runs(t95,w)
    runlabels=[]
    for path in runs:
        used=path[-1][1];last=path[-1][0]
        trace=' → '.join(f'({st}, {show(w[i:])})' for st,i in path)
        # If a branch became stuck before consuming the input, show its remaining suffix.
        if used<len(w): trace+=f' → stuck with {w[used:]} unread'
        elif last in t95['machine']['favourable']: trace+=' → complete and favourable'
        else: trace+=' → complete but non-favourable'
        runlabels.append(trace)
    # Stopping after the last input is legal even with an available ε edge.
    # Keep previous valid option IDs stable and append the missing stop at t.
    options=list(dict.fromkeys(runlabels))
    correct=set(options)
    errors = {
        f'(s, {w}) → (p, {w[1:]}) → (r, {w[2:]}) → (d, {show(w[3:])}) → complete and favourable':
            'The jump from s to p leaves the entire word unread.',
        f'(s, {w}) → (h, {w[1:]}) → (t, {w[1:]}) → (d, {w[1:]}) → stuck with {w[1:]} unread':
            'The arrow from h to t needs another a. It cannot leave the suffix unchanged.',
        f'(s, {w}) → (p, {w}) → (q, {w[1:]}) → (d, {w[2:]}) → stuck with {w[2:]} unread':
            'From q the b arrows lead to p and r. Neither goes straight to d.'
    }
    if w=='aabb':
        options.sort(key=lambda x: 'complete but' in x)
    options.extend(list(errors)[:max(2,6-len(options))])
    accept=nfa_accept(t95,w)
    verdict='accepted' if accept else 'rejected'
    for status in ('accepted','rejected'):
        label=f'The word is {status}.'
        options.append(label)
        if status==verdict: correct.add(label)
    def reason(label):
        if label in errors: return errors[label]
        if label.startswith('The word'):
            return ('A complete run reaches d with no input left.' if accept else
                    'Every branch stops with unread symbols, even those that reach d.')
        if 'stuck' in label:
            state,rem=re.findall(r'\((\w+), (\w+)\)',label)[-1]
            return f'At {state} there is no move for the next {rem[0]}. The unread suffix is {rem}.'
        if 'non-favourable' in label:
            return 'All input is read. Stopping at this point is legal even if an ε-jump is available.'
        return 'This path consumes the whole word and finishes at the favourable state d.'
    def judge(label):
        if label.startswith('The word'):
            return label == ('The word is accepted.' if nfa_accept(t95,w) else 'The word is rejected.')
        return valid_nfa_run_claim(label,t95,w)
    assert len(runs)=={'abb':3,'abbbb':3,'aabb':6}[w]
    ask(id,'nfa',f'For {w}, select every possible computation (including stuck branches) and the correct verdict.',
        options,correct,
        'Split at s. Jump to p without reading anything, or consume a to reach h.|'
        + {'abb':'From q on b, choose r to reach d on the last b. Choosing p ends at r.',
           'abbbb':'Both routes to d arrive too early. One leaves bb unread and the other leaves b.',
           'aabb':'Read aa to reach t and loop twice on b. Stop at t or jump to d after the last b.'}[w],
        [reason(x) for x in options],judge,level=2,sub='9.5(c)',nums=[199,200],minutes=7,
        givens='Each pair shows the current state and unread input.',
        extra=machine_steps(t95))
for w in ('abb','abbbb','aabb'):
    nfa_computation_choices('T9.5(c)-'+w,w)

# T9.6: both course-valid machines (a deterministic prefix-memory DFA and an
# NFA that guesses where the substring starts) are kept as answer options.
bbab_dfa=dfa('spqru','ab',{
 ('s','a'):'s',('s','b'):'p',('p','a'):'s',('p','b'):'q',
 ('q','a'):'r',('q','b'):'q',('r','a'):'s',('r','b'):'u',
 ('u','a'):'u',('u','b'):'u'},'s','u',
 [(0,0),(170,0),(340,0),(510,0),(680,0)])
bbab_nfa=nfa('spqru','ab',{
 ('s','a'):['s'],('s','b'):['s','p'],('p','b'):['q'],
 ('q','a'):['r'],('r','b'):['u'],('u','a'):['u'],('u','b'):['u']},
 's','u',[(0,0),(170,0),(340,0),(510,0),(680,0)])
opts96=[
 'DFA: s loops on a; s-b→p; p-a→s, p-b→q; q-a→r, q-b→q; r-a→s, r-b→u; u loops on a,b.',
 'NFA: s loops on a,b and also branches on b to p; p-b→q; q-a→r; r-b→u; u loops on a,b.',
 'DFA: after any b, move directly to the favourable state u.',
 'NFA: s loops on a,b; on a it branches to p, then p-b→q, q-b→r, r-a→u.',
 'DFA: s-b→p, p-b→q, q-a→r, r-b→u, and all other transitions reject.']
good96=set(opts96[:2])
ask('T9.6','substring','Choose all deterministic or nondeterministic automata that accept exactly the words over {a,b} containing bbab as a substring.',
    opts96,good96,
    'The remembered prefixes are ε, b, bb, and bba; once bbab occurs, remain favourable.|An NFA can also loop while guessing the first b of a matching occurrence.',
    ['The DFA state tracks the longest relevant pattern prefix; the final transition completes bbab.',
     'The NFA keeps a search branch and starts a candidate match at each b.',
     'This accepts words with any b, even when bbab never appears.',
     'The proposed branch spells abba. It misses the required bbab.',
     'Without fallback or loops, it misses valid occurrences after earlier symbols.'],
    lambda x: (lambda m: bool(m) and equivalent_automata(m,pattern_matcher(['bbab'],'ab')))(parse_machine_description(x,'ab')),
    level=2,sub='9.6',nums=[192,203],minutes=7,
    givens='The target substring is bbab; symbols before and after it are unrestricted.')

# T9.7 original NFA and its reachable subset DFA.
t97=nfa('spq','ab',{
 ('s','a'):['s','p'],('s','ε'):['p'],('s','b'):['q'],
 ('p','b'):['q'],('q','a'):['p','q']
},'s','q',[(0,0),(220,0),(440,0)])
d97,names97=subset_dfa(t97)
start97,finals97,table97,reachable97=independent_subset_model(t97)
assert (start97,finals97,table97)==(d97['machine']['initial'],set(d97['machine']['favourable']),transitions(d97))
assert set(names97.values())=={'{s,p}','{q}','{p,q}','∅'}
assert transitions(d97)[('{s,p}','a')]=='{s,p}'
assert transitions(d97)[('{s,p}','b')]=='{q}'
assert transitions(d97)[('{q}','a')]=='{p,q}'
facts97=[
 ('The DFA start state is {s,p}.',True),('The favourable subsets are {q} and {p,q}.',True),
 ('{s,p} on a goes to {s,p}.',True),('{s,p} on b goes to {q}.',True),
 ('{q} on a goes to {p,q}.',True),('{q} on b goes to ∅.',True),
 ('{p,q} on a goes to {p,q}.',True),('{p,q} on b goes to {q}.',True),
 ('∅ loops to itself on both a and b.',True),
 ('The initial state is {s}; ε-closure adds no other state.',False),
 ('The empty subset is favourable.',False),('{q} on b goes to {p}.',False),
 ('{p,q} on b goes to ∅.',False),('Every subset is favourable.',False)]
good97={x for x,v in facts97 if v}
ask('T9.7','subset','Transform the pictured NFA with the subset construction. Select every correct feature of the equivalent DFA.',
    [x for x,_ in facts97],good97,
    'The initial ε-closure of s is {s,p}; only subsets containing q are favourable.|For each symbol, collect destinations from all members and close under ε again.',
    ['The initial state includes p because s has an ε-jump to p.',
     'Both listed subsets contain the original favourable q.',
     'The a destinations from s and p give s,p again.',
     'Only s on b contributes q.',
     'q on a reaches itself and p.',
     'There is no b-arrow from q.',
     'q on a contributes both p and q.',
     'Only p on b contributes q.',
     'No original state is reachable from ∅.',
     'The ε closure contains p.',
     'No original favourable state is present in ∅.',
     'q has no b transition.',
     'p on b reaches q.',
     'Only subsets containing q are favourable.'],
    lambda x:subset_claim(x,t97,d97),level=2,sub='9.7',nums=[205,206,207,213],minutes=8,
    givens='The NFA has s initial, q favourable, s-a→s and p, s-ε→p, s-b→q, p-b→q, q-a→p and q.',
    extra=machine_steps(t97))

# Practice Work 9.1: original NFA transcribed from the scanned worksheet and
# independently checked against the official DFA diagram/solution.
p91=nfa('spr','ab',{
 ('s','a'):['r'],('s','b'):['r'],('s','ε'):['p'],
 ('p','a'):['r'],('p','b'):['p','r'],('r','a'):['s']
},'s','r',[(0,0),(190,180),(380,0)])
d91,names91=subset_dfa(p91)
start91,finals91,table91,reachable91=independent_subset_model(p91)
assert (start91,finals91,table91)==(d91['machine']['initial'],set(d91['machine']['favourable']),transitions(d91))
assert set(names91.values())=={'{s,p}','{r}','{p,r}','{s,p,r}','∅'}
assert set(d91['machine']['favourable'])=={'{r}','{p,r}','{s,p,r}'}
factsP91=[(f'{a} on {c} goes to {b}.',b) for (a,c),b in transitions(d91).items()]
goodP91={f'{a} on {c} goes to {b}.' for (a,c),b in transitions(d91).items()}
falseP91=[
 ('The initial subset is {s}.',False),('The initial subset is {s,p}.',True),
 ('{s,p} on a goes to {r}.',True),('{s,p} on b goes to {p,r}.',True),
 ('{r} on a goes to {s,p}.',True),('{r} on b goes to ∅.',True),
 ('{p,r} on a goes to {s,p,r}.',True),('{p,r} on b goes to {p,r}.',True),
 ('{s,p,r} on a goes to {s,p,r}.',True),('{s,p,r} on b goes to {p,r}.',True),
 ('∅ loops on a and b.',True),('Only subsets containing r are favourable.',True),
 ('{s,p} is favourable because it contains p.',False),
 ('{r} on b goes to {r}.',False),('{p,r} on b goes to {r}.',False),
 ('The empty subset is favourable.',False)]
labelsP91=[x for x,_ in falseP91]; goodP91={x for x,v in falseP91 if v}
ask('P9.1','subset','Apply subset construction to the worksheet NFA. Select all correct states, accepting subsets and transition facts in the resulting DFA.',
    labelsP91,goodP91,
    'The ε-closure of s is {s,p}.|Move each member on the same symbol, close again, and mark every subset containing r as favourable.',
    ['An ε-jump from s reaches p before the first input symbol.',
     'The start must include p.',
     's on a and p on a both reach r.',
     's reaches r on b and p reaches both p and r.',
     'r on a reaches s; its ε-closure is {s,p}.',
     'There is no b-transition from r.',
     'p on a reaches r and r on a reaches s.',
     'Both p and r have b-destinations p,r and none.',
     'The a destinations from s,p,r are r,r,s; closure gives all three.',
     'On b only p contributes p,r; r has no b-arrow.',
     'No NFA state can be reached from the empty active set.',
     'The original favourable state is r.',
     'A subset is favourable only if it contains r.',
     'The start does not contain r.',
     'The b destination from r is empty.',
     'The empty subset contains no favourable state.'],
    lambda x:subset_claim(x,p91,d91),level=2,sub='9.1',nums=[205,206,207,213],minutes=8,
    givens='Worksheet NFA: s initial, r favourable; s-a→r, s-b→r, s-ε→p; p-a→r, p-b→p,r; r-a→s.',
    extra=machine_steps(p91))

# Practice Work 9.2(a): both official solution styles are valid.
p92dfa=dfa('spqtr','01',{
 ('s','0'):'s',('s','1'):'p',('p','0'):'q',('p','1'):'t',
 ('q','0'):'s',('q','1'):'r',('t','0'):'q',('t','1'):'r',
 ('r','0'):'r',('r','1'):'r'},'s','r',
 [(0,0),(180,0),(360,0),(180,180),(540,0)])
p92nfa=nfa('sabcdf','01',{
 ('s','0'):['s'],('s','1'):['s','a','c'],
 ('a','1'):['b'],('b','1'):['f'],
 ('c','0'):['d'],('d','1'):['f'],
 ('f','0'):['f'],('f','1'):['f']},'s','f',
 [(0,0),(170,-100),(340,-100),(170,120),(340,120),(510,0)])
optsP92=[
 'DFA rows (0,1): s=(s,p), p=(q,t), q=(s,r), t=(q,r), r=(r,r); start s, final r.',
 'NFA: s loops on both bits. Paths labelled 111 and 101 lead from s to favourable f, which loops on both bits.',
 'DFA rows: s=(s,p), p=(q,t), q=(s,r), t=(q,q), r=(r,r); start s, final r.',
 'NFA with a branch that accepts after reading 110 or 100.',
 'DFA rows: s=(p,p), p=(q,t), q=(s,r), t=(q,r), r=(r,r); start s, final r.']
goodP92=set(optsP92[:2])
def p92_machine_claim(label):
    import re
    target=pattern_matcher(['111','101'],'01')
    if label.startswith('NFA:') or label.startswith('NFA with'):
        patterns=re.findall(r'\b[01]{3}\b',label)
        return len(patterns)>0 and equivalent_automata(substring_nfa(patterns,'01'),target)
    rows=re.findall(r'([spqtr])=\(([spqtr]),([spqtr])\)',label)
    if len(rows)!=5:return False
    tx={(state,'0'):zero for state,zero,one in rows}
    tx.update({(state,'1'):one for state,zero,one in rows})
    machine=dfa([state for state,_,_ in rows],'01',tx,'s','r')
    return equivalent_automata(machine,target)
ask('P9.2(a)','substring','Design a DFA or NFA for binary words containing 111 or 101. Select every correct machine description.',
    optsP92,goodP92,
    'The DFA tracks the longest suffix that is a prefix of either target; the NFA guesses the start of either pattern.|After a full target appears, remain favourable for every continuation.',
    ['The transitions track prefixes 1, 11 and 10, and the final state is absorbing.',
     'This NFA has a search branch and separate paths for 111 and 101.',
     'After 11 the machine is at t. A third 1 must reach r to accept 111.',
     'The required patterns end in 1, not 0.',
     'A leading 0 should leave the no-prefix state unchanged.'],
    p92_machine_claim,level=2,sub='9.2(a)',nums=[192,203],minutes=7,
    givens='The original task explicitly permits either a deterministic or nondeterministic finite automaton.')

fixedP92={'p on 1 goes to t.','s on 1 goes to p.'}
tableP92=[
 ('p on 0 goes to q.',True),('p on 1 goes to t.',True),
 ('q on 0 goes to s.',True),('q on 1 goes to r.',True),
 ('r on 0 goes to r.',True),('r on 1 goes to r.',True),
 ('s on 0 goes to s.',True),('s on 1 goes to p.',True),
 ('t on 0 goes to q.',True),('t on 1 goes to r.',True),
 ('q on 0 goes to q.',False),('t on 1 goes to t.',False),
 ('s on 0 goes to p.',False),('r on 0 goes to q.',False)]
goodTP92={x for x,v in tableP92 if v and x not in fixedP92}
ask('P9.2(b)','substring','Complete the DFA for binary words containing 111 or 101 as a substring. Select each correct missing cell value.',
    [x for x,_ in tableP92],goodTP92,
    'Use the state meanings for partial matches of 111 and 101.|The provided entries are p on 1→t and s on 1→p; all other listed cells fill the remaining table.',
    [ 'The table gives this transition.' if v else 'This transition differs from the required prefix update.'
      for _,v in tableP92],
    lambda x:(cell_claim(x,p92dfa) is True and x not in fixedP92),
    level=1,sub='9.2(b)',nums=[189,192],minutes=6,
    givens='The state order is p,q,r,s,t; start s; only favourable state r; fixed cells: p on 1→t and s on 1→p.')

# Small Group Tutorial 1: source page 1 and its solution image were rendered
# from the original PDFs because the extraction manifest had omitted page 1.
tree_nodes='a b c d e f g h i j k l m n o p q r s'.split()
tree_edges=[('a','b'),('a','c'),('a','d'),('b','e'),('b','f'),('b','g'),
 ('e','j'),('e','k'),('g','l'),('g','m'),('d','h'),('d','i'),('h','n'),
 ('i','o'),('i','p'),('o','q'),('o','r'),('o','s')]
tree_xy={'a':(340,0),'b':(160,130),'c':(340,130),'d':(520,130),
 'e':(60,260),'f':(160,260),'g':(260,260),'h':(460,260),'i':(580,260),
 'j':(10,390),'k':(110,390),'l':(210,390),'m':(310,390),'n':(410,390),
 'o':(530,390),'p':(630,390),'q':(470,520),'r':(530,520),'s':(590,520)}
tree_fig=dict(
 nodes=[dict(id=x,label=x,x=tree_xy[x][0],y=tree_xy[x][1]) for x in tree_nodes],
 edges=[{'from':a,'to':b} for a,b in tree_edges],directed=True,
 alt='Rooted tree: a is root; children are a→b,c,d; b→e,f,g; e→j,k; g→l,m; d→h,i; h→n; i→o,p; o→q,r,s.')
tree_steps=draw_steps(tree_fig,[[i] for i in range(len(tree_edges))],
 [f'Reveal the parent-child edge {a} to {b}; child order is read left to right.' for a,b in tree_edges])
tree_givens='Use the rooted tree shown. Read the tree from the top. The child order is left to right. The full vertex set is a through s.'
tree_children,tree_parent,tree_level=tree_relations(tree_nodes,tree_edges,'a')
def tree_claim(part_id,label):
    if part_id=='S9.1(a)':return label=='a' and tree_parent[label] is None
    if part_id=='S9.1(b)':return label in tree_nodes and bool(tree_children[label])
    if part_id=='S9.1(c)':return label in tree_nodes and not tree_children[label]
    if part_id=='S9.1(d)':
        return ((label=='None; there are no such vertices.') and not tree_children['j']) or label in tree_children['j']
    if part_id=='S9.1(e)':return label==tree_parent['h']
    if part_id=='S9.1(f)':return label in [x for x in tree_children[tree_parent['o']] if x!='o']
    if part_id=='S9.1(g)':
        v='m';anc=set()
        while tree_parent[v] is not None:v=tree_parent[v];anc.add(v)
        return label in anc
    if part_id=='S9.1(h)':
        stack=list(tree_children['b']);descendants=set()
        while stack:
            v=stack.pop();descendants.add(v);stack.extend(tree_children[v])
        return label in descendants
    if part_id=='X19':return label in {v for v,lvl in tree_level.items() if lvl==max(tree_level.values())}
    if part_id=='X20':return label==tree_parent['o']
    return False
def tree_options(correct,include_none=False):
    labels=list(tree_nodes)
    if include_none:labels+=['None; there are no such vertices.']
    return labels
def tree_reason(v,correct,kind):
    if v=='None; there are no such vertices.':
        return 'No vertex in the requested relation qualifies.' if not correct else 'The requested set is empty.'
    return (f'{v} is in the requested set.' if v in correct else f'{v} is not in the requested set.')

ask('S9.1(a)','tree_review','In the pictured rooted tree, which vertex is the root?',
    ['a','b','c','d','e'],{'a'},
    'The root is the unique top vertex with no parent.|The incoming start of the tree is a.',
    ['The only vertex without a parent is a.','b is below a.','c is a child of a.','d is a child of a.','e is below b.'],
    lambda x:tree_claim('S9.1(a)',x),level=0,sub='1(a)',nums=[140,141],minutes=2,givens=tree_givens,extra=tree_steps)
internal={v for v in tree_nodes if tree_children[v]}
ask('S9.1(b)','tree_review','Select all internal vertices of the pictured rooted tree.',
    tree_options(internal),internal,
    'An internal vertex has at least one child.|Use the visible outgoing parent-child edges; leaves have none.',
    [tree_reason(v,internal,'internal') for v in tree_nodes],
    lambda x:tree_claim('S9.1(b)',x),level=1,sub='1(b)',nums=[140,141],minutes=3,givens=tree_givens,extra=tree_steps)
leaves={v for v in tree_nodes if not tree_children[v]}
ask('S9.1(c)','tree_review','Select all leaves of the pictured rooted tree.',
    tree_options(leaves),leaves,
    'A leaf has no children.|Every vertex without an outgoing child edge belongs in the answer.',
    [tree_reason(v,leaves,'leaf') for v in tree_nodes],
    lambda x:tree_claim('S9.1(c)',x),level=1,sub='1(c)',nums=[140,141],minutes=3,givens=tree_givens,extra=tree_steps)
ask('S9.1(d)','tree_review','Which vertices are children of j?',
    tree_options(set(),True),{'None; there are no such vertices.'},
    'Read edges away from the root.|j is a leaf, so it has no children.',
    [tree_reason(v,set(),'child') for v in tree_nodes]+['j has no children because it is a leaf.'],
    lambda x:tree_claim('S9.1(d)',x),level=0,sub='1(d)',nums=[140,141],minutes=2,givens=tree_givens,extra=tree_steps,
    trap='The question names a vertex that looks like it might have children; verify the diagram.')
ask('S9.1(e)','tree_review','Which vertex is the parent of h?',
    ['a','b','c','d','i'],{'d'},
    'Follow the edge entering h from its parent.|h is a child of d.',
    ['a is an ancestor but not the parent.','b is on another branch.','c is a leaf child of a.','The edge d→h gives the parent.','i is a sibling of h.'],
    lambda x:tree_claim('S9.1(e)',x),level=0,sub='1(e)',nums=[140,141],minutes=2,givens=tree_givens,extra=tree_steps)
ask('S9.1(f)','tree_review','Which vertices are siblings of o?',
    ['h','n','p','q','r'],{'p'},
    'Siblings share the same parent and are distinct vertices.|o and p both have parent i.',
    ['h has parent d.','n has parent h.','p shares parent i with o.','q is a child of o.','r is a child of o.'],
    lambda x:tree_claim('S9.1(f)',x),level=0,sub='1(f)',nums=[140,141],minutes=2,givens=tree_givens,extra=tree_steps)
ancestors=set();_ancestor='m'
while tree_parent[_ancestor] is not None:_ancestor=tree_parent[_ancestor];ancestors.add(_ancestor)
ask('S9.1(g)','tree_review','Select all ancestors of m (do not include m itself).',
    tree_options(ancestors),ancestors,
    'Follow the unique path from the root to m.|The path is a→b→g→m, so omit m and keep the three earlier vertices.',
    [tree_reason(v,ancestors,'ancestor') for v in tree_nodes],
    lambda x:tree_claim('S9.1(g)',x),level=1,sub='1(g)',nums=[140,141],minutes=3,givens=tree_givens,extra=tree_steps)
desc=set();_stack=list(tree_children['b'])
while _stack:_v=_stack.pop();desc.add(_v);_stack.extend(tree_children[_v])
ask('S9.1(h)','tree_review','Select all descendants of b (do not include b itself).',
    tree_options(desc),desc,
    'Start below b and collect every child and lower descendant.|The branches are e,f,g, with j,k below e and l,m below g.',
    [tree_reason(v,desc,'descendant') for v in tree_nodes],
    lambda x:tree_claim('S9.1(h)',x),level=1,sub='1(h)',nums=[140,141],minutes=3,givens=tree_givens,extra=tree_steps)

# Small Group Tutorial 2: normalize sentence tokens to lowercase and remove
# punctuation, matching the official worked solution's displayed tree.
bst_order=re.findall(r'[A-Za-z]+','Old programmers never die, they just lose their memories.'.lower())
bst_parent,bst_side,bst_children=bst_from_insertion(bst_order)
# Encode each insertion by the parent and side of its first free slot.
def bst_label(relations):
    return ' · '.join(parent+'-'+side[0].upper() for parent,side in relations)

slots=[(bst_parent[v],bst_side[v]) for v in bst_order[1:]]
bst_correct=bst_label(slots)
bst_labels=[bst_correct]
for i in (1,4,5,6,7):
    variant=slots.copy()
    parent,side=variant[i]
    variant[i]=(parent,'left' if side=='right' else 'right')
    if i==1: variant[0]=('old','left')
    bst_labels.append(bst_label(variant))

def bst_valid(label):
    # Replay insertions from the sentence without consulting the built tree.
    children={}
    for key,claim in zip(bst_order[1:],label.split(' · '),strict=True):
        node=bst_order[0]
        while True:
            side='L' if key<node else 'R'
            if (node,side) not in children:break
            node=children[node,side]
        if claim!=node+'-'+side:return False
        children[node,side]=key
    return True

bst_fig=fig(['old','never','programmers','die','they','just','their','lose','memories'],
 [(0,1),(0,2),(1,3),(2,4),(3,5),(5,7),(7,8),(4,6)],True,
 [(350,0),(120,130),(580,130),(40,260),(700,260),(100,390),(800,390),(160,520),(220,650)],
 'Lexicographic BST with old at root, never left, programmers right, die below never, they below programmers, and each remaining word placed by comparison.')
bst_steps=draw_steps(bst_fig,[[i] for i in range(len(bst_fig['edges']))],
 ['Insert the next word by following lexicographic comparisons.' for _ in bst_fig['edges']])
ask('S9.2(a)','tree_review','Insert the lowercase words in order, ignoring punctuation. Which list gives the parent and side of each insertion after old?',
    bst_labels,{bst_correct},
    'Start at old. Route programmers right and never left.|Follow never → die → just → lose to insert memories. On the other branch, their goes left of they.',
    ['Every parent and side matches the first free slot on the search path.',
     'programmers sorts after old and never sorts before it.',
     'just follows die in alphabetical order, so turn right at die.',
     'lose follows just in alphabetical order, so it goes on the right.',
     'their and they agree on the. The next letters i and y put their on the left.',
     'memories begins with m, which follows the l of lose.'],
    bst_valid,level=1,sub='2(a)',nums=[151,152,153,154,155,156,157,158,159],minutes=8,
    givens='“Old programmers never die, they just lose their memories.” For example, key-L means left child of key.')
cmp_options=['2 comparisons','3 comparisons','4 comparisons','5 comparisons','6 comparisons']
for suffix,target,count,first,why in [
 ('lose','lose',5,'old','Compare old, never, die, just, then lose itself.'),
 ('java','java',4,'old','Compare old, never, die, and just; then java is inserted as the left child of just.')]:
 ask('S9.2(b)-'+suffix,'tree_review',
     f'In the official BST, how many comparisons locate {target} or add it if absent, starting from the root?',
     cmp_options,{f'{count} comparisons'},
     'Follow one root-to-position path and count each stored key compared.|For an insertion, the final comparison that identifies the empty child position is not an additional key comparison.',
     [f'This path has {count} key comparisons.' if x==f'{count} comparisons' else 'This count omits or adds a visited key comparison.' for x in cmp_options],
     lambda x,target=target:int(re.search(r'\d+',x)[0])==bst_search_count(bst_order[0],bst_children,target),
     level=1,sub='2(b)',nums=[150,151,160,161],minutes=3,
     givens='Use the course solution BST, with lowercase tokens and punctuation removed.')

pre_nodes,ino_nodes,post_nodes=tree_traversals('a',tree_children)
pre=' '.join(pre_nodes);ino=' '.join(ino_nodes);post=' '.join(post_nodes)
orders={'preorder':pre,'inorder':ino,'postorder':post}
ss_flat=re.sub(r'\s+',' ',SS)
assert ', '.join(pre_nodes)+'.' in ss_flat
assert ', '.join(ino_nodes)+'.' in ss_flat
assert ', '.join(post_nodes)+'.' in ss_flat
wrong_orders=[
 'a b c d e f g h i j k l m n o p q r s',
 'j k e f l m g b c n h q r s o p i d a',
 'j e k b f l g m a c n h d q o r s i p',
 'a b e j k f g l m c d h n i o q r s p'
]
for name,correct in orders.items():
    letter={'preorder':'a','inorder':'b','postorder':'c'}[name]
    candidates=[
      'a d i p o q r s h n c b g m l f e k j',
      'p s r q o i n h d c m l g f k j e b a',
      'j k e f l m g b c n h q r s o p i d a',
      'a b e j k f g l m c d h n i o q r s p',
      'j e k b f l g m a c n h d q o r s i p']
    labels=list(dict.fromkeys([f'{name}: {correct}',*[f'{name}: {x}' for x in candidates if x!=correct]]))[:5]
    ask('S9.3('+letter+')','tree_review',f'Choose the {name} traversal for the vertices of the pictured tree.',
        labels,{labels[0]},
        ('Preorder visits a vertex before its ordered child subtrees.|Repeat the same visit rule recursively within each subtree.' if name=='preorder' else
         'Inorder visits the leftmost subtree, then the vertex, then remaining subtrees left to right.|Apply this same convention recursively at every internal vertex.' if name=='inorder' else
         'Postorder visits all ordered child subtrees before the vertex.|Visit the root only after every descendant subtree has been completed.'),
        ['This sequence follows the FC1 '+name+' rule and the displayed left-to-right child order.']+
        ['This sequence follows a different visit order or changes a subtree position.' for _ in labels[1:]],
        lambda x,name=name,expected=orders[name]:x.split(':',1)[0]==name and x.split(':',1)[1].strip()==expected,
        level=1,sub='3('+letter+')',nums=[162,163,164,165],minutes=5,
        givens=tree_givens,extra=tree_steps)

# Small Group Tutorial 4: two-state motion on a, trap p on b; only s is favourable.
s4=dfa('sqp','ab',{('s','a'):'q',('s','b'):'p',('q','a'):'s',('q','b'):'p',
 ('p','a'):'p',('p','b'):'p'},'s','s',[(0,0),(180,0),(360,0)])
def run_claims(id,d,w,concept_id,sub,nums):
    path=dfa_trace(d,w); accepted=path[-1] in d['machine']['favourable']
    configs=', '.join(f'({s}, {show(w[i:])})' for i,s in enumerate(path))
    verdict='accepted' if accepted else 'rejected'
    correct=f'({configs}); {w} is {verdict}.'
    if accepted:
        bad_final=next(n['id'] for n in d['nodes'] if n['id'] not in d['machine']['favourable'])
    else:
        bad_final=d['machine']['favourable'][0]
    badpath=path[:-1]+[bad_final]
    badconfigs=', '.join(f'({s}, {show(w[i:])})' for i,s in enumerate(badpath))
    opts=[correct,
      f'({badconfigs}); {w} is {verdict}.',
      f'({configs}); {w} is '+('rejected.' if accepted else 'accepted.'),
      f'Trace without the initial configuration: {", ".join(f"({s}, {show(w[i:])})" for i,s in enumerate(path[1:],1))}; {w} is {verdict}.',
      f'({configs}); the final state is '+('favourable.' if not accepted else 'not favourable.')]
    reasons=[
      'The state sequence follows the unique transition for each input symbol, and the verdict uses its endpoint.',
      'The final state conflicts with the state reached by the last transition.',
      'The path is correct, but this option reverses the acceptance decision.',
      'A computation must show its initial configuration as well as each later one.',
      'The stated favourability contradicts the endpoint in the trace.']
    ask(id,concept_id,f'For input {show(w)}, which option gives the full computation from the initial state and the correct verdict?',
      opts,{correct},'Follow the transition from the current state once per symbol.|At the end, check the current state against the favourable set.',
      reasons,lambda x:valid_dfa_trace_claim(x,d,w),level=1,sub=sub,nums=nums,minutes=3,
      givens='The automaton diagram supplied with this small-group question is read-only.',
      extra=trace_frames(d,w))
for w in ('aaaa','ababa','aabb','aaa'):
    run_claims('S9.4(a)-'+w,s4,w,'nfa','4(a)',[172,175])
lang4=['Words with an even number of a symbols and no b symbols.',
       'The language {a^(2n) : n is a nonnegative integer}.',
       'Every word containing an even number of a symbols, with b symbols allowed.',
       'Nonempty words with an even number of a symbols and no b symbols.',
       'Words with an odd number of a symbols and no b symbols.']
def language_machine4(label):
    if label in lang4[:2]:
        return dfa('eot','ab',{('e','a'):'o',('e','b'):'t',('o','a'):'e',('o','b'):'t',
            ('t','a'):'t',('t','b'):'t'},'e','e')
    if label==lang4[2]:
        return dfa('eo','ab',{('e','a'):'o',('e','b'):'e',('o','a'):'e',('o','b'):'o'},'e','e')
    if label==lang4[3]:
        return dfa('zeot','ab',{('z','a'):'o',('z','b'):'t',('o','a'):'e',('o','b'):'t',
            ('e','a'):'o',('e','b'):'t',('t','a'):'t',('t','b'):'t'},'z','e')
    if label==lang4[4]:
        return dfa('eot','ab',{('e','a'):'o',('e','b'):'t',('o','a'):'e',('o','b'):'t',
            ('t','a'):'t',('t','b'):'t'},'e','o')
    return None
good4=set(lang4[:2])
ask('S9.4(b)','nfa','Select every equivalent English or set description of the language of the pictured machine.',
    lang4,good4,'The symbol b enters a non-favourable trap.|Only a changes the state, and an even number of a symbols returns to favourable s; ε is included.',
    ['This is the exact parity and alphabet condition.',
     'This set notation includes ε when n=0.',
     'Any b enters p and keeps the word rejected.',
     'ε is accepted, so requiring a nonempty word is too restrictive.',
     'The start is favourable after zero a symbols, and each a toggles parity.'],
    lambda x:(lambda m: m is not None and equivalent_automata(s4,m))(language_machine4(x)),
    level=1,sub='4(b)',nums=[186,173],minutes=4,
    givens='Only s is favourable; both transitions from p loop at p.',extra=machine_steps(s4))

# Small Group Tutorial 5: x--1->y, x--0->z; y--0,1->z; z loops on 0,1.
s5=dfa('xyz','01',{('x','0'):'z',('x','1'):'y',('y','0'):'z',('y','1'):'z',
 ('z','0'):'z',('z','1'):'z'},'x','z',[(0,0),(180,0),(360,0)])
for w in ('1101','010100','1'):
    run_claims('S9.5(a)-'+w,s5,w,'nfa','5(a)',[172,175])
lang5=['All binary words except ε and 1.',
       'Every word of length at least two, plus each word beginning with 0.',
       'All nonempty binary words.',
       'All words ending in 0.',
       'Exactly the words of length two.']
def language_machine5(label):
    if label==lang5[0]:
        return dfa('suv','01',{('s','0'):'u',('s','1'):'v',('u','0'):'u',('u','1'):'u',
            ('v','0'):'u',('v','1'):'u'},'s','u')
    if label==lang5[1]:
        return dfa('squ','01',{('s','0'):'u',('s','1'):'q',('q','0'):'u',('q','1'):'u',
            ('u','0'):'u',('u','1'):'u'},'s','u')
    if label==lang5[2]:
        return dfa('su','01',{('s','0'):'u',('s','1'):'u',('u','0'):'u',('u','1'):'u'},'s','u')
    if label==lang5[3]:
        return dfa('s01','01',{('s','0'):'0',('s','1'):'1',('0','0'):'0',('0','1'):'1',
            ('1','0'):'0',('1','1'):'1'},'s','0')
    if label==lang5[4]:
        return dfa('squd','01',{('s','0'):'q',('s','1'):'q',('q','0'):'u',('q','1'):'u',
            ('u','0'):'d',('u','1'):'d',('d','0'):'d',('d','1'):'d'},'s','u')
    return None
good5=set(lang5[:2])
ask('S9.5(b)','nfa','Select every equivalent description of the language of the pictured machine.',
    lang5,good5,'From x, a 0 reaches favourable z immediately; a 1 reaches y, and one more symbol reaches z.|Thereafter z loops on both symbols.',
    ['The only rejected inputs are ε and the one-symbol word 1.',
     'A word beginning in 0 is accepted even if it has length one; any word starting in 1 needs a second symbol.',
     'The one-symbol word 1 is rejected.',
     'For example, 10 is accepted, so the language is not limited to words ending in 0.',
     'Longer inputs are accepted after reaching z.'],
    lambda x:(lambda m:m is not None and equivalent_automata(s5,m))(language_machine5(x)),
    level=1,sub='5(b)',nums=[173,175],minutes=4,
    givens='The only favourable state is z; z loops on 0 and 1.',extra=machine_steps(s5))

# Small Group Tutorial 6: the source symbols are 2 and 3. The scanned diagram
# verifies s--3->s, s--2->p, p--2->s, p--3->r, and r loops on both.
s6=dfa('spr','23',{('s','2'):'p',('s','3'):'s',('p','2'):'s',('p','3'):'r',
 ('r','2'):'r',('r','3'):'r'},'s','r',[(0,0),(180,0),(360,0)])
def language_machine6(label):
    if label in lang6[:2]:return regex_nfa('(3|22)*23(2|3)*','23')
    if label==lang6[2]:return substring_nfa(['23'],'23')
    if label==lang6[3]:return suffix_machine('23','23')
    if label==lang6[4]:
        states=['e0','o0','e1','o1'];tx={}
        for parity,seen in [(p,s) for p in 'eo' for s in '01']:
            state=parity+seen
            tx[(state,'2')]=('o' if parity=='e' else 'e')+seen
            tx[(state,'3')]=parity+'1'
        return dfa(states,'23',tx,'e0','e1')
    return None
for w in ('322332','2323233','3223223'):
    run_claims('S9.6(a)-'+w,s6,w,'nfa','6(a)',[172,175])
lang6=['(3 or 22, repeated zero or more times) followed by 23 and then any word over {2,3}.',
       '(3|22)*23(2|3)*.',
       'All words containing 23 as a substring.',
       'All words ending in 23.',
       'Words with an even number of 2 symbols and at least one 3.']
good6=set(lang6[:2])
ask('S9.6(b)','nfa','The source labels this description tricky. Select every equivalent description of the pictured DFA language.',
    lang6,good6,
    'Before the accepting state, returns to s consume either 3 or a pair 22.|The first transition to r must then read 23, after which both symbols loop.',
    ['This describes the prefix cycles and the accepting suffix exactly.',
     'The regular expression is another notation for the same language.',
     'The machine can accept without adjacent 23 if the prefix is not constrained.',
     'It accepts many strings that do not end in 23 because r is a loop state.',
     'Parity of 2s is not the state invariant.'],
    lambda x:(lambda m:m is not None and equivalent_automata(s6,m))(language_machine6(x)),
    level=2,sub='6(b)',nums=[190,191],minutes=7,
    givens='The state r is favourable and has loops on both 2 and 3.',extra=machine_steps(s6))

# Store official expected IDs exactly; checked by weekly.finish below.
EXPECTED_OFFICIAL='''T9.1(a) T9.1(b)-ba T9.1(b)-aa T9.1(b)-ababab T9.1(b)-ababa T9.1(b)-ababb T9.1(c)
T9.2 T9.3(a) T9.3(b) T9.4 T9.5(a) T9.5(b) T9.5(c)-abb T9.5(c)-abbbb T9.5(c)-aabb T9.6 T9.7
P9.1 P9.2(a) P9.2(b)
S9.1(a) S9.1(b) S9.1(c) S9.1(d) S9.1(e) S9.1(f) S9.1(g) S9.1(h)
S9.2(a) S9.2(b)-lose S9.2(b)-java
S9.3(a) S9.3(b) S9.3(c)
S9.4(a)-aaaa S9.4(a)-ababa S9.4(a)-aabb S9.4(a)-aaa S9.4(b)
S9.5(a)-1101 S9.5(a)-010100 S9.5(a)-1 S9.5(b)
S9.6(a)-322332 S9.6(a)-2323233 S9.6(a)-3223223 S9.6(b)'''

def parse_subset_label(label):
    value=label.strip().strip('.').replace(' ','')
    if value in ('∅','∅','{}'):return frozenset()
    if value.startswith('{') and value.endswith('}'):
        return frozenset(x for x in value[1:-1].split(',') if x)
    return None

def subset_sequence_claim(label,machine,w):
    parts=[p.strip() for p in label.split('→')]
    claimed=[parse_subset_label(p) for p in parts]
    actual=nfa_run_states(machine,w)
    return all(x is not None for x in claimed) and claimed==actual

def nfa_rule_claim(label):
    runs=all_runs(t95,'abb');final=set(t95['machine']['favourable'])
    complete=[path for path in runs if path[-1][1]==3]
    accepting=[path for path in complete if path[-1][0] in final]
    bad=[path for path in runs if path[-1][1]<3 or path[-1][0] not in final]
    if label.startswith('One complete computation ending in a favourable state'):
        return bool(accepting)
    if label.startswith('Every computation must end in a favourable state'):
        return all(path[-1][1]==3 and path[-1][0] in final for path in runs)
    if label.startswith('A branch that gets stuck does not cancel'):
        return bool(accepting) and any(path[-1][1]<3 for path in runs)
    if label.startswith('A favourable state reached with input still unread'):
        return any(state in final and i<5 for path in all_runs(t95,'abbbb') for state,i in path) and not nfa_accept(t95,'abbbb')
    if label.startswith('An ε-jump leaves the unread suffix unchanged'):
        path=('s',0)
        return ('p',0) in [(dst,0) for dst in nfa_transitions(t95).get((path[0],'ε'),set())]
    if label.startswith('If any branch gets stuck'):
        stuck=any(path[-1][1]<3 for path in runs)
        return not stuck or not nfa_accept(t95,'abb')
    return False

def nfa_structure_claim(label):
    tx=nfa_transitions(t95)
    if label.startswith('The ε-column can contain'):
        return any(sym=='ε' for _,sym in tx)
    if label.startswith('Every NFA cell must contain exactly one'):
        return all(len(tx.get((n['id'],c),set()))==1 for n in t95['nodes'] for c in t95['machine']['alphabet'])
    if label.startswith('A missing transition forces'):
        return not (nfa_accept(t95,'abb') and any(path[-1][1]<3 for path in all_runs(t95,'abb')))
    if label.startswith('A favourable state is never allowed'):
        return not bool(t95['machine']['favourable'])
    if label.startswith('An NFA can have multiple destinations'):
        return any(len(dest)>1 for dest in tx.values())
    return False

def nfa_accept_rule_claim(label):
    if label.startswith('At least one computation reads the whole word'):
        runs=all_runs(t95,'abb');final=set(t95['machine']['favourable'])
        return any(i==3 and s in final for path in runs for s,i in [path[-1]])
    if label.startswith('Every computation reaches a favourable state'):
        toy=nfa('sfg','ab',{('s','a'):['f'],('f','b'):['g']},'s','f')
        w='ab';runs=all_runs(toy,w);final=set(toy['machine']['favourable'])
        condition=all(any(s in final for s,i in path) for path in runs)
        return not condition or nfa_accept(toy,w)
    if label.startswith('Some computation reaches a favourable state before'):
        toy=nfa('sfg','ab',{('s','a'):['f'],('f','b'):['g']},'s','f')
        w='ab';runs=all_runs(toy,w);final=set(toy['machine']['favourable'])
        condition=any(s in final and i<len(w) for path in runs for s,i in path)
        return not condition or nfa_accept(toy,w)
    if label.startswith('The first transition reaches a favourable state'):
        toy=nfa('sfg','ab',{('s','a'):['f'],('f','b'):['g']},'s','f')
        w='ab';condition=any(s in toy['machine']['favourable'] and i==1
                             for path in all_runs(toy,w) for s,i in path)
        return not condition or nfa_accept(toy,w)
    if label.startswith('No computation gets stuck'):
        toy=nfa('sf','ab',{('s','b'):['s']},'s','f')
        w='b';condition=all(path[-1][1]==len(w) for path in all_runs(toy,w))
        return not condition or nfa_accept(toy,w)
    return False

def substring_principle_claim(label):
    witness=substring_nfa(['bbab'],'ab');det=pattern_matcher(['bbab'],'ab')
    if label.startswith('A search state loops'):
        return all(witness['machine']['initial'] in nfa_transitions(witness).get(('s',c),set())
                   for c in 'ab') and equivalent_automata(witness,det)
    if label.startswith('Once the entire substring is found'):
        final=set(det['machine']['favourable']);tx=transitions(det)
        return all(tx[(q,c)]==q for q in final for c in 'ab')
    if label.startswith('The initial state may choose to start matching at exactly one'):
        # A one-position guess fails to find later occurrences such as abbbab.
        return nfa_accept(witness,'abbbab') is False
    if label.startswith('A match must begin at the first character'):
        return nfa_accept(witness,'abbab') is False
    if label.startswith('A deterministic machine can be built'):
        return det['machine']['kind']=='DFA' and equivalent_automata(det,witness)
    return False

def x18_claim(label):
    import re
    if label.startswith('Yes: the subset sequence is'):
        claimed=[parse_subset_label(x) for x in re.findall(r'\{[^}]+\}|∅',label)]
        return claimed==nfa_run_states(t97,'ba') and nfa_accept(t97,'ba')
    if label.startswith('No: every run gets stuck after b'):
        return all(path[-1][1]<1 for path in all_runs(t97,'b'))
    if label.startswith('No: q is not favourable'):
        return 'q' not in t97['machine']['favourable']
    if label.startswith('Yes: the initial state is {s}'):
        return epsilon_closure(t97,{'s'})==frozenset({'s'}) and nfa_run_states(t97,'b')[-1]==frozenset({'p'})
    if label.startswith('No: the empty subset is reached after a'):
        return not nfa_run_states(t97,'ba')[-1]
    return False

def parity_word_claim(label):
    word_value='abba';counts={c:word_value.count(c) for c in 'ab'}
    state=dfa_trace(parity,word_value)[-1]
    if label.startswith('The word abba has an even number of a'):
        return counts['a']%2==0
    if label.startswith('The word abba has an even number of b'):
        return counts['b']%2==0
    if label.startswith('The parity state after abba is'):
        claimed=re.search(r'is (\w+)\.',label)[1]
        return state==claimed
    if label.startswith('The word abba is accepted'):
        return dfa_accept(parity,word_value)
    if label.startswith('Reading a changes the b-parity'):
        before='EE';after=transitions(parity)[(before,'a')]
        return before[1]!=after[1]
    return False

def tree_generated_claim(part_id,label):
    if part_id in ('X19','X20'):return tree_claim(part_id,label)
    if part_id=='X21':
        return int(label)==bst_search_count(bst_order[0],bst_children,'their')
    return False

def x22_claim(label):
    tx=nfa_transitions(t95)
    if label.startswith('An NFA may have no destination'):
        return any(not tx.get((n['id'],c),set()) for n in t95['nodes'] for c in 'ab')
    if label.startswith('An NFA must have exactly one initial state'):
        return isinstance(t95['machine']['initial'],str)
    if label.startswith('An ε-jump consumes'):
        return any(j!=i and t in tx.get((s,'\u03b5'),set()) for path in all_runs(t95,'abb') for (s,i),(t,j) in zip(path,path[1:]))
    if label.startswith('A word may have multiple computations'):
        return len(all_runs(t95,'abb'))>1
    if label.startswith('An NFA accepts only when every computation'):
        runs=all_runs(t95,'abb');final=set(t95['machine']['favourable'])
        return all(path[-1][1]==3 and path[-1][0] in final for path in runs)
    if label.startswith('The empty word may be accepted'):
        return nfa_accept(nfa_example,'')
    return False

def empty_subset_claim(label):
    empty='∅';_,_,tx,_=independent_subset_model(t97);alphabet=d97['machine']['alphabet']
    if label.startswith('The empty subset is a legitimate'):
        return '\u2205' in independent_subset_model(t97)[3]
    if label.startswith('From the empty subset, every symbol'):
        return all(tx.get((empty,c))==empty for c in alphabet)
    if label.startswith('The empty subset is favourable if'):
        return bool(set() & set(t97['machine']['favourable']))
    if label.startswith('The empty subset represents'):
        return True
    if label.startswith('A DFA transition may be missing'):
        return any((empty,c) not in tx for c in alphabet)
    if label.startswith('The empty subset is the initial state'):
        return d97['machine']['initial']==empty
    return subset_claim(label,t97,d97)

def subset_general_claim(label):
    if label.startswith('The DFA initial state is'):
        start,_,_,_=independent_subset_model(t97)
        return d97['machine']['initial']==start
    if label.startswith('A subset is favourable when'):
        _,finals,_,reachable=independent_subset_model(t97)
        return all((bool(set(state.strip('{}').split(','))&set(t97['machine']['favourable'])) ==
                    (state in finals)) for state in reachable)
    if label.startswith('The subset construction preserves'):
        return equivalent_automata(t97,d97)
    if label.startswith('Every theoretical subset must be reachable'):
        return len(d97['nodes'])==2**len(t97['nodes'])
    if label.startswith('A DFA subset transition unions moves'):
        _,_,table,_=independent_subset_model(t97)
        return table==transitions(d97)
    if label.startswith('ε-jumps are removed'):
        return 'ε' not in d97['machine']['alphabet']
    if label.startswith('The converted DFA can have up to'):
        return len(d97['nodes'])<=2**len(t97['nodes'])
    return False

# Fresh exam-style questions are generated only from this week's in-scope
# material. The answer oracle below evaluates each choice independently.
ask('X01','memory','For the DFA whose language consists of binary words ending in 11, select every accepted input.',
    ['11','011','1011','111','1010','10010'],
    {'11','011','1011','111'},
    'The DFA remembers the last two bits.|A word is accepted exactly when its final two symbols are 11.',
    ['The word ends in 11.','The word ends in 11.','The word ends in 11.','The final two symbols are 11.','The word ends in 10.','The word ends in 10.'],
    lambda x:dfa_accept(end11,x),level=0,nums=[190],minutes=2)

ask('X02','memory','Over the alphabet {2,3}, select every word whose length is divisible by three.',
    ['ε','223','333333','22','2323','23232'],
    {'ε','223','333333'},
    'The DFA state tracks length modulo three.|The empty word has length zero; the other accepted examples have lengths three and six.',
    ['Zero is divisible by three; the initial state is favourable.',
     'This word has length three.',
     'This word has length six.',
     'Length two has residue two.',
     'Length four has residue one.',
     'Length five has residue two.'],
    lambda x:dfa_accept(mod3,word(x)),level=0,nums=[191],minutes=2)

nfa_facts=[
 ('One complete computation ending in a favourable state is enough to accept.',True),
 ('Every computation must end in a favourable state.',False),
 ('A branch that gets stuck does not cancel a different accepting branch.',True),
 ('A favourable state reached with input still unread does not yet accept.',True),
 ('An ε-jump leaves the unread suffix unchanged.',True),
 ('If any branch gets stuck, the whole NFA rejects.',False)]
good_nfa_facts={x for x,v in nfa_facts if v}
ask('X03','nfa','Select every correct rule for acceptance and computation in an NFA.',
    [x for x,_ in nfa_facts],good_nfa_facts,
    'NFA acceptance is existential over complete computations.|A stuck or unfavourable branch matters only if no complete favourable run exists.',
    ['This is the course definition of acceptance.',
     'Other computations may be bad while one run accepts.',
     'A bad branch does not erase a good one.',
     'Acceptance is checked only after all input is read.',
     'ε consumes no input symbol.',
     'One stuck branch is not enough to reject.'],
    nfa_rule_claim,level=0,nums=[197,199],minutes=3)

ask('X04','subset','For the slide NFA with ε edge s→q, what is ε-closure({s})?',
    ['{s}','{q}','{s,q}','{s,r}','∅'],{'{s,q}'},
    'Include s itself and every state reachable from it using only ε-jumps.|The one jump reaches q; no other ε-edge leaves q.',
    ['This omits a state reached by an ε-jump.',
     'Closure includes the starting state too.',
     'This includes s and q, exactly the states reachable without consuming input.',
     'There is no ε-path from s to r.',
     'The starting state is always in its own ε-closure.'],
    lambda x:parse_subset_label(x)==epsilon_closure(nfa_example,{'s'}),level=1,nums=[198,206],minutes=3)

ask('X05','substring','For the DFA that recognizes aab as a substring, select every accepted input.',
    ['aab','baab','aaab','aba','baa','ε'],
    {'aab','baab','aaab'},
    'A word is accepted when some three consecutive symbols are aab.|A preceding prefix does not affect the match.',
    ['The whole word is the target substring.',
     'The final three symbols are aab.',
     'The final three symbols are aab.',
     'The word has no consecutive aab.',
     'The final symbols are aa, not aab.',
     'No substring has been read.'],
    lambda x:dfa_accept(aab,word(x)),level=0,nums=[192],minutes=2)

labels06=['{s,p} → {q} → {p,q}','{s,p} → {s,p} → {q}',
 '{s,p} → {q} → ∅','{s,p} → {p} → {p,q}','{s,p} → {q} → {q}']
ask('X06','subset','For Tutorial 9.7, what subset-state sequence results on input ba?',
    labels06,{labels06[0]},
    'Start in the ε-closure {s,p}.|On b reach {q}; on a, q reaches p and q.',
    ['This uses the original NFA transitions and the initial ε-closure.',
     'The first b does not leave {s,p} unchanged.',
     'q has no b-transition; the second input is a.',
     'The initial subset includes p and s, not only p.',
     'On a, q reaches both p and q.'],
    lambda x:subset_sequence_claim(x,t97,'ba'),level=1,nums=[206,207,213],minutes=3)

opts07=[
 'A search state loops over the input and may begin matching at each first symbol of the target.',
 'Once the entire substring is found, a favourable state loops on every alphabet symbol.',
 'The initial state may choose to start matching at exactly one fixed input position.',
 'A match must begin at the first character of the word.',
 'A deterministic machine can be built by remembering the longest useful suffix-prefix match.']
good07={opts07[0],opts07[1],opts07[4]}
ask('X07','substring','Which design principles can correctly support a finite automaton for substring matching? Select all that apply.',
    opts07,good07,
    'For an NFA, retain a search branch while guessing a match start.|For a DFA, store the longest suffix already matching a target prefix; after a full match, remain favourable.',
    ['This lets the machine try every possible starting position.',
     'Once found, later symbols cannot undo the fact that the substring occurred.',
     'A substring may start at any position.',
     'This would miss matches that begin later.',
     'This is the deterministic prefix-memory method.'],
    substring_principle_claim,level=1,nums=[189,192,203],minutes=4)

ask('X08','nfa','A transition table has seven states and alphabet {a,b,c}. How many state-symbol cells does a DFA need?',
    ['7','14','21','28','49'],{'21'},
    'There is one cell for each state-symbol pair.|Seven rows times three symbol columns gives 21 cells.',
    ['This counts only states.',
     'This uses two symbols rather than three.',
     '7 × 3 = 21.',
     'This uses four symbols.',
     'A square table would incorrectly use seven columns.'],
    lambda x:int(x)==7*3,level=0,nums=[178,179],minutes=2)

ask('X09','nfa','Select every feature that is permitted in an NFA and can distinguish it from a DFA.',
    ['The ε-column can contain jumps that consume no input.',
     'Every NFA cell must contain exactly one destination.',
     'A missing transition forces the whole NFA to reject, even if another branch accepts.',
     'A favourable state is never allowed in an NFA.',
     'An NFA can have multiple destinations for one state-symbol pair.'],
    {'The ε-column can contain jumps that consume no input.',
     'An NFA can have multiple destinations for one state-symbol pair.'},
    'Compare the permitted NFA features with the DFA definition.|An NFA may also have zero or several destinations for one state-symbol pair.',
    ['This is one of the defining NFA features.',
     'NFA cells may be empty or contain multiple states.',
     'Acceptance depends on whether any complete favourable branch exists.',
     'NFAs may have favourable states.',
     'This is also permitted in an NFA.'],
    nfa_structure_claim,
    level=0,nums=[197,198],minutes=2)

ask('X10','subset','In Practice 9.1, what is the destination of subset {s,p} on b?',
    ['{r}','{p,r}','{s,p}','{s,p,r}','∅'],{'{p,r}'},
    'From s, b reaches r; from p, b reaches p and r.|Take the union, then ε-close it; neither destination adds a new ε-state.',
    ['This omits the p loop from state p.',
     'The union of destinations is {p,r}.',
     'No b-arrow returns to s.',
     'This adds s without a transition.',
     'There are two reachable destinations, not zero.'],
    lambda x:subset_claim('{s,p} on b goes to '+x+'.',p91,d91),level=1,nums=[205,207,213],minutes=3)

ask('X11','nfa','Which condition is sufficient for an NFA to accept an input word?',
    ['At least one computation reads the whole word and ends favourable.',
     'Every computation reaches a favourable state at some time.',
     'Some computation reaches a favourable state before the word ends.',
     'The first transition reaches a favourable state.',
     'No computation gets stuck.'],
    {'At least one computation reads the whole word and ends favourable.'},
    'Acceptance requires a complete computation.|The condition is existential: one successful path is sufficient.',
    ['This exactly states the acceptance rule.',
     'The other branches need not accept.',
     'Unread symbols mean the computation has not finished.',
     'The final state, not the first move, decides.',
     'A stuck bad branch can coexist with an accepting branch.'],
    nfa_accept_rule_claim,level=0,nums=[199],minutes=2)

good12={'{q}','{p,q}','{s,q}','{s,p,q}'}
opts12=['{q}','{p,q}','{s,q}','{s,p,q}','{s,p}','∅']
ask('X12','subset','For an NFA whose only favourable state is q, which subset states are favourable?',
    opts12,good12,
    'A subset is favourable exactly when it contains at least one original favourable state.|Check each set for q.',
    ['This contains q.','This contains q.','This contains q.','This contains q.','This omits q.','The empty set contains no state.'],
    lambda x:bool(parse_subset_label(x)&{'q'}),level=1,nums=[206],minutes=2)

ask('X13','memory','Which input reaches the favourable state of the DFA for words ending in 11?',
    ['0011','1100','1010','0101','1000'],{'0011'},
    'The last two symbols decide acceptance.|Only 0011 ends in 11.',
    ['The final two symbols are 11.','The word ends in 00.','The word ends in 10.','The word ends in 01.','The word ends in 00.'],
    lambda x:dfa_accept(end11,x),level=0,nums=[190],minutes=2)

ask('X14','substring','In the aab matcher, after reading aaa without having previously matched aab, which progress state is active?',
    ['s: no useful suffix','qa: suffix a','qaa: suffix aa','qaab: complete match','A separate dead state'],
    {'qaa: suffix aa'},
    'After each of the three a symbols, the pattern matcher remains at the state for a pending aa.|The following b would complete aab.',
    ['The word ends in a, so a useful prefix remains.',
     'The longest useful suffix remains aa, the state reached after two a symbols.',
     'No following b completed aab.',
     'No full occurrence has been seen.',
     'The machine uses overlap-aware progress states, not a dead state.'],
    lambda x:x.split(':',1)[0]==next(n['label'] for n in aab['nodes'] if n['id']==dfa_trace(aab,'aaa')[-1]),level=2,nums=[192],minutes=4)

opts15=['The word abba has an even number of a symbols.',
 'The word abba has an even number of b symbols.',
 'The parity state after abba is EE.',
 'The word abba is accepted by the DFA for even a and odd b.',
 'Reading a changes the b-parity.']
good15=set(opts15[:3])
ask('X15','memory','For the parity DFA from Tutorial 9.2, select all correct statements about input abba.',
    opts15,good15,
    'Count each symbol separately: abba has two a symbols and two b symbols.|The ending parity is even-even, while the target accepts even-odd.',
    ['There are two a symbols.',
     'There are two b symbols.',
     'Both parities are even, giving EE.',
     'The required b-parity is odd.',
     'An a toggles only the a-parity.'],
    parity_word_claim,level=1,nums=[186],minutes=3)

ask('X16','subset','How many subsets are available as theoretical DFA states for an NFA with four states?',
    ['4','8','12','16','24'],{'16'},
    'Each of four original states is either present or absent in a subset.|There are 2^4 possible subsets.',
    ['This counts the original NFA states only.',
     'This is 2^3.',
     'There is no fixed 12-state subset bound.',
     '2^4 = 16.',
     'This is 4 factorial, not the subset count.'],
    lambda x:int(x)==2**4,level=1,nums=[206,214],minutes=3)

facts17=[
 ('The empty subset is a legitimate subset-construction state.',True),
 ('From the empty subset, every symbol leads back to the empty subset.',True),
 ('The empty subset is favourable if the original NFA has a favourable state.',False),
 ('The empty subset represents that no NFA state is currently reachable.',True),
 ('A DFA transition may be missing from the empty subset.',False),
 ('The empty subset is the initial state for every NFA.',False)]
good17={x for x,v in facts17 if v}
ask('X17','subset','Select every correct statement about the empty subset in subset construction.',
    [x for x,_ in facts17],good17,
    'A DFA needs one destination for every state-symbol pair, even when no NFA branch is active.|No active state means no symbol can create a destination.',
    ['The empty set is one of the possible subsets.',
     'The union of zero destination sets is empty.',
     'It contains no original favourable state.',
     'It records that all branches have disappeared.',
     'The empty subset still needs defined outgoing DFA transitions.',
     'The initial subset is the ε-closure of the original start.'],
    empty_subset_claim,level=2,nums=[205,207,211],minutes=4)

ask('X18','subset','For the Tutorial 9.7 NFA, is input ba accepted?',
    ['Yes: the subset sequence is {s,p}, {q}, {p,q}.',
     'No: every run gets stuck after b.',
     'No: q is not favourable.',
     'Yes: the initial state is {s} and b reaches {p}.',
     'No: the empty subset is reached after a.'],
    {'Yes: the subset sequence is {s,p}, {q}, {p,q}.'},
    'Start with ε-closure {s,p}; b reaches q.|On a, q can go to p and q, so the final subset contains favourable q.',
    ['The final subset contains the favourable state q.',
     'q has an a transition, so the run continues.',
     'q is the original favourable state.',
     'The initial ε-jump adds p before reading b.',
     'The a-transition from q reaches p and q.'],
    x18_claim,
    level=1,nums=[199,206,207],minutes=3)

maxlevel={'q','r','s'}
ask('X19','tree_review','In the Week 9 rooted-tree review diagram, select every vertex at the greatest level.',
    list(tree_nodes),maxlevel,
    'Count edges from the root a.|The longest paths reach q, r and s beneath o.',
    [f'{v} is '+('at the greatest level.' if v in maxlevel else 'above or on a shorter branch.') for v in tree_nodes],
    lambda x:tree_generated_claim('X19',x),level=1,nums=[140,144,145],minutes=3)

ask('X20','tree_review','In the Week 9 rooted tree, what is the parent of o?',
    ['h','i','p','d','o is the root'],{'i'},
    'Find the edge that enters o from its parent.|The diagram shows i→o; p is o’s sibling.',
    ['h is on the neighbouring branch.','The parent-child edge is i→o.','p shares o’s parent but is not the parent.','d is an ancestor but not the parent.','The root is a, not o.'],
    lambda x:tree_generated_claim('X20',x),level=1,nums=[140,141],minutes=3,givens=tree_givens,extra=tree_steps)

ask('X21','tree_review','How many stored-key comparisons locate their in the official BST?',
    ['1','2','3','4','5'],{'4'},
    'Follow old → programmers → they → their.|Count each key that is compared, including the matching key.',
    ['This stops at old.','This stops at programmers.','This stops at they.','The match at their is the fourth comparison.','There are only four nodes on the search path.'],
    lambda x:int(x)==bst_search_count(bst_order[0],bst_children,'their'),level=1,nums=[150,151,160,161],minutes=3,
    givens='Use the lowercase, punctuation-stripped tree from the official solution.')

facts22=[
 ('An NFA may have no destination from a state on a symbol.',True),
 ('An NFA must have exactly one initial state.',True),
 ('An ε-jump consumes the next input symbol.',False),
 ('A word may have multiple computations in an NFA.',True),
 ('An NFA accepts only when every computation is favourable.',False),
 ('The empty word may be accepted without consuming a symbol.',True)]
good22={x for x,v in facts22 if v}
ask('X22','nfa','Select every correct structural fact about Week 9 NFAs.',
    [x for x,_ in facts22],good22,
    'An NFA retains one initial state but permits branching, missing moves, and ε-jumps.|Acceptance is based on a complete favourable computation, including a possible zero-move computation.',
    ['Missing transitions are allowed.',
     'The course NFA definition still specifies one initial state.',
     'ε consumes no symbol.',
     'Multiple paths can arise from choices.',
     'Only one successful complete path is required.',
     'A favourable initial state can accept ε.'],
    x22_claim,level=1,nums=[196,197,199],minutes=3)

ask('X23','substring','Which input is accepted by the DFA for words containing bbab as a substring?',
    ['abbbab','abbba','bbba','babbb','aababb'],{'abbbab'},
    'Search for the consecutive block b,b,a,b.|Only abbbab contains that block.',
    ['Positions 3–6 spell bbab. The first two symbols can be skipped.','This contains bbba, not bbab.','The final four symbols are bbba.','The only a comes before the final bbb. No bb is followed by ab.','The word ends with babb, not bbab.'],
    lambda x:dfa_accept(bbab_dfa,x),level=1,nums=[192,203],minutes=3)

facts24=[
 ('The DFA initial state is the ε-closure of the original initial state.',True),
 ('A subset is favourable when it contains at least one old favourable state.',True),
 ('The subset construction preserves the accepted language.',True),
 ('Every theoretical subset must be reachable from the initial subset.',False),
 ('A DFA subset transition unions moves from all current NFA states.',True),
 ('ε-jumps are removed from the resulting DFA transition labels.',True),
 ('The converted DFA can have up to 2^n states for n NFA states.',True)]
good24={x for x,v in facts24 if v}
ask('X24','subset','Select every correct general property of subset construction.',
    [x for x,_ in facts24],good24,
    'The construction groups all simultaneously reachable NFA states into a deterministic state.|It preserves the language, incorporates ε-closure, and may create at most one subset per original-state subset.',
    ['This accounts for free moves before the first input symbol.',
     'This is the exact accepting-subset criterion.',
     'Every input path corresponds to an active-state subset, preserving acceptance.',
     'Unreachable subsets need not appear in the explored converted machine.',
     'All current NFA states contribute possible destinations.',
     'The DFA has no ε transitions.',
     'There are 2^n subsets in total.'],
    subset_general_claim,level=2,nums=[204,206,207,214],minutes=5)

# The official worksheet's BST solution lowercases Old and strips punctuation.
# Keep this note in the local audit rather than changing any source files.
def oracle(part_id,activity,part,choice):
    return oracles[part_id](part_id,activity,part,choice)

# Additional independent invariants protect source diagrams, solutions,
# option masks, timings, schema fields and all slide references.
assert transitions(t91)=={('s','a'):'q',('s','b'):'f',('q','a'):'f',('q','b'):'s',('f','a'):'f',('f','b'):'f'}
assert dfa_trace(t91,'ba')==['s','f','f'] and dfa_trace(t91,'ababab')[-1]=='s'
assert dfa_trace(parity,'abba')[-1]=='EE'
assert dfa_trace(s4,'aaaa')[-1]=='s' and dfa_trace(s4,'ababa')[-1]=='p'
assert [dfa_trace(s5,w)[-1] for w in ('1101','010100','1')]==['z','z','y']
assert [dfa_trace(s6,w)[-1] for w in ('322332','2323233','3223223')]==['p','r','s']
assert pre==' '.join('a b e j k f g l m c d h n i o q r s p'.split())
assert bst_parent['their']=='they' and bst_parent['memories']=='lose'
assert nfa_accept(p91,'b') and not nfa_accept(p91,'ε')
assert nfa_accept(t97,'ba') and nfa_accept(t97,'b')
assert nfa_accept(bbab_nfa,'abbab') and not nfa_accept(bbab_nfa,'abbb')
assert all(('bbab' in ''.join(w)) == nfa_accept(bbab_nfa,''.join(w))
           for n in range(6) for w in product('ab',repeat=n))
assert all(dfa_accept(bbab_dfa,''.join(w)) == ('bbab' in ''.join(w))
           for n in range(8) for w in product('ab',repeat=n))
assert set(run for run in all_runs(t95,'abb'))
assert nfa_accept(t95,'abb') and not nfa_accept(t95,'abbbb') and nfa_accept(t95,'aabb')

from study_edits import calibrate, answer

lesson['concepts']=list(cs.values())
activities={a['parts'][0]['id']:a for a in acts}
parts={i:a['parts'][0] for i,a in activities.items()}
assert set(oracles)==set(parts)
durations = {
 'W1':6,'W2':7,'T9.1(a)':3,'T9.1(c)':6,'T9.2':11,'T9.3(a)':7,'T9.3(b)':10,'T9.4':10,
 'T9.5(a)':5,'T9.5(b)':12,'T9.6':10,'T9.7':12,'P9.1':12,'P9.2(a)':10,'P9.2(b)':11,
 'S9.2(a)':9,'S9.2(b)-lose':4,'S9.2(b)-java':4,'S9.4(b)':6,'S9.5(b)':5,'S9.6(b)':8,
 **{f'S9.1({k})':v for k,v in zip('abcdefgh',[2,5,5,3,2,3,4,5])},
 **{f'S9.3({k})':v for k,v in zip('abc',[7,9,8])},
 **{f'X{j:02}':v for j,v in enumerate([4,4,5,3,4,6,6,3,4,5,3,4,3,4,5,3,5,5,5,2,4,5,3,6],1)}
}
for i,p in parts.items():
    if i.startswith('T9.5(c)'):
        durations[i]=11 if i.endswith('aabb') else 10
        w=i.split('-')[1]
        answer(p,f'{len(all_runs(t95,w))} branches. '+('Accepted via d.' if nfa_accept(t95,w) else 'Rejected. Every branch gets stuck.'))
    elif '(a)-' in i or '(b)-' in i and i.startswith('T'):
        durations[i]=3 if len(i.split('-')[-1])<=2 else 5 if len(i.split('-')[-1])>=6 else 4
    if i.startswith('S9.6') or i=='X02':
        activities[i]['givens']+=' The sheet uses □ for 2 and ◇ for 3.'
calibrate(lesson,dict(memory=8,substring=10,nfa=10,subset=14,tree_review=12),durations)
for k,example in zip(cs,[
 'For a word ending in 11, a final 0 clears any progress.',
 'In aaa, the last two letters still give you aa towards aab.',
 'For example, one path may get stuck while another reads baba and finishes at s.',
 'If s can jump to q, start with {s,q} before reading anything.',
 'For example, never comes before old, so it goes left.']):
    cs[k]['plainEnglish']+=' '+example

for i,drawing in {'T9.5(a)':t95,'X04':nfa_example,'X06':t97,'X10':p91,'X18':t97,
                  'X19':tree_fig,'X21':bst_fig,'S9.2(b)-java':bst_fig,'S9.2(b)-lose':bst_fig}.items():
    activities[i]['figure']=drawing
for i in ('T9.1(a)','T9.5(a)'):
    activities[i]['figure']=dict(activities[i]['figure'],alt='Start at s. '+activities[i]['givens'])
activities['X15']['givens']='Accept even a-count and odd b-count. State letters give a parity first and b parity second.'
activities['T9.6']['givens']='Start at s. Only u is favourable. The substring may occur anywhere.'
parts['T9.7']['response']['choices'][3]['explanation']='Both s and p reach q on b. Their union contains q once.'
parts['T9.3(b)']['response']['choices'][4]['explanation']='After a leading 3 no suffix can repair the first symbol. Both loops stay in d.'
parts['X08']['solution']['trapFeedback']='A DFA has one column per symbol and no ε column.'
for i in ['S9.2(b)-lose','S9.2(b)-java','X21']:
    path={'X21':'old → programmers → they → their','S9.2(b)-lose':'old → never → die → just → lose',
          'S9.2(b)-java':'old → never → die → just'}[i]
    parts[i]['solution']['why']=['Compare the target at each stored key.',path+'. Count each visited key once.']
    for o in parts[i]['response']['choices']:
        diff=int(o['label'][0])-len(path.split(' → '))
        o['explanation']=('This misses a comparison.' if diff<0 else 'This counts extra keys.' if diff else 'This counts each key once.')+' The search visits '+path+'.'

for i,summary in {
 'T9.2':'Start EE. Accept only EO. Toggle the first letter on a and the second on b.',
 'T9.5(b)':'Read columns a, b, ε. The branching cells are (q,b) and (h,a). Only s and t have ε exits.',
 'P9.1':'Start {s,p}. Favourable subsets are {r}, {p,r} and {s,p,r}. The remaining reachable state is ∅.',
 'S9.2(a)':'Root old. Left branch never → die → just → lose → memories. Right branch programmers → they → their.'
}.items():answer(parts[i],summary)
for o in parts['T9.2']['response']['choices']:
    label=o['label']
    if ' on ' in label:
        state,_,symbol,*_=label.split()
        dest=transitions(parity)[state,symbol]
        o['explanation']=f'Reading {symbol} changes only its own parity. From {state} this gives {dest}.'
    elif label.startswith('State'):
        st=label.split()[1]
        o['explanation']=f'The first letter {st[0]} describes a and the second {st[1]} describes b. E is even and O is odd.'
    else:o['explanation']='At ε both counts are zero (EE). Only EO meets the target parities.'
for o in parts['T9.5(b)']['response']['choices']:
    st,_,sym,*_=o['label'].split()
    if sym=='no':o['explanation']='No arrow leaves d, so all three cells of its row are empty.'
    else:
        targets=sorted(nfa_transitions(t95).get((st,sym),[]))
        o['explanation']=f'From {st} follow every arrow labelled {sym}. '+('The destinations are '+', '.join(targets)+'.' if targets else 'No such arrow leaves this state.')
for o in parts['P9.2(b)']['response']['choices']:
    st,_,sym,*_=o['label'].split()
    dest=transitions(p92dfa)[st,sym]
    why=dict(s='No useful prefix remains.',p='The useful suffix is 1.',q='The useful suffix is 10.',t='The useful suffix is 11.',r='A match has already occurred.')
    o['explanation']=('This cell is already given, so leave it out.' if o['label'] in fixedP92 else f'From {st}, reading {sym} gives {dest}. '+why[dest])
parts['P9.2(b)']['solution']['why']=['Track the longest useful suffix. States p, q and t represent 1, 10 and 11.',
    'Reading 1 from q or t completes a match. Stay in r thereafter.','Omit the two cells already printed on the sheet.']
for i,detail in {
 'W1':'A final 0 resets the count of trailing ones.', 'W2':'The empty input cannot yet contain aab.',
 'T9.3(a)':'The initial state must reject the empty input.',
 'T9.7':'Collect all destinations, using ∅ only if none exist.',
 'S9.1(a)':'Only the top vertex a has no parent.', 'S9.1(e)':'The edge entering h starts at d.',
 'S9.1(f)':'A sibling must share the parent i with o.',
 'X08':'Each of seven rows needs exactly three symbol columns.', 'X10':'The two b moves from p reach p and r.',
 'X12':'A favourable subset must include at least one original favourable state.',
 'X15':'Each pair of identical symbols restores that count to even parity.',
 'X16':'Each of four states can be included or excluded independently.',
 'X20':'The immediate edge into o starts at i.', 'X22':'Both configurations have the same unread suffix.'
}.items():
    for o in parts[i]['response']['choices']:
        if len(o['explanation'].split())<8:o['explanation']+=' '+detail
for i in ('X01','X13'):
    for o in parts[i]['response']['choices']:
        w=o['label']
        o['explanation']=f'{w} ends in {w[-2:]}. The DFA finishes at {dfa_trace(end11,w)[-1]}. Only p accepts.'
for w in ('abb','abbbb','aabb'):
    solutions={tuple(re.findall(r'\((\w+), (\w+)\)',line)) for line in TS.splitlines() if line.startswith(f'(s, {w})')}
    assert solutions=={tuple((state,show(w[idx:])) for state,idx in path) for path in all_runs(t95,w)}

# The official tree question presents twenty candidate answers. Four minutes
# allows time to inspect the diagram and compare the listed child sets.
for activity in lesson['activities']:
    for part in activity['parts']:
        if part['id']=='S9.1(d)':
            part['estimatedMinutes']=4
    activity['estimatedMinutes']=sum(part['estimatedMinutes'] for part in activity['parts'])
lesson['readingMinutes']=sum(concept['estimatedMinutes'] for concept in lesson['concepts'])
lesson['readingMinutes']+=sum(activity['estimatedMinutes'] for activity in lesson['activities'] if activity['role']=='worked')
lesson['practiceMinutes']=sum(activity['estimatedMinutes'] for activity in lesson['activities'] if activity['role']=='practice')
lesson['estimatedMinutes']=lesson['readingMinutes']+lesson['practiceMinutes']

if __name__=='__main__':
    finish(EXPECTED_OFFICIAL,oracle)
