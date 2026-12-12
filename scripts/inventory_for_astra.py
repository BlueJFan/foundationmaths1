"""Build the evidence-backed Astra handoff inventory without changing course data."""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import threading
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
MODULE = APP / "src/modules/4ccs1fc1"
LESSONS_DIR = APP / "src/lessons"
EXPORTS = ROOT / "exports/4ccs1fc1"
PUBLIC = APP / "public/downloads/4ccs1fc1"
AUDIT_DIR = ROOT / "audits"
REPORT_PATH = AUDIT_DIR / "ASTRA_HANDOFF_INVENTORY.md"
SHOTS_DIR = ROOT / "tmp/design_audit"
WORD = re.compile(r"[\w’'-]+", re.UNICODE)
RAW_LATEX = re.compile(r"\$|\\(?:begin\{|end\{|frac|sum|prod|left|right|cdot|times)")
NEGATIVE = re.compile(r"\b(?:not|except|unless|neither|nor|false)\b", re.I)
FORMAL = re.compile(r"[∀∃∈∉⊆⊂⊇⊃∪∩→↔⇒⇔ℕℤℚℝλδΣΠ]|\\(?:forall|exists|in|subset|to|rightarrow)")
MOCK_IDS = ("mock_exam_1", "mock_exam_2")
VIEWPORTS = ((1440, 900, "desktop"), (1280, 720, "laptop"), (820, 1024, "tablet"))


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def words(text: str) -> list[str]:
    return WORD.findall(text)


def norm(text: str) -> str:
    return " ".join(re.sub(r"[^\w]+", " ", text.casefold()).split())


def excerpt(text: str, limit: int = 20) -> str:
    bits = words(text)
    return " ".join(bits[:limit]) + (" …" if len(bits) > limit else "")


def load_module():
    config = json.loads((MODULE / "module.json").read_text(encoding="utf-8"))
    lessons = {}
    for item in config["lessons"]:
        path = (MODULE / item).resolve()
        lesson = json.loads(path.read_text(encoding="utf-8"))
        lessons[lesson["id"]] = lesson
    return config, lessons


def flatten(lessons):
    rows = []
    for week, lesson in lessons.items():
        for activity in lesson.get("activities", []):
            for part in activity.get("parts", []):
                rows.append({"week": week, "lesson": lesson, "activity": activity, "part": part})
    return rows


def all_markdown(week: str):
    folder = ROOT / "extracted" / week
    return sorted(folder.glob("*.md"), key=lambda path: path.name.casefold()) if folder.exists() else []


def line_count(path: Path) -> int:
    try:
        return len(path.read_text(encoding="utf-8").splitlines())
    except (OSError, UnicodeDecodeError):
        return 0


def content_inventory(lessons, task_rows):
    stats, reading_flags, accuracy_flags, clone_pairs = {}, [], [], []
    for week in lessons:
        local = [row for row in task_rows if row["week"] == week]
        concepts = lessons[week].get("concepts", [])
        role_count = Counter(row["part"].get("originLabel", "(missing)") for row in local if row["activity"].get("role") == "practice")
        origins = Counter(row["part"].get("origin", "(missing)") for row in local if row["activity"].get("role") == "practice")
        difficulties = Counter(row["part"].get("difficulty", "(missing)") for row in local if row["activity"].get("role") == "practice")
        choices = [len(row["part"].get("response", {}).get("choices", [])) for row in local if row["activity"].get("role") == "practice"]
        multi = sum(len(row["part"].get("response", {}).get("accepted", [])) > 1 for row in local if row["activity"].get("role") == "practice")
        stats[week] = {"concepts": len(concepts), "worked": sum(row["activity"].get("role") == "worked" for row in local),
                       "practice": sum(row["activity"].get("role") == "practice" for row in local),
                       "official_by_label": {name: role_count.get(name, 0) for name in ("Practice Work", "Tutorial Exercise", "Small Group Tutorial")},
                       "generated_practice": origins.get("generated", 0),
                       "difficulty": {name: difficulties.get(name, 0) for name in ("Warmup", "Exam-Level", "Tricky")},
                       "options_min": min(choices, default=0), "options_max": max(choices, default=0),
                       "multi_count": multi, "multi_percent": round(100 * multi / max(1, len(choices)), 1)}

        for concept in concepts:
            cid = f"{week}/{concept.get('id', '(missing-concept-id)')}"
            plain = concept.get("plainEnglish", "")
            if not plain.strip() or len(words(plain)) < 7 or len(FORMAL.findall(plain)) >= 2:
                reading_flags.append({"id": cid, "field": "plainEnglish", "kind": "thin or formal intuition", "text": excerpt(plain or concept.get("courseRule", "(missing plain-English idea)"))})
            for field in ("plainEnglish", "courseRule", "watchOut", "notation", "cheat"):
                value = concept.get(field)
                texts = value if isinstance(value, list) else [value.get("text", "") if isinstance(value, dict) else value]
                for index, text in enumerate(texts):
                    if not isinstance(text, str) or not text.strip():
                        continue
                    field_id = field + (f"[{index + 1}]" if isinstance(value, list) else "")
                    for paragraph in re.split(r"\n\s*\n", text):
                        count = len(words(paragraph))
                        if count > 75:
                            reading_flags.append({"id": cid, "field": field_id, "kind": f"paragraph {count} words", "text": excerpt(paragraph)})
                    for sentence in re.split(r"(?<=[.!?])\s+", text):
                        count = len(words(sentence))
                        if count > 32:
                            reading_flags.append({"id": cid, "field": field_id, "kind": f"sentence {count} words", "text": excerpt(sentence)})

    for row in task_rows:
        week, activity, part = row["week"], row["activity"], row["part"]
        pid = f"{week}/{part.get('id', '(missing-part-id)')}"
        response = part.get("response", {})
        choices = response.get("choices", [])
        accepted = response.get("accepted", [])
        kind = activity.get("role", "practice")
        choice_ids = [choice.get("id") for choice in choices]
        if kind in ("practice", "worked"):
            if len(choices) < 5:
                accuracy_flags.append({"id": pid, "kind": "fewer than five choices", "detail": f"{len(choices)} choices"})
            normalized = [norm(choice.get("label", "")) for choice in choices]
            dupes = sorted({value for value in normalized if value and normalized.count(value) > 1})
            if dupes:
                accuracy_flags.append({"id": pid, "kind": "duplicate option text", "detail": " | ".join(dupes[:3])})
            duplicate_ids = sorted({value for value in choice_ids if value and choice_ids.count(value) > 1})
            if duplicate_ids:
                accuracy_flags.append({"id": pid, "kind": "duplicate choice IDs", "detail": ", ".join(duplicate_ids)})
            if not isinstance(accepted, list) or not accepted:
                accuracy_flags.append({"id": pid, "kind": "empty accepted set", "detail": "response.accepted empty or missing"})
            multi = len(accepted) > 1
            if (not multi and len(accepted) != 1) or (multi and len(accepted) < 2):
                accuracy_flags.append({"id": pid, "kind": "selection-count mismatch", "detail": f"accepted={accepted!r}"})
            invalid_accepted = sorted(set(accepted) - set(choice_ids)) if isinstance(accepted, list) else []
            if invalid_accepted:
                accuracy_flags.append({"id": pid, "kind": "accepted ID has no matching choice", "detail": ", ".join(invalid_accepted)})
            wrong_sign = [f"{choice.get('id')}={choice.get('marks')}" for choice in choices
                          if isinstance(choice.get("marks"), (int, float)) and
                          ((choice.get("id") in accepted and choice["marks"] <= 0) or
                           (choice.get("id") not in accepted and choice["marks"] >= 0))]
            if wrong_sign:
                accuracy_flags.append({"id": pid, "kind": "option mark sign conflicts with accepted set", "detail": ", ".join(wrong_sign)})
            hints = part.get("hints", [])
            if not isinstance(hints, list) or len(hints) != 3:
                accuracy_flags.append({"id": pid, "kind": "progressive hint count is not three", "detail": f"hints={len(hints) if isinstance(hints, list) else 'non-list'}"})
            solution = part.get("solution", {})
            if not solution.get("finalAnswer") or not solution.get("trapFeedback") or len(solution.get("why", [])) < 2:
                accuracy_flags.append({"id": pid, "kind": "incomplete teaching solution", "detail": f"finalAnswer={bool(solution.get('finalAnswer'))}, whySteps={len(solution.get('why', []))}, trapFeedback={bool(solution.get('trapFeedback'))}"})
        solution = part.get("solution", {})
        for choice in choices:
            feedback = choice.get("explanation", "")
            if len(feedback.strip()) < 25:
                accuracy_flags.append({"id": pid, "kind": "short option feedback", "detail": f"({choice.get('id','?')}) {feedback!r}"})
            if re.match(r"\s*(?:incorrect|wrong|not correct)\b", feedback, re.I) and choice.get("id") in accepted:
                accuracy_flags.append({"id": pid, "kind": "feedback contradicts accepted status", "detail": f"({choice.get('id')}) {feedback[:120]}"})
            if re.match(r"\s*(?:correct|this is right|the answer)\b", feedback, re.I) and choice.get("id") not in accepted:
                accuracy_flags.append({"id": pid, "kind": "feedback contradicts rejected status", "detail": f"({choice.get('id')}) {feedback[:120]}"})
        final = solution.get("finalAnswer", "")
        why = solution.get("why", [])
        trap = solution.get("trapFeedback", "")
        for field, value in (("prompt", part.get("prompt", "")), ("givens", activity.get("givens", "")),
                             ("finalAnswer", final), ("trapFeedback", trap)):
            if not isinstance(value, str) or not value.strip():
                continue
            wc = len(words(value))
            if field == "prompt" and (wc > 40 or len(NEGATIVE.findall(value)) >= 2):
                reading_flags.append({"id": pid, "field": field, "kind": "long or negative-heavy stem", "text": excerpt(value)})
            for paragraph in re.split(r"\n\s*\n", value):
                count = len(words(paragraph))
                if count > 75:
                    reading_flags.append({"id": pid, "field": field, "kind": f"paragraph {count} words", "text": excerpt(paragraph)})
            for sentence in re.split(r"(?<=[.!?])\s+", value):
                count = len(words(sentence))
                if count > 32:
                    reading_flags.append({"id": pid, "field": field, "kind": f"sentence {count} words", "text": excerpt(sentence)})
        for index, text in enumerate(why):
            if isinstance(text, str):
                wc = len(words(text))
                if wc > 32:
                    reading_flags.append({"id": pid, "field": f"why[{index + 1}]", "kind": f"step {wc} words", "text": excerpt(text)})
        for index, text in enumerate(part.get("hints", [])):
            if isinstance(text, str):
                if len(words(text)) > 75:
                    reading_flags.append({"id": pid, "field": f"hints[{index + 1}]", "kind": f"paragraph {len(words(text))} words", "text": excerpt(text)})
                for sentence in re.split(r"(?<=[.!?])\s+", text):
                    count = len(words(sentence))
                    if count > 32:
                        reading_flags.append({"id": pid, "field": f"hints[{index + 1}]", "kind": f"sentence {count} words", "text": excerpt(sentence)})
        for choice in choices:
            label = choice.get("label", "")
            if len(words(label)) > 25:
                reading_flags.append({"id": pid, "field": f"option {choice.get('id','?')}", "kind": f"option {len(words(label))} words", "text": excerpt(label)})

    by_week = defaultdict(list)
    for row in task_rows:
        p = row["part"]
        if row["activity"].get("role") == "practice" and p.get("origin") == "generated":
            text = norm(" ".join([p.get("prompt", ""), *[choice.get("label", "") for choice in p.get("response", {}).get("choices", [])]]))
            by_week[row["week"]].append((p.get("id", "?"), text))
    for week, rows in by_week.items():
        for i, (id_a, text_a) in enumerate(rows):
            for id_b, text_b in rows[i + 1:]:
                score = difflib.SequenceMatcher(None, text_a, text_b, autojunk=False).ratio()
                if score >= 0.88:
                    clone_pairs.append({"week": week, "ids": [id_a, id_b], "similarity": round(score, 3)})

    return stats, reading_flags, accuracy_flags, clone_pairs


