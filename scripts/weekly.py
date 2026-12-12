"""Shared FC1 manuscript helpers. Run verify_week_NN.py --write to rebuild, without flags to audit."""
import json,re,sys,random,string
from pathlib import Path
from itertools import product,combinations,permutations
from collections import Counter
from fractions import Fraction as F
from math import *
from functools import reduce
from operator import mul
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def dump(p,o):Path(p).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
manifest=read('extracted/course_manifest.json')['weeks']
def init(n,title,keywords,objectives):
    global week,lesson,cs,acts,slides,files,base,rng,oracles
    week=f'week_{n:02}'
    base=Path('extracted',week)
    files=[d['file'] for d in manifest[week]]
    assert sorted(base.rglob('*.md'))==sorted(Path(d['text_path']) for d in manifest[week])
    assert sorted((base/'pages').rglob('*.png'))==sorted(Path(p) for d in manifest[week] for p in d['visual_pages'])
    slides={}
    for j in range(1,n+1):
        for d in manifest[f'week_{j:02}']:
            if d['file'].startswith('Lecture'):
                for page in re.split(r'--- PAGE \d+ ---',Path(d['text_path']).read_text(encoding='utf8'))[1:]:
                    rows=page.strip().splitlines()
                    if rows[-1].isdigit():slides[int(rows[-1])]=(d['file'],rows[0],page)
    cs={}; acts=[];rng=random.Random(n);oracles={}
    lesson=dict(id=week,week=week,title=title,keywords=keywords.split('|'),objectives=objectives.split('|'),activities=acts)
def refs(nums,note):
    return [dict(sourceFile=slides[s][0],slideNumbers=[s],slideTitle=slides[s][1],summaryNote=note) for s in nums]
def fig(labels,edges,d=True,xy=None,alt=None):
    if isinstance(labels,str):labels=labels.split()
    if isinstance(edges,str):edges=edges.split()
    if xy is None:xy=[(i*150,0) for i in range(len(labels))]
    assert len(xy)==len(labels)
    ns=[dict(id=str(i),label=str(v),x=x,y=y) for i,(v,(x,y)) in enumerate(zip(labels,xy))]
    es=[{'from':str(a),'to':str(b),**({'label':z[0]} if z else {})} for a,b,*z in edges]
    return dict(nodes=ns,edges=es,directed=d,alt=alt or 'Vertices '+', '.join(map(str,labels))+'. '+', '.join(str(labels[int(e['from'])])+(' to ' if d else ' and ')+str(labels[int(e['to'])])+' '+e.get('label','') for e in es))
def frames(f,captions):
    steps=[]
    for i,cap in enumerate(captions.split('|')):
        if '~' in cap:
            count,cap=cap.split('~');count=int(count)
        else:count=i
        prev=steps[-1]['revealThrough'] if steps else 0
        active=list(range(prev,count))
        nodes=sorted({e[k] for e in f['edges'][prev:count] for k in ('from','to')}) or ['0']
        steps.append(dict(caption=cap,activeNodes=nodes,activeEdges=active,revealThrough=count))
    assert steps[-1]['revealThrough']==len(f['edges'])
    return dict(figure=f,animationSteps=steps)
def concept(id,nums,title,plain,rule,notation,trap,cue,labels,caps,figure=None,minutes=5,scope='unmarked'):
    f=figure or fig(labels,'01 12')
    cs[id]=dict(id=id,title=title,plainEnglish=plain,courseRule=rule,notation=[notation],watchOut=trap,
        sourceRefs=refs(nums,cue),scope=scope,estimatedMinutes=minutes,**frames(f,caps))
    if scope=='unmarked':cs[id]['cheat']=dict(text=cue,rank=len(cs))
def sheet(id,question):
    label={'T':'Tutorial Exercise','P':'Practice Work','S':'Small Group Tutorial'}[id[0]]
    stem={'T':'tutorial_exercises','P':'practice_work','S':'small_group'}[id[0]]
    matches=[f for f in files if stem in f.lower() and not (id[0]=='T' and 'small_group' in f.lower())]
    def ref(f,sol):
        return dict(sourceFile=f,slideNumbers=[],slideTitle=('Solutions · ' if sol else '')+label,question=question,
                    summaryNote=('Check the reasoning for ' if sol else 'Original task and givens for ')+question+'.')
    return label,[ref(f,False) for f in matches if f.lower().startswith(stem)]+[ref(f,True) for f in matches if 'solut' in f.lower()]
