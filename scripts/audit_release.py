"""Check printed slide numbers, worksheet citations, question masks and published FC1 packs."""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import pymupdf


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


sources = read("extracted/course_manifest.json")["weeks"]
module = "4ccs1fc1"
public = Path("app/public/downloads", module)
exports = Path("exports", module)
registry = Path("app/src/modules", module)
slides = {}
files = {e['file']: e for entries in sources.values() for e in entries}


def check_ref(ref):
    filename = ref['sourceFile']
    assert filename in files and ref['summaryNote'].strip() and ref['slideTitle'].strip(), ref
    if not ref['slideNumbers']:
        assert ref.get('question') and not filename.startswith('Lecture'), ref
        return
    if filename not in slides:
        entry = files[filename]
        pages = Path(entry['text_path']).read_text(encoding='utf8').split('--- PAGE ')[1:]
        index = {}
        with pymupdf.open(entry['source_path']) as doc:
            assert len(doc) == entry['pages'] == len(pages)
            for page, md in zip(doc, pages):
                lines = page.get_text().strip().splitlines()
                if not lines[-1].isdigit():
                    continue
                assert md.strip().splitlines()[-1] == lines[-1]
                # Mathematical headings are split into multiple PDF spans.
                index[int(lines[-1])] = lines
        slides[filename] = index
    for n in ref['slideNumbers']:
        def normal(t):
            return re.sub(r'[\s\x00-\x1f]', '', t.replace('ℕ','N').replace('\x00','(').replace('\x01',')').replace('∗','*').replace('Language_of','Language of'))
        lines = slides[filename][n]
        assert normal(ref['slideTitle']) in {normal(''.join(lines[:j])) for j in range(1,12)}, (filename,n,lines[:6],ref['slideTitle'])


def check_pack(week):
    path = public / week
    names = {f"{week}_{edition}.pdf" for edition in ("Guided_Notes","Practice_Workbook","Mock_Exam")}
    archive = week+"_Offline_Pack.zip"
    with ZipFile(path / archive) as z:
        assert sorted(z.namelist()) == sorted(names)
        for name in names:
            assert z.read(name) == (path/name).read_bytes()
    for name in names | {archive}:
        assert (path/name).read_bytes() == (exports/week/name).read_bytes() == (exports.parent/week/name).read_bytes()


def check(week):
    for e in sources[week]:
        assert Path(e['text_path']).is_file()
        with pymupdf.open(e['source_path']) as pdf:
            assert len(pdf) == e['pages']
    images = sorted(Path(p) for e in sources[week] for p in e['visual_pages'])
    assert images == sorted(Path('extracted',week,'pages').rglob('*.png'))
    lesson = read(Path('app/src/lessons',week+'.json'))
    counts = Counter()
    learn = sum(c['estimatedMinutes'] for c in lesson['concepts'])
    practice = 0
    ids = set()
    records = [lesson,*lesson['concepts'],*lesson['activities']]
    for a in lesson['activities']:
        assert a['estimatedMinutes'] == sum(p['estimatedMinutes'] for p in a['parts'])
        if a['role']=='worked':
            learn += a['estimatedMinutes']
        else:
            practice += a['estimatedMinutes']
        for p in a['parts']:
            records.append(p)
            assert p['id'] not in ids
            ids.add(p['id'])
            resp = p['response']
            choices = resp['choices']
            accepted = set(resp['accepted'])
            assert len({c['label'] for c in choices}) == len(choices) >= 5, p['id']
            assert len({c['id'] for c in choices}) == len(choices)
            assert accepted == {c['id'] for c in choices if c['marks']>0}
            assert all(c['marks'] and c['explanation'].strip() for c in choices)
            assert len(p['hints']) == 3 and len(p['solution']['why']) >= 2 and p['solution']['trapFeedback']
            if p['scope']!='unmarked' or p['origin'] in ('worked','extension'):
                assert not p.get('mockEligible')
            counts[p['origin']] += 1
            counts['options'] += len(choices)
    assert (learn,practice,learn+practice)==tuple(lesson[k] for k in ('readingMinutes','practiceMinutes','estimatedMinutes'))
    for record in records:
        assert record['sourceRefs']
        for ref in record['sourceRefs']:
            check_ref(ref)
            counts['refs'] += 1
    check_pack(week)
    durations = {p['id']:p['estimatedMinutes'] for a in lesson['activities'] if a['role']=='practice' for p in a['parts']}
    paper = read(registry/'papers'/(week+'.json'))
    timed = [durations[pid.split('/')[1]] for pid in paper['ids']]
    for file in (exports/week).glob('*.pdf'):
        check_pdf(file,learn,practice,durations,timed)
    print(week,len(images),'images',learn,practice,dict(counts))


def check_pdf(file, learn, practice, durations, timed, named=False):
    from math import ceil,floor
    with pymupdf.open(file) as pdf:
        assert all(abs(p.rect.width-595)<2 and abs(p.rect.height-842)<2 for p in pdf)
        pages = [p.get_text() for p in pdf]
    assert not any(re.search(r'\\(?:begin|end|frac|square|varepsilon|mathbb|cup)\b',p) for p in pages), file
    cover = " ".join(pages[0].split())
    mock = 'Mock_Exam' in file.name
    if not mock:
        for name, count in [('Learn',learn),('Practice',practice),('Total',learn+practice)]:
            assert f'{name} ~{count} min' in cover, file
    if 'Notes' in file.name:
        assert 'Spaced Revision Plan' in cover and 'Exam Cheat Sheet' in pages[-1]
        assert all('Exam Cheat Sheet' not in t for t in pages[:-1])
        return
    if mock:
        total=sum(timed)
        low,high=5*ceil(total*1.1/5),5*floor(total*1.15/5)
        timer=min(high,max(low,5*floor(total*1.12/5+.5))) if low<=high else max(total+1,floor(total*1.12+.5))
        assert f"{120 if named else timer} minutes" in cover and "10 compulsory" in cover, (file,total,timer,cover[:120])
        durations={f'Q{i}':m for i,m in enumerate(timed,1)}
    k=next(j for j,t in enumerate(pages) if 'Step-by-step why' in t)
    assert all(not re.search(r'Final answer|Option reasoning|Watch out|Wrong selection|Missed correct option',p) for p in pages[:k])
    assert sum(p.count('Final answer') for p in pages[k:])==len(durations)
    for section in [pages[:k],pages[k:]]:
        found=[]
        for page in section:
            ids=[line.split()[0] for line in page.splitlines() if line.strip() and line.split()[0] in durations]
            times=list(map(int,re.findall(r'~(\d+)\s*min',page)))
            if "Question Bank Learn" in page: times=times[3:]
            assert times==[durations[i] for i in ids],(file,ids,times,page[:240])
            found.extend(ids)
        assert sorted(found)==sorted(durations), (file,set(durations)^set(found))
        if mock:assert found==list(durations)


if __name__ == '__main__':
    for week in sys.argv[1:] or [f'week_{i:02}' for i in range(1,12)]:
        check(week)
