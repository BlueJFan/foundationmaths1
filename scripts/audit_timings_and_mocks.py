"""Read-only estimate and mock-depth inventory for the 4CCS1FC1 lessons."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "app/src/modules/4ccs1fc1"
REPORT = ROOT / "audits/TIMING_AND_MOCK_SNAPSHOT.md"
COMPLEX = re.compile(
    r"matrix|automaton|automata|state|transition|adjacency|relation|function|graph|tree|"
    r"probab|conditional|bayes|recurs|induction|truth table|subset construction|dfa|nfa|"
    r"regular expression|derive|calculate",
    re.I,
)


def json_file(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def duration_minutes(total: int, fixed: bool = False) -> int:
    if fixed:
        return 120
    if total <= 0:
        return 0
    lower = math.ceil(total * 1.10 / 5) * 5
    upper = math.floor(total * 1.15 / 5) * 5
    target = math.floor(total * 1.12 + 0.5)
    if lower <= upper:
        nearest_five = math.floor(total * 1.12 / 5 + 0.5) * 5
        return min(upper, max(lower, nearest_five))
    return max(total + 1, target)


def min_max_sum(values: list[int]) -> str:
    if not values:
        return "—"
    return f"{min(values)} / {max(values)} / {sum(values)}"


def part_index(lessons: dict[str, dict]):
    result = {}
    for lesson_id, lesson in lessons.items():
        for activity in lesson["activities"]:
            for part in activity["parts"]:
                result[f"{lesson_id}/{part['id']}"] = (lesson, activity, part)
    return result


def main() -> None:
    config = json_file(MODULE / "module.json")
    lessons = {}
    for relative in config["lessons"]:
        path = (MODULE / relative).resolve()
        lesson = json_file(path)
        lessons[lesson["id"]] = lesson
    index = part_index(lessons)
    lines = [
        "# Timing and mock-depth snapshot",
        "",
        "Generated mechanically from the registered 4CCS1FC1 lesson JSON and paper manifests. This report is read-only evidence; it does not validate answers or calibrate estimates.",
        "",
        "Weekly mock timers use the app policy: sum selected question minutes, add approximately 12% checking time, and use a five-minute mark when it stays within a 10–15% buffer. Otherwise use the nearest whole minute. Full-Module Mock Exams 1 and 2 are fixed at 120 minutes.",
        "",
        "## Per-week study timing",
        "",
        "Counts are individual concepts or question parts. Each min / max / sum triplet is in minutes; Learn combines concepts and worked-example parts.",
        "",
        "| Week | Concepts: count · min/max/sum | Worked parts: count · min/max/sum | Practice parts: count · min/max/sum | Learn | Practice | Total week |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    suspicious = []
    for week in sorted(lessons, key=lambda item: int(item.split("_")[1])):
        lesson = lessons[week]
        concepts = [int(item["estimatedMinutes"]) for item in lesson["concepts"]]
        worked = [int(part["estimatedMinutes"]) for activity in lesson["activities"] if activity["role"] == "worked" for part in activity["parts"]]
        practice = [int(part["estimatedMinutes"]) for activity in lesson["activities"] if activity["role"] == "practice" for part in activity["parts"]]
        learn_sum = sum(concepts) + sum(worked)
        practice_sum = sum(practice)
        lines.append(
            f"| {week} | {len(concepts)} · {min_max_sum(concepts)} | {len(worked)} · {min_max_sum(worked)} | {len(practice)} · {min_max_sum(practice)} | {learn_sum} min | {practice_sum} min | {learn_sum + practice_sum} min |"
        )
        for label, values in (("concepts", concepts), ("worked parts", worked), ("practice parts", practice)):
            if len(values) >= 4 and len(set(values)) == 1:
                suspicious.append(f"- **{week} {label}:** all {len(values)} estimates are {values[0]} min (uniform-estimate candidate).")
        for activity in lesson["activities"]:
            for part in activity["parts"]:
                text = " ".join((part.get("prompt", ""), activity.get("givens", ""), part.get("solution", {}).get("finalAnswer", "")))
                tags = []
                if len(part["response"].get("accepted", [])) > 1:
                    tags.append("multi-select")
                if COMPLEX.search(text):
                    tags.append("complex-topic wording")
                if part["estimatedMinutes"] <= 3 and tags:
                    suspicious.append(f"- **{week}/{part['id']}:** {part['estimatedMinutes']} min for {', '.join(tags)} (review estimate against task complexity).")

    lines.extend(["", "## Suspiciously uniform or low estimates", ""])
    lines.extend(suspicious or ["No estimates matched these mechanical heuristics."])
    lines.extend([
        "",
        "The low-estimate heuristic flags multi-select questions and stems containing common matrix, automaton, graph, proof, or probability terms at 3 minutes or less. These are review candidates only.",
        "",
        "## Per-week mock timing",
        "",
        "Summed item time is read from the exact canonical IDs in each weekly mock manifest.",
        "",
        "| Week | Questions | Summed item minutes | Configured timer |",
        "|---|---:|---:|---:|",
    ])
    for week in sorted(lessons, key=lambda item: int(item.split("_")[1])):
        manifest = json_file(MODULE / "papers" / f"{week}.json")
        minutes = [index[item][2]["estimatedMinutes"] for item in manifest["ids"] if item in index]
        unresolved = [item for item in manifest["ids"] if item not in index]
        configured = duration_minutes(sum(minutes))
        suffix = f"; unresolved IDs: {', '.join(unresolved)}" if unresolved else ""
        lines.append(f"| {week} | {len(manifest['ids'])} | {sum(minutes)} min | {configured} min{suffix} |")

    lines.extend([
        "",
        "## Full-module mock depth",
        "",
        "A question is marked multi-select when its canonical part has more than one accepted option ID. Flags identify fewer than 6 choices or fewer than 8 estimated solving minutes.",
        "",
    ])
    for paper_id in ("mock_exam_1", "mock_exam_2"):
        manifest = json_file(MODULE / "papers" / f"{paper_id}.json")
        rows = []
        total = 0
        for number, canonical_id in enumerate(manifest["ids"], 1):
            found = index.get(canonical_id)
            if not found:
                rows.append((number, canonical_id.split("/", 1)[0], canonical_id, "unresolved", 0, 0, "UNRESOLVED ID"))
                continue
            _lesson, _activity, part = found
            choices = part["response"]["choices"]
            accepted = part["response"]["accepted"]
            minutes = int(part["estimatedMinutes"])
            total += minutes
            flags = []
            if len(choices) < 6:
                flags.append(f"only {len(choices)} options (<6)")
            if minutes < 8:
                flags.append(f"only {minutes} min (<8)")
            rows.append((number, canonical_id.split("/", 1)[0], canonical_id, "multi-select" if len(accepted) > 1 else "single-answer", len(choices), minutes, "; ".join(flags) or "—"))
        lines.extend([
            f"### {manifest['title']}",
            "",
            f"Current selected-item sum: **{total} minutes** · configured timer: **120 minutes** · questions: **{len(manifest['ids'])}**.",
            "",
            "| Q# | Week | Canonical ID | Selection | Options | Minutes | Review flags |",
            "|---:|---|---|---|---:|---:|---|",
        ])
        for number, week, canonical_id, selection, option_count, minutes, flags in rows:
            lines.append(f"| {number} | {week} | `{canonical_id}` | {selection} | {option_count} | {minutes} | {flags} |")
        lines.append("")

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