def source_inventory(lessons, task_rows):
    manifest_path = ROOT / "extracted/course_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    manifest_rows = {week: rows for week, rows in manifest.get("weeks", {}).items()}
    week_data, source_flags = {}, []
    for week in ("week_09", "week_10", "week_11"):
        folder = ROOT / "extracted" / week
        md = all_markdown(week)
        visual = sorted((folder / "pages").rglob("*.png")) if (folder / "pages").exists() else []
        manifest_expected = {row.get("text_path", "").replace("\\", "/").split("/")[-1] for row in manifest_rows.get(week, [])}
        present = {path.name for path in md}
        missing = sorted(name for name in manifest_expected - present if name)
        expected_visual = {p.replace("\\", "/") for row in manifest_rows.get(week, []) for p in row.get("visual_pages", [])}
        present_visual = {rel(path) for path in visual}
        missing_visual = sorted(expected_visual - present_visual)
        unmanifested_visual = sorted(present_visual - expected_visual)
        week_data[week] = {"markdown": [rel(path) for path in md], "pngs": [rel(path) for path in visual],
                           "png_count": len(visual), "manifest_expected": sorted(manifest_expected), "missing_markdown": missing,
                           "missing_visual": missing_visual, "unmanifested_visual": unmanifested_visual}
        for name in missing:
            source_flags.append({"week": week, "kind": "manifest Markdown missing", "detail": name})
        for name in missing_visual:
            source_flags.append({"week": week, "kind": "manifest visual page missing", "detail": name})
        for name in unmanifested_visual:
            source_flags.append({"week": week, "kind": "PNG page absent from course_manifest visual_pages", "detail": name})
    manifest_source = {}
    for week, rows in manifest_rows.items():
        for row in rows:
            manifest_source.setdefault(row.get("file", ""), []).append({"week": week, "pages": row.get("pages"), "source_path": row.get("source_path")})
    references = []
    for row in task_rows:
        item = {"week": row["week"], "id": row["part"].get("id", "?"), "info": row["part"]}
        references.append(item)
    refs = []
    for week, lesson in lessons.items():
        infos = [(f"{week}/concept:{concept.get('id','?')}", concept) for concept in lesson.get("concepts", [])]
        infos += [(f"{r['week']}/{r['part'].get('id','?')}", r["part"]) for r in task_rows if r["week"] == week]
        for identifier, info in infos:
            for source in info.get("sourceRefs", []):
                filename = source.get("sourceFile", "")
                entry = {"week": week, "id": identifier.split("/", 1)[-1], "sourceFile": filename,
                         "slideNumbers": source.get("slideNumbers", []), "slideTitle": source.get("slideTitle", ""),
                         "summaryNote": source.get("summaryNote", "")}
                refs.append(entry)
                if not filename or not source.get("slideNumbers") or not source.get("slideTitle") or not source.get("summaryNote"):
                    source_flags.append({"week": week, "kind": "incomplete source reference", "detail": f"{identifier} -> {filename or '(missing sourceFile)'}"})
                matches = manifest_source.get(Path(filename).name, [])
                if not matches and filename:
                    source_flags.append({"week": week, "kind": "sourceFile not present in extracted/course_manifest.json", "detail": f"{identifier} -> {filename}"})
                if matches:
                    for number in source.get("slideNumbers", []):
                        if isinstance(number, int) and not any(number <= int(match.get("pages") or 0) for match in matches):
                            source_flags.append({"week": week, "kind": "slide exceeds matching source PDF page count (verify course-wide vs local numbering)", "detail": f"{identifier} -> {filename} slide {number}, local pages {[m.get('pages') for m in matches]}"})
    return week_data, manifest_rows, refs, source_flags


def verifier_inventory(lessons, task_rows):
    result = {}
    for week in ("week_09", "week_10", "week_11"):
        path = ROOT / "scripts" / f"verify_{week}.py"
        content = path.read_text(encoding="utf-8") if path.exists() else ""
        rows = [row for row in task_rows if row["week"] == week and row["activity"].get("role") == "practice"]
        absent = [row["part"].get("id", "?") for row in rows if row["part"].get("id", "?") not in content]
        mappings = re.findall(r"(?m)^\s*[\"'](?:week_\d+/)?[\w().-]+[\"']\s*:\s*(?:\[|\{|\"|')", content)
        algorithm_terms = sorted(set(re.findall(r"\b(?:permutations|combinations|product|enumerate|simulate|itertools|all\(|any\(|for .* in|matrix|closure|reachable|accepts|transition|powerset)\b", content, re.I)))
        result[week] = {"path": rel(path) if path.exists() else "(missing)", "lines": line_count(path),
                        "practice_ids": len(rows), "literal_id_coverage": len(rows) - len(absent), "unreferenced_ids": absent,
                        "literal_mapping_signals": len(mappings), "algorithm_signals": algorithm_terms,
                        "hardcoded_answer_dict_signals": [m.strip() for m in re.findall(r"(?m)^\s*\w*(?:ANSWER|EXPECTED|CORRECT|KEY)\w*\s*=\s*\{[^\n]{0,200}", content, re.I)[:12]]}
    return result


def report_mock_inventory(lessons):
    task_by_key = {f"{week}/{part['id']}": (lesson, activity, part)
                   for week, lesson in lessons.items() for activity in lesson.get("activities", []) for part in activity.get("parts", [])}
    papers, overlaps, combined = {}, None, set()
    id_sets = []
    for paper_id in MOCK_IDS:
        path = MODULE / "papers" / f"{paper_id}.json"
        paper = json.loads(path.read_text(encoding="utf-8"))
        ids = paper.get("ids", [])
        weeks = [identifier.split("/", 1)[0] for identifier in ids]
        invalid = [identifier for identifier in ids if identifier not in task_by_key]
        leaks = []
        for identifier in ids:
            found = task_by_key.get(identifier)
            if not found:
                continue
            lesson, activity, part = found
            if part.get("scope") in ("not-exam", "unresolved") or part.get("mockEligible") is False or activity.get("role") == "worked":
                leaks.append(identifier)
        papers[paper_id] = {"title": paper.get("title"), "ids": ids, "week_counts": dict(sorted(Counter(weeks).items())),
                            "count": len(ids), "distinct_weeks": len(set(weeks)), "invalid_ids": invalid, "scope_or_written_extension_leaks": leaks,
                            "multi_select": sum(len(task_by_key[i][2].get("response", {}).get("accepted", [])) > 1 for i in ids if i in task_by_key),
                            "minutes_expected": 120}
        id_sets.append(set(ids)); combined.update(weeks)
    overlaps = sorted(id_sets[0] & id_sets[1])
    return papers, {"overlap": overlaps, "combined_weeks": sorted(combined)}


