from pathlib import Path
import json,sys,re
import pymupdf as pdf
w=sys.argv[1]
mod=Path("app/src/modules/4ccs1fc1")
def read(p):return json.loads(p.read_text(encoding='utf8'))
parts={l['id']+'/'+p['id']:p for src in read(mod/'module.json')['lessons'] for l in [read(mod/src)] for a in l['activities'] if a['role']=='practice' for p in a['parts']}
def clean(s):return re.sub(r'\s+','',s)
def prompt_tokens(prompt):
    plain=re.sub(r'\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$[^$]*\$',' ',prompt)
    return re.findall(r'[A-Za-z0-9]+',plain.lower())
def has_tokens_in_order(tokens,text):
    text=re.sub(r'[^A-Za-z0-9]+','',text.lower())
    pos=0
    for token in tokens:
        pos=text.find(token,pos)
        if pos<0:return False
        pos+=len(token)
    return True
used=set()
for name in [w,'mock_exam_1','mock_exam_2']:
    ids=read(mod/'papers'/(name+'.json'))['ids']
    assert len(set(ids))==len(ids)==10 and not used.intersection(ids)
    used.update(ids)
    path=Path('exports/4ccs1fc1',w if name==w else 'mocks',name+'_Mock_Exam.pdf')
    assert path.read_bytes()==Path('app/public/downloads/4ccs1fc1',path.parent.name,path.name).read_bytes()
    d=pdf.open(path)
    pages=[p.get_text() for p in d]
    cut=next(i for i,v in enumerate(pages) if 'Step-by-step why' in v)
    tasks=''.join(pages[:cut])
    key=''.join(pages[cut:])
    assert not any(s in tasks for s in ['Step-by-step','Final answer','Slide ','Solution','Incorrect -','Correct +'])
    count=0
    for j,part in enumerate(ids,1):
        p=parts[part]
        assert p.get('mockEligible',True) and p['scope']=='unmarked'
        count+=len(p['response']['accepted'])>1
        match=re.search(r'\nQ'+str(j)+r'\b(.*?)\n\([A-Za-z]\)',tasks,re.S)
        assert match and p['originLabel'] in match[1],part
        tokens=prompt_tokens(p['prompt'])
        assert has_tokens_in_order(tokens,match[1]),(part,p['prompt'],match[1])
        if p['origin']=='official':assert 'Q'+next(r['question'] for r in p['sourceRefs'] if 'question' in r) in match[1]
        pos=key.find('Final answer')
        assert re.search(r'\nQ'+str(j)+r'\b',key[:pos]),part
        assert set(re.findall(r'\(([A-Za-z])\) Correct option.*?\+\d+',key[pos:].split('Add the signed marks')[0]))==set(p['response']['accepted']),part
        tasks=tasks[match.end():];key=key[pos+12:]
    print(name,count,'multi-select',len(set(x.split('/')[0] for x in ids)),'weeks')
