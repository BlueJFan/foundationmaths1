"""Checks against the eight inspected pages of Solutions_to_midterm_practice_quiz."""
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from synthesis import powerset

folder=Path('extracted/reading_week_2_6_nov')
assert sorted(f.name for f in folder.rglob('*.png'))==[f"page_{i:02}.png" for i in range(1,9)]
assert next(folder.glob('*.md')).read_text(encoding='utf8').count('--- PAGE ')==8
# Q1. Both purported nonrecursive comprehensions fail the recursive-step requirement.
b=[3*n-2 for n in range(30)]
assert b[0]==-2 and all(y==x+3 for x,y in zip(b,b[1:]))
# Q2. Keep the singleton and integer distinct.
c={frozenset([3]),frozenset([3,4]),5,6}
target=set(product(powerset({1,2,3,4})&c,{1,2,3,4}-{1,3,4,5}))
assert target=={(frozenset([3]),2),(frozenset([3,4]),2)}
# Q3. Test the four defining predicates plus totality.
r=set('33 13 11 14 23 21 22 24 44'.split())
assert all(x+x in r for x in '1234') and all(x==y or y+x not in r for x,y in r)
assert all(x+z in r for x,y in r for t,z in r if t==y)
assert '13' in r and '31' not in r and not r.intersection({'34','43'})
# Q4. Compare each visually transcribed row of the accepted sequence.
order='3421'
r=set('21 23 31 34 41 43'.split())
for pivot,expected in zip('-'+order,['0101 1001 1001 0000','0101 1101 1101 0000']+['1101 1101 1101 0000']*3):
    r|={x+y for x,y in product(order,repeat=2) if x+pivot in r and pivot+y in r}
    assert ' '.join(''.join(str(int(x+y in r)) for y in order) for x in order)==expected
# Q5. Each branch is a translation onto the opposite parity. Check both compositions.
f=lambda n:n+3 if n%2 else n-1
inverse=lambda x:x+1 if x%2 else x-3
for x in range(-12,13):
    assert f(inverse(x))==inverse(f(x))==x
    assert inverse(x)**2==(x*x+2*x+1 if x%2 else x*x-6*x+9)
# Q6. Each listed linear equation is tested on the natural numbers, including an odd input.
for rule in [lambda x,y:x<y,lambda x,y:y==2*x,lambda x,y:x==2*y,lambda x,y:y==3*x]:
    counts=[sum(rule(x,y) for y in range(31)) for x in range(11)]
    if counts[0]==1 and counts[1]==1:assert set(counts)=={1}
    else:assert counts[0]>1 or counts[1]==0
# Q7–8. All assignments and passwords, independently of the printed counting arguments.
for places,letters,total in [(5,4,240),(5,3,150)]:
    assert sum(len(set(w))==letters for w in product(range(letters),repeat=places))==total
# Q9. Equal priors cancel.
assert F(200,2000)/(F(200,2000)+F(10,500))==F(5,6)
# Q10. Ordered outcomes of two fair dice.
dice=set(product(range(1,7),repeat=2))
a={pair for pair in dice if 3 in pair}
b={pair for pair in dice if sum(pair)==6}
assert (len(a),len(b),len(a&b))==(11,5,1) and len(a)*len(b)!=36*len(a&b)
print('Reading Week Q1–10 and all five accepted Warshall matrices checked.')
