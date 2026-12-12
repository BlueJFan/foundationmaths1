from source_audit import *
from zipfile import ZipFile
folder=Path('exports/4ccs1fc1',w)
files={f.name:f.read_bytes() for f in folder.glob('*.pdf')}
assert len(files)==3
with ZipFile(folder/(w+'_Offline_Pack.zip')) as z:
    assert len(z.namelist())==3 and all(z.read(n)==v for n,v in files.items())
for f in folder.glob(w+'_*'):
    for b in ['exports','app/public/downloads/4ccs1fc1','app/dist/downloads/4ccs1fc1'][:3 if '--dist' in sys.argv else 2]:
        assert f.read_bytes()==Path(b,w,f.name).read_bytes()
items=[]
for name in sorted(files):
    d=pdf.open(folder/name)
    t=[p.get_text() for p in d]
    assert all(abs(p.rect.width-595)<2 and abs(p.rect.height-842)<2 for p in d)
    if 'Notes' in name:
        assert 'Spaced Revision Plan' in t[0] and 'Exam Cheat Sheet' in t[-1] and not any('Exam Cheat Sheet' in v for v in t[:-1])
        indices=[0,1,len(t)-1]
    else:
        k=next(i for i,v in enumerate(t) if 'Step-by-step why' in v)
        assert not any(any(x in v for x in ['Final answer','Correct +','Incorrect -','Watch out','Option reasoning']) for v in t[:k])
        assert sum(v.count('Final answer') for v in t)==sum(v.count('Single Answer')+v.count('Select ALL that apply') for v in t[:k])-2*('Mock' in name)
        indices=[0,1,max(range(k),key=lambda i:len(t[i])),k]
        if 'Workbook' in name and len(sys.argv)>2:
            indices.extend(i for i in range(k) if any(v in t[i] for v in sys.argv[2:] if v!='--dist'))
    for i in dict.fromkeys(indices):items.append((name+' p'+str(i+1),d,i))
sheets('output',items,455,655,3,2)
