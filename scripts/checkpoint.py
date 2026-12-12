"""Write the resume index after the corresponding content commit."""
import json,subprocess,sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
n=int(sys.argv[1])
lines=['# 4CCS1FC1 compilation checkpoints','','Week 01 was already compiled. Its workspace snapshot is listed below. Original checkpoint 0329ac9. Counts are response parts. AI counts exclude worked examples and extensions.','','| Week | Commit | Official | Fresh AI | Multi / bank |','|---|---|---:|---:|---:|']
outputs=[]
for i in range(1,n+1):
    w=f'week_{i:02}'
    h=subprocess.check_output(['git','log','-1','--format=%H','--grep=^Checkpoint: compiled and verified 4CCS1FC1 '+w+'$'],text=True).strip() if i>1 else subprocess.check_output(['git','rev-parse','45a1a82'],text=True).strip()
    assert h,w
    lesson=json.loads(Path('app/src/lessons',w+'.json').read_text(encoding='utf8'))
    parts=[p for a in lesson['activities'] if a['role']=='practice' for p in a['parts']]
    counts=Counter(p['origin'] for p in parts)
    lines.append(f"| {w} | {h} | {counts['official']} | {counts['generated']} | {sum(len(p['response']['accepted'])>1 for p in parts)} / {len(parts)} |")
    folder=Path('exports/4ccs1fc1',w)
    with ZipFile(folder/(w+'_Offline_Pack.zip')) as z:
        assert sorted(z.namelist())==sorted(f.name for f in folder.glob('*.pdf')) and len(z.namelist())==3
        assert all(z.read(k)==(folder/k).read_bytes() for k in z.namelist())
    outputs.append('### '+w)
    for f in sorted(folder.glob(w+'_*')):
        paths=[f,Path('app/public/downloads/4ccs1fc1',w,f.name),Path('exports',w,f.name)]
        assert all(p.read_bytes()==f.read_bytes() for p in paths)
        outputs.append('- '+' · '.join(f'[{p.as_posix()}]({p.as_posix()})' for p in paths))
    outputs.append('')
lines+=['','Remaining in this request — '+(', '.join(f'week_{i:02}' for i in range(n+1,9 if n>=7 else 7)) or 'none'),'Later syllabus weeks outside this request — week_'+('09' if n>=7 else '07')+' through week_11.','',f'NEXT_WEEK_TO_RUN: week_{n+1:02}','','Source coverage and discrepancies are in audits/week_NN.md for the newly compiled weeks. Week 02 corrects the sign in Tutorial 2.7 case 4. Build, lint, automated tests and Chromium checks in development and production passed at each new checkpoint. The bundle size advisory is non-fatal.','','## Verified editions','','The public copies are tracked. The exports directories are local copies. Named mock PDFs live in app/public/downloads/4ccs1fc1/mocks/ with matching manifests in app/src/modules/4ccs1fc1/papers/.','',*outputs]
Path('PROGRESS_CHECKPOINT.md').write_text('\n'.join(lines),encoding='utf8')
print('\n'.join(lines[:n+12]))
