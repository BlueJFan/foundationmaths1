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
                    for a, p in pairs]) == '00d6e550d3a50a4db8a2f04a00bdfff1d4836550cf558609356dfb7d55c6005c'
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
    if r['kind'] == 'steps':
        assert a['role']=='worked' or (r['mode']=='write' and len(s['rubric']) >= 2)
        seen = set()
        for step in r['steps']:
            assert step['id'] not in seen and set(step['requires']) <= seen
            seen.add(step['id'])
        assert seen and set(r['blanks']) <= seen
    else:
        assert r['kind']=='recall'
new = [p for k,p in parts.items() if k.startswith('N')]
assert len(new)==12 and all(p['response']['kind']=='recall' for p in new)
assert {p['difficulty'] for p in new} == {'Warmup','Exam-Level','Tricky'}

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


def final(k):
    return parts[k]['solution']['finalAnswer']


def short(k, value, official=None):
    for text in [final(k), *parts[k]['response']['accepted']]:
        assert (int(text) if type(value) is int else parse(text)) == value, k
    if official:
        assert parse(official) == value
    checked.add(k)


def choices(k, *truth):
    r = parts[k]['response']
    opts = r['choices']
    assert len(opts) == len(truth)
    keys = [chr(97+i) for i in range(len(opts))]
    assert [c['id'] for c in opts] == keys
    assert r['accepted'] == [key for key, ok in zip(keys,truth) if ok], k
    assert final(k) == ' · '.join(c['label'] for c, ok in zip(opts,truth) if ok)
    for c, ok in zip(opts,truth):
        assert c['marks'] == (1 if ok else -1)
        if not ok:
            assert '('+c['id']+')' in parts[k]['solution']['trapFeedback']
    for mask in product([False,True], repeat=len(opts)):
        score = max(0, sum(c['marks'] for c, pick in zip(opts,mask) if pick))
        assert score == max(0, sum(1 if ok else -1 for pick,ok in zip(mask,truth) if pick))
        assert (score == sum(truth)) == (mask == truth)
    checked.add(k)


tutorial = files['Solutions_to_tutorial_exercises_1.pdf']
practice = files['Solutions_to_practice_work_1.pdf']
S = F(['s',empty])
for letter, value in zip('abcd', ['s' in S, F('s') in S, empty <= S, empty in S]):
    choices('T1.1'+letter, value, not value)
    assert f'({letter}) {value}.' in tutorial

listings = re.findall(r'^\([abc]\) (\{[^|\n]*\})\.$',tutorial,re.M)
short('T1.2a',F(n for n in range(27) if 19<n<26),listings[0])
short('T1.2b',F(2*k+1 for k in range(-5,4) if k%2==0),listings[1])
short('T1.2c',F('EXAM COMMITTEE'.replace(' ','')),listings[2])
lo, hi = map(int,re.fullmatch(r'\{x \| x ∈ ℕ and (\d+) < x < (\d+)\}',final('T1.3a')).groups())
assert set(range(lo+1,hi)) == set(range(1,monthrange(2026,7)[1]+1))
lo, hi = map(int,re.fullmatch(r'\{n² \| n ∈ ℕ and (\d+) ≤ n ≤ (\d+)\}',final('T1.3b')).groups())
assert F(i*i for i in range(lo,hi+1)) == parse('{1,4,9,16,25,36,49}')
assert final('T1.4a') == '{2n | n ∈ ℕ and n > 0}'
# Positive evens are 2 + 2k for k >= 0, exactly the image of n=k+1.
# A one-way arithmetic recursion is fixed by its first term and constant gap.
for key, first, gap in [('T1.4b',2*1,2),('W2',5*0+2,5)]:
    seed, step = map(int,re.findall(r'\d+',final(key)))
    assert seed==first and step==gap and ' + ' in final(key)
