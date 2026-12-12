"""Verify full-module paper coverage, eligibility, PDFs, and the offline bundle."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import re

import pymupdf
from audit_release import check_pdf
from synthesis import PAPERS, records
from itertools import product
from study_edits import verify_masks


ROOT = Path(__file__).resolve().parents[1]
MODULE = "4ccs1fc1"
MODULE_DIR = ROOT / "app/src/modules" / MODULE
EXPORTS = ROOT / "exports" / MODULE
PUBLIC = ROOT / "app/public/downloads" / MODULE
BUNDLE_NAME = "4CCS1FC1_All_Weeks_Offline_Bundle.zip"


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def main() -> None:
    config = read(MODULE_DIR / "module.json")
    lessons = [read(MODULE_DIR / path) for path in config["lessons"]]
    lesson_ids = {lesson["id"] for lesson in lessons}
    expected_weeks = {f"week_{n:02d}" for n in range(1, 12)}
    if lesson_ids != expected_weeks:
        raise SystemExit(f"Registered lessons differ from Weeks 1-11: {sorted(lesson_ids)}")

    parts = {}
    for lesson in lessons:
        for activity in lesson["activities"]:
            for part in activity["parts"]:
                parts[f"{lesson['id']}/{part['id']}"] = (lesson, activity, part)

    fresh={}
    for n,lesson in enumerate(lessons,1):
        for pid,minutes,_,givens,prompt,options,*_ in records(n):
            identifier=f"{lesson['id']}/{pid}"
            _,a,p=parts[identifier]
            assert (a["givens"],p["prompt"],p["estimatedMinutes"])==(givens,prompt,minutes)
            truth={label:valid for label,valid,_ in options}
            choices=p["response"]["choices"]
            assert set(truth)=={c["label"] for c in choices}
            fresh[identifier]=verify_masks(p,{c["id"] for c in choices if truth[c["label"]]})
    assert len(fresh)==14
    weekly=set().union(*(read(MODULE_DIR/"papers"/f"{w}.json")["ids"] for w in expected_weeks))
    metrics={}
    chosen: dict[str, list[str]] = {}
    covered: Counter[str] = Counter()
    multi = {}
    for name, expected_seed in (("mock_exam_1", 101), ("mock_exam_2", 202)):
        manifest = read(MODULE_DIR / "papers" / f"{name}.json")
        ids = manifest["ids"]
        if manifest["seed"] != expected_seed or len(ids) != 10 or len(set(ids)) != 10:
            raise SystemExit(f"Invalid seed or question count in {name}")
        assert ids==PAPERS[expected_seed] and not weekly.intersection(ids)
        durations=[parts[k][2]["estimatedMinutes"] for k in ids]
        sizes=[len(parts[k][2]["response"]["choices"]) for k in ids]
        assert min(sizes)>=6 and min(durations)>=10 and 100<=sum(durations)<=120
        metrics[name]=dict(minutes=sum(durations),options=sizes,masks=sum(2**n for n in sizes))
        weeks = []
        multi[name] = 0
        for identifier in ids:
            if identifier not in parts:
                raise SystemExit(f"Unresolvable question: {identifier}")
            lesson, activity, part = parts[identifier]
            if (activity["role"] != "practice" or part["scope"] != "unmarked"
                    or part.get("mockEligible", True) is False):
                raise SystemExit(f"Ineligible mock question: {identifier}")
            response = part.get("response", {})
            choices = response.get("choices", [])
            accepted = response.get("accepted", [])
            if len(choices) < 5 or len(accepted) != len(set(accepted)) or not accepted:
                raise SystemExit(f"Question lacks an eligible MCQ response: {identifier}")
            assert part["origin"] in ("official","generated")
            assert all(next(c for c in lesson["concepts"] if c["id"]==k)["scope"]=="unmarked"
                       for k in activity["conceptIds"])
            assert part["solution"]["finalAnswer"] and len(part["solution"]["why"])>=2
            assert all(c["explanation"] for c in choices) and len(part["hints"])==3
            assert len({c["id"] for c in choices})==len(choices)
            for bits in product((0,1),repeat=len(choices)):
                selected={c["id"] for c,b in zip(choices,bits) if b}
                full=sum(c["marks"] for c in choices if c["id"] in accepted)
                raw=sum(c["marks"] for c,b in zip(choices,bits) if b)
                missed=set(accepted)-selected
                wrong=selected-set(accepted)
                expected=full-sum(abs(c["marks"]) for c in choices if c["id"] in missed|wrong)
                assert max(0,raw)==max(0,expected)
                assert (raw==full)==(not missed and not wrong)
            if not set(accepted)<{c["id"] for c in choices}:
                raise SystemExit(f"Invalid choice in {identifier}")
            if any(choice.get("marks", 0) > 0 for choice in choices if choice["id"] not in accepted):
                raise SystemExit(f"Positive distractor weight in {identifier}")
            if any(choice.get("marks", 0) <= 0 for choice in choices if choice["id"] in accepted):
                raise SystemExit(f"Non-positive accepted weight in {identifier}")
            if len(accepted) > 1:
                multi[name] += 1
            weeks.append(lesson["id"])
            covered[lesson["id"]] += 1
        if len(set(weeks)) != 10:
            raise SystemExit(f"{name} does not draw from ten distinct weeks: {weeks}")
        if multi[name] not in (4, 5):
            raise SystemExit(f"{name} has {multi[name]} multi-select questions")
        chosen[name] = ids

        pdf_name = f"{name}_Mock_Exam.pdf"
        exported = EXPORTS / "mocks" / pdf_name
        published = PUBLIC / "mocks" / pdf_name
        if digest(exported) != digest(published):
            raise SystemExit(f"Published paper differs from export: {name}")
        check_pdf(exported,None,None,{},durations,named=True)
        document = pymupdf.open(exported)
        page_text = [page.get_text() for page in document]
        if not all(abs(page.rect.width - 595) < 1 and abs(page.rect.height - 842) < 1 for page in document):
            raise SystemExit(f"Non-A4 page in {name}")
        text = "\n".join(page_text)
        marker = "Full Mark Scheme & Step-by-Step Why"
        if marker not in text:
            raise SystemExit(f"Missing separate mark scheme in {name}")
        questions, key = text.split(marker, 1)
        if "120 minutes" not in questions or "10 compulsory questions" not in questions or "No written proofs" not in questions:
            raise SystemExit(f"Incorrect timed cover in {name}")
        if "Final answer" in questions or "Step-by-step why" in questions or "[Not Exam Material]" in questions:
            raise SystemExit(f"Answer material or excluded scope leaked into {name}")
        if len(re.findall(r"Step-by-step why", key)) != 10:
            raise SystemExit(f"Expected ten step-by-step solutions in {name}")
        for question in range(1, 11):
            if not re.search(rf"(?m)^Q{question}(?:\s|$)", questions):
                raise SystemExit(f"Missing Q{question} from paper {name}")
            if not re.search(rf"(?m)^Q{question}(?:\s|$)", key):
                raise SystemExit(f"Missing Q{question} from mark scheme {name}")

    assert set(fresh)<=set().union(*chosen.values())
    if set(chosen["mock_exam_1"]) & set(chosen["mock_exam_2"]):
        raise SystemExit("Full-module mocks overlap")
    if set(covered) != expected_weeks or sorted(covered.values()) != [1, 1] + [2] * 9:
        raise SystemExit(f"Week distribution is not balanced: {dict(covered)}")

    weekly_names = [f"week_{n:02d}_Offline_Pack.zip" for n in range(1, 12)]
    expected_bundle = [*weekly_names, "mock_exam_1_Mock_Exam.pdf", "mock_exam_2_Mock_Exam.pdf"]
    bundle = EXPORTS / "mocks" / BUNDLE_NAME
    public_bundle = PUBLIC / "mocks" / BUNDLE_NAME
    if digest(bundle) != digest(public_bundle):
        raise SystemExit("Published full-module bundle differs from export")
    with ZipFile(bundle) as archive:
        for member in archive.namelist():
            folder=member[:7] if member.startswith('week_') else 'mocks'
            assert archive.read(member)==(EXPORTS/folder/member).read_bytes()
        if archive.namelist() != expected_bundle:
            raise SystemExit(f"Unexpected bundle contents: {archive.namelist()}")
    for week, filename in zip(sorted(expected_weeks), weekly_names):
        exported = EXPORTS / week / filename
        published = PUBLIC / week / filename
        if digest(exported) != digest(published):
            raise SystemExit(f"Weekly pack differs between export and public copy: {week}")
        with ZipFile(exported) as archive:
            names = archive.namelist()
            required = {f"{week}_Guided_Notes.pdf", f"{week}_Practice_Workbook.pdf", f"{week}_Mock_Exam.pdf"}
            if len(names) != 3 or set(names) != required:
                raise SystemExit(f"Unexpected weekly pack contents: {week}: {names}")

    print(json.dumps({
        "papers": {name: {"seed": 101 if name.endswith("1") else 202,
                          "questions": 10, "weeks": sorted({part.split('/')[0] for part in chosen[name]}),
                          "multiSelect": multi[name]} for name in chosen},
        "metrics":metrics, "newQuestions":len(fresh), "overlap": 0,
        "weekDistribution": dict(sorted(covered.items())),
        "bundleFiles": len(expected_bundle),
        "bundle": str(bundle),
    }, indent=2))


if __name__ == "__main__":
    main()