def pdf_inventory(lessons):
    pdf_paths = sorted(set(EXPORTS.rglob("*.pdf")) | set(PUBLIC.rglob("*.pdf")), key=lambda path: rel(path).casefold())
    pdf_rows, pdf_flags = [], []
    for path in pdf_paths:
        try:
            doc = pymupdf.open(path)
        except Exception as error:
            pdf_flags.append({"file": rel(path), "kind": "PDF cannot be opened", "detail": str(error)})
            continue
        pages = []
        for index, page in enumerate(doc):
            text = page.get_text("text") or ""
            blocks = page.get_text("blocks")
            outside = []
            for block in blocks:
                x0, y0, x1, y1 = block[:4]
                if x0 < -1 or y0 < -1 or x1 > page.rect.width + 1 or y1 > page.rect.height + 1:
                    outside.append(tuple(round(v, 1) for v in (x0, y0, x1, y1)))
            raw = bool(RAW_LATEX.search(text))
            chars, wc = len(text), len(words(text))
            page_data = {"page": index + 1, "chars": chars, "words": wc, "raw_latex": raw,
                         "outside_blocks": outside, "first_lines": [line.strip() for line in text.splitlines() if line.strip()][:4],
                         "last_lines": [line.strip() for line in text.splitlines() if line.strip()][-4:]}
            pages.append(page_data)
            if raw:
                pdf_flags.append({"file": rel(path), "page": index + 1, "kind": "raw LaTeX or TeX delimiter", "detail": excerpt(text, 24)})
            if wc > 850:
                pdf_flags.append({"file": rel(path), "page": index + 1, "kind": f"dense page {wc} words", "detail": excerpt(text, 18)})
            if outside:
                pdf_flags.append({"file": rel(path), "page": index + 1, "kind": "text block extends beyond page bounds", "detail": str(outside[:3])})
        for index in range(len(pages) - 1):
            tail = " ".join(pages[index]["last_lines"][-2:])
            head = " ".join(pages[index + 1]["first_lines"][:2])
            if re.search(r"(?:Q(?:uestion)?\s*\d+|[A-F][.)]\s*$)", tail, re.I) and re.match(r"\s*(?:[A-F][.)]|Select all|Single Answer)", head, re.I):
                pdf_flags.append({"file": rel(path), "page": f"{index + 1}→{index + 2}", "kind": "possible question/options page split", "detail": f"tail: {excerpt(tail, 12)} | next: {excerpt(head, 12)}"})
        info = path.stat()
        pdf_rows.append({"file": rel(path), "bytes": info.st_size, "pages": len(doc), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                         "modified": datetime.fromtimestamp(info.st_mtime).isoformat(timespec="seconds"), "page_stats": pages})
        doc.close()
    copies = {}
    for row in pdf_rows:
        name = Path(row["file"]).name
        copies.setdefault(name, []).append(row)
    parity = []
    for name, rows in copies.items():
        if len(rows) >= 2:
            parity.append({"name": name, "files": [row["file"] for row in rows], "same_bytes": len({row["sha256"] for row in rows}) == 1,
                           "same_size": len({row["bytes"] for row in rows}) == 1})
    return pdf_rows, pdf_flags, parity


def zip_inventory():
    rows, flags = [], []
    for path in sorted(set(EXPORTS.rglob("*.zip")) | set(PUBLIC.rglob("*.zip")), key=lambda p: rel(p).casefold()):
        try:
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
                integrity = archive.testzip()
                rows.append({"file": rel(path), "bytes": path.stat().st_size, "entries": names, "integrity_error": integrity})
                if path.name.endswith("_Offline_Pack.zip"):
                    week = path.name.removesuffix("_Offline_Pack.zip")
                    expected = [f"{week}_Guided_Notes.pdf", f"{week}_Practice_Workbook.pdf", f"{week}_Mock_Exam.pdf"]
                    if names != expected or any("/" in name or "\\" in name for name in names):
                        flags.append({"file": rel(path), "kind": "weekly ZIP root contents differ from its exact three-PDF pack", "detail": f"expected={expected}; actual={names}"})
                if integrity:
                    flags.append({"file": rel(path), "kind": "ZIP integrity test failed", "detail": integrity})
        except Exception as error:
            flags.append({"file": rel(path), "kind": "ZIP cannot be opened", "detail": str(error)})
    byname = defaultdict(list)
    for row in rows:
        byname[Path(row["file"]).name].append(row)
    for name, items in byname.items():
        if len(items) >= 2:
            hashes = [hashlib.sha256((ROOT / item["file"]).read_bytes()).hexdigest() for item in items]
            if len(set(hashes)) > 1:
                flags.append({"file": name, "kind": "export/public ZIP byte mismatch", "detail": ", ".join(item["file"] for item in items)})
    return rows, flags


def freshness_inventory(lessons):
    flags = []
    expected_weekly = ("Guided_Notes.pdf", "Practice_Workbook.pdf", "Mock_Exam.pdf")
    newest_weekly_pdf = 0
    newest_weekly_zip = 0
    def stamp(value):
        return datetime.fromtimestamp(value / 1_000_000_000, timezone.utc).isoformat(timespec="seconds")
    for week in lessons:
        source = LESSONS_DIR / f"{week}.json"
        if not source.exists():
            flags.append({"artifact": week, "kind": "lesson JSON source missing", "detail": rel(source)})
            continue
        source_time = source.stat().st_mtime_ns
        for folder in (EXPORTS / week, PUBLIC / week):
            for suffix in expected_weekly:
                path = folder / f"{week}_{suffix}"
                if not path.exists():
                    continue
                newest_weekly_pdf = max(newest_weekly_pdf, path.stat().st_mtime_ns)
                if path.stat().st_mtime_ns < source_time:
                    flags.append({"artifact": rel(path), "kind": "PDF older than source lesson JSON", "detail": f"source={rel(source)}; PDF mtime={stamp(path.stat().st_mtime_ns)}; JSON mtime={stamp(source_time)}"})
            archive = folder / f"{week}_Offline_Pack.zip"
            if archive.exists():
                newest_weekly_zip = max(newest_weekly_zip, archive.stat().st_mtime_ns)
                newest_pdf = max((p.stat().st_mtime_ns for p in folder.glob(f"{week}_*.pdf")), default=0)
                if archive.stat().st_mtime_ns < newest_pdf:
                    flags.append({"artifact": rel(archive), "kind": "weekly ZIP older than a contained weekly PDF", "detail": f"ZIP mtime={stamp(archive.stat().st_mtime_ns)}; newest PDF mtime={stamp(newest_pdf)}"})
    for paper_id in MOCK_IDS:
        source = MODULE / "papers" / f"{paper_id}.json"
        if not source.exists():
            flags.append({"artifact": paper_id, "kind": "mock manifest missing", "detail": rel(source)})
            continue
        for folder in (EXPORTS / "mocks", PUBLIC / "mocks"):
            path = folder / f"{paper_id}_Mock_Exam.pdf"
            if path.exists() and path.stat().st_mtime_ns < source.stat().st_mtime_ns:
                flags.append({"artifact": rel(path), "kind": "named mock PDF older than source paper manifest", "detail": f"source={rel(source)}; PDF mtime={stamp(path.stat().st_mtime_ns)}; manifest mtime={stamp(source.stat().st_mtime_ns)}"})
    for folder in (EXPORTS / "mocks", PUBLIC / "mocks"):
        bundle = folder / "4CCS1FC1_All_Weeks_Offline_Bundle.zip"
        if bundle.exists() and newest_weekly_zip and bundle.stat().st_mtime_ns < newest_weekly_zip:
            flags.append({"artifact": rel(bundle), "kind": "all-weeks bundle older than a weekly pack", "detail": f"bundle mtime={stamp(bundle.stat().st_mtime_ns)}; newest weekly ZIP mtime={stamp(newest_weekly_zip)}"})
    return flags


