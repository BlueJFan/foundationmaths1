"""Run with .venv/Scripts/python.exe scripts/verify_week_01.py."""
from calendar import monthrange
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from math import lcm
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'extracted/week_01'


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


lesson = load(ROOT / 'app/src/lessons/week_01.json')
import sys
from early_edits import revise
from copy import deepcopy
from synthesis import extend, manuscript
updated=manuscript(lesson)
revise(updated,1)
extend(updated)
if "--write" in sys.argv:
    (ROOT / 'app/src/lessons/week_01.json').write_text(json.dumps(updated,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    lesson=load(ROOT / 'app/src/lessons/week_01.json')
assert lesson==updated
lesson=manuscript(lesson)
assert lesson['id'] == lesson['week'] == 'week_01'
manifest = load(source.parent / 'course_manifest.json')['weeks']['week_01']
files = {x['file']: (ROOT / x['text_path']).read_text(encoding='utf8') for x in manifest}
assert set(source.glob('*.md')) == {ROOT / x['text_path'] for x in manifest}
assert set((source / 'pages').rglob('*.png')) == {ROOT / v for x in manifest for v in x['visual_pages']}
for x in manifest:
    assert files[x['file']].count('--- PAGE ') == x['pages']
# Pin the visually audited originals and the actual inputs (no keys or marks).
# Changes to a question or option require a fresh transcription check.
assert fingerprint([files[k] for k in sorted(files)]) == '256baa82b976ae261cd227d5f7bdee12b23b63b367abfbbbb8d48ae1e7e5a629'
activities, concepts = lesson['activities'], lesson['concepts']
pairs = [(a, p) for a in activities for p in a['parts']]
assert fingerprint([(a['givens'], p['id'], p['prompt'], [c['label'] for c in p['response'].get('choices', [])])
                    for a, p in pairs]) == '8957a6acaa1e1f75b515f247d7db6bb62640bd448cf622bd18f126cf6bac157f'
parts = {p['id']: p for _, p in pairs}
lecture = 'Lecture_slides_week_1.pdf'
titles = {}
for block in files[lecture].split('--- PAGE ')[1:]:
    lines = block.strip().splitlines()
    printed = int(lines[-1])
    assert printed == int(lines[0].split()[0])
    titles[printed] = lines[1]
assert set(titles) == set(range(1, 21))
assert 'lecture slide 8 (Russell’s paradox)' in (source.parent / 'week_11/Revision_and_2027_January_exam_paper_info.md').read_text(encoding='utf8')
concept_ids = {c['id'] for c in concepts}
assert concept_ids == set('listing numbers builder recursion subset power combine remove russell'.split())
all_items = [lesson, *concepts, *activities, *(p for _, p in pairs)]
assert len({x['id'] for x in all_items}) == len(all_items)
for x in all_items:
    assert x['estimatedMinutes'] > 0
    numbers = set()
    for ref in x['sourceRefs']:
        file = ref['sourceFile']
        assert ref['summaryNote'] and file in files
        if file == lecture:
            assert ref['slideNumbers']
            for n in ref['slideNumbers']:
                assert titles[n] == ref['slideTitle']
                numbers.add(n)
        else:
            assert not ref['slideNumbers'] and ref['question']
            assert ref['slideTitle'] in files[file]
    assert numbers
    if x is lesson:
        assert numbers == set(titles)
    elif 'scope' in x:
        assert x['scope'] == ('not-exam' if 8 in numbers else 'unmarked')
        assert 8 not in numbers or numbers == {8}
    if 'figure' in x:
        f = x['figure']
        nodes = {v['id'] for v in f['nodes']}
        assert f['alt'] and len(nodes) == len(f['nodes']) and len(x['animationSteps']) >= 2
        for e in f['edges']:
            assert {e['from'], e['to']} <= nodes
        for i, frame in enumerate(x['animationSteps']):
            assert frame['caption'] and set(frame['activeNodes']) <= nodes
            assert frame['revealThrough'] == min(i, len(f['edges']))
            assert all(0 <= j < frame['revealThrough'] for j in frame['activeEdges'])
        assert frame['revealThrough'] == len(f['edges'])
        if f['edges'] and x['id'] != 'russell':
            vals = {v['id']: int(v['label']) for v in f['nodes']}
            assert all(vals[e['from']] + int(e['label']) == vals[e['to']] for e in f['edges'])
assert {n for c in concepts for r in c['sourceRefs'] for n in r['slideNumbers']} == set(titles)
assert sorted(c['cheat']['rank'] for c in concepts if c['scope']=='unmarked') == list(range(1, 9))
assert all(c['plainEnglish'] and c['notation'] and c['courseRule'] and c['watchOut'] and
           ('cheat' in c) == (c['scope']=='unmarked') for c in concepts)


def minutes(items):
    return sum(x['estimatedMinutes'] for x in items)


assert minutes(concepts) + minutes(a for a in activities if a['role']=='worked') == lesson['readingMinutes']
assert minutes(a for a in activities if a['role']=='practice') == lesson['practiceMinutes']
assert minutes(concepts + activities) == lesson['estimatedMinutes']
for a, p in pairs:
    k = p['id']
    assert a['conceptIds'] and set(a['conceptIds']) <= concept_ids
    assert ('russell' in a['conceptIds']) == (k == 'X08')
    assert a['role'] == ('worked' if k.startswith('W') else 'practice')
    assert a['estimatedMinutes'] == minutes(a['parts']) and a['sourceRefs'] == p['sourceRefs']
    if k[0] in 'TP':
        origin = 'Tutorial_exercises_1.pdf' if k.startswith('T') else 'Practice_work_1.pdf'
        assert {r['sourceFile'] for r in p['sourceRefs'] if r.get('question') == k[1:].split('-')[0]} == {
            origin, 'Solutions_to_' + origin[0].lower() + origin[1:]}
    s, r = p['solution'], p['response']
    assert len(set(p['hints'])) == 3 and all(p['hints'])
    assert len(s['why']) >= 2 and all(s['why']) and s['trapFeedback'] and s['finalAnswer']
    assert r['kind']=='recall' and p['origin']==dict(T='official',P='official',N='generated',W='worked',X='extension')[k[0]]
    assert p.get('mockEligible', True)==(k not in ('W1','W2','X08','T1.8-explain'))
new = [p for k,p in parts.items() if k.startswith('N')]
assert len(new)>=20 and all(p['response']['kind']=='recall' for p in new)
assert {p['difficulty'] for p in new} == {'Warmup','Exam-Level','Tricky'}

for group in (new,[p for a,p in pairs if a['role']=='practice']):
    assert .4 <= sum(len(p['response']['accepted'])>1 for p in group)/len(group) <= .5
assert {c for a,p in pairs if p in new for c in a['conceptIds']}==concept_ids-{'russell'}
F = frozenset
empty = F()
checked = set()


def power(x):
    return F(F(c) for i in range(len(x)+1) for c in combinations(x,i))


def parse(text):
    """Parse nested listings without evaluating lesson code."""
    tokens = iter(re.findall(r'-?\d+|[A-Za-z]+|[^\s]', text.replace('−','-')))

    def item(v):
        if v == '∅':
            return empty
        if v != '{':
            assert v not in '},'
            return int(v) if v.lstrip('-').isdigit() else v
        v = next(tokens)
        result = set()
        while v != '}':
            result.add(item(v))
            v = next(tokens)
            if v == ',':
                v = next(tokens)
                assert v != '}'
            else:
                assert v == '}'
        return F(result)

    value = item(next(tokens))
    assert next(tokens, None) is None
    return value


def labels(k):
    return [c['label'] for c in parts[k]['response']['choices']]


def choices(k, *truth):
    r = parts[k]['response']
    opts = r['choices']
    assert 5 <= len(opts) == len(truth) and 0 < sum(truth) < len(opts), k
    keys = [chr(97+i) for i in range(len(opts))]
    assert len(set(labels(k))) == len(opts)
    assert [c['id'] for c in opts] == keys
    assert r['accepted'] == [key for key, ok in zip(keys,truth) if ok], (k,truth)
    answer = ' · '.join(f'({key}) {label}' for key,label,ok in zip(keys,labels(k),truth) if ok)
    assert parts[k]['solution']['finalAnswer'] == answer
    for c, ok in zip(opts,truth):
        assert c['marks'] == (1 if ok else -1)
        assert len(c['explanation'].strip()) > 12
    for mask in product([False,True], repeat=len(opts)):
        score = max(0, sum(c['marks'] for c, pick in zip(opts,mask) if pick))
        assert score == max(0, sum(1 if ok else -1 for pick,ok in zip(mask,truth) if pick))
        assert (score == sum(truth)) == (mask == truth)
    checked.add(k)


def listing(k, value, official=None):
    convert = int if type(value) is int else parse
    choices(k, *(convert(label)==value for label in labels(k)))
    if official:
        assert parse(official) == value


def progression(k, first, gap, both=False):
    """Decide equality of infinite arithmetic progressions from the actual options."""
    def valid(label):
        basis,rule = label.split(', ',1)
        seeds = [int(v) for v in re.findall(r'-?\d+',basis.replace('−','-'))]
        if rule=='double.':
            # The missing 6 lies between the consecutive outputs 4 and 8.
            assert seeds==[2] and first==gap==2
            return 6 in [2**i for i in range(1,4)]
        step = int(re.search(r'\d+',rule)[0])
        if both != ('subtract' in rule):
            return False  # Only one of the two sets is bounded below.
        period = lcm(gap,step)
        if both:
            # Both two-way unions repeat on all of Z.
            return all(((n-first)%gap==0)==any((n-s)%step==0 for s in seeds)
                       for n in range(period))
        # Check all initial exceptions and one complete joint period beyond them.
        return all((n>=first and (n-first)%gap==0)==any(n>=s and (n-s)%step==0 for s in seeds)
                   for n in range(min(first,*seeds),max(first,*seeds)+period+1))
    choices(k, *map(valid,labels(k)))


tutorial = files['Solutions_to_tutorial_exercises_1.pdf']
practice = files['Solutions_to_practice_work_1.pdf']
S = F(['s',empty])
single = F('s')
# For a verdict with a reason both the truth value and the justification matter.
# A premise must entail the verdict over possible lists, and hold for the given S.
domain = power(F(['s',single,empty]))
claims = [lambda x:'s' in x, lambda x:single in x, lambda x:empty<=x, lambda x:empty in x]
premises = [
    [lambda x:single not in x, lambda x:empty<=x, lambda x:'s' in x,
     lambda x:isinstance('s',str), lambda x:'s' in empty],
    [lambda x:'s' in x,lambda x:'s' not in x,lambda x:single<=x,
     lambda x:not any(isinstance(v,F) for v in x), lambda x:single not in x],
    [lambda x:len(empty)==0,lambda x:not (empty-x),lambda x:len(x)==2,
     lambda x:x<=empty,lambda x:empty in x],
    [lambda x:empty<=x,lambda x:len(empty)==0,lambda x:'s' in x,lambda x:empty in x,
     lambda x:all(empty in y for y in domain)]
]
for letter, claim, reasons in zip('abcd',claims,premises):
    key = 'T1.1'+letter
    assert f'({letter}) {claim(S)}.' in tutorial
    choices(key, *(reason(S) and claim(S)==v.startswith('True') and
                   all(not reason(x) or claim(x)==claim(S) for x in domain)
                   for v,reason in zip(labels(key),reasons)))

listings = re.findall(r'^\([abc]\) (\{[^|\n]*\})\.$',tutorial,re.M)
listing('T1.2a',F(n for n in range(27) if 19<n<26),listings[0])
listing('T1.2b',F(2*k+1 for k in range(-5,4) if k%2==0),listings[1])
listing('T1.2c',F('EXAM COMMITTEE'.replace(' ','')),listings[2])
days=set(range(1,monthrange(2026,7)[1]+1))
choices('T1.3a',*(v==days for v in [set(range(1,32)),set(range(32)),set(range(1,31)),
                                  {n+1 for n in range(31)},set(range(-1,32))]))  # −1 alone refutes (e).
squares=parse('{1,4,9,16,25,36,49}')
choices('T1.3b',*({n*n for n in rng}==squares for rng in
        [range(8),range(1,8)]),{2*n for n in range(1,8)}==squares,
        {n*n for n in range(1,7)}==squares,{n*n for n in range(-7,0)}==squares)
# Membership tests have period four away from zero, with the sign constant.
representatives=range(-4,5)
choices('T1.4a',*(all(pred(x)==(x>0 and x%2==0) for x in representatives)
        for pred in [lambda x:x%2==0 and x//2>0,lambda x:x%2==0 and x//2>=0,
                     lambda x:(x-2)%2==0 and (x-2)//2>=0,lambda x:x%2==0 and x!=0,
                     lambda x:x>=1 and x%2==0,lambda x:x%4==0 and x//4>0]))
progression('T1.4b',2,2)
progression('T1.5',3,2,True)
assert all(t in tutorial for t in ['0 < x < 32','1 ≤n ≤7','2n | n ∈N and n > 0','n + 2 ∈Even+','−625 ∈A'])
A,B,C = F([1,2,3]),F([1,3,5]),F([3,F([3,5]),5,6])
for i,v in enumerate([(A|B)&C,power(B)&C,(B-C)|(C-A)]):
    listing('T1.6'+'abc'[i],v,listings[3+i])
A,B,C = map(F,['abcd','abe','acef'])
for letter,v,official in zip('abc',[(A&B)-C,A-(B|C),power(A)&power(B)],re.findall(r'= (\{.*\})\.',practice)[:3]):
    listing('P1.1'+letter,v,official)
triples=[list(map(parse,re.findall(r'\{[^}]*\}|∅',s))) for s in labels('T1.7')]
choices('T1.7',*((a&b)|c != a&(b|c) for a,b,c in triples))
assert 'A = {1}, B = {1, 2} and C = {3, 4}' in tutorial and triples[0]==[{1},{1,2},{3,4}]
u={1,2,3}
candidates=[list(map(parse,re.findall(r'\{[^}]*\}|∅',s))) for s in labels('P1.2')]
choices('P1.2',*(a<=u and b<=u and a|(u-b)!= (u-a)|b for a,b in candidates))
assert 'U = {1, 2, 3}, let A = {1} and B = {2}' in practice and candidates[1]==[{1},{2}]
# A single arbitrary element with all possible membership bits proves identities
# and both general counterexample criteria, independently of universe size.
u = F([1])
cases = list(product(power(u), repeat=3))
for a,b,c in cases:
    assert (((a&b)|c) ^ (a&(b|c))) == c-a
    assert ((a|(u-b)) ^ ((u-a)|b)) == a^b
    assert (a<=b)==(a|b==b)==(a&b==a)==(u-b<=u-a)
    assert u-(a|b)==(u-a)&(u-b) and u-(a&b)==(u-a)|(u-b)
    assert a-(b)==a&(u-b) and a|(u-a)==u and a&(u-a)==empty
    assert a&(b|c)==(a&b)|(a&c)
    assert a&b==b&a and a|b==b|a and a&a==a|a==a
    assert a&empty==empty and a|empty==a
    assert a&(b&c)==(a&b)&c and a|(b|c)==(a|b)|c

def in_w(n):
    return n%4==2 and n<7 and n%3!=0


period = lcm(4,3)
# Every n < 7 has a unique representative in [7-period,6] by adding
# nonnegative multiples of period. Both residue predicates are invariant.
top = {n for n in range(7-period,7) if in_w(n)}
assert period==12 and top=={-2,2}
choices('T1.8',top=={2,-2} and period==12,in_w(-10),bool(top) and period>0,
        not any(map(in_w,[0,2])),all(in_w(2-4*j) for j in range(3)),in_w(12-12))
assert 'The correct answers: (a), (b), (c)' in tutorial
assert [int(x) for x in re.findall(r'-?\d+',tutorial.split('W = {')[1].split('. . .')[0].replace('−','-'))] == sorted([n for n in range(-38,7) if in_w(n)],reverse=True)
choices('T1.8-explain',in_w(6),period==12 and all(in_w(v-12) for v in top),
        not in_w(-10) or isinstance(F([-10]),int),in_w(2) and 2 in {0,2},
        all(in_w(2-4*j) for j in range(3)),12-12==0 and not in_w(0))
a,b = {4,7,8},{10,4,9}
choices('W1',*(list(map(parse,v.split(' and ')))==[a&b,a-b] for v in labels('W1')))
progression('W2',2,5)
listing('N01',len(parse('{r,r,{r},∅,{r}}')))
choices('N02',0 in range(1),0>0,Fraction(-3,2).denominator!=0,Fraction(1,2).denominator==1,
        Fraction(1,2)>0,-1 in range(1))
listing('N03',F(3*n-1 for n in range(4)))
choices('N04',*({2,4,7}.isdisjoint(parse(c)) for c in labels('N04')))
L = F([empty,F('a')])
choices('N05','a' in L,F([empty])<=L,F('a')<=L,F([F('a')])<L,empty in L,F([empty]) in L)
listing('N06',F(range(6))-({0,3}|{1,3,5}))
listing('N07',len(power(F('pqr')-F('q'))))
progression('N08',3,4)
u=F([1])
choices('N09',all((a&b)|c==a&(b|c) for a,b,c in cases),
        all(a|(b&c)==(a|b)&(a|c) for a,b,c in cases),
        all(a-b==a&(u-b) for a,b,c in cases),all(a-b==a&b for a,b,c in cases),
        all((u-a)|a==u for a,b,c in cases),all(u-(a|b)==(u-a)|(u-b) for a,b,c in cases))
listing('N10',power(F([empty,F('x')])))
R = {5*k+1 for k in range(-4,4)}
listing('N11',sum(v<0 and v%2!=0 for v in R))
a,b = F([1,2]),F([2,3])
choices('N12',F([2]) in power(a)&power(b),F([1,3]) in power(a)|power(b),
        power(a)<power(a|b),power(a)<=b,F([2])<a&b,empty in power(a)&power(b))
listing('N13',parse('{p,q,p}'))
listing('N14',sum(n>0 for n in range(-2,3)))
u,a,b=map(F,['abcd','a','ac'])
choices('N15',u-b<u-a,u-a<=u-b,(u-a)-(u-b)=={'c'},(u-a)&b==empty,(u-b)|b==u,a-(u-b)==empty)
listing('N16',({1,2,4}|{2,3})-({2,3}&{3,4}))
progression('N17',-1,6,True)
listing('N18',len(power({empty,1,2})&power({empty,2,3})))
# Two witnesses allow both equal and strict inclusion.
included=[(a,b) for a,b in product(power({1,2}),repeat=2) if a<=b]
choices('N19',*(all(test(a,b) for a,b in included) for test in
        [lambda a,b:a|b==b,lambda a,b:a&b==b,lambda a,b:a&b==a,
         lambda a,b:b<a,lambda a,b:a<b,lambda a,b:b|a==b]))
listing('N20',power('xy')-power('yz'))
consistent = [v for v in [True,False] if v==(not v)]
choices('X08',consistent==[True],consistent==[False],not consistent,len(consistent)==2,
        empty in empty and False in consistent)
assert checked==set(parts),checked ^ set(parts)
print(f'Passed {len(checked)} parts, {sum(len(labels(k)) for k in checked)} options, {len(new)} generated items, references, scope and time.')