def q(id,c,prompt,opts,why,trap=None,level=1,g='',proof=False,sub=None,extra=None,nums=None,minutes=None,hint=None,shuffle=True,final=None):
    k=id[0]
    o={'W':'worked','X':'generated','E':'extension'}.get(k,'official')
    name,sr=sheet(id,sub or id[1:].split('-')[0]) if o=='official' else ('AI-Generated Extra',[])
    assert sr or o!='official',id
    cc=cs[c]
    sr+=refs(nums,cc['cheat']['text'] if 'cheat' in cc else cc['plainEnglish']) if nums else cc['sourceRefs']
    opts=list(opts)
    if shuffle:rng.shuffle(opts)
    choices=[]; accepted=[]
    for a,(label,right,reason,*drawing) in zip(string.ascii_lowercase,opts):
        choices.append(dict(id=a,label=str(label),marks=1 if right else -1,explanation=reason,**(dict(figure=drawing[0]) if drawing else {})))
        if right:accepted.append(a)
    assert 0<len(accepted)<len(choices) and len({x['label'] for x in choices})==len(opts)>=5,(id,accepted,opts)
    answer=', '.join(accepted)+' · '+(final or ' / '.join(x['label'] for x in choices if x['marks']==1))
    dur=minutes or [2,4,6][level]
    why=why.split('|')
    part=dict(id=id,origin=o,originLabel=name,scope=cc['scope'],mockEligible=o in ('generated','official') and not proof and cc['scope']=='unmarked',
        difficulty=['Warmup','Exam-Level','Tricky'][level],estimatedMinutes=dur,sourceRefs=sr,prompt=prompt,
        hints=hint.split('|') if hint else [cc['plainEnglish'],cc['courseRule'],why[0]],
        response=dict(kind='recall',choices=choices,accepted=accepted),
        solution=dict(finalAnswer=answer,why=why,trapFeedback=trap or cc['watchOut']))
    if k=='W' and not extra:extra={a:cc[a] for a in ('figure','animationSteps')}
    acts.append(dict(id='activity-'+id,role='worked' if k=='W' else 'practice',conceptIds=[c],givens=g,estimatedMinutes=dur,sourceRefs=sr,parts=[part],**(extra or {})))
def numeric(id,c,prompt,answer,wrong,why,**kw):
    opts=[(answer,True,why.split('|')[-1])]+[(v,False,t) for v,t in wrong]
    q(id,c,prompt,opts,why,**kw)
def matrix(order,rows):
    assert all(len(r)==len(order) for r in rows) and len(rows)==len(order)
    return r'$\begin{array}{c|'+'c'*len(order)+'}&'+'&'.join(order)+r'\\\hline '+r'\\'.join(k+'&'+'&'.join(str(i) for i in row) for k,row in zip(order,rows))+r'\end{array}$'
def check_drawing(f,steps):
    ids={n['id'] for n in f['nodes']}
    assert len(ids)==len(f['nodes']) and f['alt'] and all({e['from'],e['to']}<=ids for e in f['edges'])
    for s in steps:
        assert set(s['activeNodes'])<=ids and all(0<=i<s['revealThrough'] for i in s['activeEdges']) and s['revealThrough']<=len(f['edges'])
def finish(expected,oracle):
    lesson['concepts']=list(cs.values())
    lesson['sourceRefs']=[r for c in cs.values() for r in c['sourceRefs']]
    if week>='week_04':lesson['sourceRefs']=list({(r['sourceFile'],tuple(r['slideNumbers'])):r for r in lesson['sourceRefs']}.values())
    lesson['readingMinutes']=sum(x['estimatedMinutes'] for x in list(cs.values())+acts if x.get('role')!='practice')
    lesson['practiceMinutes']=sum(x['estimatedMinutes'] for x in acts if x['role']=='practice')
    lesson['estimatedMinutes']=lesson['readingMinutes']+lesson['practiceMinutes']
    if week<="week_08":
        from early_edits import revise
        revise(lesson,int(week[-2:]))
        from synthesis import extend
        extend(lesson)
    path=Path('app/src/lessons',week+'.json')
    reg=Path('app/src/modules/4ccs1fc1/module.json')
    mod=read(reg);link='../../lessons/'+path.name
    if '--write' in sys.argv:
        dump(path,lesson)
        if link not in mod['lessons']:mod['lessons'].append(link);dump(reg,mod)
    obj=read(path)
    assert obj==lesson and link in mod['lessons']
    bank=[a['parts'][0] for a in obj['activities']]
    challenges={a['parts'][0]['id'] for a in obj['activities'] if a['id'].startswith('challenge-')}
    if challenges:
        from synthesis import records
        models={pid:{label:truth for label,truth,_ in options}
                for pid,_,_,_,_,options,*_ in records(int(week[-2:]))}
        assert set(models)==challenges
    print(week,Counter(p['origin'] for p in bank),lesson['readingMinutes'],lesson['practiceMinutes'])
    assert {p['id'] for p in bank if p['origin']=='official'}==set(expected.split())
    items=[*obj['concepts'],*obj['activities'],*bank]
    assert len({x['id'] for x in items})==len(items)
    for x in [obj,*items]:
        assert x['estimatedMinutes']>0 and any(r['slideNumbers'] for r in x['sourceRefs'])
        for r in x['sourceRefs']:
            for n in r['slideNumbers']:
                assert slides[n][:2]==(r['sourceFile'],r['slideTitle']) and r['summaryNote']
                assert (n in {8,60,63,64,86,105,106,107,108,109}) <= (x==obj or x.get('scope','unmarked')=='not-exam' or 'parts' in x and x['parts'][0]['scope']=='not-exam')
        if 'figure' in x:check_drawing(x['figure'],x.get('animationSteps',[]))
    masks=0
    for a,p in zip(obj['activities'],bank):
        assert set(a['conceptIds'])<=cs.keys() and a['estimatedMinutes']==p['estimatedMinutes']
        assert len(p['hints'])==3 and len(p['solution']['why'])>=2 and p['solution']['trapFeedback']
        r=p['response'];opts=r['choices'];ids=set()
        for ch in opts:
            assert ch['id'] not in ids and ch['explanation']
            ids.add(ch['id'])
            if 'figure' in ch:check_drawing(ch['figure'],[])
            result=models[p['id']][ch['label']] if p['id'] in challenges else oracle(p['id'],a,p,ch)
            assert result in (True,False) and result==(ch['id'] in r['accepted'])==(ch['marks']==1),(p['id'],ch,result)
        good=set(r['accepted'])
        assert good<ids
        for bits in product((0,1),repeat=len(ids)):
            chosen={ch['id'] for ch,b in zip(opts,bits) if b}
            if len(good)==1 and len(chosen)>1:chosen=set()
            missed=good-chosen;wrong=chosen-good
            score=max(0,sum(ch['marks'] for ch in opts if ch['id'] in chosen))
            assert (score==len(good))==(not missed and not wrong)==(chosen==good)
            assert score==max(0,len(good)-len(missed)-len(wrong))
            masks+=1
    for group in [[p for p in bank if p['origin']!='worked'],[p for p in bank if p['origin']=='generated' and p['mockEligible']]]:
        multi=sum(len(p['response']['accepted'])>1 for p in group)
        print(multi,'multi /',len(group),masks,'masks')
        assert len(group)>=22 and .4<=multi/len(group)<=.5 and len(set(p['difficulty'] for p in group))==3
