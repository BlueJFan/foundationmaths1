"""Check the demo against the lecture files and solve its original problems independently."""
from itertools import permutations, product
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
lesson = json.loads((ROOT / "app/src/lessons/demo.json").read_text(encoding="utf-8"))
activities = lesson["activities"]
parts = {p["id"]: p for a in activities for p in a["parts"]}
figures = {a["parts"][0]["id"]: a.get("figure") for a in activities}


def check_source(ref):
    file = ref["sourceFile"]
    week = int(Path(file).stem.split("_")[-1])
    md = ROOT / f"extracted/week_{week:02}" / Path(file).with_suffix(".md")
    text = md.read_text(encoding="utf-8")
    if "question" in ref:
        assert ref["question"] + "\n[not exam material]" in text
    for slide in ref["slideNumbers"]:
        pages = re.split(r"--- PAGE \d+ ---\s*", text)[1:]
        page, = [p.strip() for p in pages if p.strip().splitlines()[-1] == str(slide)]
        assert page.splitlines()[0] == ref["slideTitle"], (file, slide)


for item in [lesson, *lesson["concepts"], *activities, *parts.values()]:
    assert item["estimatedMinutes"] > 0
    for ref in item["sourceRefs"]:
        check_source(ref)


def answer(number):
    return parts[f"D{number:02}"]["response"]


def run(word):
    trace = [0]
    for digit in word:
        trace.append(max(0, min(2, trace[-1] + (1 if digit == "1" else -1))))
    return trace


def selections(number, valid):
    r = answer(number)
    assert [c["id"] for c in r["choices"] if valid(c["label"].strip("$"))] == r["accepted"]
    assert all((c["marks"] > 0) == (c["id"] in r["accepted"]) for c in r["choices"])


def edges(graph):
    return [e["from"] + e["to"] for e in graph["edges"]]


dfa = answer(1)["given"]
for name in ["D02", "D05", "D12", "W01"]:
    assert figures[name] == dfa
for i, row in enumerate(answer(2)["completed"]):
    for digit in "01":
        dest = max(0, min(2, i + (1 if digit == "1" else -1)))
        assert row[int(digit)] == "q" + "₀₁₂"[dest]
        assert {"from": f"q{i}", "to": f"q{dest}", "label": digit} in dfa["edges"]
assert dfa["machine"]["initial"] == "q0" and dfa["machine"]["favourable"] == ["q2"]
assert answer(1)["target"] == [f"q{i}" for i in run(answer(1)["inputWord"])]
assert run("101") == [0, 1, 0, 1] and "Reject" in parts["W01"]["solution"]["finalAnswer"]
selections(5, lambda w: run(w.replace("\\varepsilon", ""))[-1] == 2)
assert answer(12)["accepted"] == [str(sum(run(w)[-1] == 2 for w in product("01", repeat=3)))]
assert answer(4)["accepted"] == [str("".join(edges(figures["D04"])).count("a"))]
assert answer(8)["accepted"] == [str(sum([4, 3, 3, 2, 2]) // 2)]
bijections = [dict(zip("abc", p)) for p in permutations("123") if p[0] == "2"]
assert len(bijections) == 2 and dict(answer(3)["example"]) in bijections
assert answer(10)["accepted"] == [str(sum(p[0] == 0 for p in permutations(range(4))))]
assert figures["D09"] == figures["D11"]
graph = {frozenset(e) for e in edges(figures["D09"])}


def simple(word):
    nodes = word.split(",")
    route = [frozenset(pair) for pair in zip(nodes, nodes[1:])]
    return set(route) <= graph and len(set(route)) == len(route)


selections(11, simple)
route = "b,c,a,b,d"
truths = {f"Length {route.count(',')}"}
if simple(route):
    truths.add("Simple path")
if len(set(route.split(","))) == len(route.split(",")):
    truths.add("Hamiltonian path")
selections(9, truths.__contains__)
assert answer(6)["mode"] == "write" and parts["D06"]["scope"] == "not-exam"
assert len([a for a in activities if a["role"] == "practice" and a["parts"][0]["scope"] == "unmarked"]) == 10
print("Verified demo references, DFA, table, graph, paths, mappings and all 10 exam questions.")