seed, up, down = map(int,re.findall(r'-?\d+',final('T1.5').replace('−','-')))
# Two-way steps generate the entire congruence class, with no lower bound.
assert up==down==2 and (seed-3)%up==0 and 'n + 2, n − 2' in final('T1.5')
assert all(t in tutorial for t in ['0 < x < 32','1 ≤n ≤7','2n | n ∈N and n > 0','n + 2 ∈Even+','−625 ∈A'])
checked.update(['T1.3a','T1.3b','T1.4a','T1.4b','T1.5','W2'])
A,B,C = F([1,2,3]),F([1,3,5]),F([3,F([3,5]),5,6])
for i,v in enumerate([(A|B)&C,power(B)&C,(B-C)|(C-A)]):
    short('T1.6'+'abc'[i],v,listings[3+i])
A,B,C = map(F,['abcd','abe','acef'])
for letter,v,official in zip('abc',[(A&B)-C,A-(B|C),power(A)&power(B)],re.findall(r'= (\{.*\})\.',practice)[:3]):
    short('P1.1'+letter,v,official)
for k,src in [('T1.7',tutorial),('P1.2',practice)]:
    values = [parse(x) for x in re.findall(r'\{[^}]*\}',final(k))]
    assert all(x in src for x in re.findall(r'\{[^}]*\}',final(k)))
    if k=='T1.7':
        a,b,c = values
        assert (a&b)|c != a&(b|c)
    else:
        u,a,b = values
        assert a<=u and b<=u and a|(u-b) != (u-a)|b
    checked.add(k)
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
assert re.findall(r'\(([a-f])\)',final('T1.8-explain')) == parts['T1.8']['response']['accepted']
for field in ('why','trapFeedback'):
    assert parts['T1.8-explain']['solution'][field]==parts['T1.8']['solution'][field]
checked.add('T1.8-explain')
a,b = {4,7,8},{10,4,9}
assert list(map(parse,re.findall(r'\{[^}]*\}',final('W1')))) == [a&b,a-b]
checked.add('W1')

short('N01',len(parse('{r,r,{r},∅,{r}}')))
choices('N02',0 in range(1),0>0,isinstance(Fraction(-3,2),Fraction),Fraction(1,2).denominator==1)
short('N03',F(3*n-1 for n in range(4)))
choices('N04',*({2,4,7}.isdisjoint(c) for c in [{2,3},{1,5},{7},{0,4}]))
L = F([empty,F('a')])
choices('N05','a' in L,F([empty])<=L,F('a')<=L,F([F('a')])<L)
short('N06',F(range(6))-({0,3}|{1,3,5}))
short('N07',len(power(F('pqr')-F('q'))))


def progression(seeds,step):
    # Periodic above the largest seed, so one complete further period suffices.
    return all((n>=3 and (n-3)%4==0)==any(n>=s and (n-s)%step==0 for s in seeds)
               for n in range(max(seeds)+lcm(step,4)+1))


choices('N08',*(progression(s,d) for s,d in [([3],4),([3],2),([7],4),([3,7],8)]))
choices('N09',all((a&b)|c==a&(b|c) for a,b,c in cases),
        all(a|(b&c)==(a|b)&(a|c) for a,b,c in cases),
        all(a-b==a&(u-b) for a,b,c in cases),all(a-b==a&b for a,b,c in cases))
short('N10',power(F([empty,F('x')])))
R = {5*k+1 for k in range(-4,4)}
short('N11',sum(v<0 and v%2!=0 for v in R))
a,b = F([1,2]),F([2,3])
choices('N12',F([2]) in power(a)&power(b),F([1,3]) in power(a)|power(b),
        power(a)<power(a|b),power(a)<=b)
consistent = [v for v in [True,False] if v==(not v)]
choices('X08',consistent==[True],consistent==[False],not consistent)
assert checked==set(parts), checked ^ set(parts)
print(f'Passed {len(checked)} parts including {len(new)} new exam items, all choices, references, scope and time.')