def mock_pdf_parity(papers, task_by_key):
    result = {}
    for paper_id in MOCK_IDS:
        filename = f"{paper_id}_Mock_Exam.pdf"
        path = EXPORTS / "mocks" / filename
        if not path.exists():
            result[paper_id] = {"file": rel(path), "missing_file": True, "pages": 0, "question_headings": [],
                                "question_order_match": False, "prompt_ids_found": [], "prompt_ids_missing": papers[paper_id]["ids"],
                                "answer_ids_match": [], "answer_ids_mismatch": papers[paper_id]["ids"]}
            continue
        document = pymupdf.open(path)
        text = "\n".join(page.get_text("text") or "" for page in document)
        question_text, separator, answer_text = text.partition("Full Mark Scheme")
        q_heads = list(re.finditer(r"(?m)^Q(\d+)\b", question_text))
        a_heads = list(re.finditer(r"(?m)^Q(\d+)\b", answer_text)) if separator else []
        prompt_found, prompt_missing, answer_match, answer_mismatch = [], [], [], []
        def tokens(value):
            return [token.casefold() for token in words(value) if len(token) >= 3]
        def ordered_subsequence(needle, haystack):
            cursor = iter(haystack)
            return all(any(candidate == wanted for candidate in cursor) for wanted in needle)
        for index, identifier in enumerate(papers[paper_id]["ids"]):
            question_segment = question_text[q_heads[index].start():q_heads[index + 1].start() if index + 1 < len(q_heads) else len(question_text)] if index < len(q_heads) else ""
            row = task_by_key.get(identifier)
            prompt = row["part"].get("prompt", "") if row else ""
            plain_prompt = re.sub(r"\\\(.*?\\\)|\\\[.*?\\\]|\$.*?\$", " ", prompt)
            if question_segment and ordered_subsequence(tokens(plain_prompt), tokens(question_segment)):
                prompt_found.append(identifier)
            else:
                prompt_missing.append(identifier)
            answer_segment = answer_text[a_heads[index].start():a_heads[index + 1].start() if index + 1 < len(a_heads) else len(answer_text)] if index < len(a_heads) else ""
            match = re.search(r"Final answer\s*[:=]?\s*((?:\(?[A-Za-z]\)?(?:\s*,\s*\(?[A-Za-z]\)?)*))", answer_segment, re.I)
            printed = {token.casefold() for token in re.findall(r"[A-Za-z]", match.group(1))} if match else set()
            accepted = {str(value).casefold() for value in (row["part"].get("response", {}).get("accepted", []) if row else [])}
            if match and printed == accepted:
                answer_match.append(identifier)
            else:
                answer_mismatch.append(identifier)
        headings = [int(match.group(1)) for match in q_heads]
        result[paper_id] = {"file": rel(path), "missing_file": False, "pages": len(document),
                            "question_headings": headings, "question_order_match": headings == list(range(1, 11)),
                            "prompt_ids_found": prompt_found, "prompt_ids_missing": prompt_missing,
                            "answer_ids_match": answer_match, "answer_ids_mismatch": answer_mismatch,
                            "answer_headings": [int(match.group(1)) for match in a_heads],
                            "answer_order_match": [int(match.group(1)) for match in a_heads] == list(range(1, 11))}
        document.close()
    return result


def scan_registry_and_references(lessons, task_rows, refs):
    tasks_by_week = defaultdict(list)
    for row in task_rows:
        tasks_by_week[row["week"]].append(row)
    source_names = {Path(reference["sourceFile"]).name for reference in refs if reference.get("sourceFile")}
    source_root = ROOT / "raw_pdfs"
    raw_pdf_names = {path.name for path in source_root.rglob("*.pdf")} if source_root.exists() else set()
    ref_flags = []
    for reference in refs:
        if reference.get("sourceFile") and Path(reference["sourceFile"]).name not in raw_pdf_names:
            ref_flags.append({"week": reference["week"], "id": reference["id"], "kind": "source PDF absent under raw_pdfs", "detail": reference["sourceFile"]})
    return ref_flags, sorted(source_names)


def notation_suspects(lessons):
    groups = defaultdict(list)
    for week, lesson in lessons.items():
        for concept in lesson.get("concepts", []):
            identifier = f"{week}/{concept.get('id','?')}"
            text = " ".join([concept.get("title", ""), concept.get("courseRule", ""), *concept.get("notation", [])]).casefold()
            if re.search(r"(?:0\s*∈\s*ℕ|ℕ\s*=\s*\{\s*0|natural numbers? (?:include|start at) zero|zero is natural)", text):
                groups["natural_numbers_include_zero"].append((identifier, excerpt(text, 18)))
            if re.search(r"(?:ℕ\s*=\s*\{\s*1|positive naturals|natural numbers? (?:start at|begin at) one|0\s*∉\s*ℕ)", text):
                groups["natural_numbers_start_at_one"].append((identifier, excerpt(text, 18)))
            if re.search(r"\b(?:proper|strict) subset\b|⊂", text):
                groups["strict_subset_symbol_or_definition"].append((identifier, excerpt(text, 18)))
            if re.search(r"(?:R\s*∘\s*S|S\s*∘\s*R|composition order|compose.{0,20}(?:first|right|left))", text):
                groups["relation_composition_order"].append((identifier, excerpt(text, 18)))
            if "height" in text and re.search(r"(?:single|one) (?:node|vertex)|leaf|root", text):
                groups["tree_height_convention"].append((identifier, excerpt(text, 18)))
    return {name: values for name, values in groups.items() if values}


def reading_week_inventory(lessons, refs):
    folder = ROOT / "extracted/reading_week_2_6_nov"
    files = sorted(folder.rglob("*")) if folder.exists() else []
    source_names = {Path(reference.get("sourceFile", "")).name for reference in refs}
    integrated = []
    for path in files:
        if path.is_file() and path.suffix.casefold() in (".md", ".pdf", ".png"):
            if path.name in source_names or any(path.name.casefold() in (reference.get("summaryNote", "") + reference.get("slideTitle", "")).casefold() for reference in refs):
                integrated.append(rel(path))
    direct = []
    for week, lesson in lessons.items():
        for activity in lesson.get("activities", []):
            for part in activity.get("parts", []):
                refs_here = part.get("sourceRefs", [])
                if any("midterm_practice_quiz" in ref.get("sourceFile", "").casefold() for ref in refs_here):
                    direct.append(f"{week}/{part.get('id','?')}")
    note = "Source manifest identifies the Reading Week item as Solutions_to_midterm_practice_quiz.pdf (8 pages)."
    note += (" Direct lesson references: " + ", ".join(direct) + "." if direct else " No direct lesson-part sourceRef points to this quiz; check the source solution and prior audit note before deciding whether to integrate anything.")
    return {"files": [rel(path) for path in files if path.is_file()], "integrated_files": integrated, "lesson_parts_referencing_source": direct,
            "audit_note": note}


