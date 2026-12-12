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
                index[int(lines[-1])] = lines[0]
        slides[filename] = index
    for n in ref['slideNumbers']:
        assert slides[filename].get(n) == ref['slideTitle'], (filename,n,slides[filename].get(n),ref['slideTitle'])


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
    print(week,len(images),'images',learn,practice,dict(counts))


if __name__ == '__main__':
    for week in sys.argv[1:] or [f'week_{i:02}' for i in range(1,12)]:
        check(week)
