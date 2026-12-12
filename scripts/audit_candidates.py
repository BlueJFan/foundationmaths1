"""Reconcile every row in the frozen Astra inventory against the original and current lessons."""
import csv
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

from audit_release import check_ref, files, read

ROOT=Path('audits')
source=(ROOT/'ASTRA_HANDOFF_INVENTORY.md').read_text(encoding='utf8').splitlines()
records={}
old={}
for n in range(1,12):
    path=f'app/src/lessons/week_{n:02}.json'
    for d,records_map in [(read(path),records),(json.loads(subprocess.check_output(['git','show','1742cb3:'+path])),old)]:
        for a in d['activities']:
            for p in a['parts']:
                records_map[d['week']+'/'+p['id']]=dict(p,givens=a.get('givens'),figure=a.get('figure'))
        for c in d['concepts']:
            records_map[d['week']+'/concept:'+c['id']]=c

def choice(record,letter):
    return next(o for o in record['response']['choices'] if o['id']==letter)

def concept(key):
    return key.replace('/','/concept:',1)

scope={
    'russell':'Exam guide p4, slide 8',
    'laws':'Exam guide p4, slide 60',
    'diag':'Exam guide p4, slides 63–64',
    'doors':'Exam guide p4, slides 86 and 105–109',
    'proof':'Exam guide p4, Tutorial 6.9–10 and Tutorial 8.7(d,e)',
    'not-exam-scope':'Lecture 10 slides 227, 238, 240. General reverse conversion and the formal nonregularity proof are outside FC1.',
}
def disposition(i,line):
    fields=dict(x.split('=',1) for x in line[2:].split(' · ') if '=' in x)
    key=fields.get('id','')
    kind=fields.get('kind','')
    detail=fields.get('detail','')
    if i<377:
        field=fields['field']
        if key not in records:key=concept(key)
        def value(r):
            if field.startswith('option '):return choice(r,field.split()[1])['label']
            if field=='hints[2]':return r['hints'][2]
            return r.get(field,r.get('solution',{}).get(field))
        before,now=value(old[key]),value(records[key])
        assert before and now,(i,key,field)
        outcome='Revised' if before!=now else 'Retained'
        if 'begin array' in fields['text']:
            evidence='Array entries counted as words. Preserve mathematical rows and axes.'
        elif 'thin' in kind:
            assert now!=before
            evidence=now
        else:
            evidence=now[:155]
        return 'B1',key,field,outcome,evidence
    if i<990:
        r=records[key]
        if 'short' in kind:
            ch=detail.split(')')[0][1:]
            before=choice(old[key],ch)
            after=choice(r,ch)
            assert after['explanation'] and (after['marks']>0)==(ch in r['response']['accepted'])
            result='Rewritten' if before!=after else 'Retained concise witness or calculation'
            return 'C1',key,ch,result,after['explanation']
        labels=[o['label'] for o in r['response']['choices']]
        assert len(set(labels))==len(labels)
        return 'C1',key,'duplicate','Distinct mathematical choices',' | '.join(labels)
    if i<1027:
        a,b=[fields['week']+'/'+x for x in re.findall("'([^']+)'",fields['ids'])]
        r,s=records[a],records[b]
        assert any(r[k]!=s[k] for k in ('givens','figure','prompt'))
        n=int(fields['week'][-2:])
        reason={2:'Six different relations have six different property profiles.',
                3:'Different image sizes, codomains and collisions.',
                7:'Siblings and ancestors require different paths.',
                8:'Different DFA languages. One tracks a phase change, the other tracks parity.',
                10:'New language comparison or construction.'}[n]
        changed=n==10 or b=='week_03/X06'
        if n==3 and changed:reason='X06 now reverses a permutation. X01 retains the bijection test.'
        if n in (2,3):
            assert r['response']['accepted']!=s['response']['accepted'] or changed
        return 'C2',a,b,'Revised' if changed else 'Distinct',reason
    if i<5876:
        if 'not-exam' in kind:
            assert records[concept(key)]['scope']=='not-exam'
            return 'C3',key,'scope','Exclusion confirmed',scope[key.split('/')[1]]
        if 'absent' in kind:
            key=fields['week']+'/'+key
            assert Path(files[detail]['source_path']).is_file()
            assert any(x['sourceFile']==detail for x in old[key]['sourceRefs'])
            return 'C3',key,detail,'Located via manifest',files[detail]['text_path']
        key,file=detail.split(' -> ')
        name=file.split(' slide ')[0]
        number=int(file.split(' slide ')[1].split(',')[0]) if ' slide ' in file else None
        refs=[r for r in records[key]['sourceRefs'] if r['sourceFile']==name and
              (number in r['slideNumbers'] if number else r.get('question'))]
        assert refs,(i,key,file)
        for ref in refs: check_ref(ref)
        return 'C3',key,file,'Printed slide' if number else 'Question reference',refs[0].get('question') or refs[0]['slideTitle']
    key=line.split(chr(96))[1]
    return 'C4',key,'notation','Confirmed',{'numbers':'Slide 5 includes zero in ℕ and excludes it from ℕ⁺.',
        'subset':'Slides 11–12 use ⊂ for proper inclusion and ⊆ for inclusion allowing equality.',
        'depth':'Slides 144–146 give the root level zero and height as the maximum level.'}[key.split('/')[1]]

rows=[]
for i,line in enumerate(source,1):
    if line.startswith('- ') and (233<=i<377 or 395<=i<5890):
        rows.append((i,*disposition(i,line)))
counts=Counter(r[1] for r in rows)
assert counts==dict(B1=142,C1=592,C2=34,C3=4846,C4=4),counts
with (ROOT/'astra_dispositions.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['inventory_line','section','item','field_or_source','decision','evidence'])
    w.writerows(rows)
print(counts,Counter(r[4] for r in rows))