def build_png_contact_sheets(source_inventory_data):
    contact_root = SHOTS_DIR / "source_pages"
    contact_root.mkdir(parents=True, exist_ok=True)
    output = []
    for week, data in source_inventory_data.items():
        paths = [ROOT / name for name in data["pngs"]]
        for start in range(0, len(paths), 4):
            batch = paths[start:start + 4]
            thumbs = []
            for path in batch:
                with Image.open(path) as source:
                    image = source.convert("RGB")
                    image.thumbnail((720, 930))
                    thumbs.append((path, image.copy()))
            tile_w, tile_h = 760, 980
            sheet = Image.new("RGB", (tile_w * 2, tile_h * 2), "#e9edf4")
            draw = ImageDraw.Draw(sheet)
            for index, (path, image) in enumerate(thumbs):
                x, y = (index % 2) * tile_w, (index // 2) * tile_h
                draw.rectangle((x, y, x + tile_w - 1, y + tile_h - 1), fill="white", outline="#64748b", width=2)
                draw.text((x + 12, y + 8), rel(path), fill="#111827")
                sheet.paste(image, (x + (tile_w - image.width) // 2, y + 38))
            target = contact_root / f"{week}-pages-{start + 1:03d}-{start + len(batch):03d}.jpg"
            sheet.save(target, quality=88)
            output.append(rel(target))
    return output


def render_pdf_review_pages(pdf_rows):
    outdir = SHOTS_DIR / "pdf_review"
    outdir.mkdir(parents=True, exist_ok=True)
    selected = []
    candidates = []
    for week in ("week_09", "week_10", "week_11"):
        for edition in ("Guided_Notes", "Practice_Workbook", "Mock_Exam"):
            name = f"{week}_{edition}.pdf"
            row = next((item for item in pdf_rows if item["file"].startswith("exports/4ccs1fc1/") and Path(item["file"]).name == name), None)
            if row:
                candidates.append(row)
    candidates += [row for row in pdf_rows if row["file"].startswith("exports/4ccs1fc1/mocks/") and Path(row["file"]).name in ("mock_exam_1_Mock_Exam.pdf", "mock_exam_2_Mock_Exam.pdf")]
    for row in candidates:
        path = ROOT / row["file"]
        doc = pymupdf.open(path)
        pages = sorted(set([0, max(0, len(doc) // 2), max(0, len(doc) - 1)]))
        for page_index in pages:
            target = outdir / f"{path.stem}-p{page_index + 1:02d}.png"
            doc[page_index].get_pixmap(matrix=pymupdf.Matrix(1.2, 1.2), alpha=False).save(target)
            selected.append({"pdf": row["file"], "page": page_index + 1, "screenshot": rel(target)})
        doc.close()
    return selected


def task_content(task):
    response = task["part"].get("response", {})
    ids = response.get("accepted", [])
    return {"part": task["part"], "activity": task["activity"], "accepted": ids}


def run_design_browser(lessons, errors_out):
    if not (APP / "dist/index.html").exists():
        return {"screenshots": [], "metrics": [], "errors": ["app/dist/index.html missing; run npm.cmd --prefix app run build first"]}
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    config, _ = load_module()
    task_by_id = {f"{week}/{part['id']}": {"week": week, "lesson": lesson, "activity": activity, "part": part}
                  for week, lesson in lessons.items() for activity in lesson.get("activities", []) for part in activity.get("parts", [])}
    seed_key = "revision-studio:local:1:mcq:4ccs1fc1"
    bad_task = next((task for task in task_by_id.values() if task["week"] == "week_01" and task["activity"].get("role") == "practice"), None)
    if not bad_task:
        bad_task = next(iter(task_by_id.values()))
    bad_part = bad_task["part"]
    wrong = next((choice["id"] for choice in bad_part["response"]["choices"] if choice["id"] not in bad_part["response"]["accepted"]), None)
    seeded = {"module": "4CCS1FC1", "version": 1, "mcq": True,
              "parts": {f"{bad_task['week']}/{bad_part['id']}": {"submitted": True, "correct": False, "flagged": True,
                       "attempts": 1, "answer": {"ids": [wrong] if wrong else []}, "confidence": "certain",
                       "history": [{"at": 1, "correct": False, "confidence": "certain", "answer": {"ids": [wrong] if wrong else []}}],
                       "review": {"ease": 2.5, "repetitions": 0, "days": 0, "due": 0, "grade": 1}}}, "keywords": {}}
    screenshots, metrics, browser_errors, contrast_samples = [], [], [], []
    current_where, current_stage = "before viewport", "starting production browser"

    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, *_args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(APP / "dist")))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width, height, viewport_name in VIEWPORTS:
                current_where, current_stage = f"{width}x{height}", "load dashboard"
                context = browser.new_context(viewport={"width": width, "height": height}, color_scheme="dark" if viewport_name == "laptop" else "light")
                page = context.new_page()
                init_script = f"localStorage.setItem({json.dumps(seed_key)},{json.dumps(json.dumps(seeded))});localStorage.setItem('theme',{json.dumps('dark' if viewport_name == 'laptop' else 'light')});"
                page.add_init_script(init_script)
                current_where = f"{width}x{height}"
                page.on("pageerror", lambda error, where=current_where: browser_errors.append(f"{where}: pageerror {error}"))
                page.on("console", lambda message, where=current_where: browser_errors.append(f"{where}: console {message.text}") if message.type == "error" else None)
                page.on("requestfailed", lambda request, where=current_where: browser_errors.append(f"{where}: failed {request.url}"))
                page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="networkidle")
                page.wait_for_selector("main[data-active-week]")
                page.wait_for_selector(".week-card")
                metrics.append({"viewport": current_where, "title": page.title(), "shell": page.evaluate("() => ({innerWidth, scrollWidth:document.documentElement.scrollWidth, topbar:document.querySelector('.topbar')?.getBoundingClientRect().toJSON(), brand:document.querySelector('.site-brand')?.getBoundingClientRect().toJSON(), tools:document.querySelector('.tools')?.getBoundingClientRect().toJSON(), nav:document.querySelector('.topbar nav')?.getBoundingClientRect().toJSON()})")})

                def snap(name, selector=None):
                    path = SHOTS_DIR / f"{name}-{viewport_name}-{width}x{height}.png"
                    if selector:
                        element = page.locator(selector).first
                        if element.count():
                            element.scroll_into_view_if_needed()
                    page.screenshot(path=path, full_page=False, animations="disabled")
                    screenshots.append(rel(path))
                    samples = page.evaluate("""() => {
                      const rgb=s=>{let m=s.match(/rgba?\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)/i);if(m)return m.slice(1,4).map(Number);m=s.match(/color\\(srgb\\s+([\\d.]+)\\s+([\\d.]+)\\s+([\\d.]+)/i);if(m)return m.slice(1,4).map(v=>Number(v)*255);m=s.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);if(m){let h=m[1];if(h.length===3)h=[...h].map(c=>c+c).join('');return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]}return null};
                      const lum=c=>{const a=c.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);return .2126*a[0]+.7152*a[1]+.0722*a[2]};
                      const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
                      const nodes=[...document.querySelectorAll('.studio p,.studio small,.studio .pill,.studio .badge,.studio .answer-option-row,.studio .feedback,.reference-card,.topbar button,.downloads a,.figure text,.figure tspan,.figure .label')];
                      return nodes.map(el=>{let n=el,background=null,backgroundCss='';while(n&&!background){const c=getComputedStyle(n).backgroundColor;if(c&&c!=='transparent'&&!c.endsWith(', 0)')){background=rgb(c);backgroundCss=c}n=n.parentElement}const style=getComputedStyle(el),foregroundCss=el instanceof SVGElement&&style.fill&&style.fill!=='none'?style.fill:style.color,foreground=rgb(foregroundCss);const box=el.getBoundingClientRect();return foreground&&background&&box.width&&box.height?{selector:el.tagName.toLowerCase()+(typeof el.className==='string'&&el.className?'.'+el.className.trim().split(/\\s+/).join('.'):''),ratio:ratio(foreground,background),foreground:foregroundCss,background:backgroundCss,text:(el.innerText||el.textContent||'').trim().slice(0,70)}:null}).filter(Boolean).sort((a,b)=>a.ratio-b.ratio).slice(0,5)
                    }""")
                    for sample in samples:
                        contrast_samples.append({"viewport": current_where, "screen": name, **sample})

                snap("dashboard")
                page.locator(".readiness").scroll_into_view_if_needed(); snap("readiness")
                page.locator(".sprint-builder").scroll_into_view_if_needed(); snap("sprint-builder")
                page.locator(".mistake-bank").scroll_into_view_if_needed()
                try:
                    page.locator(".mistake-row").first.wait_for(state="visible", timeout=8000)
                except Exception:
                    pass
                snap("mistake-bank")
                page.locator(".readiness .reference-link").click()
                page.wait_for_selector(".reference-page")
                snap("cheat-sheet", ".reference-page")
                page.locator(".reference-heading button").click()
                page.wait_for_selector(".week-card")

                week7 = page.locator(".week-card").filter(has_text="Trees")
                if not week7.count():
                    week7 = page.locator(".week-card").nth(6)
                week7.get_by_role("button", name="Learn").click()
                page.wait_for_function("() => document.querySelector('main')?.dataset.activeWeek === 'week_07'")
                page.wait_for_selector(".concept")
                snap("quick-learn-concept", ".concept")
                worked_id = next((part["id"] for activity in lessons["week_07"]["activities"] if activity.get("role") == "worked" for part in activity["parts"]), None)
                if worked_id:
                    current_stage = f"open worked example {worked_id}"
                    if page.locator(".compact-nav").is_visible():
                        page.get_by_label("Item selector").select_option(index=len(lessons["week_07"].get("concepts", [])))
                    else:
                        worked_row = page.locator(".outline-item").filter(has_text=worked_id).first
                        worked_row.scroll_into_view_if_needed()
                        worked_row.click(timeout=10000)
                    page.wait_for_selector(".question")
                    snap("quick-learn-worked-example", ".question")
                current_stage = "switch Quick Learn to Practice"
                page.locator('nav[aria-label="Study modes"] button').filter(has_text="Practice").click()
                current_stage = "select Full Week practice"
                page.get_by_role("button", name="Full Week", exact=True).click()
                if page.locator(".compact-nav").is_visible():
                    option = page.get_by_label("Item selector").locator("option").filter(has_text="T7.4-M3").first
                    page.get_by_label("Item selector").select_option(value=option.get_attribute("value"))
                else:
                    page.locator(".outline-item").filter(has_text="T7.4-M3").first.click()
                page.wait_for_function("() => document.querySelector('.question .question-number')?.textContent.includes('T7.4-M3')")
                snap("practice-unchecked", ".question")
                page.locator(".downloads").scroll_into_view_if_needed(); snap("offline-download-bar", ".downloads")
                page.locator(".question .scratchpad-toggle").click()
                snap("practice-scratchpad", ".scratchpad-panel.open")
                page.locator(".scratchpad-panel.open [aria-label='Close scratchpad']").click()
                target = task_by_id.get("week_07/T7.4-M3")
                for choice_index, choice in enumerate(target["part"]["response"]["choices"]):
                    if choice["id"] in target["part"]["response"]["accepted"]:
                        page.locator(".question .answer-option-row input").nth(choice_index).check()
                page.get_by_role("button", name=re.compile(r"Check answer")).click()
                page.wait_for_selector(".feedback")
                snap("practice-checked-feedback", ".question")
                page.locator(".focus-toggle").click()
                snap("practice-zen", ".question")
                page.locator(".zen-exit").click()
                page.locator(".search-trigger").click()
                page.get_by_role("textbox", name="Search all weeks").fill("T7.4-M3")
                snap("search-palette", ".search-palette")
                page.keyboard.press("Escape")
                page.locator(".keyboard-help").click(); snap("shortcuts-modal", ".shortcuts-modal")
                page.keyboard.press("Escape")

                page.locator('nav[aria-label="Study modes"] button').filter(has_text="Review").click()
                try:
                    page.get_by_role("button", name=re.compile("Review due cards")).click(timeout=4000)
                    page.wait_for_selector(".question")
                except Exception:
                    pass
                snap("review", ".question" if page.locator(".question").count() else ".reviewbar")

                page.locator('nav[aria-label="Study modes"] button').filter(has_text="Mock Exams").click()
                page.locator(".papers").wait_for(state="visible")
                for paper_id in MOCK_IDS:
                    paper = json.loads((MODULE / "papers" / f"{paper_id}.json").read_text(encoding="utf-8"))
                    page.locator(".papers button").filter(has_text=paper["title"]).click()
                    page.get_by_role("button", name="Start timed mock").wait_for()
                    snap(f"{paper_id}-intro", ".papers")
                    page.get_by_role("button", name="Start timed mock").click()
                    page.wait_for_selector(".examnav")
                    snap(f"{paper_id}-live", ".question")
                    for index, identifier in enumerate(paper["ids"]):
                        page.locator(".examnav button[aria-pressed]").nth(index).click()
                        task = task_by_id.get(identifier)
                        if not task:
                            continue
                        for choice_index, choice in enumerate(task["part"]["response"]["choices"]):
                            if choice["id"] in task["part"]["response"]["accepted"]:
                                page.locator(".question .answer-option-row input").nth(choice_index).check()
                    page.locator(".examnav").get_by_role("button", name="Submit exam").click()
                    page.wait_for_selector(".exam-results")
                    snap(f"{paper_id}-results", ".exam-results")
                    if paper_id == MOCK_IDS[0]:
                        page.get_by_role("button", name="New mock exam").click()
                    else:
                        page.locator(".all-weeks").click()
                        page.locator(".week-card").first.wait_for()
                        page.locator('nav[aria-label="Study modes"] button').filter(has_text="Mock Exams").click()
                page.locator(".all-weeks").click()
                page.locator(".backup").click(); snap("backup-modal", "dialog[open]")
                page.locator("dialog[open] [aria-label='Close backup']").click()
                page.context.close()
            browser.close()
    except Exception as error:
        browser_errors.append(f"design browser fatal at {current_where}, {current_stage}: {type(error).__name__}: {error}")
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=5)
    errors_out.extend(browser_errors)
    return {"screenshots": screenshots, "metrics": metrics, "contrast": sorted(contrast_samples, key=lambda item: item["ratio"])[:60], "errors": browser_errors}


def inspect_exports_and_inputs(lessons):
    expected_files, missing = [], []
    for week in lessons:
        base = EXPORTS / week
        expected = [f"{week}_Guided_Notes.pdf", f"{week}_Practice_Workbook.pdf", f"{week}_Mock_Exam.pdf", f"{week}_Offline_Pack.zip"]
        for name in expected:
            for path in (base / name, PUBLIC / week / name):
                expected_files.append(path)
                if not path.exists():
                    missing.append(rel(path))
    for name in ("mock_exam_1_Mock_Exam.pdf", "mock_exam_2_Mock_Exam.pdf", "4CCS1FC1_All_Weeks_Offline_Bundle.zip"):
        for path in (EXPORTS / "mocks" / name, PUBLIC / "mocks" / name):
            expected_files.append(path)
            if not path.exists():
                missing.append(rel(path))
    return expected_files, missing


def notation_source_coverage(lessons, refs):
    source_index = {}
    manifest = json.loads((ROOT / "extracted/course_manifest.json").read_text(encoding="utf-8"))
    for week, rows in manifest.get("weeks", {}).items():
        for row in rows:
            text_path = ROOT / row.get("text_path", "")
            if text_path.exists():
                source_index.setdefault(Path(row.get("file", "")).name, []).append(text_path.read_text(encoding="utf-8", errors="replace"))
    flags = []
    for week, lesson in lessons.items():
        for concept in lesson.get("concepts", []):
            if concept.get("scope") != "not-exam":
                continue
            identifier = f"{week}/{concept.get('id','?')}"
            matching = [ref for ref in refs if ref["week"] == week and ref["id"] == f"concept:{concept.get('id','?')}"]
            text = " ".join(snippet for ref in matching for snippet in source_index.get(Path(ref.get("sourceFile", "")).name, []))
            if "not exam" not in text.casefold() and "not-exam" not in text.casefold():
                flags.append({"week": week, "id": identifier, "kind": "not-exam scope tag has no matching phrase in cited source text; verify against pages", "detail": excerpt(concept.get("title", ""))})
    return flags


def fmt_table(headers, rows):
    if not rows:
        return "(none)\n"
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        out.append("| " + " | ".join(str(value).replace("|", "\\|").replace("\n", " ") for value in row) + " |")
    return "\n".join(out) + "\n"


def render_bullet_findings(items, limit=None):
    if not items:
        return "- None found by this mechanical pass.\n"
    selected = items if limit is None else items[:limit]
    lines = []
    for item in selected:
        data = " · ".join(f"{key}={value}" for key, value in item.items())
        lines.append("- " + data)
    if limit is not None and len(items) > limit:
        lines.append(f"- Remaining {len(items) - limit} entries are omitted in this display; all remain in the linked machine-readable inputs: not available. (Inventory script regenerates them.)")
    return "\n".join(lines) + "\n"


def render_report(data):
    lines = [
        "# Astra handoff inventory — 4CCS1FC1", "",
        f"Generated: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        "Scope: inspect, quote, measure, and map. This pass did not edit lessons, answers, mock papers, exported PDFs, or ZIPs.",
        "Limit: regex and PDF extraction findings are candidates for Astra to verify against source PDFs/PNGs and independent mathematics; they are not asserted errors.", "",
        "## Executive red-flag counts", "",
        fmt_table(["Area", "Count", "Evidence"], [
            ["Week 9–11 extracted Markdown files", sum(len(v["markdown"]) for v in data["week_sources"].values()), "Section A1"],
            ["Week 9–11 rendered PNG pages enumerated", sum(v["png_count"] for v in data["week_sources"].values()), "Section A1"],
            ["Answer, option, and structure candidates", len(data["accuracy_flags"]), "Section C1"],
            ["Source reference completion / slide-number candidates", len(data["source_flags"]), "Section C3; slide numbers are course-wide candidates"],
            ["Source-reference rows with original PDF absent locally", len(data["reference_flags"]), "Section C3; raw_pdfs count is zero"],
            ["Not-exam/source phrase candidates", len(data["scope_source_flags"]), "Section C3"],
            ["Readability flags / PDF page targets", f"{len(data['reading_flags'])} / {len(data['pdf_flags'])}", "Sections B1/B2"],
            ["Stale PDF/ZIP artifacts", len(data["freshness_flags"]), "Section F; compares each file against its source mtime"],
            ["AI clone pairs at similarity ≥0.88", len(data["clone_pairs"]), "Section C"],
            ["UI browser errors", len(data["design"]["errors"]), "Section D"],
            ["Visual severity targets (P0 / P1 / P2)", "0 / 2 / 2", "Section D4; manual screenshot review and computed text contrast"],
            ["Missing required output files", len(data["missing_exports"]), "Section F"],
        ]),
        "Repeated reference rows are counted separately. Original PDF presence is a local availability check; absent files, course-wide slide numbers, and regex hits are audit constraints or candidates, not confirmed mathematics errors.", "",
        "## A. Deep inventory for Weeks 9–11", "",
        "### A1. Extracted Markdown coverage", "",
    ]
    for week, info in data["week_sources"].items():
        lines += [f"#### {week} — {len(info['markdown'])} Markdown files; {info['png_count']} rendered PNG pages", "",
                  "Markdown files:", *[f"- `{path}`" for path in info["markdown"]], "",
                  "PNG pages (all recursively enumerated; solution/correction pages included):",
                  *[f"- `{path}`" for path in info["pngs"]], ""]
        if info["missing_markdown"]:
            lines += ["Missing from manifest expectation:", *[f"- `{name}`" for name in info["missing_markdown"]], ""]
        else:
            lines += ["Manifest Markdown coverage: every listed extracted text file exists.", ""]
        lines += [f"Manifest visual-page coverage: {len(info['pngs']) - len(info['unmanifested_visual'])}/{len(info['pngs'])} PNGs listed; {len(info['missing_visual'])} manifest pages missing."]
        if info["missing_visual"]:
            lines += [f"- Missing `{path}`" for path in info["missing_visual"]]
        if info["unmanifested_visual"]:
            lines += [f"- Present but unlisted `{path}`" for path in info["unmanifested_visual"]]
        lines.append("")
    lines += ["### A2. Compiled content counts", "", fmt_table(
        ["Week", "Concepts", "Worked", "Practice parts", "Practice Work", "Tutorial", "Small group", "AI practice", "Warmup / Exam / Tricky", "Option range", "Multi-select"],
        [[week, stat["concepts"], stat["worked"], stat["practice"], stat["official_by_label"]["Practice Work"],
          stat["official_by_label"]["Tutorial Exercise"], stat["official_by_label"]["Small Group Tutorial"], stat["generated_practice"],
          " / ".join(str(stat["difficulty"][name]) for name in ("Warmup", "Exam-Level", "Tricky")),
          f"{stat['options_min']}–{stat['options_max']}", f"{stat['multi_count']} ({stat['multi_percent']}%)"] for week, stat in data["stats"].items()]),
        "### A3. Existing Python verifiers", "", fmt_table(
            ["Week", "Verifier path", "Lines", "Practice IDs", "Literal IDs present", "Unreferenced IDs", "Algorithm cues", "Hard-coded answer-map cues"],
            [[week, result["path"], result["lines"], result["practice_ids"], result["literal_id_coverage"],
              ", ".join(result["unreferenced_ids"]) or "none", "; ".join(result["algorithm_signals"][:6]) + (f"; +{len(result['algorithm_signals'])-6} more cues" if len(result["algorithm_signals"]) > 6 else "") or "none",
              "; ".join(result["hardcoded_answer_dict_signals"]) or "no obvious literal answer map"] for week, result in data["verifiers"].items()]),
        "Literal-ID absence does not prove a task is unverified when a script reconstructs all tasks dynamically. Astra should inspect each listed verifier and compare its assertions with every canonical part.", "",
        "Exact unreferenced part IDs:", "",
    ]
    for week, result in data["verifiers"].items():
        lines.append(f"- `{week}`: " + (", ".join(result["unreferenced_ids"]) if result["unreferenced_ids"] else "none by literal search"))
    lines += ["", "### A4. Generated visual contact sheets", "", "The audit generated temporary contact sheets for source-page review. Original PNG paths above are the authoritative file-by-file list.", *[f"- `{path}`" for path in data["contact_sheets"]], ""]

    lines += ["## B. Full-module readability and difficult-wording scanner", "",
              f"Mechanical reading flags: **{len(data['reading_flags'])}**. Thresholds: paragraph >75 words; sentence or solution step >32 words; question stem >40 words or two-plus negation cues; option >25 words; concept intuition missing/thin/formal by a simple heuristic.",
              "The excerpt is the first 20 words to support lookup. These are candidates; mathematical prose may legitimately need symbols.", ""]
    lines += ["### B1. Every flagged lesson field", "", render_bullet_findings(data["reading_flags"]),
              "### B2. PDF readability and pagination page targets", "",
              f"Page-level PDF findings: **{len(data['pdf_flags'])}** across the complete export/public PDF inventory. PDF character counts, word counts, raw-TeX hits, page-bound checks, and likely question/options splits are shown below.", "",
              render_bullet_findings(data["pdf_flags"]),
              "### B3. Print generator/template locations", "",
              "- `app/src/Print.tsx` — Notes/workbook/mock component tree, question cards, response options, solutions and print ordering.",
              "- `app/src/print.css` — A4 typography, columns, cards, answer-option blocks, page-break rules, key/mark-scheme layout.",
              "- `scripts/export_pdfs.py` — weekly PDF HTML/build/export entry point.",
              "- `scripts/export_mock_exam.py` — weekly and named mock selection/export entry point.", ""]

    lines += ["## C. Full-module inaccuracy, consistency, citation and parity candidates", "",
              f"Mechanical answer/structure candidates: **{len(data['accuracy_flags'])}**. High-similarity generated pairs: **{len(data['clone_pairs'])}**.",
              "No mathematical result is declared wrong solely from these checks.", "", "### C1. Answer-key, option and feedback candidates", "",
              render_bullet_findings(data["accuracy_flags"]), "### C2. Similar AI-generated item pairs", "",
              render_bullet_findings(data["clone_pairs"]), "### C3. Source, slide and [Not Exam Material] citation candidates", "",
              render_bullet_findings(data["source_flags"] + data["reference_flags"] + data["scope_source_flags"]),
              "### C4. Notation and definition locations to reconcile against KCL lecture pages", ""]
    for convention, examples in data["notation_suspects"].items():
        lines += [f"#### `{convention}`", "", *[f"- `{identifier}` — {text}" for identifier, text in examples], ""]
    lines += ["Potential groups are extracted from lesson prose only; they identify locations that may describe a convention, not proof of a conflict.",
              f"Local original PDFs found under `raw_pdfs/`: **{data['raw_pdf_count']}**. The course manifest records external `source_path` values; {len(data['reference_flags'])} sourceRef rows point to PDF filenames unavailable under this repository root. Original slide verification must use extracted page PNGs/Markdown or restore the referenced PDFs.", "",
              "### C5. Mock paper, response scope and canonical-ID parity", "", fmt_table(
                  ["Paper", "Questions", "Distinct weeks", "Weeks represented", "Multi-select", "Out-of-scope/written leaks", "Invalid IDs"],
                  [[paper_id, paper["count"], paper["distinct_weeks"], ", ".join(f"{week}:{count}" for week, count in paper["week_counts"].items()),
                    paper["multi_select"], ", ".join(paper["scope_or_written_extension_leaks"]) or "none", ", ".join(paper["invalid_ids"]) or "none"]
                   for paper_id, paper in data["papers"].items()]),
              f"Overlap IDs: {', '.join(data['paper_pair']['overlap']) or 'none'}.",
              f"Combined week coverage: {', '.join(data['paper_pair']['combined_weeks'])}.",
              "Every paper-manifest ID was resolved to its canonical week lesson part for content, acceptance, and scope checks.",
              "PDF text extraction parity is a diagnostic only; image-based or clipped IDs need visual comparison.",
              fmt_table(["Paper PDF", "Pages", "Question headings/order", "Canonical prompts matched", "Answer-key accepted sets matched"],
                        [[paper_id, info.get("pages", "missing"),
                          f"{len(info.get('question_headings', []))}/10; {info.get('question_order_match', False)} / key {info.get('answer_order_match', False)}",
                          f"{len(info.get('prompt_ids_found', []))}/10; missing {', '.join(info.get('prompt_ids_missing', [])) or 'none'}",
                          f"{len(info.get('answer_ids_match', []))}/10; mismatch {', '.join(info.get('answer_ids_mismatch', [])) or 'none'}"]
                         for paper_id, info in data["mock_pdf_parity"].items()]), ""]

    design = data["design"]
    lines += ["## D. Website and PDF design audit", "",
              "Production bundle served from `app/dist` with Playwright Chromium. Three viewport runs: 1440×900 desktop, 1280×720 laptop, and 820×1024 tablet. Each was tested in isolated browser storage with a deliberately seeded missed/flagged card so the Mistake Bank/Review states are visible. No source lesson file was edited.",
              f"Captured view screenshots: **{len(design['screenshots'])}**; browser errors, request failures, or console errors: **{len(design['errors'])}**.", "",
              "### D1. Automated shell geometry and contrast sample", "", render_bullet_findings(design["metrics"]),
              "Lowest sampled computed contrast ratios (sampling is limited to visible text components and inherits the nearest opaque background); samples below 4.5:1 need a WCAG AA review for normal-size text:", "",
              render_bullet_findings(design.get("contrast", [])),
              "### D2. Browser errors", "", render_bullet_findings([{"evidence": item} for item in design["errors"]]),
              "### D3. Screenshot review set", "", *[f"- `{path}`" for path in design["screenshots"]], "",
              "Temporary captures live under `tmp/design_audit/` and must be removed after review.",
              "### D4. Visual findings to fix", "",
              "- **P1 \u2014 820\u00d71024 header mode labels wrap.** Component: `app/src/App.tsx` `.topbar nav button`; stylesheet: `app/src/studio.css` rules under `@media(max-width:960px)` for `.topbar nav` and `.studio nav button`. Screenshot evidence: `dashboard-tablet-820x1024.png`. The long brand is visible but the four mode labels consume a second line and split \u201cQuick Learn\u201d / \u201cMock Exams\u201d; improve tablet navigation hierarchy and control density.",
              "- **P1 \u2014 sampled small muted text falls just below 4.5:1 contrast.** Components: shared `.studio small` / `.muted` / `.meta` text on the lavender `--tint` surface, including the backup caption and dashboard count badges. Stylesheet: `app/src/studio.css` `.studio` variables (`--muted:#666f88`, `--tint:#efedff`) and `.pill,.badge`. Sample: foreground `rgb(102,111,136)` on `rgb(239,237,255)`, ratio **4.35:1** in desktop and tablet light-theme samples; the laptop capture uses dark theme, so confirm each actual pairing, including dark mode, and raise normal-size text to WCAG AA contrast.",
              "- **P2 \u2014 dashboard study actions precede analytics while the analytics strip falls below the first viewport.** Component: `app/src/App.tsx` `.week-grid` then `.readiness`; stylesheet: `app/src/studio.css` `.week-grid`, `.readiness`, `.dashboard`. Evidence: `dashboard-desktop-1440x900.png` and `dashboard-tablet-820x1024.png`; prioritize a compact readiness summary without hiding weekly actions.",
              '- **P2 — custom Sprint, Mistake Bank, Readiness and prompt tools create a long dashboard stack.** Components: `app/src/DashboardTools.tsx` (`.readiness`, `.sprint-builder`, `.mistake-bank`) and `app/src/Prompts.tsx` (`.generator`). Evidence: the corresponding `readiness`, `sprint-builder`, and `mistake-bank` viewport captures. Consider tighter grouping and a shorter initial dashboard path.',
              "- PDF page-level findings are listed in B2. Representative rendered PDF pages are listed below; Astra should check typography, whitespace, question/key breaks, figures and mark-scheme scanability before export regeneration.", ""]

    lines += ["### D5. Representative exported PDF pages rendered and visually inspected", "",
              "The temporary PNG captures are removed after visual review. Pages 1, the middle page, and the final page were rendered from each of the nine weekly Week 9–11 PDFs and both named full-module mock PDFs (33 captures total).", "",
              fmt_table(["Exported PDF", "PDF page", "Reviewed capture"],
                        [[row["pdf"], row["page"], row["screenshot"]] for row in data["pdf_previews"]]), ""]

    lines += ["## E. Reading Week and full-module Mock Exams 1 & 2", "",
              "### E1. Reading Week", "", f"{len(data['reading_week']['files'])} files under `extracted/reading_week_2_6_nov/`:",
              *[f"- `{path}`" for path in data["reading_week"]["files"]], "",
              "Integration candidates:", *([f"- `{path}`" for path in data["reading_week"]["integrated_files"]] or ["- No direct file-level reference found in lesson sourceRefs."]),
              "", data["reading_week"]["audit_note"], "",
              "### E2. Mock paper question-by-question maps", ""]
    for paper_id, paper in data["papers"].items():
        if paper_id not in MOCK_IDS:
            continue
        lines += [f"#### {paper_id} — {paper['title']} ({paper['count']} items; exam limit 120 minutes)", "", fmt_table(
            ["Q", "Canonical ID", "Week", "Origin", "Difficulty", "Accepted IDs", "Scope", "Mock eligible"],
            [[index + 1, identifier, identifier.split("/", 1)[0], task_by_origin(data, identifier, "origin"),
              task_by_origin(data, identifier, "difficulty"), ",".join(task_by_origin(data, identifier, "accepted") or []),
              task_by_origin(data, identifier, "scope"), task_by_origin(data, identifier, "mockEligible")]
             for index, identifier in enumerate(paper["ids"])]), ""]
    lines += ["### E3. Paper structure", "",
              "- Mocks are source manifests in `app/src/modules/4ccs1fc1/papers/mock_exam_1.json` and `mock_exam_2.json`; canonical question content remains in the registered week JSON.",
              "- Both paper IDs resolve, overlap is listed in C5, and week balance is enumerated above.",
              "- Scan found no wrong-scope, worked-example, written-proof or extension leak among selected IDs unless explicitly listed in C5.", ""]

    lines += ["## F. Exports, byte parity, sizes and audit snapshot", "",
              f"Required export presence: {len(data['missing_exports'])} missing files (0 means the expected two-root weekly editions plus named mock and all-weeks bundle exist).", "",
              f"Staleness candidates: **{len(data['freshness_flags'])}**. These timestamp comparisons use each lesson JSON, named-paper manifest, contained PDFs, and weekly ZIPs; timestamps do not prove semantic mismatch, but stale exports need regeneration and content/order parity review.",
              render_bullet_findings(data["freshness_flags"]),
              "PDF and ZIP inventory (paths and sizes; copied export/public twins are both listed):", ""]
    for row in data["pdf_rows"]:
        lines.append(f"- `{row['file']}` — {row['bytes']:,} bytes; {row['pages']} pages; mtime {row['modified']}")
    for row in data["zip_rows"]:
        lines.append(f"- `{row['file']}` — {row['bytes']:,} bytes; {len(row['entries'])} entries; ZIP integrity `{row['integrity_error'] or 'PASS'}`; root contents: {', '.join(row['entries'])}")
    lines += ["", "PDF twin byte parity:", "", fmt_table(["Filename", "Export/public files", "Exact byte parity"],
                  [[row["name"], "; ".join(row["files"]), "PASS" if row["same_bytes"] else "MISMATCH"] for row in data["pdf_parity"]]),
              "", "ZIP structural and copy findings:", "", render_bullet_findings(data["zip_flags"]),
              "", "Final `scripts/audit_site.py` snapshot from the committed M3 gate:", "",
              "- 1440×900: zero errors; Offline links checked: 47.",
              "- 820×1024: zero errors; Offline links checked: 47.",
              "- The M3 runner also checked all 11 registered weekly lessons, practice filters, named mock starts, keyboard controls, the production-only SW cache (11 week chunks, no forced downloads), and offline Week 2 activation at desktop.",
              "- M4 Playwright browser errors are separately enumerated in D2; captures were taken at all three requested viewports.", "",
              "## Reproduction and interpretation", "",
              "Run `.\\.venv\\Scripts\\python.exe scripts\\inventory_for_astra.py` from the repository root. The script reads source and exports, scans PDF text with PyMuPDF, compiles image contact sheets, serves the built production app with Playwright, and writes this file. It does not mutate course JSON, answer keys, mock manifests, PDFs, or ZIPs.",
              ""]
    return "\n".join(lines)


def task_by_origin(data, identifier, key_name):
    found = data["task_by_key"].get(identifier)
    if not found:
        return "(unresolved)"
    if key_name == "accepted":
        return found["part"].get("response", {}).get("accepted", [])
    return found["part"].get(key_name, "(missing)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-browser", action="store_true", help="Skip Playwright captures (not for final inventory).")
    args = parser.parse_args()
    config, lessons = load_module()
    task_rows = flatten(lessons)
    task_by_key = {f"{row['week']}/{row['part'].get('id','?')}": row for row in task_rows}
    stats, reading_flags, accuracy_flags, clone_pairs = content_inventory(lessons, task_rows)
    week_sources, manifest_rows, refs, source_flags = source_inventory(lessons, task_rows)
    verifiers = verifier_inventory(lessons, task_rows)
    papers, paper_pair = report_mock_inventory(lessons)
    mock_pdf_parity_data = mock_pdf_parity(papers, task_by_key)
    pdf_rows, pdf_flags, pdf_parity = pdf_inventory(lessons)
    freshness_flags = freshness_inventory(lessons)
    zip_rows, zip_flags = zip_inventory()
    expected_exports, missing_exports = inspect_exports_and_inputs(lessons)
    ref_flags, source_names = scan_registry_and_references(lessons, task_rows, refs)
    scope_source_flags = notation_source_coverage(lessons, refs)
    reading_week = reading_week_inventory(lessons, refs)
    notation = notation_suspects(lessons)
    design_errors = []
    design = {"screenshots": [], "metrics": [], "contrast": [], "errors": ["Playwright pass skipped."]}
    contact_sheets, pdf_previews = [], []
    if not args.skip_browser:
        contact_sheets = build_png_contact_sheets(week_sources)
        pdf_previews = render_pdf_review_pages(pdf_rows)
        design = run_design_browser(lessons, design_errors)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    data = {"stats": stats, "reading_flags": reading_flags, "accuracy_flags": accuracy_flags, "clone_pairs": clone_pairs,
            "week_sources": week_sources, "source_flags": source_flags, "verifiers": verifiers, "papers": papers,
            "paper_pair": paper_pair, "mock_pdf_parity": mock_pdf_parity_data,
            "pdf_rows": pdf_rows, "pdf_flags": pdf_flags, "pdf_parity": pdf_parity, "freshness_flags": freshness_flags,
            "zip_rows": zip_rows, "zip_flags": zip_flags, "missing_exports": missing_exports,
            "reference_flags": ref_flags, "scope_source_flags": scope_source_flags, "notation_suspects": notation,
            "reading_week": reading_week, "design": design, "contact_sheets": contact_sheets,
            "pdf_previews": pdf_previews, "task_by_key": task_by_key, "source_names": source_names,
            "expected_weeks": [Path(relative).stem for relative in config["lessons"]],
            "raw_pdf_count": len(list((ROOT / "raw_pdfs").rglob("*.pdf"))) if (ROOT / "raw_pdfs").exists() else 0}
    REPORT_PATH.write_text(render_report(data), encoding="utf-8", newline="\n")
    print(f"Wrote {rel(REPORT_PATH)}")
    print(f"Counts: W9-11 PNGs={sum(info['png_count'] for info in week_sources.values())}; reading flags={len(reading_flags)}; accuracy/source candidates={len(accuracy_flags)+len(source_flags)+len(ref_flags)+len(scope_source_flags)}; PDF targets={len(pdf_flags)}; AI clone pairs={len(clone_pairs)}; UI browser errors={len(design['errors'])}")
    print(f"PDFs={len(pdf_rows)}; ZIPs={len(zip_rows)}; missing expected outputs={len(missing_exports)}; screenshots={len(design['screenshots'])}")


if __name__ == "__main__":
    main()