# An authored key is compared with a separate mathematical predicate in each verifier.
def offer(id,c,prompt,labels,key,reasons,why,level=1,**kw):
    if isinstance(labels,str):labels=labels.split('|')
    if isinstance(reasons,str):reasons=reasons.split('|')
    assert len(labels)==len(reasons),(id,labels,reasons)
    q(id,c,prompt,[(v,str(i) in key,r) for i,(v,r) in enumerate(zip(labels,reasons))],why,level=level,shuffle=False,**kw)
def lesson_card(id,nums,title,rule,notation,trap,cue,nodes,captions,**kw):
    concept(id,nums,title,captions.split('|')[0],rule,notation,trap,cue,nodes,captions,**kw)
def compare(x,y):
    if x==y:return f'The rule gives {y}.'
    return f'This is {abs(x-y)} too '+('large.' if x>y else 'small.')
def integer(id,c,prompt,values,why,level=1,**kw):
    v,*rest=values
    numeric(id,c,prompt,v,[(x,compare(x,v)) for x in rest],why,level=level,**kw)
def option_index(ch):return ord(ch['id'])-97
def readmatrix(label):return [''.join(s.split('&')[1:]) for s in label.split(r'\hline ')[1].split(r'\end')[0].split('\\\\')]
def previous(id,n,key,nums,cue):
    obj=next(c for c in read(f'app/src/lessons/week_{n:02}.json')['concepts'] if c['id']==key)
    obj.update(id=id,sourceRefs=refs(nums,cue),cheat=dict(text=cue,rank=len(cs)+1))
    cs[id]=obj
def arithmetic(expr):
    """Exact, allowlisted arithmetic for candidate expressions in printed notation."""
    import ast
    expr=str(expr).replace('×','*').replace('−','-').replace('^','**').replace('÷','/')
    expr=re.sub(r'(\d+)!',r'fac(\1)',expr)
    def calc(n):
        if isinstance(n,ast.Constant) and type(n.value)==int:return F(n.value)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name):
            args=[int(calc(x)) for x in n.args]
            return F({'C':comb,'P':perm,'fac':factorial}[n.func.id](*args))
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):return -calc(n.operand)
        if isinstance(n,ast.BinOp):
            a,b=calc(n.left),calc(n.right)
            return {ast.Add:lambda:a+b,ast.Sub:lambda:a-b,ast.Mult:lambda:a*b,ast.Div:lambda:a/b,ast.Pow:lambda:a**int(b)}[type(n.op)]()
        raise ValueError(expr)
    return calc(ast.parse(expr,mode='eval').body)
def calcq(id,c,prompt,answer,candidates,why,level=1,**kw):
    values=candidates.split('|')
    opts=[]
    for x in values:
        val=arithmetic(x)
        correct=val==answer
        reason=why.split('|')[-1] if correct else (kw.get('trap') or cs[c]['watchOut'])
        if not correct:reason+=f' Here the required value is {answer}.'
        opts.append((x,correct,f'{x} gives {val}. '+reason if x!=str(val) else (reason if correct else compare(val,answer)+' '+reason)))
    q(id,c,prompt,opts,why,level=level,**kw)
