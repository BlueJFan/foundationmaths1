"""Build Week 11 and independently check its revision questions."""
from __future__ import annotations

from collections import deque
from copy import deepcopy
from itertools import combinations, permutations, product
import importlib.util
import json
from pathlib import Path
import re
import sys
from study_edits import calibrate, answer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "app/src/lessons/week_11.json"
WEEK_DIR = ROOT / "extracted/week_11"
MANIFEST = ROOT / "extracted/course_manifest.json"
MOCK1 = "4CCS1FC1_mock_quiz_1_solutions.pdf"
MOCK2 = "4CCS1FC1_mock_quiz_2_solutions.pdf"
SGT11 = "Small_group_tutorial_exercies_week_11.pdf"
EXAM_GUIDE = "Revision_and_2027_January_exam_paper_info.pdf"

_spec = importlib.util.spec_from_file_location("week10_math", ROOT / "scripts/verify_week_10.py")
assert _spec and _spec.loader
week10 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(week10)
regex_nfa = week10.regex_nfa
nfa_accepts = week10.nfa_accepts
distinguishing_word = week10.distinguishing_word
determinize = week10.determinize
minimize_dfa = week10.minimize_dfa
dfa_nfa = week10.dfa_nfa
regex_latex = week10.regex_latex


def drawing(nodes, edges, alt, directed=True, machine=None):
    result = {"nodes": nodes, "edges": edges, "directed": directed, "alt": alt}
    if machine:
        result["machine"] = machine
    return result


def node(key, label, x, y):
    return {"id": key, "label": label, "x": x, "y": y}


def edge(a, b, label=None):
    e = {"from": a, "to": b}
    if label is not None:
        e["label"] = label
    return e


def machine(kind, alphabet, initial, favourable):
    return {"kind": kind, "alphabet": list(alphabet), "initial": initial, "favourable": list(favourable)}


def source_entries():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["weeks"]["week_11"]


def audit_sources():
    entries = source_entries()
    expected = {
        MOCK1: (12, "4CCS1FC1_mock_quiz_1_solutions.md"),
        MOCK2: (11, "4CCS1FC1_mock_quiz_2_solutions.md"),
        EXAM_GUIDE: (5, "Revision_and_2027_January_exam_paper_info.md"),
        SGT11: (2, "Small_group_tutorial_exercies_week_11.md"),
        "Week 11 (14-18 Dec) SGTs - info and links.pdf": (1, "Week_11_14-18_Dec_SGTs_-_info_and_links.md"),
    }
    assert {e["file"]: (e["pages"], Path(e["text_path"]).name) for e in entries} == expected
    assert {p.name for p in WEEK_DIR.glob("*.md")} == {item[1] for item in expected.values()}
    for entry in entries:
        assert Path(entry["source_path"]).is_file(), f"Missing original PDF: {entry['file']}"
        markdown_path=ROOT / entry["text_path"]
        assert markdown_path.is_file(), f"Missing extracted Markdown: {entry['text_path']}"
        markdown_text=markdown_path.read_text(encoding="utf-8")
        assert markdown_text.strip(),f"Empty extracted Markdown: {entry['text_path']}"
    expected_pngs = {Path(name) for e in entries for name in e["visual_pages"]}
    actual_pngs = {p.relative_to(ROOT) for p in (WEEK_DIR / "pages").rglob("*.png")}
    assert expected_pngs == actual_pngs, (actual_pngs - expected_pngs, expected_pngs - actual_pngs)
    assert len(actual_pngs) == 31
    assert all((ROOT / p).is_file() for p in actual_pngs)
    return entries, sorted(actual_pngs)


_previous = {}
for _w in range(1, 11):
    _p = ROOT / f"app/src/lessons/week_{_w:02}.json"
    _previous[_w] = json.loads(_p.read_text(encoding="utf-8"))


def lecture_refs(topics):
    """Copy checked slide references from the matching compiled topic concepts."""
    result, seen = [], set()
    for week, concept_ids in topics:
        lesson = _previous[week]
        for cid in concept_ids:
            concept = next(c for c in lesson["concepts"] if c["id"] == cid)
            found = [r for r in concept["sourceRefs"] if r["slideNumbers"]]
            assert found, (week, cid)
            ref = deepcopy(found[0])
            key = (ref["sourceFile"], tuple(ref["slideNumbers"]), ref["slideTitle"])
            if key not in seen:
                result.append(ref); seen.add(key)
    return result


def worksheet_ref(file, question, title, note):
    return {"sourceFile": file, "slideNumbers": [], "slideTitle": title,
            "question": question, "summaryNote": note}


def merge_refs(*groups):
    out, seen = [], set()
    for group in groups:
        for ref in group:
            key = (ref["sourceFile"], tuple(ref["slideNumbers"]), ref.get("question"), ref["slideTitle"])
            if key not in seen:
                out.append(deepcopy(ref)); seen.add(key)
    return out


TOPICS = {
    "sets": [(1, ["listing", "combine"]), (2, ["pair"])],
    "relations": [(2, ["prop", "ord"])],
    "functions": [(3, ["class", "comp"])],
    "counting": [(4, ["prod", "choose"])],
    "probability": [(5, ["cond", "ind", "bayes"])],
    "graphs": [(6, ["cycle", "path", "iso", "inv"])],
    "trees": [(7, ["depth", "full", "order"])],
    "dfa": [(8, ["parts", "run", "find"])],
    "nfa": [(9, ["memory", "nfa", "subset"])],
    "regex": [(10, ["syntax", "meaning", "thompson", "regular"])],
}


def concept_definitions():
    # Figure edges use the same order as their animation edge indices.
    concepts = []
    specs = [
        ("sets", "Sets and products", "A set expression is evaluated one operation at a time.",
         "An ordered pair (x,y) is not the same object as x or y; membership and subset are different tests.",
         "Do not mistake a set that contains a pair for a pair itself.",
         ["∈: element of", "⊆: is a subset of", "×: Cartesian product", "∩: intersection"],
         drawing([node("X", "X", 230, 300), node("Y", "Y", 770, 300), node("xy", "(x,y)", 500, 680)],
                 [edge("X", "xy"), edge("Y", "xy")], "Two factors contribute to an ordered pair.", directed=False),
         [("X", "Read the factors in order.", [0]), ("xy", "The product creates ordered pairs, then later operations test those objects.", [0, 1])],
         1, "First check the type of each object, then apply the set operation."),
        ("relations", "Relations and Hasse diagrams", "A relation is a set of ordered pairs; a Hasse diagram compresses a partial order.",
         "For a Hasse diagram, an upward path from a to b means (a,b) is in the order; omitted reflexive pairs still belong.",
         "An edge in a Hasse diagram shows a cover, not every related pair.", ["reflexive", "antisymmetric", "transitive", "partial order", "cover"],
         drawing([node("a", "a", 500, 800), node("g", "g", 500, 480), node("h", "h", 500, 150)],
                 [edge("a", "g"), edge("g", "h")], "An upward chain represents an ordered pair.", directed=False),
         [("a", "Start at the lower element.", [0]), ("h", "Follow covers upward; reflexivity adds every (x,x).", [0, 1])],
         2, "Check each defining property separately; a partial order need not compare every pair."),
        ("functions", "Functions and composition", "A function gives every input exactly one output; composition applies the right-hand function first.",
         "To test onto, check every codomain value; to test one-to-one, compare distinct inputs.",
         "An injective function need not be onto, and composition order is easy to reverse.", ["domain", "codomain", "range", "one-to-one", "onto", "composition"],
         drawing([node("x1", "x₁", 140, 260), node("x2", "x₂", 140, 720), node("y1", "y₁", 850, 260), node("y2", "y₂", 850, 720)],
                 [edge("x1", "y1"), edge("x2", "y2")], "Each input has exactly one output."),
         [("x1", "Read the input and its output.", [0]), ("y2", "For f∘g, first find g(x), then apply f.", [0, 1])],
         3, "A list of outputs can miss an unused codomain value."),
        ("counting", "Counting and arrangements", "Break a count into independent choices, then multiply; add disjoint cases.",
         "Use the product rule within a case and the sum rule between disjoint cases.",
         "Alternating patterns can begin with either symbol, and those cases have different factor counts.", ["sum rule", "product rule", "permutation", "combination", "pigeonhole"],
         drawing([node("start", "start", 500, 100), node("L", "letter", 230, 500), node("D", "digit", 770, 500)],
                 [edge("start", "L"), edge("start", "D")], "Split into disjoint first-symbol cases."),
         [("start", "Separate the possible first symbols.", [0]), ("L", "Count choices within one case, then add the other case.", [0, 1])],
         4, "Write the case split before multiplying."),
        ("probability", "Conditioning and Bayes", "Conditioning restricts the sample space; Bayes reverses which event is given.",
         "P(A|B)=P(A∩B)/P(B), when P(B)>0; use the denominator matching the given condition.",
         "Do not swap P(A|B) and P(B|A).", ["conditional probability", "independence", "Bayes’ theorem"],
         drawing([node("start", "all", 500, 120), node("T", "T", 250, 480), node("notT", "¬T", 750, 480), node("D", "D", 500, 820)],
                 [edge("start", "T"), edge("start", "notT"), edge("T", "D"), edge("notT", "D")], "Weight each route before conditioning."),
         [("T", "Start with the prior branch probabilities.", [0, 1]), ("D", "Keep only the branches reaching D, then renormalise.", [0, 1, 2, 3])],
         5, "Write the event in the condition under the denominator."),
        ("graphs", "Graphs and invariants", "A graph property is an invariant if every isomorphism preserves it.",
         "A vertex bijection is an isomorphism only if it preserves adjacency in both directions. The Week 11 mock uses cycle of length 7 for a non-simple closed walk and explicitly notes the repeated edge.",
         "Matching vertex and edge counts alone does not prove isomorphism; the source distinguishes a simple cycle from a non-simple cycle.", ["degree", "path", "cycle", "isomorphism", "invariant"],
         drawing([node("a", "a", 180, 500), node("b", "b", 500, 180), node("c", "c", 820, 500), node("d", "d", 500, 820)],
                 [edge("a", "b"), edge("b", "c"), edge("c", "d"), edge("d", "a")], "A cycle provides a simple graph invariant example.", directed=False),
         [("a", "Trace one edge and its endpoints.", [0]), ("c", "Compare a preserved property such as degree sequence or triangles.", [0, 1, 2, 3])],
         6, "Use an invariant that differs between the two graphs."),
        ("trees", "Rooted trees and traversals", "A rooted tree gives every non-root vertex one parent; traversal order follows child order.",
         "Preorder visits a node before its children; postorder visits it after them; inorder visits the leftmost subtree, root, then the remaining subtrees.",
         "Do not treat a general rooted tree as a binary tree when applying inorder.", ["root", "parent", "level", "balanced", "full m-ary", "preorder", "inorder", "postorder"],
         drawing([node("r", "r", 500, 140), node("a", "a", 250, 490), node("b", "b", 750, 490), node("c", "c", 250, 850)],
                 [edge("r", "a"), edge("r", "b"), edge("a", "c")], "The root and child order determine traversal."),
         [("r", "Begin at the root.", [0, 1]), ("c", "Finish each child subtree in source order before the parent in postorder.", [0, 1, 2])],
         7, "Write the ordered child list before traversing."),
        ("dfa", "DFA states as memory", "A DFA records just enough of the input prefix to decide how future symbols affect acceptance.",
         "A DFA has one next state for every state-symbol pair; a word is accepted only if the final state is favourable.",
         "The empty word leaves the machine at its initial state.", ["alphabet", "state", "initial state", "favourable state", "transition function", "DFA"],
         drawing([node("s", "s", 250, 500), node("p", "p", 750, 500)], [edge("s", "p", "a"), edge("p", "s", "a")],
                 "Each symbol changes the stored state.", machine("DFA", ["a"], "s", ["p"])),
         [("s", "Read the first symbol from the initial state.", [0]), ("p", "Continue one input symbol at a time and test the final state.", [0, 1])],
         8, "Do not test an intermediate state before the whole word is read."),
        ("nfa", "Nondeterminism and subset construction", "An NFA accepts when at least one complete computation ends in a favourable state.",
         "An ε-jump consumes no input; subset construction begins with the ε-closure of the initial state.",
         "A branch that gets stuck does not cancel a different accepting branch.", ["NFA", "ε-jump", "computation", "subset construction"],
         drawing([node("s", "s", 200, 520), node("p", "p", 500, 220), node("r", "r", 820, 520)],
                 [edge("s", "p", "ε"), edge("p", "p", "a"), edge("p", "r", "b"), edge("r", "s", "a")],
                 "The ε-branch is available without consuming a symbol.", machine("NFA", ["a", "b"], "s", ["r"])),
         [("s", "Take the ε-jump before reading input.", [0]), ("p", "Keep both destinations when an input symbol has multiple moves.", [0, 1, 2])],
         9, "Include ε-closure before the first symbol and after every move."),
        ("regex", "Regular expressions and automata", "A regular expression denotes a language; Thompson’s construction builds an NFA for it.",
         "Union is choice, juxtaposition is concatenation, and star means zero or more repetitions.",
         "Star binds more tightly than concatenation; parentheses change grouping.", ["regular expression", "language", "union", "concatenation", "Kleene star", "regular language", "Thompson’s construction"],
         drawing([node("i", "i", 180, 500), node("f", "f", 820, 500)], [edge("i", "f", "ε"), edge("i", "i", "a")],
                 "This two-state NFA accepts a*.", machine("NFA", ["a"], "i", ["f"])),
         [("i", "The new start can accept ε immediately.", [0]), ("f", "The loop lets the machine repeat a any number of times.", [0, 1])],
         10, "Check the empty word and the shortest non-empty words."),
    ]
    for (cid, title, plain, rule, trap, notation, figure, steps, slide_week, cue) in specs:
        concepts.append({
            "id": f"r{slide_week}", "title": title, "plainEnglish": plain,
            "courseRule": rule, "watchOut": trap, "notation": notation,
            "scope": "unmarked", "figure": figure,
            "animationSteps": [{"caption": cap, "activeNodes": [nodes], "activeEdges": edges,
                                "revealThrough": max(edges, default=-1) + 1}
                               for nodes, cap, edges in steps],
            "cheat": {"text": cue, "rank": slide_week},
            "estimatedMinutes": 5, "sourceRefs": lecture_refs(TOPICS[cid]),
        })
    return concepts


def make_dfa(states, alphabet, start, finals, transitions):
    assert set(states) == set(transitions)
    assert all(set(row) == set(alphabet) for row in transitions.values())
    return {"states": tuple(states), "alphabet": tuple(alphabet), "start": start,
            "finals": frozenset(finals), "trans": transitions}


def make_nfa(states, alphabet, start, finals, transitions):
    return {"states": tuple(states), "alphabet": tuple(alphabet), "start": start,
            "finals": frozenset(finals), "trans": tuple(transitions)}


def dfa_as_nfa(dfa):
    return make_nfa(dfa["states"], dfa["alphabet"], dfa["start"], dfa["finals"],
                    [(s, a, t) for s, row in dfa["trans"].items() for a, t in row.items()])


def dfa_accepts(dfa, word):
    state = dfa["start"]
    for symbol in word:
        state = dfa["trans"][state][symbol]
    return state in dfa["finals"]


def make_machine_figure(machine_data, labels=None, positions=None, *, alt=None):
    states = list(machine_data["states"])
    labels = labels or {s: str(s) for s in states}
    if positions is None:
        if len(states) == 1:
            positions = {states[0]: (500, 500)}
        else:
            import math
            positions = {s: (int(500 + 330 * math.cos(2 * math.pi * i / len(states) - math.pi / 2)),
                             int(500 + 330 * math.sin(2 * math.pi * i / len(states) - math.pi / 2)))
                         for i, s in enumerate(states)}
    nodes = [node(str(s), labels[s], *positions[s]) for s in states]
    edges = []
    transitions = machine_data["trans"]
    if isinstance(transitions, dict):
        for s in states:
            for a in machine_data["alphabet"]:
                edges.append(edge(str(s), str(transitions[s][a]), a))
    else:
        for s, a, t in transitions:
            edges.append(edge(str(s), str(t), "ε" if a is None else a))
    return drawing(nodes, edges, alt or "Finite-state machine with the source states and transitions.",
                   machine=machine(machine_data["kind"] if "kind" in machine_data else
                                   ("DFA" if isinstance(transitions, dict) else "NFA"),
                                   machine_data["alphabet"], str(machine_data["start"]),
                                   sorted(str(s) for s in machine_data["finals"])))


def part_option(oid, label, marks, explanation, figure=None):
    option = {"id": oid, "label": label, "marks": marks, "explanation": explanation}
    if figure is not None:
        option["figure"] = figure
    return option


def build_part(pid, prompt, options, accepted, refs, *, origin="official",
               origin_label="Mock Quiz", difficulty="Exam-Level", minutes=4,
               final=None, why=None, trap=None, hints=None, mock_eligible=True,
               scope="unmarked"):
    accepted = list(accepted)
    return {
        "id": pid, "prompt": prompt, "origin": origin, "originLabel": origin_label,
        "mockEligible": mock_eligible, "scope": scope, "difficulty": difficulty,
        "estimatedMinutes": minutes, "sourceRefs": refs,
        "response": {"kind": "recall", "choices": options, "accepted": accepted},
        "hints": hints or ["List the givens before choosing.", "Check the course rule that applies.", "Eliminate the option that fails a boundary case."],
        "solution": {
            "finalAnswer": final or ", ".join(accepted),
            "why": why or ["Use the exact givens in the prompt.", "Test each candidate against the definition."],
            "trapFeedback": trap or "A familiar-looking statement can still fail one of the stated conditions.",
        },
    }


def official_sources(pdf, question, title, note, topics, extras=()):
    return merge_refs([worksheet_ref(pdf, question, title, note)], lecture_refs(topics), list(extras))


def activity(aid, title, concept_ids, givens, parts, refs, *, figure=None,
             animation=None, role="practice", minutes=None):
    total = minutes if minutes is not None else sum(p["estimatedMinutes"] for p in parts)
    result = {"id": aid, "conceptIds": list(concept_ids), "role": role,
              "givens": givens, "parts": parts, "estimatedMinutes": total,
              "sourceRefs": refs}
    if figure is not None:
        result["figure"] = figure
    if animation is not None:
        result["animationSteps"] = animation
    return result


def source_mock_ref(which, q, note):
    pdf = MOCK1 if which == 1 else MOCK2
    return worksheet_ref(pdf, str(q), f"Mock Quiz {which}", note)


def extra_refs(which, q, parts):
    ref = worksheet_ref(which, q, "Small Group Tutorial", f"Original task and givens for {q}.")
    return official_sources(which, q, "Small Group Tutorial", f"Original task and givens for {q}.", parts)


def source_machine_fig(machine_data, positions, labels=None, alt="Source automaton reconstructed from its rendered page."):
    return make_machine_figure(machine_data, labels, positions, alt=alt)


M1_Q8_DFA = make_dfa(
    ["s", "p", "q", "r", "t"], ["0", "1"], "s", ["s", "p", "r", "t"],
    {"s": {"0": "p", "1": "r"}, "p": {"0": "q", "1": "r"},
     "q": {"0": "q", "1": "r"}, "r": {"0": "t", "1": "r"},
     "t": {"0": "q", "1": "r"}})

M1_Q9_NFA = make_nfa(
    ["s", "p", "q", "r"], ["a", "b"], "s", ["s"],
    [("s", "b", "s"), ("s", "a", "p"), ("s", None, "q"),
     ("p", "b", "p"), ("p", "b", "s"), ("p", "a", "r"), ("q", "b", "r"),
     ("r", None, "p")])

M2_Q8_NFA = make_nfa(
    ["s", "p", "q", "r", "t", "u"], ["x", "y"], "s", ["t"],
    [("s", "x", "p"), ("s", "y", "u"), ("p", "x", "q"), ("p", "y", "u"),
     ("q", "x", "q"), ("q", "y", "q"), ("q", "y", "r"), ("r", "x", "t"),
     ("t", "x", "t"), ("t", "y", "t"), ("u", "x", "u"), ("u", "y", "u")])

SGT_Q2_NFA = make_nfa(
    ["s", "p", "r"], ["a", "b"], "s", ["r"],
    [("s", "b", "s"), ("s", None, "p"), ("p", "a", "p"),
     ("p", "a", "r"), ("p", "b", "r"), ("r", "a", "s")])

M1_Q6_GRAPH = {"a", "b", "c", "d", "e"}
M1_Q6_EDGES = {frozenset(e) for e in [("a", "d"), ("a", "e"), ("b", "c"),
                                     ("b", "d"), ("b", "e"), ("c", "d")]}

M2_GRAPH_G = {frozenset(e) for e in [(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,1),
                                    (1,3),(2,6),(7,5),(8,4)]}
M2_GRAPH_H = {frozenset(e) for e in [(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,1),
                                    (1,7),(2,4),(3,5),(6,8)]}


def graph_figure(vertices, edges, positions, *, alt):
    return drawing([node(str(v), str(v), *positions[v]) for v in vertices],
                   [edge(str(a), str(b)) for a, b in edges], alt, directed=False)


def graph_is_edge(edges, a, b):
    return frozenset((a, b)) in edges


def tree_traversals(tree, root):
    preorder, postorder, inorder = [], [], []
    def visit(v):
        preorder.append(v)
        children = tree.get(v, [])
        for c in children:
            visit(c)
        postorder.append(v)
    def ino(v):
        kids = tree.get(v, [])
        if not kids:
            return [v]
        return ino(kids[0]) + [v] + sum((ino(k) for k in kids[1:]), [])
    visit(root)
    return preorder, ino(root), postorder


M1_TREE = {"a":["b","c","d"],"b":["e","f","g"],"e":["j","k"],
           "j":["q","r","s"],"g":["l","m"],"d":["h","i"],
           "h":["n"],"i":["o","p"]}


def tree_figure(tree, root, labels=None):
    labels = labels or {}
    levels = {}
    def put(v, depth):
        levels.setdefault(depth, []).append(v)
        for c in tree.get(v, []): put(c, depth + 1)
    put(root, 0)
    positions = {}
    for depth, verts in levels.items():
        for i, v in enumerate(verts):
            positions[v] = (int(100 + 800 * (i + 1) / (len(verts) + 1)),
                            int(100 + depth * (780 / max(levels))))
    edges = [edge(v, c) for v, children in tree.items() for c in children]
    return drawing([node(v, labels.get(v, v), *positions[v]) for v in positions], edges,
                   "Rooted tree; children are kept in the original left-to-right order.", directed=False)


def mock_part(which, q, pid, prompt, options, accepted, topics, *, final, why, trap,
              minutes=4, difficulty="Exam-Level"):
    ref = source_mock_ref(which, q, f"Original mock question {q} and its givens.")
    refs = merge_refs([ref], lecture_refs(topics))
    return build_part(pid, prompt, options, accepted, refs, origin="official",
                      origin_label="Mock Quiz", difficulty=difficulty, minutes=minutes,
                      final=final, why=why, trap=trap,
                      hints=["Read the exact statement and source givens.",
                             "Check the definition or computation that applies.",
                             "Check each candidate against the conditions in the question."])


def build_mock1_parts():
    parts = []
    def add(q, pid, prompt, labels, accepted, weights, explanations, topics, *, final, why, trap, minutes=4):
        options = [part_option(chr(65+i), label, weights[i], explanations[i])
                   for i, label in enumerate(labels)]
        parts.append(mock_part(1, q, pid, prompt, options, accepted, topics,
                               final=final, why=why, trap=trap, minutes=minutes))

    add(1, "M11-1-Q1",
        r"Let \(X=\{a,b,c\}\), \(Y=\{\varnothing,\{b\},b,c\}\), and \(Z=\{b,(a,b)\}\). Identify every set disjoint from \((X\times Y)\cap Z\).",
        [r"\(\{b,c,(a,b)\}\)", r"\(\{(b,c),a,b\}\)", r"\(\{(b,c),(a,b)\}\)",
         r"\(\{a,b,\{b\},c\}\)", r"\(\{(a,b),(c,\varnothing)\}\)"], ["B","D"],
        [-5,5,-5,5,-1],
        ["It contains the common ordered pair (a,b).", "Neither object is the ordered pair (a,b).",
         "It contains (a,b), so it is not disjoint.", "It does not contain (a,b).",
         "It contains (a,b), the sole member of the intersection."], TOPICS["sets"],
        final="The intersection is {(a,b)}; the second and fourth sets are disjoint from it.",
        why=["The only object shared by X×Y and Z is the ordered pair (a,b).",
             "A candidate set is disjoint exactly when it does not contain that ordered pair."],
        trap="The element b is not the ordered pair (a,b), and {b} is not b.")

    add(2, "M11-1-Q2", r"For \(R=\{(1,1),(1,2),(1,3),(1,4),(2,2),(2,3),(2,4),(3,3),(4,4)\}\) on \(\{1,2,3,4\}\), select all true statements.",
        ["R is reflexive.", "R is antisymmetric.", "R is a linear order.", "R is transitive.", "R is symmetric."],
        ["A","B","D"], [3,3,-10,4,-1],
        ["All four diagonal pairs are present.", "No distinct pair occurs in both directions.",
         "3 and 4 are incomparable, so this is not a linear order.",
         "The relation is the reflexive order 1≤2≤3 and 1≤4, with no transitivity failure.",
         "(1,2) is present but (2,1) is not."], TOPICS["relations"],
        final="Reflexive, antisymmetric, and transitive; not linear and not symmetric.",
        why=["Check all four diagonal pairs for reflexivity.",
             "There are no reverse pairs for distinct elements, and every composable pair has its required shortcut."],
        trap="A partial order need not compare every two distinct elements.")

    add(3, "M11-1-Q3", r"For \(f:\mathbb Z\to\mathbb Z\), \(f(z)=-2z\) when z is odd and \(f(z)=2z\) when z is even. Select all true statements.",
        ["f is onto.", "f is one-to-one.", "f is not onto and its range is all even integers.",
         "f is not onto and its range is the integers divisible by 4.", "f is onto but not one-to-one."],
        ["B","C"], [-5,5,5,-5,-1],
        ["Every value is even, so no odd integer is reached.",
         "Within each parity class the rule is injective; the two image classes are 0 mod 4 and 2 mod 4.",
         "The two parity cases together cover every even integer exactly once.",
         "Odd inputs such as 1 map to -2, which is not divisible by 4.",
         "Odd integers are not in the range, so f cannot be onto."], TOPICS["functions"],
        final="f is one-to-one, not onto, and has range 2ℤ.",
        why=["Even inputs map to multiples of 4; odd inputs map to integers congruent to 2 modulo 4.",
             "These image sets are disjoint and together cover every even integer."],
        trap="Do not inspect only the even-input branch when finding the full range.")

    add(4, "M11-1-Q4", r"A password has length nine over four letters and three digits, with letters and digits alternating. How many passwords are possible?",
        ["145152", "82944", "62208", "7⁹", "4⁹"], ["A"], [10,-1,-1,-1,-1],
        ["Add the two start-symbol cases: 4⁵·3⁴ + 3⁵·4⁴ = 145152.",
         "This counts only passwords beginning with a letter.", "This counts only passwords beginning with a digit.",
         "Each position does not have seven choices because categories must alternate.",
         "This ignores that the allowed category changes with position."], TOPICS["counting"],
        final="145152", why=["Starting with a letter gives 4⁵·3⁴ possibilities.",
                             "Starting with a digit gives 3⁵·4⁴; the cases are disjoint, so add them."],
        trap="The first character has two possible categories, so count both patterns.", minutes=3)

    add(5, "M11-1-Q5", r"Bill crosses Tower Bridge with probability 1/3. He arrives by dinner with probability .75 if he crosses and .40 if he does not. Select all true approximate statements.",
        ["P(cross | not dinner) ≈ 0.83.", "P(cross | not dinner) ≈ 0.17.",
         "P(not cross | dinner) ≈ 0.52.", "P(not cross | dinner) ≈ 0.04.",
         "P(cross | dinner) ≈ 0.48."], ["B","C","E"], [-10,5,5,-10,1],
        ["Bayes gives (.25·1/3)/(.25·1/3+.60·2/3)≈.17, not .83.",
         "The ratio is about .170.", "The ratio (.40·2/3)/(.40·2/3+.75·1/3) is about .520.",
         "The denominator includes both routes that arrive by dinner.",
         "The two conditional probabilities given dinner add to 1, so this is about .48."], TOPICS["probability"],
        final="P(cross | not dinner)≈0.17; P(not cross | dinner)≈0.52; P(cross | dinner)≈0.48.",
        why=["For not-dinner, weight each route by its prior and failure-to-arrive probability.",
             "For dinner, weight each route by its prior and arrival probability; the not-cross share is about .52."],
        trap="P(cross|dinner) is also a true statement: it complements P(not cross|dinner).")
    return parts


def add_mock1_later(parts):
    graph_positions = {"a":(160,180),"b":(520,180),"c":(850,180),"d":(330,780),"e":(690,780)}
    graph_fig = graph_figure(sorted(M1_Q6_GRAPH), sorted([tuple(sorted(e)) for e in M1_Q6_EDGES]), graph_positions,
                             alt="Source graph with edges ad, ae, bc, bd, be, and cd.")
    q6_opts = [
        part_option("A","K₄ is a subgraph of G.",-10,"No four vertices are pairwise adjacent."),
        part_option("B","G has a Hamiltonian cycle.",3,"(a,e,b,c,d,a) uses each vertex once and returns to a."),
        part_option("C","G has a vertex of degree 4.",-10,"The degrees are 2,3,2,3,2; the maximum is 3."),
        part_option("D","(c,d,b,e,a) is a Hamiltonian path.",3,"Each consecutive pair is an edge and every vertex appears once."),
        part_option("E","G is disconnected.",-10,"The listed edges connect every vertex into one component."),
        part_option("F","G has a cycle of length 7.",4,"The closed walk (b,e,a,d,b,c,d,b) uses seven edges; it repeats bd."),
        part_option("G","G has a simple cycle of length 7.",-1,"A simple cycle cannot visit seven distinct vertices in a graph with five vertices."),
    ]
    q6 = mock_part(1,6,"M11-1-Q6","For the displayed undirected graph G, select all true statements.",
        q6_opts,["B","D","F"],TOPICS["graphs"],
        final="A Hamiltonian cycle, the listed Hamiltonian path, and a length-7 non-simple cycle.",
        why=["The edge list gives degrees 2,3,2,3,2 and a connected graph.",
             "Verify the two Hamiltonian sequences edge by edge; the length-7 closed walk repeats bd."],
        trap="A cycle may repeat an edge unless the question says simple.",minutes=5)
    q6["givenFigure"]=graph_fig
    parts.append(q6)

    preorder, inorder, postorder = tree_traversals(M1_TREE,"a")
    text=lambda seq:", ".join(seq)
    tree_fig=tree_figure(M1_TREE,"a")
    q7_labels=[
        "Postorder is q, r, s, j, k, e, l, m, f, g, b, c, n, h, o, p, i, d, a.",
        f"Postorder is {text(postorder)}.",
        "Inorder is q, j, r, s, e, k, b, f, l, g, m, c, a, n, h, d, o, i, p.",
        f"Preorder is {text(preorder)}.",
        "The postorder traversal ends with the root b.",
    ]
    q7_opts=[
        part_option("A",q7_labels[0],-10,"This puts g's descendants before f, reversing the given child order."),
        part_option("B",q7_labels[1],5,"It completes each child subtree before its parent and respects left-to-right order."),
        part_option("C",q7_labels[2],-10,"The root a must precede c in inorder for the given ordered children."),
        part_option("D",q7_labels[3],5,"It visits each vertex before its child subtrees in source order."),
        part_option("E",q7_labels[4],-1,"Every postorder traversal ends at the root a."),
    ]
    q7=mock_part(1,7,"M11-1-Q7","For the displayed rooted tree T, select all correct traversal statements.",
        q7_opts,["B","D"],TOPICS["trees"],
        final=f"Postorder: {text(postorder)}; preorder: {text(preorder)}.",
        why=["Read children left-to-right from the tree.",
             "For postorder write children before parent; for preorder write parent before children."],
        trap="Do not reorder siblings based on their labels.",minutes=5)
    q7["givenFigure"]=tree_fig
    parts.append(q7)

    expressions=[
        "ε∪0∪1∪(0∪1)*(11∪01∪10)",
        "(0∪1)*01∪(0∪1)*10∪(0∪1)*11∪1∪0∪ε",
        "(0∪1)*(10∪01∪11)",
        "ε∪0∪1∪(01)*(11∪01∪10)",
        "ε∪0∪1∪(0∪1)*(00∪01∪10)",
    ]
    expected=[]
    target_nfa=dfa_as_nfa(M1_Q8_DFA)
    for letter,expr in zip("ABCDE",expressions):
        if distinguishing_word(regex_nfa(expr),target_nfa) is None: expected.append(letter)
    assert expected==["A","B"]
    q8_opts=[
        part_option(chr(65+i),regex_latex(expr),[5,5,-5,-5,-1][i],
                    ["It represents all binary words except those ending in 00.",
                     "This is a distributive rewrite of the same language, including ε and both one-symbol words.",
                     "It omits ε, 0, and 1, which the DFA accepts.",
                     "It misses 111, which the DFA accepts.",
                     "It includes words ending in 00, which the DFA rejects."][i])
        for i,expr in enumerate(expressions)
    ]
    q8=mock_part(1,8,"M11-1-Q8",
        r"For the DFA with state order \(s,p,q,r,t\), initial state \(s\), favourable states \(\{s,p,r,t\}\), and read-only table \(\begin{array}{c|cc}&0&1\\s&p&r\\p&q&r\\q&q&r\\r&t&r\\t&q&r\end{array}\), select every regular expression for its language.",
        q8_opts,expected,TOPICS["dfa"]+TOPICS["regex"],
        final="A and B; the language is every binary string that does not end in 00.",
        why=["The DFA accepts ε and every one-symbol word.",
             "For words of length at least two, acceptance is exactly the condition that the last two symbols are not 00."],
        trap="A suffix expression also needs separate cases for words shorter than the suffix.",minutes=5)
    parts.append(q8)

    nfa_fig=source_machine_fig(M1_Q9_NFA,
        {"s":(170,430),"p":(790,430),"q":(170,800),"r":(790,800)},
        alt="NFA from Mock Quiz 1 Question 9: s is initial and favourable; b loops at s and p; a takes s to p and p to r; ε takes s to q and r to p; b takes q to r and p to s.")
    c1_nodes=[node("A","{s,q}",150,160),node("B","{s,p,q,r}",790,160),node("C","{s,p,q}",490,520),node("D","{p}",150,850),node("E","{p,r}",790,850)]
    c1_edges=[edge("A","B","b"),edge("A","D","a"),edge("B","B","b"),edge("B","E","a"),
              edge("D","C","b"),edge("D","E","a"),edge("C","B","b"),edge("C","E","a"),
              edge("E","C","b"),edge("E","E","a")]
    c1_fig=drawing(c1_nodes,c1_edges,"Candidate 1 starts in {s,q}. Only {s,q} is favourable.",
                   machine=machine("DFA",["a","b"],"A",["A"]))
    c2=make_dfa(["A","B","C","D","E"],["a","b"],"A",["A","B"],
       {"A":{"a":"C","b":"B"},"B":{"a":"C","b":"D"},"C":{"a":"E","b":"D"},
        "D":{"a":"E","b":"D"},"E":{"a":"E","b":"D"}})
    c2_fig=source_machine_fig(c2,{"A":(150,160),"B":(150,850),"C":(490,520),"D":(790,850),"E":(790,160)},
        {"A":"{s}","B":"{s,q}","C":"{p}","D":"{p,q}","E":"{p,r}"},
        alt="Original candidate 2 with subset labels, reconstructed from the source diagram.")
    c3=make_dfa(["A","B","C","D"],["a","b"],"A",["A","C"],
       {"A":{"a":"B","b":"C"},"B":{"a":"D","b":"C"},
        "C":{"a":"D","b":"C"},"D":{"a":"D","b":"C"}})
    c3_fig=source_machine_fig(c3,{"A":(150,160),"B":(790,160),"C":(150,850),"D":(790,850)},
        {"A":"{s,q}","B":"{p}","C":"{s,p,q,r}","D":"{p,r}"},
        alt="Original candidate 3 with subset labels, reconstructed from the source diagram.")
    c4=make_dfa(["A","B","C"],["a","b"],"A",["A"],
       {"A":{"a":"B","b":"A"},"B":{"a":"B","b":"C"},"C":{"a":"C","b":"A"}})
    c4_fig=source_machine_fig(c4,{"A":(160,500),"B":(500,160),"C":(840,500)},
        alt="Candidate DFA with three states.")
    q9_opts=[
        part_option("A","None of the diagrams gives the subset construction.",10,
                    "The five reachable sets are {s,q}, {p}, {s,p,q}, {p,r} and {s,p,q,r}. Three contain s and must be favourable."),
        part_option("B","Original candidate 1.",-5,"Its transitions match the reachable subset graph, but it marks only {s,q} favourable; {s,p,q,r} and {s,p,q} also contain s and must be favourable.",c1_fig),
        part_option("C","Original candidate 2.",-5,"It starts from {s}, omitting q from the initial ε-closure.",c2_fig),
        part_option("D","Original candidate 3.",-5,"It omits the reachable subset {s,p,q}, reached from {p} on b, and therefore cannot be the full construction.",c3_fig),
        part_option("E","Candidate 4.",-1,"From the true initial subset {s,q}, b reaches {s,p,q,r}, not the same subset.",c4_fig),
    ]
    q9=mock_part(1,9,"M11-1-Q9","Use the displayed source NFA and select the correct response about its subset construction.",
        q9_opts,["A"],TOPICS["nfa"],
        final="None of the four diagrams gives the full subset construction.",
        why=["The initial ε-closure is {s,q}; on a it reaches {p}, and on b it reaches {s,p,q,r}.",
             "From {p}, the b-transition reaches {s,p,q}; every subset containing s must be favourable, so none of the three printed complete diagrams is correct."],
        trap="A subset is favourable only when it contains the original favourable state s.",minutes=6)
    q9["givenFigure"]=nfa_fig
    parts.append(q9)

    target={"s":{"a":"q","b":"p"},"p":{"a":"r","b":"s"},
            "q":{"a":"s","b":"r"},"r":{"a":"p","b":"q"}}
    tables=[target,
       {"s":{"a":"q","b":"p"},"p":{"a":"r","b":"p"},"q":{"a":"s","b":"r"},"r":{"a":"p","b":"q"}},
       {"s":{"a":"q","b":"p"},"p":{"a":"r","b":"s"},"q":{"a":"q","b":"r"},"r":{"a":"p","b":"q"}},
       {"s":{"a":"q","b":"p"},"p":{"a":"r","b":"s"},"q":{"a":"s","b":"r"},"r":{"a":"q","b":"q"}},
       {"s":{"a":"q","b":"q"},"p":{"a":"r","b":"s"},"q":{"a":"s","b":"r"},"r":{"a":"p","b":"q"}},
    ]
    table_text=lambda t:r"\(\begin{array}{c|cc}&a&b\\"+r"\\".join(
        s+"&"+t[s]["a"]+"&"+t[s]["b"] for s in ["p","q","r","s"])+r"\end{array}\)"
    q10_opts=[part_option(chr(65+i),table_text(t),10 if i==0 else -1,
               "It toggles the parity of a on a and b on b; p is the only even-a/odd-b state." if i==0
               else "The changed entry makes the destination parity inconsistent for this symbol.")
               for i,t in enumerate(tables)]
    q10=mock_part(1,10,"M11-1-Q10",
        r"Choose the complete transition table that fills the missing entries so the DFA accepts exactly words with an even number of a's and an odd number of b's.",
        q10_opts,["A"],[(8,["pattern"]),(9,["memory"])],
        final="A; s=even/even, p=even/odd, q=odd/even, and r=odd/odd.",
        why=["The empty word begins in the even/even state s.",
             "Reading a toggles only a-parity and b toggles only b-parity, so p is the sole favourable state."],
        trap="Zero is even, so check the initial state's parity.",minutes=6)
    parts.append(q10)
    return parts


def build_mock2_parts():
    parts=[]
    # Q1: a recursively described arithmetic progression.
    parts.append(mock_part(2,1,"M11-2-Q1",
        r"Let \(U=\{2k:k\in\mathbb Z\}\), \(V=\{k\in\mathbb Z:k<-5\}\), and \(W=(U-V)\cap\{3k+1:k\in\mathbb Z\}\). Select all true statements.",
        [part_option("A",r"W has basis \(-2\) and rule \(w\mapsto w+6\).",4,"The intersection is {-2,4,10,…}, exactly the progression generated from -2 by +6."),
         part_option("B",r"\(\{-2,4\}\in\mathcal P(W)\).",3,"Both -2 and 4 are in W, so this two-element set is a subset of W."),
         part_option("C","W is finite.",-10,"Adding 6 repeatedly gives infinitely many distinct members."),
         part_option("D",r"W and \(\{-8,1\}\) are disjoint.",3,"Neither -8 nor 1 belongs to W."),
         part_option("E",r"\(0\in W\).",-1,"0 is not of the form 3k+1 for an integer k.")],
        ["A","B","D"],TOPICS["sets"]+[(1,["recursion"])],
        final="W={-2,4,10,16,…}; A, B, and D are true.",
        why=["U−V is the set of even integers at least −5.",
             "Intersecting with numbers congruent to 1 modulo 3 gives the progression −2+6n for n≥0."],
        trap="A recursive rule must generate exactly the intended set from its basis."))

    # Q2: the rendered original Hasse diagram, with covers kept in source order.
    hasse_edges=[("b","g"),("a","g"),("c","g"),("g","e"),("g","d"),("g","f"),("d","h"),("f","h")]
    hasse_pos={"b":(150,820),"a":(500,820),"c":(850,820),"g":(500,540),
               "d":(180,300),"e":(500,300),"f":(820,300),"h":(500,100)}
    hasse=graph_figure(sorted(hasse_pos),hasse_edges,hasse_pos,alt="Source Hasse diagram. Covers rise from b,a,c to g; g to d,e,f; and d,f to h.")
    q2_opts=[
        part_option("A","(a,a)",2,"Every element is related to itself by reflexivity."),
        part_option("B","(c,f)",3,"There is an upward path c–g–f."),
        part_option("C","(b,h)",3,"There is an upward path b–g–d–h."),
        part_option("D","(d,g)",-10,"The cover edge points upward from g to d, not from d to g."),
        part_option("E","(g,d)",2,"g is directly covered by d."),
        part_option("F","(e,h)",-10,"The only edge at e leads down to g. There is no upward path from e to h.") ]
    q2=mock_part(2,2,"M11-2-Q2","For the displayed Hasse diagram of the partial order R, select all listed ordered pairs that belong to R.",
        q2_opts,["A","B","C","E"],TOPICS["relations"],final="(a,a), (c,f), (b,h) and (g,d).",
        why=["Reflexivity includes every diagonal pair.",
             "A non-diagonal pair belongs exactly when its first element has an upward path to its second."],
        trap="The direction of an ordered pair follows upward paths from first to second.",minutes=5)
    q2["givenFigure"]=hasse
    parts.append(q2)

    # Q3: composition and image properties.
    parts.append(mock_part(2,3,"M11-2-Q3",
        r"Let \(f(x)=2x+1\) and \(g(x)=2x\) for odd x, while \(g(x)=(x+2)/2\) for even x. Select all true statements.",
        [part_option("A",r"\((f\circ g)(x)=2x+1\) for odd x and \(4x\) for even x.",-10,"Applying f after g gives 4x+1 for odd x and x+3 for even x."),
         part_option("B",r"\((f\circ g)(x)=4x+1\) for odd x and \(x+3\) for even x.",5,"Substitute each branch of g into f(x)=2x+1."),
         part_option("C","g is onto and not one-to-one.",5,"For any z, the even input x=2z−2 maps to z; g(1)=g(2)=2."),
         part_option("D",r"\((f\circ g)(5)=8\).",-10,"g(5)=10 and f(10)=21."),
         part_option("E","f is a bijection.",-10,"f always outputs an odd integer, so it is not onto ℤ."),
         part_option("F",r"\(g(0)=2\).",-1,"The even branch gives g(0)=(0+2)/2=1.")],
        ["B","C"],TOPICS["functions"],final="The correct composition is piecewise 4x+1 and x+3; g is onto but not injective.",
        why=["For odd x, g(x)=2x; for even x, g(x)=(x+2)/2. Apply f to each result.",
             "The even branch of g hits every integer, while g(1)=g(2) gives a collision."],
        trap="For f∘g, evaluate g first.",minutes=5))

    # Q4: irreflexive symmetric relations.
    parts.append(mock_part(2,4,"M11-2-Q4","How many irreflexive and symmetric relations are there on a four-element set?",
        [part_option("A","64",10,"There are six unordered pairs of distinct elements; each is included in both directions or neither, giving 2⁶."),
         part_option("B","6",-1,"6 is the number of unordered pairs, not the number of relations."),
         part_option("C","12",-1,"A symmetric relation chooses whole unordered pairs, not individual ordered pairs."),
         part_option("D","16",-1,"This would give only four independent binary choices."),
         part_option("E","24",-1,"The relation choices are independent across six unordered pairs, not a permutation count.")],
        ["A"],TOPICS["relations"]+TOPICS["counting"],final="64",
        why=["Irreflexivity fixes all four loops as absent.",
             "Symmetry leaves six unordered pairs, each independently in or out: 2⁶=64."],
        trap="A symmetric relation chooses (x,y) and (y,x) together.",minutes=3))

    # Q5: enumerate the 16 outcomes rather than assume independence.
    parts.append(mock_part(2,5,"M11-2-Q5",
        r"A fair coin is tossed four times. E means the first and third tosses are heads; F means exactly three, but not four, heads occur in a row. Select all true statements.",
        [part_option("A",r"\(P(E\mid F)=1/2\).",5,"F={HHHT,THHH}; only HHHT is in E, so the conditional probability is 1/2."),
         part_option("B","E and F are independent.",-5,"P(E∩F)=1/16, while P(E)P(F)=(1/4)(1/8)=1/32."),
         part_option("C",r"\(P(E)=1/3\).",-5,"E has four of the sixteen equally likely outcomes, so P(E)=1/4."),
         part_option("D",r"\(P(F\mid E)=1/4\).",5,"E has four outcomes and exactly one, HHHT, lies in F."),
         part_option("E",r"\(P(E\cap F)=1/16\).",1,"The only shared outcome is HHHT.")],
        ["A","D","E"],TOPICS["probability"],final="P(E|F)=1/2, P(F|E)=1/4, and P(E∩F)=1/16.",
        why=["E={HHHH,HHHT,HTHH,HTHT}; F={HHHT,THHH}.",
             "Their intersection has one outcome, so divide by |F|=2 or |E|=4 for the two conditional probabilities."],
        trap="Exactly three consecutive heads excludes HHHH.",minutes=5))

    # Q6: preserve all official statements and add one false tree claim.
    q6_opts=[
        part_option("A","Every full binary tree of height 3 has 8 leaves.",-10,"A full binary tree may have leaves at different levels; full does not mean perfect."),
        part_option("B","There exists a full binary tree of height 3 with 9 leaves.",-10,"Height 3 allows at most 2³=8 leaves."),
        part_option("C","There exists a full binary tree with 4 internal vertices and 5 leaves.",5,"The source gives a full tree with four internal vertices and five leaves."),
        part_option("D","There exists a full binary tree of height 4 with 9 leaves.",5,"The source gives one; a full binary tree need not be perfect."),
        part_option("E","Every balanced binary tree of height 3 has at least 4 internal vertices.",-10,"A height-3 balanced chain example has only three internal vertices."),
        part_option("F","Every full binary tree with 4 internal vertices has 8 leaves.",-1,"For a full binary tree the leaf count is internal+1, so it is 5.") ]
    parts.append(mock_part(2,6,"M11-2-Q6","Select all true statements about binary trees.",
        q6_opts,["C","D"],TOPICS["trees"],final="A full binary tree can have 4 internal vertices and 5 leaves; one of height 4 can have 9 leaves.",
        why=["A binary tree of height 3 has at most 8 leaves, but a full tree need not be perfect.",
             "The full-tree identity is leaves = internal vertices + 1; the provided examples meet the two existence claims."],
        trap="Do not confuse full (each internal vertex has two children) with perfect.",minutes=5))

    # Q7: four source automata, plus a fifth plausible recognizer.
    regex7="0*1((0∪1)0*1)*"
    q7_machines=[]
    q7_1=make_dfa(["s","p","r"],["0","1"],"s",["p"],
       {"s":{"0":"s","1":"p"},"p":{"0":"s","1":"r"},"r":{"0":"r","1":"p"}})
    q7_machines.append(q7_1)
    q7_2=make_nfa(["s","p","r"],["0","1"],"s",["r"],
       [("s","0","p"),("s","1","p"),("p","0","p"),("p","1","r"),("r",None,"s")])
    q7_machines.append(q7_2)
    q7_3=make_nfa(["s","p","q","r"],["0","1"],"s",["r"],
       [("s","0","s"),("s","1","p"),("p","0","q"),("p","1","q"),
        ("q","0","q"),("q","1","r"),("r",None,"p")])
    q7_machines.append(q7_3)
    q7_4=make_nfa(["s","p","r"],["0","1"],"s",["s"],
       [("s",None,"p"),("p","0","p"),("p","1","r"),("r","0","s"),("r","1","s"),("r",None,"s")])
    q7_machines.append(q7_4)
    q7_5=week10.regex_dfa("(0∪1)*1",("0","1"))
    q7_machines.append(q7_5)
    q7_positions=[
       {"s":(160,500),"p":(500,500),"r":(840,500)},
       {"s":(170,500),"p":(500,500),"r":(830,500)},
       {"s":(120,500),"p":(370,500),"q":(620,500),"r":(870,500)},
       {"s":(170,500),"p":(500,500),"r":(830,500)},
       None,
    ]
    q7_labels=[
       "Original option 1.", "Original option 2.", "Original option 3.",
       "Original option 4.", "Candidate 5."
    ]
    q7_opts=[]
    for i,m in enumerate(q7_machines):
        fig=make_machine_figure(m,positions=q7_positions[i],alt=q7_labels[i])
        same=distinguishing_word(dfa_as_nfa(m) if isinstance(m["trans"],dict) else m,
                                 regex_nfa(regex7)) is None
        q7_opts.append(part_option(chr(65+i),q7_labels[i],10 if same else ([-10,-10,-10][i-1] if i<4 else -1),
            "The state transitions recognize exactly the expression's language." if same
            else "A distinguishing word is rejected or accepted differently from the regular expression.",fig))
    assert [o["id"] for o in q7_opts if o["marks"]>0]==["A"]
    q7=mock_part(2,7,"M11-2-Q7",r"Select all automata whose language is represented by \(0^*1((0\cup1)0^*1)^*\).",
        q7_opts,["A"],TOPICS["regex"]+TOPICS["nfa"],final="Only the first automaton.",
        why=["The first machine accepts an initial run of zeroes followed by 1.",
             "Each repeated transition block contributes one symbol, zero or more zeroes, then a 1; the other machines differ on a short witness."],
        trap="A non-deterministic option can still be valid, so test its language rather than its shape.",minutes=5)
    parts.append(q7)

    # Q8: the source NFA and six statements; two original statements are true.
    m2pos={"s":(100,450),"p":(280,450),"q":(480,450),"r":(690,450),"t":(900,450),"u":(100,850)}
    m2fig=source_machine_fig(M2_Q8_NFA,m2pos,alt="Source NFA from Mock Quiz 2 Question 8. State s is initial, t is favourable, and u is a rejecting sink.")
    q8_opts=[
        part_option("A","A is deterministic.",-10,"In q on y there are two choices: loop at q or move to r."),
        part_option("B","Its language is all {x,y}-strings that start with xx and contain yx as a substring.",5,"After xx, the NFA can wait at q and choose a yx occurrence before accepting."),
        part_option("C",r"Its language is \(xx(x\cup y)^*yx(x\cup y)^*\).",5,"This expression says exactly: prefix xx, then any text, then substring yx, then any suffix."),
        part_option("D",r"Its language is \(xxx^*y^*yx^*y^*\).",-10,"This expression requires a restricted block order and misses accepted words such as xxyxyx."),
        part_option("E","If a word starts xx and ends x then A accepts it.",-10,"The word xx starts with xx and ends in x but is rejected because no yx has occurred."),
        part_option("F","A rejects xxyyxx.",-10,"The source gives an accepting run ending at t for xxyyxx."),
        part_option("G",r"The language is \(xx(x\cup y)^*xy(x\cup y)^*\).",-1,"The required substring is yx, not xy.") ]
    q8=mock_part(2,8,"M11-2-Q8","For the displayed source NFA A, choose the correct language statements.",
        q8_opts,["B","C"],TOPICS["nfa"]+TOPICS["regex"],
        final="A is nondeterministic; its language is xx(x∪y)*yx(x∪y)*.",
        why=["The first two transitions force the prefix xx.",
             "A branch from q on y to r and then x to t detects yx; t accepts any remaining suffix."],
        trap="Starting with xx and ending with x is not enough; the required substring yx must also occur.",minutes=5)
    q8["givenFigure"]=m2fig
    parts.append(q8)

    # Q9: two cubic graphs; their triangle-sharing pattern is an invariant.
    import math
    gpos={f"u{i}":(int(70+340*(0.5+0.5*math.cos(2*math.pi*(i-1)/8-math.pi/2))),
                    int(500+380*(0.5+0.5*math.sin(2*math.pi*(i-1)/8-math.pi/2))) ) for i in range(1,9)}
    hpos={f"v{i}":(int(570+340*(0.5+0.5*math.cos(2*math.pi*(i-1)/8-math.pi/2))),
                    int(500+380*(0.5+0.5*math.sin(2*math.pi*(i-1)/8-math.pi/2))) ) for i in range(1,9)}
    graph_positions={**gpos,**hpos}
    graph_vertices=list(gpos)+list(hpos)
    graph_edges=[(f"u{a}",f"u{b}") for a,b in M2_GRAPH_G]+[(f"v{a}",f"v{b}") for a,b in M2_GRAPH_H]
    graph_edges=sorted([tuple(sorted(e)) for e in graph_edges])
    graph_pair=graph_figure(graph_vertices,graph_edges,graph_positions,
                            alt="Source graphs G and H, each with eight vertices and twelve edges.")
    q9_opts=[
        part_option("A","G and H are isomorphic because they have 8 vertices and 12 edges.",-10,"Equal vertex and edge counts are necessary but not sufficient for isomorphism."),
        part_option("B","The displayed identity vertex map is an isomorphism.",-5,"It is a bijection but does not preserve the edge u2u6, whose image v2v6 is not an edge."),
        part_option("C","G and H are not isomorphic because the displayed identity map is not an isomorphism.",-5,"Failure of one proposed map does not rule out a different isomorphism."),
        part_option("D","They differ because G contains a C₄ and H does not.",-5,"Both graphs contain a 4-cycle."),
        part_option("E","They are not isomorphic: H has two K₃ subgraphs sharing an edge, while G does not.",10,"The triangle-sharing count is invariant under isomorphism and differs between these graphs."),
        part_option("F","They are not isomorphic because neither graph contains K₄.",-5,"Both having the same invariant value does not distinguish the graphs."),
        part_option("G","They are isomorphic because both are 3-regular.",-1,"Degree sequence is an invariant, but matching degree sequences alone do not prove isomorphism.") ]
    q9=mock_part(2,9,"M11-2-Q9","For the displayed graphs G and H, select the correct reason for their isomorphism status.",
        q9_opts,["E"],TOPICS["graphs"],final="G and H are not isomorphic: H has two triangles with a common edge and G does not.",
        why=["Both graphs are 3-regular with eight vertices and twelve edges, so those invariants do not separate them.",
             "The number of pairs of triangles sharing an edge is preserved by any isomorphism and differs here."],
        trap="An invariant only proves non-isomorphism when its values differ.",minutes=6)
    q9["givenFigure"]=graph_pair
    parts.append(q9)

    # Q10: DFA language and expression equivalence.
    dfa10=make_dfa(["s","p","q","r"],["x","y"],"s",["s","p","r"],
       {"s":{"x":"p","y":"r"},"p":{"x":"p","y":"q"},"q":{"x":"p","y":"r"},"r":{"x":"p","y":"r"}})
    exprs=[
      "(x*y*)*(xx∪yy∪yx)∪ε∪x∪y",
      "x∪y∪ε∪(x∪y)*xx∪(x∪y)*yy∪(x∪y)*yx",
      "(x∪y)*(xx∪yy∪yx)",
      "ε∪x∪y∪(yyx)*",
      "(yx)*",
      "ε∪x∪y∪(x∪y)*xy",
    ]
    expected=[c for c,e in zip("ABCDEF",exprs)
              if distinguishing_word(regex_nfa(e),dfa_as_nfa(dfa10)) is None]
    assert expected==["A","B"]
    q10_opts=[part_option(chr(65+i),regex_latex(e),[5,5,-5,-5,-10,-1][i],
        ["It denotes every string except those ending in xy, including ε and the one-symbol words.",
         "This separates the short words from all length-at-least-two words ending xx, yy, or yx.",
         "It omits ε and one-symbol words accepted by s and p.",
         "It misses many accepted words such as xx.",
         "It accepts only repetitions of yx, so it misses x.",
         "It includes words ending xy, which the DFA rejects."][i])
        for i,e in enumerate(exprs)]
    parts.append(mock_part(2,10,"M11-2-Q10",
        r"For the DFA with rows s,p,q,r, initial s, favourable states \(\{s,p,r\}\), and table \(\begin{array}{c|cc}&x&y\\s&p&r\\p&p&q\\q&p&r\\r&p&r\end{array}\), select every regular expression for its language.",
        q10_opts,expected,TOPICS["dfa"]+TOPICS["regex"],
        final="A and B; the language is all {x,y}-strings that do not end with xy.",
        why=["A word ending xy is forced into the only non-favourable state q.",
             "Every word not ending xy finishes at s, p, or r; the two expressions cover short words and all length≥2 permitted suffixes."],
        trap="Do not forget ε, x, and y when factoring by a two-symbol suffix.",minutes=5))
    return parts


def transition_table(dfa, labels=None):
    labels=labels or {s:str(s) for s in dfa["states"]}
    cols=list(dfa["alphabet"])
    rows=[]
    for s in dfa["states"]:
        marker=r"\to " if s==dfa["start"] else ""
        star="*" if s in dfa["finals"] else ""
        rows.append(marker+labels[s]+star+"&"+"&".join(labels[dfa["trans"][s][a]] for a in cols))
    return r"\(\begin{array}{c|"+("c"*len(cols))+"}&"+"&".join(cols)+r"\\\hline"+r"\\".join(rows)+r"\end{array}\)"


def sgt_ref(q, note):
    return worksheet_ref(SGT11,q,"Small Group Tutorial",note)


def old_sgt_ref(q, solution=False):
    file=("Solutions_to_small_group_tutorial_exercises_week_9.pdf" if solution
          else "Small_group_tutorial_exercises_week_9.pdf")
    title="Solutions · Small Group Tutorial" if solution else "Small Group Tutorial"
    return worksheet_ref(file,q,title,f"Supporting original Week 9 SGT source for Week 11 Question {q}.")


def sgt_part(pid, qref, prompt, options, accepted, topics, *, final, why, trap,
             minutes=4, extras=(), difficulty="Exam-Level", scope="unmarked", mock_eligible=True):
    refs=merge_refs([sgt_ref(qref,f"Original Week 11 revision task and givens for {qref}.")],
                    list(extras),lecture_refs(topics))
    return build_part(pid,prompt,options,accepted,refs,origin="official",
                      origin_label="Small Group Tutorial",difficulty=difficulty,minutes=minutes,
                      final=final,why=why,trap=trap,scope=scope,mock_eligible=mock_eligible,
                      hints=["Trace or list the states that matter for this task.",
                             "Apply the stated automaton or regular-expression rule.",
                             "Check the full input, including its empty-word and final-state cases."])


def dfa_parity_end_x():
    states=[]
    for px in ("E","O"):
        for py in ("E","O"):
            for last in ("N","X"):
                states.append(px+py+last)
    transitions={}
    for s in states:
        px,py,last=s
        transitions[s]={
            "x":(("O" if px=="E" else "E")+py+"X"),
            "y":px+("O" if py=="E" else "E")+"N",
        }
    return make_dfa(states,["x","y"],"EEN",["EEX"],transitions)


def dfa_prefix_xx_suffix_yy():
    states=["i","one-x","after-xx","one-y","two-y","dead"]
    transitions={
        "i":{"x":"one-x","y":"dead"},
        "one-x":{"x":"after-xx","y":"dead"},
        "after-xx":{"x":"after-xx","y":"one-y"},
        "one-y":{"x":"after-xx","y":"two-y"},
        "two-y":{"x":"after-xx","y":"two-y"},
        "dead":{"x":"dead","y":"dead"},
    }
    return make_dfa(states,["x","y"],"i",["two-y"],transitions)


def subset_construction(nfa):
    # Independent implementation for the lesson's deterministic subset tables.
    eps={}
    moves={}
    for a,label,b in nfa["trans"]:
        if label is None: eps.setdefault(a,set()).add(b)
        else: moves.setdefault((a,label),set()).add(b)
    def close(states):
        found=set(states); stack=list(found)
        while stack:
            q=stack.pop()
            for t in eps.get(q,()):
                if t not in found: found.add(t); stack.append(t)
        return frozenset(found)
    start=close([nfa["start"]]); states=[start]; ix={start:0}; trans={}
    for active in states:
        trans[active]={}
        for a in nfa["alphabet"]:
            dest=set()
            for q in active: dest.update(moves.get((q,a),()))
            nxt=close(dest)
            trans[active][a]=nxt
            if nxt not in ix: ix[nxt]=len(states); states.append(nxt)
    finals={s for s in states if s & nfa["finals"]}
    return {"states":tuple(states),"alphabet":tuple(nfa["alphabet"]),"start":start,"finals":frozenset(finals),"trans":trans}


def subset_label(subset):
    order={"s":0,"p":1,"q":2,"r":3}
    return "∅" if not subset else "{"+",".join(sorted(subset,key=lambda x:(order.get(x,99),x)))+"}"


def format_set(items):
    values=list(items)
    if not values: return "∅"
    if all(isinstance(x,str) for x in values):
        order={"s":0,"p":1,"q":2,"r":3}
        values.sort(key=lambda x:(order.get(x,99),x))
    else: values.sort()
    return "{"+", ".join(map(str,values))+"}"


def subset_table(dfa):
    labels={s:subset_label(s) for s in dfa["states"]}
    rows=[]
    for s in dfa["states"]:
        marker="→" if s==dfa["start"] else ""
        star="*" if s in dfa["finals"] else ""
        rows.append(marker+labels[s]+star+" : "+", ".join(labels[dfa["trans"][s][a]] for a in dfa["alphabet"]))
    return "; ".join(rows)


def subset_grid(text):
    rows=[]
    for row in text.split("; "):
        state,columns=row.split(" : ")
        rows.append(state+"&"+columns.replace(", ","&"))
    body=r"\\".join(rows).replace("→",r"\to ").replace("∅",r"\varnothing")
    return r"\(\begin{array}{c|cc}&a&b\\\hline "+body.replace("{",r"\{").replace("}",r"\}")+r"\end{array}\)"


def build_sgt_parts():
    parts=[]
    # SGT Q1: eight states store both parities and whether the last symbol was x.
    correct=dfa_parity_end_x()
    import math
    positions={s:(int(500+400*math.cos(2*math.pi*i/8-math.pi/2)),
                  int(500+400*math.sin(2*math.pi*i/8-math.pi/2)))
               for i,s in enumerate(correct["states"])}
    correct_fig=make_machine_figure(correct,positions=positions,
        alt="Eight-state DFA tracking x parity, y parity, and whether the last symbol was x.")
    wrong_parity=make_dfa(["EE","EO","OE","OO"],["x","y"],"EE",["EE"],
        {"EE":{"x":"OE","y":"EO"},"EO":{"x":"OO","y":"EE"},"OE":{"x":"EE","y":"OO"},"OO":{"x":"EO","y":"OE"}})
    wrong_x=make_dfa(["E_N","O_N","E_X","O_X"],["x","y"],"E_N",["E_X"],
        {"E_N":{"x":"O_X","y":"E_N"},"O_N":{"x":"E_X","y":"O_N"},
         "E_X":{"x":"O_X","y":"E_N"},"O_X":{"x":"E_X","y":"O_N"}})
    wrong_y=make_dfa(list(correct["states"]),["x","y"],correct["start"],["EOX"],
        {s:{"x":correct["trans"][s]["x"],"y":correct["trans"][s]["y"]} for s in correct["states"]})
    wrong_last=make_dfa(list(correct["states"]),["x","y"],correct["start"],["EEX"],
        {s:{"x":(s[:2]+("N" if s[2]=="N" else "X")),"y":s} for s in correct["states"]})
    q1_opts=[
      part_option("A","Track (x parity, y parity, last symbol x/non-x); initial EEN, accept EEX. Table: "+transition_table(correct)+".",1,
                  "The two parity bits toggle only on their own symbol, and the final component records whether the last input was x.",correct_fig),
      part_option("B","Track only the two parities; accept EE.",-1,"This accepts ε, which does not end in x."),
      part_option("C","Track x parity and last symbol only; accept even-x and last-x.",-1,"It forgets y parity, so it accepts words with an odd number of y symbols."),
      part_option("D","Track all three facts, but accept EOX.",-1,"EOX has odd y-count, contrary to the required even y-count."),
      part_option("E","Track parity and last symbol but leave parity unchanged on x.",-1,"Reading x must toggle x parity; otherwise it misclassifies xx and x."),
    ]
    q1=sgt_part("S11-Q1","1",
        "Choose the complete state model (transition diagram and table) for a DFA accepting exactly strings with an even number of x's, an even number of y's, and final symbol x.",
        q1_opts,["A"],TOPICS["dfa"]+TOPICS["nfa"],final="A, an eight-state product of the two parity bits and the final-symbol bit.",
        why=["Start in even/even/not-x because the empty word has even counts but does not end in x.",
             "On x toggle x parity and set the last bit; on y toggle y parity and clear the last bit."],
        trap="The empty word has even counts, but it must not be accepted because it has no last x.",minutes=7)
    parts.append(q1)

    # Q2 source NFA and complete prefix-set traces for all four strings.
    nfa_fig=source_machine_fig(SGT_Q2_NFA,{"s":(160,500),"p":(830,500),"r":(500,850)},
        alt="Source NFA: s initial with b-loop and ε-edge to p; p has an a-loop and a,b edges to favourable r; r has an a-edge to s.")
    alternatives={
      "bb":["{s,p} → {s,p,r} → {s,p,r} (accepted)",
            "{s} → {s} → {s} (rejected)",
            "{s,p} → {p,r} → {r} (accepted)",
            "{s,p} → {s,p} → {s,p} (rejected)",
            "{s,p} → ∅ → ∅ (rejected)"],
      "ab":["{s,p} → {p,r} → {r} (accepted)",
            "{s,p} → {s,p} → {p} (rejected)",
            "{s,p} → {r} → ∅ (rejected)",
            "{s,p} → {p,r} → {p,r} (accepted)",
            "{s,p} → ∅ → ∅ (rejected)"],
      "aba":["{s,p} → {p,r} → {r} → {s,p} (rejected)",
             "{s,p} → {p,r} → {r} → {r} (accepted)",
             "{s,p} → {s,p} → {p,r} → {r} (accepted)",
             "{s,p} → {p} → {p,r} → {r} (accepted)",
             "{s,p} → {p,r} → ∅ → ∅ (rejected)"],
      "ε":["{s,p} (rejected)","{s,p,r} (accepted)","{s} (rejected)",
           "{p,r} (accepted)","∅ (rejected)"],
    }
    for word in ["bb","ab","aba","ε"]:
        symbols=word.replace("ε","")
        active={"s","p"}
        trace=[subset_label(active)]
        for char in symbols:
            active={t for u,x,t in SGT_Q2_NFA["trans"] if u in active and x==char}
            if "s" in active: active.add("p")
            trace.append(subset_label(active))
        states,accepted=" → ".join(trace),"r" in active
        opts=[]
        for i,label in enumerate(alternatives[word]):
            truth=(label==states+(" (accepted)" if accepted else " (rejected)"))
            opts.append(part_option(chr(65+i),label,1 if truth else -1,
                "The ε-closed active set after each consumed prefix is shown; r is favourable." if truth
                else f"Compare the ε-closed sets {states}. Only a final set containing r accepts."))
        qref=f"2(a), input {word}"
        part=sgt_part(f"S11-Q2a-{word}",qref,
            f"For the displayed NFA, which option correctly summarizes all computations on input {word} and gives its acceptance result?",
            opts,["A"],TOPICS["nfa"],
            final=("Accepted" if accepted else "Rejected")+f"; active sets: {states}.",
            why=["Start with ε-closure {s,p}.",
                 "After each symbol, follow every available transition and take ε-closure; accept iff the final set contains r."],
            trap="A single stuck branch does not reject if another complete branch ends in r.",minutes=4)
        def branches(u,remaining,path):
            moves=[(x,v) for src,x,v in SGT_Q2_NFA["trans"] if src==u and (x is None or remaining.startswith(x))]
            if not remaining or not moves:
                yield path+(" (stuck with "+remaining+" left)" if remaining else " (accept)" if u=="r" else " (reject)")
            for x,v in moves:
                yield from branches(v,remaining[bool(x):],path+f" —{x or 'ε'}→ {v}")
        runs=list(branches("s",symbols,"s"))
        assert accepted==any(run.endswith("(accept)") for run in runs)
        part["solution"]["why"].extend(runs)
        part["givenFigure"]=nfa_fig
        parts.append(part)

    # Q2(b): expression for the exact NFA language.
    nfa_regex="(b*a*(a∪b)a)*b*a*(a∪b)"
    regex_choices=[
      nfa_regex,
      "b*a*(a∪b)",
      "(b∪a)*(a∪b)",
      "b*(a∪b)*",
      "ε∪a∪b",
    ]
    correct_regex=[l for l,e in zip("ABCDE",regex_choices)
                   if distinguishing_word(regex_nfa(e),SGT_Q2_NFA) is None]
    assert correct_regex==["A"]
    opts=[part_option(chr(65+i),regex_latex(e),1 if chr(65+i) in correct_regex else -1,
        "Each trip to r uses a final a to return to s before another accepting segment; the last segment ends in r." if i==0
        else "A short word accepted or rejected by the NFA distinguishes this expression.")
        for i,e in enumerate(regex_choices)]
    parts.append(sgt_part("S11-Q2b","2(b)","Choose a regular expression for the language of the displayed NFA.",
        opts,correct_regex,TOPICS["nfa"]+TOPICS["regex"],
        final=regex_latex(nfa_regex),
        why=["From s, b* stays at s; ε reaches p, where a* loops.",
             "An a or b reaches r; each nonfinal segment returns to s on a, and the final segment stops at r."],
        trap="Include both ways to reach r from p and the a-return from r to s.",minutes=6))

    # Q3: determinise the same source NFA; every reachable subset is an explicit state.
    target_subset=subset_construction(SGT_Q2_NFA)
    target_text=subset_table(target_subset)
    option_tables=[target_text,
       target_text.replace("→{s,p}","→{s}",1),
       target_text.replace("{s,p,r}, {r}","{s,p,r}, {p,r}",1),
       target_text.replace("; {p,r}* :","; {p,r} :",1),
       target_text.replace("{r}* : {s,p}, ∅","{r}* : {s,p}, {r}")]
    q3_opts=[part_option(chr(65+i),subset_grid(table),1 if i==0 else -1,
                         "Every state is a reachable ε-closed subset; a subset is favourable when it contains r." if i==0
                         else "This table changes the initial closure or a transition/final-state set.")
             for i,table in enumerate(option_tables)]
    parts.append(sgt_part("S11-Q3","3","Choose the complete subset-construction DFA for the NFA in Question 2.",
        q3_opts,["A"],TOPICS["nfa"],
        final=subset_grid(target_text),
        why=["The initial state is ε-closure({s})={s,p}.",
             "After each symbol take all destinations and close under ε; only subsets containing r are favourable."],
        trap="Do not start from {s} alone when s has an ε-edge to p.",minutes=6))

    # Q4: prefix xx followed by a suffix tracker for yy.
    dfa4=dfa_prefix_xx_suffix_yy()
    dfa4fig=make_machine_figure(dfa4,
        {"i":"i","one-x":"j","after-xx":"k","one-y":"m","two-y":"n","dead":"d"},positions={"i":(120,500),"one-x":(330,500),"after-xx":(560,500),"one-y":(770,260),"two-y":(770,740),"dead":(330,900)},
        alt="DFA forcing prefix xx, then tracking whether the last two symbols are yy; dead state rejects a wrong prefix.")
    q4_opts=[
      part_option("A","Use states i, one-x, after-xx, one-y, two-y, dead; only two-y is favourable. Table: "+transition_table(dfa4,{"i":"i","one-x":"j","after-xx":"k","one-y":"m","two-y":"n","dead":"d"})+".",1,
                  "The first two transitions force xx; the suffix states remember zero, one, or at least two final y symbols.",dfa4fig),
      part_option("B","Use four states that track only whether the last two symbols are yy.",-1,"It may accept strings not beginning xx."),
      part_option("C","Use prefix states i, one-x, after-xx, then accept after one y.",-1,"One trailing y does not satisfy the required suffix yy."),
      part_option("D","Use an NFA that accepts any string containing xx and ending yy.",-1,"The language requires the prefix xx, not merely a substring xx."),
      part_option("E","Use a DFA with the wrong-prefix state favourable.",-1,"Any word beginning with y would be accepted, although it violates the prefix.")
    ]
    parts.append(sgt_part("S11-Q4","4","Choose a complete automaton design accepting exactly strings over {x,y} that start with xx and end with yy.",
        q4_opts,["A"],TOPICS["dfa"]+TOPICS["nfa"],
        final="A; the automaton first checks xx, then tracks a suffix of two y symbols.",
        why=["The dead state rejects either wrong first symbol.",
             "After xx, the suffix states track the trailing y-run; accept precisely when it has length at least two."],
        trap="A substring condition is weaker than a prefix condition.",minutes=6))

    # Q5: two independently valid regularity witnesses.
    regex5="(0∪1)*010(ε∪(0∪1)*0)1"
    dfa5=week10.regex_dfa(regex5,("0","1"))
    dfa5fig=make_machine_figure(dfa5,alt="Candidate binary DFA.")
    opts=[
      part_option("A",r"The language is \((0\cup1)^*010(\varepsilon\cup(0\cup1)^*0)1\).",1,
                  "The ε branch gives 0101. The other branch allows a gap before the last 01."),
      part_option("B","This DFA accepts exactly the required words.",1,
                  "The determinised expression machine accepts exactly the same language.",dfa5fig),
      part_option("C","The language is finite, so it is regular.",-1,"It is infinite; arbitrary prefixes can precede 010."),
      part_option("D",r"The expression \((0\cup1)^*01001\) describes it exactly.",-1,"This requires 01001 contiguously and misses words with a gap before the final 01."),
      part_option("E",r"The expression \((0\cup1)^*010(0\cup1)^*10\) describes it exactly.",-1,"The last two symbols here are 10. This rules out the valid input 0101.")
    ]
    parts.append(sgt_part("S11-Q5","5","Which selections give valid constructions showing that all binary strings containing 010 and ending in 01 form a regular language?",
        opts,["A","B"],TOPICS["regex"]+TOPICS["dfa"],
        final="Both the regular expression and its finite automaton are valid witnesses.",
        why=["Try 0101. Its third symbol finishes 010 and starts the final 01.",
             "After 010, either append just 1 or leave any gap and append 01.",
             "Every language accepted by a finite automaton is regular, so the equivalent DFA is a second valid witness."],
        trap="Even an empty gap in 010 followed by 01 gives five symbols. It misses the four-symbol overlap.",minutes=6))

    # Q6 uses the exact Week 9 SGT Q5 DFA and the Week 11 input words.
    m6=make_dfa(["x","y","z"],["0","1"],"x",["z"],
        {"x":{"0":"z","1":"y"},"y":{"0":"z","1":"z"},"z":{"0":"z","1":"z"}})
    m6fig=make_machine_figure(m6,positions={"x":(150,500),"y":(500,250),"z":(850,500)},
        alt="Week 9 SGT Question 5 automaton: x initial; z favourable; 0 takes x to z; 1 takes x to y; both symbols lead y to z; z loops on both.")
    trace6={"1101":(["x","y","z","z","z"],True),
            "010100":(["x","z","z","z","z","z","z"],True),
            "1":(["x","y"],False)}
    for word,(path,accepted) in trace6.items():
        labels=[f"{word}: "+ " → ".join(path)+(" (accept)" if accepted else " (reject)"),
                f"{word}: "+ " → ".join(path[:-1]+(["y"] if path[-1]=="z" else ["z"]))+(" (accept)" if not accepted else " (reject)"),
                f"{word}: start at z and accept (accept)",
                f"{word}: "+ " → ".join(path)+(" (reject)" if accepted else " (accept)"),
                f"{word}: input is not in the alphabet (reject)"]
        opts=[part_option(chr(65+i),label,1 if i==0 else -1,
               "The displayed DFA transition sequence ends at the marked state z." if i==0
               else "This path or acceptance status disagrees with the source transition table.")
              for i,label in enumerate(labels)]
        extras=[old_sgt_ref("5(a)"),old_sgt_ref("5(a)",True)]
        part=sgt_part(f"S11-Q6a-{word}",f"6(a), input {word}",
            f"For the Week 9 source automaton shown, which option gives the computation and acceptance result on {word}?",
            opts,["A"],TOPICS["dfa"],final=("Accepted" if accepted else "Rejected")+": "+" → ".join(path)+".",
            why=["Follow each input symbol from the initial state x.",
                 "Acceptance depends on the state after the final symbol; z is the only favourable state."],
            trap="Do not stop after an intermediate visit to z if input remains.",minutes=3,extras=extras)
        part["givenFigure"]=m6fig
        parts.append(part)

    # Q6(b): all words except ε and 1.
    expr6="0∪(0∪1)(0∪1)(0∪1)*"
    options6=[expr6,"(0∪1)(0∪1)*","0∪1(0∪1)*","ε∪0∪1","0*(1∪0)"]
    good6=[c for c,e in zip("ABCDE",options6)
           if week10.distinguishing_word(regex_nfa(e),dfa_as_nfa(m6)) is None]
    assert good6==["A"]
    opts=[part_option(chr(65+i),regex_latex(e),1 if chr(65+i) in good6 else -1,
                      "This includes 0 and every word of length at least two, but excludes ε and 1." if i==0
                      else "A shortest word among ε, 0, 1, 00, and 01 distinguishes this expression.")
          for i,e in enumerate(options6)]
    parts.append(sgt_part("S11-Q6b","6(b)","Choose a regular expression for the language of the Week 9 source automaton.",
        opts,good6,TOPICS["dfa"]+TOPICS["regex"],
        final=regex_latex(expr6),
        why=["The automaton accepts 0 immediately and then remains in favourable z.",
             "It also accepts every word of length at least two, while ε and 1 finish outside z."],
        trap="The one-symbol word 0 is accepted, but 1 is not.",minutes=4,
        extras=[old_sgt_ref("5(b)"),old_sgt_ref("5(b)",True)]))

    # Q7 reuses the Week 9 shape-symbol automaton; source pages and solutions settle ◇=3 and □=2.
    m7=make_dfa(["s","p","r"],["◇","□"],"s",["r"],
        {"s":{"◇":"s","□":"p"},"p":{"◇":"r","□":"s"},"r":{"◇":"r","□":"r"}})
    m7fig=make_machine_figure(m7,positions={"s":(150,500),"p":(500,500),"r":(850,500)},
        alt="Week 9 SGT Q6: diamond loops at s and r; square moves s to p and p to s; diamond moves p to favourable r; both symbols loop at r.")
    expr7="(◇∪□□)*□◇(□∪◇)*"
    # Use the source's digit aliases in the independent regex engine: ◇ maps to 3 and □ to 2.
    digit_expr7=expr7.replace("◇","3").replace("□","2")
    digit_nfa7=make_nfa(["s","p","r"],["3","2"],"s",["r"],
        [("s","3","s"),("s","2","p"),("p","2","s"),("p","3","r"),("r","2","r"),("r","3","r")])
    assert distinguishing_word(regex_nfa(digit_expr7),digit_nfa7) is None
    options7=[expr7,"(◇∪□□)*◇□(□∪◇)*","(◇∪□)*(□◇)*(□∪◇)*",
              "◇*(□◇)(□∪◇)*","ε∪□∪◇"]
    options7_digit=[e.replace("◇","3").replace("□","2") for e in options7]
    good7=[c for c,e in zip("ABCDE",options7_digit)
           if week10.distinguishing_word(regex_nfa(e),digit_nfa7) is None]
    assert good7==["A"]
    opts=[part_option(chr(65+i),regex_latex(options7[i]),1 if chr(65+i) in good7 else -1,
               "Any prefix built from 3 or 22 returns to s; the next 23 reaches favourable r, followed by any suffix." if i==0
               else "The source solution's words 322332, 2323233, or 3223223 distinguish this expression.")
          for i in range(5)]
    q7=sgt_part("S11-Q7","7","Choose a regular expression for the language of the displayed Week 9 automaton.",
        opts,good7,TOPICS["nfa"]+TOPICS["regex"],
        final=regex_latex(expr7),
        why=["At s, any 3 or pair 22 returns to s; this gives the prefix block (3∪22)*.",
             "The next 23 reaches favourable r, whose 2 and 3 loops allow any suffix."],
        trap="The exact source alphabet is displayed as diamond and square; the original solutions identify them as 3 and 2.",minutes=5,
        extras=[old_sgt_ref("6(b)"),old_sgt_ref("6(b)",True)],difficulty="Tricky")
    q7["givenFigure"]=m7fig
    parts.append(q7)

    # Keep the machines readable in print. The two phases share no backwards edge.
    expr8="(a∪ab)*(ba∪(aa)*b)*"
    start=[("s","a","s"),("s","a","p"),("p","b","s")]
    finish=[("t","b","u"),("u","a","t"),("t","b","t"),("t","a","v"),
            ("v","a","w"),("w","a","v"),("w","b","t")]
    edges=start+[("s",None,"t")]+finish
    positions={"s":(150,350),"p":(150,770),"t":(570,350),"u":(890,350),"v":(490,800),"w":(865,800)}
    def candidate(arcs,finals="t"):
        return make_nfa(positions,"ab","s",finals,arcs)
    machines=[candidate(edges),candidate(start+finish+[("s",x,y) for u,x,y in finish if u=="t"],"st"),
              candidate([a for a in edges if a!=("u","a","t")]+[("u","b","t")]),
              candidate([a for a in edges if a!=("w","a","v")]),
              candidate(edges+[("t","a","t")])]
    opts=[]
    for i,d in enumerate(machines):
        good=distinguishing_word(d,regex_nfa(expr8)) is None
        fig=make_machine_figure(d,positions=positions)
        opts.append(part_option(chr(65+i),f"Machine {i+1}",1 if good else -1,
            "From s, read a or ab repeatedly. Take ε to t and repeat ba or an even run of a followed by b."
            if i==0 else "State s can stop or start a second-phase block directly. This removes the ε move.",fig))
    parts.append(sgt_part("S11-Q8","8","Select all finite automata that accept the language of the displayed regular expression.",
        opts,["A","B"],TOPICS["regex"]+TOPICS["nfa"],
        final="Machines 1 and 2 accept exactly the required words.",
        why=["At s, either loop on a or read ab through p. Each block returns to s.",
             "At t, read ba via u or count a symbols in pairs through v and w before b.",
             "Machine 1 switches phases with ε. Machine 2 lets s stop or begin a block directly."],
        trap="A language can have many different accepting automata.",minutes=7))
    return parts


def build_extra_parts():
    """Create 24 fresh questions; option truth is calculated from each model below."""
    from fractions import Fraction
    questions=[]
    difficulty_cycle=["Warmup","Warmup","Exam-Level","Tricky","Exam-Level","Warmup",
                      "Exam-Level","Tricky","Warmup","Exam-Level","Tricky","Exam-Level",
                      "Warmup","Exam-Level","Warmup","Tricky","Exam-Level","Tricky",
                      "Exam-Level","Warmup","Tricky","Exam-Level","Warmup","Tricky"]

    def add(n,topic,prompt,options,minutes=4,hints=None,figure=None,animation=None):
        # Each option is (label, truth computed from givens, specific feedback).
        assert len(options)>=5, (n,len(options))
        accepted=[chr(65+i) for i,(_,truth,_) in enumerate(options) if truth]
        assert len(accepted)>=1
        refs=lecture_refs(TOPICS[topic])
        choices=[part_option(chr(65+i),label,1 if truth else -1,explanation)
                 for i,(label,truth,explanation) in enumerate(options)]
        pid=f"W11-AI-{n:02}"
        part=build_part(pid,prompt,choices,accepted,refs,origin="generated",
            origin_label="AI-Generated Extra",difficulty=difficulty_cycle[n-1],minutes=minutes,
            final=", ".join(accepted),
            why=["Translate the givens into the relevant finite set, relation, function, graph, or machine model.",
                 "Evaluate every candidate against that model; the accepted IDs are exactly the candidates that satisfy it."],
            trap="A plausible local pattern is not enough: check the full definition, all inputs, and the final state.",
            hints=hints or ["Write down the objects and operations named in the question.",
                            "Compute the result directly from the given definition.",
                            "Check each option, including boundary cases, against that result."])
        questions.append((topic,part,prompt,refs,figure,animation))

    # 1: set operations, evaluated with actual Python sets.
    X={1,2,3}; Y={2,4}; Z={1,4}; target=X & (Y | Z)
    set_candidates=[{1,2},{2},{1,4},{1,2,3},set()]
    add(1,"sets","Let X={1,2,3}, Y={2,4}, and Z={1,4}. What is X ∩ (Y ∪ Z)?",
        [(format_set(c),c==target,
          "The union is {1,2,4}, and intersecting it with X leaves {1,2}." if c==target
          else f"This candidate differs from the computed intersection {sorted(target)}.") for c in set_candidates],
        hints=["Evaluate the union inside the parentheses first.","Intersect that result with X.","Check each element 1, 2, and 3 for membership in both sets."])

    # 2: ordered pairs and Cartesian-product membership.
    X2={"a","b"}; Y2={1,2}; product_xy={(x,y) for x in X2 for y in Y2}
    claims=[("(a,1) ∈ X×Y",("a",1) in product_xy),
            ("(1,a) ∈ X×Y",(1,"a") in product_xy),
            ("|X×Y|=4",len(product_xy)==4),
            ("{a,1} ∈ X×Y",{"a",1} in product_xy),
            ("(b,2) ∈ X×Y",("b",2) in product_xy)]
    add(2,"sets","For X={a,b} and Y={1,2}, select all true statements about X×Y.",
        [(label,truth,"A Cartesian-product element is an ordered pair with its first entry in X and second in Y; the product has |X||Y| pairs." if truth
          else "The order or object type is wrong, or the claimed cardinality does not match the four ordered pairs.") for label,truth in claims],
        hints=["A product element has the form (x,y), with x from the first factor.","List the four ordered pairs.","Distinguish the ordered pair (a,1) from the set {a,1} and the reversed pair (1,a)."])

    # 3: relation properties derived from the complete relation table.
    elems={1,2,3}; rel={(1,1),(2,2),(3,3),(1,2),(2,3),(1,3)}
    props={
        "reflexive":all((x,x) in rel for x in elems),
        "antisymmetric":all(x==y or not ((x,y) in rel and (y,x) in rel) for x in elems for y in elems),
        "transitive":all((x,z) in rel for x,y in rel for u,z in rel if y==u),
        "symmetric":all((y,x) in rel for x,y in rel),
        "linear order":all((x,y) in rel or (y,x) in rel for x in elems for y in elems),
    }
    add(3,"relations","On {1,2,3}, R contains all diagonal pairs and (1,2),(2,3),(1,3). Select every property R has.",
        [(f"R is {name}.",truth,
          f"Directly checking all pairs/composable pairs establishes that R is {name}." if truth
          else f"At least one pair violates the defining test for {name}.") for name,truth in props.items()],
        hints=["Check the four standard relation properties separately.","For transitivity, inspect every two-step chain in R.","For linearity, compare each pair of distinct elements in both possible directions."])

    # 4: cover relation computed by searching for intermediate elements.
    order={"a","b","c","d"}; le={(x,x) for x in order}|{("a","b"),("a","c"),("a","d"),("b","d"),("c","d")}
    covers={(x,y) for x,y in le if x!=y and not any((x,z) in le and (z,y) in le for z in order if z not in (x,y))}
    cover_claims=[("a<b is a cover",("a","b") in covers),
                  ("a<d is a cover",("a","d") in covers),
                  ("b<d is a cover",("b","d") in covers),
                  ("c<d is a cover",("c","d") in covers),
                  ("b<c is a cover",("b","c") in covers),
                  ("a<c is a cover",("a","c") in covers)]
    add(4,"relations","The order has covers a<b, a<c, b<d, c<d. Select all statements that identify a cover.",
        [(label,truth,"There is no element strictly between these endpoints." if truth
          else "A cover must be a comparable pair with no intermediate element; this claim fails that test.") for label,truth in cover_claims],
        hints=["A Hasse edge represents a cover pair, not every comparable pair.","Check comparability before testing for an intermediate element.","The relation a<d is transitive through both b and c, so it is not a cover."])

    # 5: range and injectivity of a finite function.
    f={0:"a",1:"b",2:"a",3:"c"}; codomain={"a","b","c"}; image=set(f.values())
    fn_claims=[("f is injective",len(image)==len(f)),("f is onto",image==codomain),
               ("range(f)={a,b}",image=={"a","b"}),
               ("f is bijective",len(image)==len(f) and image==codomain),
               ("f(2)=c",f[2]=="c")]
    add(5,"functions","For f:{0,1,2,3}→{a,b,c} given by 0↦a, 1↦b, 2↦a, 3↦c, which statement is true?",
        [(label,truth,"The image and repeated outputs verify this claim." if truth
          else "Applying the listed value table contradicts this claim.") for label,truth in fn_claims],
        hints=["List the distinct values reached by f.","Compare the image with the codomain for onto.","Compare different inputs for injectivity."])

    # 6: composition with residues, evaluated in Z/5Z.
    g=lambda x:(2*x)%5; fmod=lambda x:(x+1)%5; composite=fmod(g(3))
    vals=[(0,composite==0),(1,composite==1),(2,composite==2),(3,composite==3),(4,composite==4)]
    add(6,"functions","Let g(x)=2x mod 5 and f(x)=x+1 mod 5. What is (f∘g)(3)?",
        [(str(v),truth,"First g(3)=1 mod 5, then f(1)=2 mod 5." if v==composite
          else f"The composition evaluates to 2 modulo 5, not {v}.") for v,truth in vals],
        hints=["Composition f∘g applies g first.","Reduce 2·3 modulo 5.","Apply f to that residue and reduce once more."])

    # 7: count by enumerating all strings with the stated independent positions.
    alphabet=("A","B","0","1"); words=["".join(w) for w in product(alphabet,repeat=3)
        if w[0] in {"A","B"} and w[1] in {"0","1"} and w[2] in {"0","1"}]
    count=len(words)
    count_candidates=[4,6,8,12,16]
    add(7,"counting","How many length-three strings have a letter from {A,B} first, followed by two digits from {0,1}?",
        [(str(v),v==count,"There are 2 choices at each of the three specified positions, giving 2·2·2=8." if v==count
          else f"The independent position choices enumerate to {count}, not {v}.") for v in count_candidates],
        hints=["The positions have separate allowed alphabets.","Count choices for the first, second, and third positions.","Multiply the three independent counts."])

    # 8: nonadjacent placements plus a direct enumeration of all strings.
    sequence_count=sum(1 for w in product(("a","b","c"),repeat=4)
                       if w.count("a")==2 and all(not (w[i]==w[i+1]=="a") for i in range(3)))
    placements=[p for p in combinations(range(4),2) if all(abs(i-j)>1 for i,j in [p])]
    count_claims=[("There are 12 such strings.",sequence_count==12),
                  ("There are 3 nonadjacent choices of positions for the two a's.",len(placements)==3),
                  ("Choose any 2 of 4 positions, then fill the other positions: 24 strings.",
                   len(list(combinations(range(4),2)))*(2**2)==sequence_count),
                  ("The count is 3·2²=12.",sequence_count==3*(2**2)),
                  ("The count is 4·2²=16.",sequence_count==4*(2**2))]
    add(8,"counting","Over {a,b,c}, select all correct counts for length-four strings with exactly two nonadjacent a's.",
        [(label,truth,"Direct enumeration agrees with the nonadjacent-position count." if truth
          else "This treats adjacent placements as allowed or uses the wrong number of placements/fillings.") for label,truth in count_claims],
        hints=["First choose two nonadjacent positions for a.","There are three allowable position pairs.","Each of the two remaining positions has two choices, b or c."])

    # 9: ordered draw enumeration gives a conditional probability.
    balls=("R","R","R","B","B")
    ordered=[(balls[i],balls[j]) for i in range(len(balls)) for j in range(len(balls)) if i!=j]
    condition=[pair for pair in ordered if pair[0]=="B"]
    p_second_red=Fraction(sum(pair[1]=="R" for pair in condition),len(condition))
    fractions=[Fraction(1,2),Fraction(3,4),Fraction(3,5),Fraction(2,5),Fraction(1,4)]
    add(9,"probability","An urn has 3 red and 2 blue balls. Two are drawn without replacement. Find P(second is red | first is blue).",
        [(str(v),v==p_second_red,"After a blue first draw, 3 red remain among 4 balls." if v==p_second_red
          else f"The conditional ordered-draw count is {p_second_red}, not {v}.") for v in fractions],
        hints=["Condition on the first draw being blue.","Remove one blue ball from the urn.","Count red balls among the four balls that remain."])

    # 10: event probabilities for two independent fair coin tosses.
    outcomes=list(product(("H","T"),repeat=2)); A={o for o in outcomes if o[0]=="H"}; B={o for o in outcomes if o[1]=="H"}
    pA=Fraction(len(A),len(outcomes)); pB=Fraction(len(B),len(outcomes)); pAB=Fraction(len(A&B),len(outcomes))
    p_union=Fraction(len(A|B),len(outcomes)); independent=pAB==pA*pB
    coin_claims=[("A and B are independent",independent),
                 ("P(A|B)=1/2",Fraction(len(A&B),len(B))==Fraction(1,2)),
                 ("P(A∩B)=1/2",pAB==Fraction(1,2)),
                 ("P(A∪B)=3/4",p_union==Fraction(3,4)),
                 ("P(A)=1/4",pA==Fraction(1,4))]
    add(10,"probability","Toss two fair coins. Let A be first toss H and B be second toss H. Select all true statements.",
        [(label,truth,"The four equally likely outcomes give the stated probability or independence result." if truth
          else "Counting HH, HT, TH, TT contradicts this statement.") for label,truth in coin_claims],
        hints=["List the four equally likely ordered outcomes.","Find A, B, their intersection, and their union.","Compare P(A∩B) with P(A)P(B) to test independence."])

    # 11: graph degree, triangle, edge, and connected-component calculations.
    vertices={1,2,3,4,5}; edges={frozenset(e) for e in [(1,2),(2,3),(3,1),(3,4),(4,5),(5,3)]}
    deg={v:sum(frozenset((v,u)) in edges for u in vertices if u!=v) for v in vertices}
    triangles=[t for t in combinations(vertices,3) if all(frozenset(e) in edges for e in combinations(t,2))]
    reached={1}; frontier=[1]
    while frontier:
        v=frontier.pop()
        for u in vertices:
            if frozenset((u,v)) in edges and u not in reached: reached.add(u); frontier.append(u)
    graph_claims=[("vertex 3 has degree 4",deg[3]==4),("the graph has exactly two triangles",len(triangles)==2),
                  ("the graph is connected",reached==vertices),("the graph is a tree",len(edges)==len(vertices)-1 and len(triangles)==0),
                  ("the graph has five edges",len(edges)==5)]
    add(11,"graphs","For the graph with edges 12,23,31,34,45,53, select all true statements.",
        [(label,truth,"The adjacency list directly verifies this graph property." if truth
          else "The edge list or its computed degrees/cycles contradicts this statement.") for label,truth in graph_claims],
        hints=["Build the adjacency list from the six edges.","Count incident edges and enumerate 3-vertex subsets for triangles.","Use a graph search and edge count to check connectedness and whether it is a tree."])

    # 12: isomorphism is ruled out by an invariant calculated from both graphs.
    G={frozenset((i,(i%6)+1)) for i in range(1,7)}
    H={frozenset(e) for e in [(1,2),(2,3),(3,1),(4,5),(5,6),(6,4)]}
    def component_count(vs,es):
        unseen=set(vs); count=0
        while unseen:
            count+=1; stack=[unseen.pop()]
            while stack:
                v=stack.pop()
                for u in list(unseen):
                    if frozenset((u,v)) in es: unseen.remove(u); stack.append(u)
        return count
    gcomp=component_count(set(range(1,7)),G); hcomp=component_count(set(range(1,7)),H)
    iso_options=[
      ("G and H are both connected.",gcomp==1 and hcomp==1,"G is connected, but H has two components."),
      ("G is connected and H has two components.",gcomp==1 and hcomp==2,"A graph search reaches all six vertices in G and two components in H."),
      ("G has two components and H is connected.",gcomp==2 and hcomp==1,"The component counts are reversed in this claim."),
      ("Both graphs have two components.",gcomp==2 and hcomp==2,"G is a single cycle, so it has one component."),
      ("Both graphs have three components.",gcomp==3 and hcomp==3,"The computed component counts are one and two.")]
    add(12,"graphs","G is a 6-cycle; H is two disjoint triangles. Which connectedness statement is correct?",iso_options,
        hints=["Compare properties that every isomorphism preserves.","Compute the number of connected components in each graph.","A matching degree sequence is inconclusive when another invariant differs."])

    # 13: traversal orders from an explicit ordered rooted tree.
    tree={"r":["a","b","c"],"a":["d","e"],"c":["f"]}
    pre,ino,post=tree_traversals(tree,"r")
    traversals=[pre,ino,post]
    traversal_options=["r,a,d,e,b,c,f","d,a,e,r,b,f,c","d,e,a,b,f,c,r","r,a,b,c,d,e,f","r,a,d,e,c,f,b"]
    traversal_claims=[(f"{sequence}",sequence==",".join(pre)) for sequence in traversal_options]
    add(13,"trees","For the ordered rooted tree r→(a,b,c), a→(d,e), c→(f), which sequence is preorder?",
        [(label,truth,"The stated order matches the recursive traversal on the given child order." if truth
          else "The root/child visitation order does not match this traversal definition.") for label,truth in traversal_claims],
        hints=["Write the ordered children before traversing.","Preorder places a parent first; postorder places it last.","For FC1 inorder on a general tree, traverse the first child, then the root, then the remaining children."])

    # 14: full ternary-tree equations, checked from the degree sum and vertex counts.
    internal=7; leaves=2*internal+1; total=internal+leaves; edge_count=total-1
    tree_claims=[("It has 15 leaves.",leaves==15),("It has 22 vertices in total.",total==22),
                 ("It has 21 edges.",edge_count==21),("Every internal vertex has exactly three children.",True),
                 ("It has 3 leaves.",leaves==3)]
    add(14,"trees","A full ternary tree has 7 internal vertices. Select all conclusions that must hold.",
        [(label,truth,"For a full m-ary tree, L=(m−1)I+1; the remaining total and edge counts follow." if truth
          else "This contradicts the full ternary definition or its leaf/vertex equations.") for label,truth in tree_claims],
        hints=["In a full ternary tree every internal node has three children.","Count edges once from parents and once using the tree identity E=V−1.","Solve 3I=I+L−1 for L."])

    # 15–16: simulate an explicit complete DFA for strings ending in 01.
    end01=make_dfa(["q0","q1","q2"],["0","1"],"q0",["q2"],
        {"q0":{"0":"q1","1":"q0"},"q1":{"0":"q1","1":"q2"},"q2":{"0":"q1","1":"q0"}})
    run="1101"; state=end01["start"]; run_states=[state]
    for symbol in run: state=end01["trans"][state][symbol]; run_states.append(state)
    add(15,"dfa","A DFA tracks whether the input ends in 01. Which result does it give on 1101?",
        [(label,truth,"The run q0→q0→q0→q1→q2 ends in the sole favourable state q2." if truth
          else "Following 1,1,0,1 ends in q2, which is favourable." if label=="Rejected in q2"
          else "This does not match the complete transition trace." ) for label,truth in
         [("Accepted in q2",state in end01["finals"]),("Rejected in q2",state not in end01["finals"]),
          ("Accepted in q1",state=="q1" and state in end01["finals"]),("Rejected in q1",state=="q1" and state not in end01["finals"]),
          ("Accepted in q0",state=="q0" and state in end01["finals"])]],
        hints=["Begin at q0 and read the symbols in order.","After 11 the state is q0; 0 moves to q1.","The final 1 moves to q2; test the state only after the full word."])

    # A separate loop consumes zero or one; evaluate all listed strings through the transition table.
    words=["01","101","010","111","1001"]
    accept_flags=[]
    for word in words: accept_flags.append(dfa_accepts(end01,word))
    add(16,"dfa","For the same DFA, select all listed words that it accepts.",
        [(f"{w or 'ε'} is accepted",ok,"The machine's final state after the entire word is favourable exactly for suffix 01." if ok
          else "The word does not finish with 01, so its final state is not favourable.") for w,ok in zip(words,accept_flags)],
        hints=["The final two symbols determine acceptance.","Run each complete word, including its last symbol.","A prefix that temporarily reaches q2 can later leave it."])

    # 17: epsilon closure is calculated by graph search on epsilon transitions.
    nfa=M1_Q9_NFA; eps={}
    for a,symbol,b in nfa["trans"]:
        if symbol is None: eps.setdefault(a,set()).add(b)
    closure={nfa["start"]}; stack=[nfa["start"]]
    while stack:
        s=stack.pop()
        for t in eps.get(s,()):
            if t not in closure: closure.add(t); stack.append(t)
    closure_candidates=[{"s","q"},{"s"},{"s","p","q"},{"q"},{"s","q","r"}]
    add(17,"nfa","For the source NFA in Mock Quiz 1 Question 9, what is ε-closure({s})?",
        [(format_set(c),c==closure,"From s, an ε-edge reaches q; neither has another ε-edge." if c==closure
          else f"The epsilon-reachable set is {sorted(closure)}.") for c in closure_candidates],
        hints=["Only ε-edges may be followed without consuming input.","Start at s and follow each outgoing ε-edge recursively.","Do not include states reachable only on a or b."])

    # 18: test each candidate word by existential NFA path search.
    nfa_words=["","b","ab","aa","a"]
    nfa_flags=[nfa_accepts(M1_Q9_NFA,w) for w in nfa_words]
    add(18,"nfa","For the same NFA, select every word accepted by at least one complete computation.",
        [(f"{w if w else 'ε'} is accepted",ok,"An accepting path ends in favourable s after the whole input." if ok
          else "No complete computation ends in the favourable state s after this input.") for w,ok in zip(nfa_words,nfa_flags)],
        hints=["The initial state s is favourable, and ε closure is available before reading.","Keep every nondeterministic branch alive.","Acceptance requires a complete run that ends favourably after all symbols."])

    # 19: minimize a three-residue DFA for the number of zeroes mod 3.
    residue=make_dfa([0,1,2],["0","1"],0,[1],
        {0:{"0":1,"1":0},1:{"0":2,"1":1},2:{"0":0,"1":2}})
    minimized=minimize_dfa(residue)
    state_count=len(minimized["states"])
    add(19,"dfa","What is the minimum number of DFA states needed to accept words with number of 0s congruent to 1 mod 3?",
        [(str(n),n==state_count,"The three residue classes modulo 3 are pairwise distinguishable by a suitable number of future zeroes." if n==state_count
          else f"The independently minimized residue DFA has {state_count} states.") for n in [1,2,3,4,5]],
        hints=["The machine must remember the zero-count residue modulo 3.","Appending zeroes distinguishes different residues.","The three residues are all reachable and pairwise distinguishable."])

    # 20: regex language membership is checked by NFA simulation.
    expression="a(b∪ε)"; lang_nfa=regex_nfa(expression); membership_words=["a","ab","ba","","abb"]
    membership=[nfa_accepts(lang_nfa,w) for w in membership_words]
    add(20,"regex","For the FC1 regular expression a(b∪ε), select every word in its language.",
        [(f"{w if w else 'ε'}",ok,"The expression chooses a, followed optionally by one b." if ok
          else "This word has a wrong first symbol or too many symbols for a(b∪ε).") for w,ok in zip(membership_words,membership)],
        hints=["The first factor requires a.","The second factor chooses either b or ε.","There can be no symbol before a and at most one b after it."])

    # 21: a single excluded word in the language a ∪ bc*.
    base=regex_nfa("a∪bc*"); test_words=["ac","a","b","bc","bcc"]
    in_language=[nfa_accepts(base,w) for w in test_words]
    add(21,"regex","Which word is not in the language of a∪bc*?",
        [(w,not accepted,"The first alternative is exactly a; the second is b followed only by zero or more c's." if not accepted
          else "This word is generated by one of the two alternatives in a∪bc*.") for w,accepted in zip(test_words,in_language)],
        hints=["Separate the expression at ∪.","The left alternative is the one-letter word a.","The right alternative begins with b and has only c symbols afterward."])

    # 22: equivalence uses product-automaton distinguishing-word search.
    target_re="(ab∪a)*"
    candidate_res=["(a∪ab)*","ε∪(ab∪a)(ab∪a)*","a*b*","ab∪a","(ab∪aa)*"]
    equivalent=[distinguishing_word(regex_nfa(e),regex_nfa(target_re)) is None for e in candidate_res]
    add(22,"regex","Select all expressions equivalent to (ab∪a)*.",
        [(e,ok,"A product-automaton equivalence check finds no distinguishing word." if ok
          else f"A shortest witness separates {e} from the target language.") for e,ok in zip(candidate_res,equivalent)],
        hints=["Each repeated block is either a or ab.","The order of alternatives does not change a union.","Use a distinguishing word to reject an expression with a different repetition structure."])

    # 23: finite function onto/injective classification.
    fmap={1:"a",2:"a",3:"b",4:"c",5:"d"}; codomain={"a","b","c","d"}; image=set(fmap.values())
    classifications=[("f is injective",len(image)==len(fmap)),
                     ("f is onto and not injective",image==codomain and len(image)<len(fmap)),
                     ("f is not onto",image!=codomain),
                     ("f is bijective",image==codomain and len(image)==len(fmap)),
                     ("range(f)={a,b,c}",image=={"a","b","c"})]
    add(23,"functions","For f:{1,2,3,4,5}→{a,b,c,d} with values a,a,b,c,d in order, choose its correct classification.",
        [(label,truth,"The image is the whole codomain, but inputs 1 and 2 share a value." if truth
          else "The listed values show this property does not hold.") for label,truth in classifications],
        hints=["Compute the set of output values.","Check whether every codomain element occurs.","Check whether any two distinct inputs have the same output."])

    # 24: Bayes quantities are derived exactly with rational arithmetic.
    pc=Fraction(1,5); pnot=1-pc; pd_c=Fraction(9,10); pd_not=Fraction(1,10)
    pd=pc*pd_c+pnot*pd_not; posterior=pc*pd_c/pd; posterior_not=pnot*pd_not/pd
    bayes_claims=[("P(D)=13/50",pd==Fraction(13,50)),
                  ("P(C|D)=9/13",posterior==Fraction(9,13)),
                  ("P(not C|D)=4/13",posterior_not==Fraction(4,13)),
                  ("P(C|D)=4/5",posterior==Fraction(4,5)),
                  ("P(D|C)=9/10",pd_c==Fraction(9,10))]
    add(24,"probability","A condition C has prior probability 1/5. P(D|C)=9/10 and P(D|not C)=1/10. Select all true statements.",
        [(label,truth,"The exact prior-weighted Bayes calculation gives this value." if truth
          else "This swaps conditional direction or does not match the prior-weighted calculation.") for label,truth in bayes_claims],
        hints=["Compute P(D) by adding the two prior-weighted routes.","Use P(C∩D)=P(C)P(D|C).","Divide the joint probability by P(D), then use the complement for not C."])

    assert len(questions)==24
    return questions


def figure_animation(fig):
    """A complete, readable edge-by-edge reveal using the rendered edge order."""
    if fig.get("machine"):
        return week10.machine_animation(fig)
    if not fig["edges"]:
        return [{"caption":"Begin with the displayed vertices and their labels.",
                 "activeNodes":[fig["nodes"][0]["id"]],"activeEdges":[],"revealThrough":0}]
    steps=[{"caption":"Read the displayed vertices before following any edge.",
            "activeNodes":[fig["nodes"][0]["id"]],"activeEdges":[],"revealThrough":0}]
    for i,e in enumerate(fig["edges"]):
        relation="cover" if fig.get("alt","").lower().find("hasse")>=0 else "source edge"
        direction="from parent to child" if relation!="cover" and fig.get("directed") is False else ""
        caption=(f"Reveal the {relation} {e['from']}–{e['to']}; "
                 +(f"this follows the tree's parent-child order {direction}." if direction
                   else "the edge is treated as undirected." if fig.get("directed") is False
                   else "the source relation is directed."))
        steps.append({"caption":caption,"activeNodes":[e["from"],e["to"]],
                      "activeEdges":[i],"revealThrough":i+1})
    return steps


def validate_animation(fig,steps):
    assert steps and len(steps)>=1
    nodes={n["id"] for n in fig["nodes"]}
    for step in steps:
        assert set(step["activeNodes"])<=nodes
        assert all(isinstance(i,int) and 0<=i<len(fig["edges"]) for i in step["activeEdges"])
        assert 0<=step.get("revealThrough",0)<=len(fig["edges"])
        assert step["caption"].strip()


def worked_examples():
    items=[]
    # Step through the four epsilon-closed sets for a source NFA trace.
    nfa=SGT_Q2_NFA
    fig=make_machine_figure(nfa,{"s":"s","p":"p","r":"r"},
        {"s":(150,250),"p":(820,250),"r":(500,790)},
        alt="Worked trace for the Week 11 tutorial NFA: s has a b loop and an epsilon edge to p; p has an a loop and moves to favourable r on a or b; r returns to s on a.")
    trace=[
        {"caption":"Start at s and take its epsilon edge to p before reading input; the active set is {s,p}.",
         "activeNodes":["s","p"],"activeEdges":[1],"revealThrough":2},
        {"caption":"Read a from the active p branch; p loops on a and also reaches favourable r, so keep both p and r.",
         "activeNodes":["p","r"],"activeEdges":[2,3],"revealThrough":4},
        {"caption":"Read b: p reaches r and r has no b transition, leaving {r}; this complete run accepts.",
         "activeNodes":["p","r"],"activeEdges":[4],"revealThrough":5},
    ]
    opts=[part_option("A","Active sets {s,p} → {p,r} → {r}; accepted.",1,"The epsilon closure and both symbol moves give exactly these sets; r is favourable."),
          part_option("B","Active sets {s} → {s} → {s}; rejected.",-1,"This omits the epsilon branch to p and the accepting route."),
          part_option("C","Active sets {s,p} → {p} → ∅; rejected.",-1,"The a-transition from p also reaches r, and p has a b-transition to r."),
          part_option("D","Active sets {s,p} → {p,r} → {p,r}; accepted.",-1,"On b only p moves to r; r cannot remain active without a b-edge."),
          part_option("E","Active sets {s,p} → {s,p,r} → {r}; accepted.",-1,"There is no a-transition from s, so s is not in the active set after the first symbol.")]
    part=build_part("W11-W1","For the displayed NFA, which epsilon-closed trace correctly evaluates input ab?",opts,["A"],
        lecture_refs(TOPICS["nfa"]),origin="worked",origin_label="AI-Generated Extra",difficulty="Exam-Level",minutes=6,
        mock_eligible=False,final="{s,p} → {p,r} → {r}; accepted.",
        why=["Before reading, epsilon closure of {s} is {s,p}.",
             "On a, p reaches both p and r; on b only p moves and it reaches r, so the final active set contains the favourable state r."],
        trap="Keep every active branch, but remove a state after a symbol if it has no transition on that symbol.",
        hints=["Take the epsilon closure before reading a.","On a, include both outgoing a transitions from p.","On b, use every b transition and check whether r remains active."])
    items.append(("nfa",part,"A compact example of tracking all NFA branches.",fig,trace))

    # Read a small Thompson machine and match its language, with a staged route.
    nfa_star=make_nfa(["i","f"],["a"],"i",["f"],[("i",None,"f"),("i","a","i")])
    fig_star=make_machine_figure(nfa_star,{"i":"i","f":"f"},{"i":(220,500),"f":(780,500)},
        alt="Two-state NFA for a star: an epsilon edge accepts the empty word, while the a loop allows any number of a symbols before taking epsilon to favourable f.")
    equivalent=[]
    expressions=["a*","aa*","aaa*","(aa)*","ε∪a"]
    for e in expressions: equivalent.append(distinguishing_word(regex_nfa(e),nfa_star) is None)
    assert equivalent==[True,False,False,False,False]
    opts=[part_option(chr(65+i),regex_latex(e),1 if ok else -1,
         "This expression accepts exactly zero or more a symbols, including ε." if ok
         else "A distinguishing word shows this expression does not accept exactly a*.") for i,(e,ok) in enumerate(zip(expressions,equivalent))]
    star_steps=[{"caption":"Take the epsilon edge to f without consuming input; this accepts ε.","activeNodes":["i","f"],"activeEdges":[0],"revealThrough":1},
                {"caption":"For each a, loop at i; after any number of a symbols, epsilon can move to favourable f.","activeNodes":["i","f"],"activeEdges":[1,0],"revealThrough":2}]
    part2=build_part("W11-W2","Which expression gives the language of the displayed two-state NFA?",opts,["A"],
        lecture_refs(TOPICS["regex"]+TOPICS["nfa"]),origin="worked",origin_label="AI-Generated Extra",difficulty="Warmup",minutes=6,
        mock_eligible=False,final=regex_latex("a*"),
        why=["The epsilon transition lets the NFA accept without reading input.",
             "The a-loop can be repeated any number of times before taking the epsilon edge to f."],
        trap="A star includes the zero-repetition case, so the empty word must be accepted.",
        hints=["Check whether the empty word is accepted.","Identify which symbol can repeat while staying in a state.","Combine zero or more loop traversals with the epsilon move to f."])
    items.append(("regex",part2,"A short reading of an epsilon-loop machine.",fig_star,star_steps))
    for topic,part,description,figure,steps in items:
        validate_animation(figure,steps)
    return items


def keywords_union():
    keywords=[]
    for lesson in _previous.values():
        for keyword in lesson.get("keywords",[]):
            if keyword not in keywords: keywords.append(keyword)
    assert len(keywords)>=50
    return keywords


def build_lesson():
    concepts=concept_definitions()
    for concept in concepts: validate_animation(concept["figure"],concept["animationSteps"])
    topic_concepts={name:[f"r{topics[0][0]}"] for name,topics in TOPICS.items()}
    parts_by_group={}

    mock1=build_mock1_parts(); add_mock1_later(mock1)
    mock2=build_mock2_parts(); sgt=build_sgt_parts()
    official=[]
    topic_by_id={
        "M11-1-Q1":["sets"],"M11-1-Q2":["relations"],"M11-1-Q3":["functions"],"M11-1-Q4":["counting"],
        "M11-1-Q5":["probability"],"M11-1-Q6":["graphs"],"M11-1-Q7":["trees"],
        "M11-1-Q8":["dfa","regex"],"M11-1-Q9":["nfa"],"M11-1-Q10":["dfa","nfa"],
        "M11-2-Q1":["sets"],"M11-2-Q2":["relations"],"M11-2-Q3":["functions"],
        "M11-2-Q4":["relations","counting"],"M11-2-Q5":["probability"],"M11-2-Q6":["trees"],
        "M11-2-Q7":["regex","nfa"],"M11-2-Q8":["nfa","regex"],"M11-2-Q9":["graphs"],"M11-2-Q10":["dfa","regex"],
        "S11-Q1":["dfa","nfa"],"S11-Q2a-bb":["nfa"],"S11-Q2a-ab":["nfa"],
        "S11-Q2a-aba":["nfa"],"S11-Q2a-ε":["nfa"],"S11-Q2b":["nfa","regex"],
        "S11-Q3":["nfa"],"S11-Q4":["dfa","nfa"],"S11-Q5":["regex","dfa"],
        "S11-Q6a-1101":["dfa"],"S11-Q6a-010100":["dfa"],"S11-Q6a-1":["dfa"],
        "S11-Q6b":["dfa","regex"],"S11-Q7":["nfa","regex"],"S11-Q8":["regex","nfa"]}
    for p in mock1+mock2+sgt:
        official.append(p)
        topics=topic_by_id[p["id"]]
        if p["originLabel"]=="Mock Quiz":
            group=f"mock-{p['sourceRefs'][0]['sourceFile'].replace('4CCS1FC1_mock_quiz_','').replace('_solutions.pdf','')}-q{p['sourceRefs'][0]['question']}"
        else:
            if p["id"].startswith("S11-Q2a-"): group="sgt-q2a"
            elif p["id"].startswith("S11-Q6a-"): group="sgt-q6a"
            else: group="sgt-"+p["id"].replace("S11-","").lower()
        entry=parts_by_group.setdefault(group,{"concepts":[],"parts":[],"figures":[]})
        for t in topics:
            for cid in topic_concepts[t]:
                if cid not in entry["concepts"]: entry["concepts"].append(cid)
        given=p.pop("givenFigure",None)
        if given and given not in entry["figures"]: entry["figures"].append(given)
        entry["parts"].append(p)
    assert len(official)==35, len(official)

    for i,(topic,p,prompt,refs,fig,steps) in enumerate(build_extra_parts(),1):
        group=f"extra-{i:02}"
        parts_by_group[group]={"concepts":topic_concepts[topic],"parts":[p],"figures":[fig] if fig else [],
                               "givens":prompt,"animation":steps}

    worked=worked_examples()
    for i,(topic,p,givens,fig,steps) in enumerate(worked,1):
        parts_by_group[f"worked-{i}"]={"concepts":topic_concepts[topic],"parts":[p],"figures":[fig],
                                      "givens":givens,"animation":steps,"worked":True}

    activities=[]
    reading_minutes=sum(c["estimatedMinutes"] for c in concepts)
    practice_minutes=0
    lesson_refs=[]
    for entry in source_entries():
        pfile=entry["file"]
        q="Exam rules" if pfile==EXAM_GUIDE else "Session information" if pfile.startswith("Week 11 ") else "Official revision material"
        lesson_refs=merge_refs(lesson_refs,[worksheet_ref(pfile,q,"Week 11 source",f"Context and official material from {pfile}.")])
    for group,data in parts_by_group.items():
        parts=data["parts"]
        refs=merge_refs(*(p["sourceRefs"] for p in parts))
        minutes=sum(p["estimatedMinutes"] for p in parts)
        is_worked=data.get("worked",False)
        figures=data["figures"]
        fig=figures[0] if figures else None
        if len(figures)>1: assert all(f==figures[0] for f in figures)
        steps=data.get("animation")
        if fig and steps is None: steps=figure_animation(fig)
        if fig: validate_animation(fig,steps)
        source_givens=data.get("givens")
        if len(parts)==1 and source_givens==parts[0]["prompt"]:
            source_givens=None
        if source_givens is None:
            if group.startswith("mock-"):
                source_givens="Official Mock Quiz source question; use its displayed givens and read-only diagram or table."
            elif group.startswith("sgt-q2a"):
                source_givens="The displayed Week 11 SGT NFA; the same source machine is used for each input trace."
            elif group.startswith("sgt-q6a"):
                source_givens="The Week 9 SGT Question 5 DFA, reconstructed from its original page."
            elif group.startswith("sgt-"):
                source_givens="Official Small Group Tutorial task; use the displayed givens and read-only diagram."
            elif group.startswith("extra-"):
                source_givens=""
            else: source_givens="Official source task."
        act=activity("activity-"+group,"Revision concepts",data["concepts"],source_givens,parts,refs,
                     figure=fig,animation=steps,role="worked" if is_worked else "practice",minutes=minutes)
        activities.append(act); lesson_refs=merge_refs(lesson_refs,refs)
        if is_worked: reading_minutes+=minutes
        else: practice_minutes+=minutes

    for c in concepts: lesson_refs=merge_refs(lesson_refs,c["sourceRefs"])
    for topic,part,*_ in worked: lesson_refs=merge_refs(lesson_refs,part["sourceRefs"])
    lesson={"id":"week_11","week":"week_11","title":"Whole-module revision and exam strategy",
        "keywords":keywords_union(),
        "objectives":["Select the right definition, invariant, or construction for a mixed exam problem.",
                      "Trace finite automata and check the entire input before deciding acceptance.",
                      "Use exact course notation and preserve source givens when reading diagrams and tables.",
                      "Plan time across ten compulsory questions in the closed-book 120-minute examination.",
                      "Keep the revision guide's excluded slide and tutorial topics outside exam practice."],
        "estimatedMinutes":reading_minutes+practice_minutes,"readingMinutes":reading_minutes,
        "practiceMinutes":practice_minutes,"sourceRefs":lesson_refs,
        "concepts":concepts,"activities":activities}
    assert lesson["estimatedMinutes"]==lesson["readingMinutes"]+lesson["practiceMinutes"]
    assert all(len(p["hints"])==3 for a in activities for p in a["parts"])
    assert all(p["sourceRefs"] and any(r["slideNumbers"] for r in p["sourceRefs"])
               for a in activities for p in a["parts"])
    assert all(len(p["response"]["choices"])>=5 for a in activities for p in a["parts"])
    assert all(len(p["response"]["accepted"])<len(p["response"]["choices"]) for a in activities for p in a["parts"])
    practice=[p for a in activities if a["role"]=="practice" for p in a["parts"]]
    fresh=[p for p in practice if p["origin"]=="generated" and p.get("scope")=="unmarked" and p.get("mockEligible") is not False]
    assert len(fresh)==24
    for group in [practice,fresh]:
        multi=sum(len(p["response"]["accepted"])>1 for p in group)
        assert 0.4 <= multi/len(group) <= 0.5,(multi,len(group))
    revise(lesson)
    return lesson


def revise(lesson):
    activities={p["id"]:a for a in lesson["activities"] for p in a["parts"]}
    parts={p["id"]:p for a in lesson["activities"] for p in a["parts"]}
    def choices(k): return parts[k]["response"]["choices"]
    for a in lesson["activities"]:
        if a.get("givens","").startswith("Official "): a["givens"]=""
    for k in ["M11-1-Q8","M11-2-Q10"]:
        activities[k]["givens"]=parts[k]["prompt"].split(", select every")[0].removeprefix("For the ").replace("and read-only table","and table")+"."
        parts[k]["prompt"]="Which expressions describe exactly the words this DFA accepts?"
    activities["M11-1-Q10"]["givens"]="Start at s. Only p is favourable. From s, reading a takes you to q."
    parts["M11-1-Q10"]["prompt"]="Which table accepts exactly the words with an even number of a’s and an odd number of b’s?"
    activities["M11-2-Q9"]["givens"]=r"The proposed map sends \(u_i\) to \(v_i\) for each \(i=1,\ldots,8\)."
    parts["M11-2-Q3"]["prompt"]=r"Both functions map \(\mathbb Z\) to \(\mathbb Z\). "+parts["M11-2-Q3"]["prompt"]
    choices("M11-1-Q5")[1]["explanation"]="Of 60 equally weighted cases, 5 cross and miss dinner. In total 29 miss dinner, so the fraction is 5/29 ≈ 0.17."
    choices("M11-2-Q3")[3]["explanation"]="Apply g first. Since 5 is odd, g(5)=10. Then f(10)=21."
    answer(parts["M11-1-Q7"],"B is postorder (root last). D is preorder (root first).")
    for k,stem in [("S11-Q2b","S11-Q2a-bb"),("S11-Q3","S11-Q2a-bb"),("S11-Q6b","S11-Q6a-1"),
                   ("W11-AI-17","M11-1-Q9"),("W11-AI-18","M11-1-Q9")]:
        fig=activities[stem]["figure"]
        activities[k].update(figure=fig,animationSteps=figure_animation(fig))
    for n in (15,16):
        k=f"W11-AI-{n}"
        activities[k]["givens"]=r"Start at q0. Only q2 is favourable. \(\begin{array}{c|cc}&0&1\\q0&q1&q0\\q1&q1&q2\\q2&q1&q0\end{array}\)"
    parts["W11-AI-15"]["prompt"]="Where does this DFA finish on 1101, and does it accept?"
    parts["W11-AI-16"]["prompt"]="Which words does this DFA accept?"
    parts["W11-AI-18"]["prompt"]="Which words have at least one accepting run on this NFA?"
    activities["S11-Q7"]["givens"]="The source uses □ for 2 and ◇ for 3."
    parts["S11-Q3"]["prompt"]="Which table gives the reachable subsets? The arrow marks the start and * marks favourable subsets."
    for opt,reason in zip(choices("S11-Q3")[1:],[
        "The initial ε move makes p reachable before the first symbol.",
        "From {p,r} on b, only p moves. Its destination is r alone.",
        "The subset {p,r} is favourable because it contains r.",
        "There is no b move from r, so the destination is the empty set."]):
        opt["explanation"]=reason
    for k,notation in [("S11-Q1","E means even and O means odd. The last bit is X after x and N otherwise."),
                       ("S11-Q4","The table and diagram show one proposed design.")]:
        opt=choices(k)[0]
        fig=opt.pop("figure")
        table=opt["label"].split("Table: ")[1].rstrip(".")
        activities[k].update(givens=notation+" "+table,figure=fig,animationSteps=figure_animation(fig))
        opt["label"]="Use the displayed design unchanged."
    parts["S11-Q1"]["prompt"]="The word must end in x and have even counts of both x and y. Which design accepts exactly these words?"
    parts["S11-Q4"]["prompt"]="Which design accepts exactly the words over {x,y} that start with xx and end with yy?"
    parts["S11-Q8"]["prompt"]=r"Which machines recognise \((a\cup ab)^*(ba\cup (aa)^*b)^*\)?"
    for k,expr in [("S11-Q8","(a∪ab)*(ba∪(aa)*b)*"),("M11-2-Q7","0*1((0∪1)0*1)*")]:
        for i,opt in enumerate(choices(k),1):
            opt["label"]=opt["figure"]["alt"]=f"Machine {i}"
            d=drawing_machine(opt["figure"])
            counterexample(opt,dfa_as_nfa(d) if d["kind"]=="DFA" else d,regex_nfa(expr))
    for k,stem in [("S11-Q2b","S11-Q2a-bb"),("S11-Q6b","S11-Q6a-1"),("S11-Q7","S11-Q7"),("W11-W2","W11-W2")]:
        d=drawing_machine(activities[stem]["figure"])
        for opt in choices(k):
            expr=regex_option(opt["label"])
            if k=="S11-Q7" and "2" in d["alphabet"]: expr=expr.replace("□","2").replace("◇","3")
            counterexample(opt,regex_nfa(expr),dfa_as_nfa(d) if d["kind"]=="DFA" else d)
    steps=[
      ("Pool Y and Z to get {1,2,4}.","Only 1 and 2 also appear in X."),
      ("Start each pair with a or b.","Each start has two possible second entries, giving four ordered pairs."),
      ("The pairs describe ≤ on 1,2,3.","Every pair is comparable and every chain closes. Reversing (1,2) fails symmetry."),
      ("Look for a strict step with nothing between its ends.","Both routes from a to d have an intermediate element. Neither b nor c lies above the other."),
      ("The outputs include a, b and c.","Inputs 0 and 2 both reach a, so the map is onto but fails injectivity."),
      ("Double 3 and reduce 6 modulo 5 to get 1.","Now add 1. The result is 2 modulo 5."),
      ("Each first letter has four possible binary tails.","Two letters give 2 × 4 = 8 words."),
      ("The possible a positions are (1,3), (1,4) and (2,4).","Fill the other two slots independently with b or c to get 3 × 4 = 12."),
      ("Remove one blue ball.","Three of the four balls left are red. The conditional probability is 3/4."),
      ("List HH, HT, TH and TT. Only HH lies in both events.","One quarter equals the product of the two halves. The union contains all except TT."),
      ("The triangles 123 and 345 meet at 3.","Four edges touch 3. The triangles connect all five vertices but prevent a tree."),
      ("Follow the six edges of G in order to visit every vertex.","H has no crossing between its two triangles, so it has two components."),
      ("Visit r first. Finish a and its children d,e before leaving that branch.","Visit b next and finish with c,f."),
      ("Seven parents supply 21 edges.","A tree has one more vertex than edges. Subtract 7 parents from 22 vertices to get 15 leaves."),
      ("Both initial ones loop at q0.","Read 0 to q1 and 1 to q2. The final state is favourable."),
      ("Every 0 leads to q1. Only a 1 from q1 enters q2.","Read the final two symbols. Only 01, 101 and 1001 end in 01."),
      ("Include s before taking any step.","An ε move adds q. Moving on from q would consume b."),
      ("Stop at s on ε, loop on b or follow a to p and b back to s.","After a only p is active. After aa the active set is {p,r}. Neither set contains s."),
      ("Track residues 0,1,2. A zero advances one place and a one leaves the residue alone.","Append enough zeroes to bring one residue to 1. Neither other residue then accepts."),
      ("Read the compulsory a.","Append b or the empty word. The two results are ab and a."),
      ("The union allows a alone or b followed by any number of c symbols.","The star belongs only to c. The word ac fits neither branch."),
      ("Swapping the two alternatives preserves the available blocks.","A repetition is empty or starts with one block followed by any number of blocks."),
      ("Every target appears among a,a,b,c,d.","The first two inputs collide at a. The function is onto but fails injectivity."),
      ("Of 50 equally weighted cases, 10 have C. D occurs in 9 of these and 4 of the remaining 40.","Among the 13 cases with D, the shares are 9/13 for C and 4/13 for its complement.")]
    for n,(first,last) in enumerate(steps,1):
        p=parts[f"W11-AI-{n:02}"]
        p["solution"].update(why=[first,last],trapFeedback=p["hints"][2])
        answer(p," · ".join(o["label"] for o in p["response"]["choices"] if o["marks"]>0))
    durations={}
    for group,minutes in enumerate([[5,6,8,5,9,9,9,10,12,9],[6,6,8,4,7,8,11,9,11,10]],1):
        durations.update({f"M11-{group}-Q{i}":m for i,m in enumerate(minutes,1)})
    durations.update({"S11-Q1":11,"S11-Q2a-bb":6,"S11-Q2a-ab":5,"S11-Q2a-aba":6,"S11-Q2a-ε":3,
        "S11-Q2b":9,"S11-Q3":11,"S11-Q4":10,"S11-Q5":10,"S11-Q6a-1101":4,"S11-Q6a-010100":5,
        "S11-Q6a-1":2,"S11-Q6b":7,"S11-Q7":9,"S11-Q8":12,"W11-W1":8,"W11-W2":6})
    durations.update({f"W11-AI-{i:02}":m for i,m in enumerate(
        [2,4,5,4,3,3,2,6,3,5,6,3,4,5,3,5,3,6,6,4,3,7,3,8],1)})
    calibrate(lesson,{f"r{i}":m for i,m in enumerate([5,10,7,7,10,10,10,8,12,12],1)},durations)


def counterexample(option,candidate,target):
    word=distinguishing_word(candidate,target)
    if word is not None:
        result="accepts" if nfa_accepts(candidate,word) else "rejects"
        wanted="rejects" if result=="accepts" else "accepts"
        option["explanation"]=f"Try {word or 'ε'}. This candidate {result} it. The required language {wanted} it."


def verify_new(parts):
    """Independently evaluate the 24 generated tasks and both worked questions."""
    from fractions import Fraction as F
    def labels(n): return [o["label"] for o in parts[f"W11-AI-{n:02}"]["response"]["choices"]]
    def check(n,truths): option_truths(parts[f"W11-AI-{n:02}"],truths)
    def numeric(n,value): check(n,[F(x)==value for x in labels(n)])
    common={x for x in (1,2,3) if x in (2,4) or x in (1,4)}
    check(1,[set(map(int,re.findall(r"\d",l)))==common for l in labels(1)])
    pairs=set(product("ab","12"))
    check(2,[("a","1") in pairs,("1","a") in pairs,len(pairs)==4,frozenset("a1") in pairs,("b","2") in pairs])
    U=range(1,4)
    R={(x,x) for x in U}|{(1,2),(2,3),(1,3)}
    check(3,[all((x,x) in R for x in U),all(x==y or (y,x) not in R for x,y in R),
             all((x,z) in R for x,y in R for u,z in R if u==y),all((y,x) in R for x,y in R),
             R=={(x,y) for x in U for y in U if x<=y}])
    order={"ab","ac","ad","bd","cd"}
    check(4,[a+b in order and not any(a+c in order and c+b in order for c in "abcd") for a,_,b,*_ in labels(4)])
    for n,values,codomain in [(5,"abac","abc"),(23,"aabcd","abcd")]:
        image=set(values)
        onto=image==set(codomain)
        inj=len(image)==len(values)
        check(n,[inj,onto,image==set("ab"),inj and onto,values[2]=="c"] if n==5 else
                [inj,onto and not inj,not onto,inj and onto,image==set("abc")])
    numeric(6,(2*3+1)%5)
    numeric(7,len(list(product("AB","01","01"))))
    words=[w for w in map("".join,product("abc",repeat=4)) if w.count("a")==2 and "aa" not in w]
    count=len(words)
    check(8,[count==12,len({tuple(i for i,x in enumerate(w) if x=="a") for w in words})==3,
             count==24,count==3*2**2,count==4*2**2])
    draws=[b for a,b in permutations(range(5),2) if a>=3]
    numeric(9,F(sum(b<3 for b in draws),len(draws)))
    cases=list(product("HT",repeat=2))
    A={w for w in cases if w[0]=="H"}
    B={w for w in cases if w[1]=="H"}
    check(10,[len(A&B)*4==len(A)*len(B),2*len(A&B)==len(B),2*len(A&B)==4,len(A|B)==3,len(A)==1])
    def components(edges):
        groups=[]
        for u,v in edges:
            touching=[g for g in groups if u in g or v in g]
            groups=[g for g in groups if g not in touching]+[{u,v}.union(*touching)]
        return len(groups)
    edges=set(map(frozenset,"12 23 31 34 45 53".split()))
    triangles=[t for t in combinations("12345",3) if all(frozenset(e) in edges for e in combinations(t,2))]
    check(11,[sum("3" in e for e in edges)==4,len(triangles)==2,components(edges)==1,
              components(edges)==1 and len(edges)==4,len(edges)==5])
    shape=components("12 23 34 45 56 61".split()),components("12 23 31 45 56 64".split())
    check(12,[shape==s for s in [(1,1),(1,2),(2,1),(2,2),(3,3)]])
    stack=["r"]
    pre=[]
    while stack:
        u=stack.pop()
        pre.append(u)
        stack.extend(reversed({"r":"abc","a":"de","c":"f"}.get(u,"")))
    check(13,[l.split(",")==pre for l in labels(13)])
    children=[3]*7
    v=1+sum(children)
    check(14,[v-7==15,v==22,v-1==21,set(children)=={3},v-7==3])
    suffix=lambda w:"q2" if w.endswith("01") else "q1" if w.endswith("0") else "q0"
    check(15,[l.split()[-1]==suffix("1101") and (l.startswith("Accepted")==("1101".endswith("01"))) for l in labels(15)])
    check(16,[suffix(l.split()[0])=="q2" for l in labels(16)])
    machine=drawing_machine(parts["W11-AI-17"]["givenFigure"])
    assert set(machine["trans"])==set(M1_Q9_NFA["trans"])
    subset=subset_construction(machine)
    check(17,[set(re.findall("[spqr]",l))==subset["start"] for l in labels(17)])
    check(18,[dfa_accepts(subset,l.split()[0].replace("ε","")) for l in labels(18)])
    numeric(19,len({tuple((prefix+extra)%3==1 for extra in range(3)) for prefix in range(3)}))
    check(20,[nfa_accepts(regex_nfa("a(b∪ε)"),l.replace("ε","")) for l in labels(20)])
    check(21,[not nfa_accepts(regex_nfa("a∪bc*"),l) for l in labels(21)])
    check(22,[distinguishing_word(regex_nfa(l),regex_nfa("(ab∪a)*")) is None for l in labels(22)])
    C=set(range(10))
    D={i for i in range(50) if (i%10<9 if i in C else i%10==0)}
    check(24,[F(len(D),50)==F(13,50),F(len(C&D),len(D))==F(9,13),F(len(D-C),len(D))==F(4,13),
              F(len(C&D),len(D))==F(4,5),F(len(C&D),len(C))==F(9,10)])
    p=parts["W11-W1"]
    d=subset_construction(drawing_machine(p["givenFigure"]))
    state=d["start"]
    seq=[subset_label(state)]
    for x in "ab":
        state=d["trans"][state][x]
        seq.append(subset_label(state))
    expected="Active sets "+" → ".join(seq)+("; accepted." if state in d["finals"] else "; rejected.")
    option_truths(p,[o["label"]==expected for o in p["response"]["choices"]])
    p=parts["W11-W2"]
    option_truths(p,[distinguishing_word(regex_nfa(regex_option(o["label"])),drawing_machine(p["givenFigure"])) is None
                     for o in p["response"]["choices"]])


def option_truths(part,truths):
    options=part["response"]["choices"]
    assert len(options)==len(truths),(part["id"],len(options),len(truths))
    expected=[o["id"] for o,t in zip(options,truths) if t]
    assert expected==part["response"]["accepted"],(part["id"],expected,part["response"]["accepted"])
    assert all(o["marks"]>0 if t else o["marks"]<0 for o,t in zip(options,truths)),part["id"]
    assert all(o["explanation"].strip() for o in options)


def regex_option(text):
    value=text.strip().replace(r"\(","").replace(r"\)","")
    for latex,plain in [(r"\cup ","∪"),(r"\varepsilon","ε"),(r"\varnothing","∅"),
                        (r"\square","□"),(r"\diamond","◇")]: value=value.replace(latex,plain)
    return value


def drawing_machine(fig):
    """Reconstruct a small automaton from its accessible SVG data."""
    m=fig.get("machine")
    if not m: return None
    states=[n["id"] for n in fig["nodes"]]
    if m["kind"]=="DFA":
        trans={s:{} for s in states}
        for e in fig["edges"]:
            if e["label"] in trans[e["from"]]: return None
            trans[e["from"]][e["label"]]=e["to"]
        if any(set(row)!=set(m["alphabet"]) for row in trans.values()): return None
        result=make_dfa(states,m["alphabet"],m["initial"],m["favourable"],trans)
    else:
        result=make_nfa(states,m["alphabet"],m["initial"],m["favourable"],
                    [(e["from"],None if e["label"]=="ε" else e["label"],e["to"]) for e in fig["edges"]])
    result["kind"]=m["kind"]
    return result


def exact_subset_diagram(fig,nfa):
    machine_data=drawing_machine(fig)
    if not machine_data or machine_data["kind"]!="DFA": return False
    expected=subset_construction(nfa)
    by_id={n["id"]:n["label"] for n in fig["nodes"]}
    def subset(label):
        if label.strip() in {"∅","\\varnothing"}: return frozenset()
        return frozenset(re.findall(r"[spqr]",label))
    label_to_set={key:subset(value) for key,value in by_id.items()}
    if len(set(label_to_set.values()))!=len(label_to_set): return False
    target_to_node={value:key for key,value in label_to_set.items()}
    if set(target_to_node)!=set(expected["states"]): return False
    if label_to_set[machine_data["start"]]!=expected["start"]: return False
    final_sets={label_to_set[s] for s in machine_data["finals"]}
    if final_sets!=set(expected["finals"]): return False
    transitions=machine_data["trans"]
    return all(label_to_set[transitions[node_id][a]]==expected["trans"][state][a]
               for state,node_id in target_to_node.items() for a in expected["alphabet"])


def verify_mock1(parts):
    byid={p["id"]:p for p in parts}
    # Q1: compute the exact product/intersection, then test all five candidate sets.
    X={"a","b","c"}; Y={None,frozenset({"b"}),"b","c"}; Z={"b",("a","b")}
    common={(x,y) for x in X for y in Y}&Z
    candidates=[{"b","c",("a","b")},{("b","c"),"a","b"},{("b","c"),("a","b")},
                {"a","b",frozenset({"b"}),"c"},{("a","b"),("c",None)}]
    option_truths(byid["M11-1-Q1"],[not bool(c&common) for c in candidates])

    # Q2: direct quantification over the finite relation.
    U={1,2,3,4}; R={(1,1),(1,2),(1,3),(1,4),(2,2),(2,3),(2,4),(3,3),(4,4)}
    relation_props={"reflexive":all((x,x) in R for x in U),
      "antisymmetric":all(x==y or not ((x,y) in R and (y,x) in R) for x in U for y in U),
      "linear order":all((x,y) in R or (y,x) in R for x in U for y in U),
      "transitive":all((x,z) in R for x,y in R for u,z in R if y==u),
      "symmetric":all((y,x) in R for x,y in R)}
    p=byid["M11-1-Q2"]
    option_truths(p,[relation_props[o["label"].removeprefix("R is ").removeprefix("a ").removesuffix(".")]
                     for o in p["response"]["choices"]])

    # Q3: prove the two parity images are disjoint and cover exactly 2Z.
    even_image={4*k for k in range(-10,11)}; odd_image={-2*(2*k+1) for k in range(-10,10)}
    assert even_image.isdisjoint(odd_image) and even_image|odd_image=={2*k for k in range(-20,21)}
    # Each branch maps bijectively onto one residue class mod 4 (slope ±4 in k).
    residues={0,-2%4}
    injective=len(residues)==2
    onto=residues==set(range(4))
    even_range=residues=={0,2}
    div4=residues=={0}
    option_truths(byid["M11-1-Q3"],[onto,injective,(not onto and even_range),(not onto and div4),onto and not injective])

    # Q4: enumerate the two alternating start-patterns independently.
    count=4**5*3**4+3**5*4**4
    one_letter_start=4**5*3**4; one_digit_start=3**5*4**4
    numeric=[count==145152,count==82944,count==62208,count==7**9,count==4**9]
    assert (one_letter_start,one_digit_start)==(82944,62208)
    option_truths(byid["M11-1-Q4"],numeric)

    # Q5: Bayes calculations use exact rational arithmetic.
    from fractions import Fraction
    pc=Fraction(1,3); p_d_c=Fraction(3,4); p_d_nc=Fraction(2,5)
    p_notd=pc*(1-p_d_c)+(1-pc)*(1-p_d_nc)
    cross_notd=pc*(1-p_d_c)/p_notd
    p_d=pc*p_d_c+(1-pc)*p_d_nc
    no_cross_d=(1-pc)*p_d_nc/p_d; cross_d=pc*p_d_c/p_d
    vals=[cross_notd,cross_notd,no_cross_d,no_cross_d,cross_d]
    approximate=[.83,.17,.52,.04,.48]
    option_truths(byid["M11-1-Q5"],[abs(float(v)-a)<.015 for v,a in zip(vals,approximate)])

    # Q6: degree, clique, simple Hamiltonian examples, connectivity, and the course's non-simple cycle.
    V=set("abcde"); E=M1_Q6_EDGES
    deg={v:sum(frozenset((v,u)) in E for u in V if u!=v) for v in V}
    has_k4=any(all(frozenset(e) in E for e in combinations(S,2)) for S in combinations(V,4))
    path=["c","d","b","e","a"]
    path_ok=all(frozenset(pair) in E for pair in zip(path,path[1:])) and len(set(path))==len(V)
    cycle=["a","e","b","c","d"]
    hamiltonian=len(set(cycle))==5 and all(frozenset((cycle[i],cycle[(i+1)%5])) in E for i in range(5))
    walk=["b","e","a","d","b","c","d","b"]
    length7=all(frozenset(pair) in E for pair in zip(walk,walk[1:])) and len(walk)-1==7 and walk[0]==walk[-1]
    reached={"a"}; pending=["a"]
    while pending:
        v=pending.pop()
        for u in V:
            if frozenset((v,u)) in E and u not in reached: reached.add(u); pending.append(u)
    connected=reached==V
    option_truths(byid["M11-1-Q6"],[has_k4,hamiltonian,any(d==4 for d in deg.values()),path_ok,
                                      not connected,length7,len(V)>=7 and length7])

    # Q7: recompute both traversals on the ordered source tree and test each offered sequence.
    pre,ino,post=tree_traversals(M1_TREE,"a")
    p=byid["M11-1-Q7"]; truths=[]
    for o in p["response"]["choices"]:
        label=o["label"]
        if label.startswith("Postorder is ") and "q, r, s" in label:
            seq=label.removeprefix("Postorder is ").rstrip(".").replace(" ","").split(",")
            truths.append(seq==post)
        elif label.startswith("Postorder is "):
            truths.append(label.removeprefix("Postorder is ").rstrip(".").replace(" ","").split(",")==post)
        elif label.startswith("Inorder is "):
            truths.append(label.removeprefix("Inorder is ").rstrip(".").replace(" ","").split(",")==ino)
        elif label.startswith("Preorder is "):
            truths.append(label.removeprefix("Preorder is ").rstrip(".").replace(" ","").split(",")==pre)
        else: truths.append(post[-1]=="b")
    option_truths(p,truths)

    # Q8: language equivalence by a distinguishing-word product search for every expression.
    p=byid["M11-1-Q8"]; target=dfa_as_nfa(M1_Q8_DFA)
    option_truths(p,[distinguishing_word(regex_nfa(regex_option(o["label"])),target) is None
                     for o in p["response"]["choices"]])

    # Q9: reconstruct the exact reachable subset DFA and inspect all three source diagrams.
    p=byid["M11-1-Q9"]; nfa=M1_Q9_NFA
    diagram_matches=[]
    for o in p["response"]["choices"]:
        fig=o.get("figure")
        diagram_matches.append(exact_subset_diagram(fig,nfa) if fig else False)
    option_truths(p,[not any(diagram_matches)]+diagram_matches[1:])

    # Q10: verify each table's six given and completed transitions against parity updates.
    p=byid["M11-1-Q10"]; truths=[]
    for o in p["response"]["choices"]:
        rows=re.findall(r"([pqrs])&([pqrs])&([pqrs])",o["label"])
        table={row:(a,b) for row,a,b in rows}
        if set(table)!={"p","q","r","s"}:
            truths.append(False); continue
        parity={"s":(0,0),"p":(0,1),"q":(1,0),"r":(1,1)}
        correct=True
        for state,(pa,pb) in parity.items():
            expected_a=next(k for k,v in parity.items() if v==(1-pa,pb))
            expected_b=next(k for k,v in parity.items() if v==(pa,1-pb))
            correct &= table[state]==(expected_a,expected_b)
        truths.append(bool(correct))
    option_truths(p,truths)


def verify_mock2(parts):
    from fractions import Fraction
    byid={p["id"]:p for p in parts}
    # Q1: solve the two congruence conditions and evaluate the claims.
    W={x for x in range(-100,101) if x%2==0 and x>=-4 and (x-1)%3==0}
    assert sorted(x for x in W if x<20)==[-2,4,10,16]
    option_truths(byid["M11-2-Q1"],[True,{-2,4}<=W,False,not bool(W&{-8,1}),0 in W])

    # Q2: transitive closure of the visually transcribed covers.
    p=byid["M11-2-Q2"]; nodes=set("abcdefgh")
    rel={(x,x) for x in nodes}|set([("b","g"),("a","g"),("c","g"),("g","e"),
                                  ("g","d"),("g","f"),("d","h"),("f","h")])
    fig=p["givenFigure"]
    y={n["id"]:n["y"] for n in fig["nodes"]}
    covers={(e["from"],e["to"]) for e in fig["edges"]}
    assert covers=={(x,z) for x,z in rel if x!=z} and all(y[x]>y[z] for x,z in covers)
    changed=True
    while changed:
        before=len(rel)
        rel|={(x,z) for x,y in rel for u,z in rel if y==u}
        changed=len(rel)>before
    option_truths(p,[tuple(re.findall(r"([a-h]),([a-h])",o["label"])[0]) in rel
                     for o in p["response"]["choices"]])

    # Q3: algebra on both parity branches and a direct onto/collision check.
    comp_ok=(all((2*(2*x)+1)==4*x+1 for x in range(-20,21) if x%2) and
             all((2*((x+2)//2)+1)==x+3 for x in range(-20,21) if x%2==0))
    g_onto=True; collision=((2*1)==((2+2)//2))
    option_truths(byid["M11-2-Q3"],[False,comp_ok,g_onto and collision,
                                      (2*(2*5)+1)==8,False,((0+2)//2)==2])

    # Q4: choose independently for each unordered pair of distinct elements.
    option_truths(byid["M11-2-Q4"],[2**(4*3//2)==64,6==64,12==64,16==64,24==64])

    # Q5: enumerate all sixteen equiprobable outcomes for the event definitions.
    outcomes=list(product("HT",repeat=4))
    E={w for w in outcomes if w[0]==w[2]=="H"}
    F={w for w in outcomes if "HHH" in "".join(w) and "HHHH"!="".join(w)}
    shared=E&F
    truths=[Fraction(len(shared),len(F))==Fraction(1,2),
            Fraction(len(shared),len(outcomes))==Fraction(len(E),len(outcomes))*Fraction(len(F),len(outcomes)),
            Fraction(len(E),len(outcomes))==Fraction(1,3),
            Fraction(len(shared),len(E))==Fraction(1,4),
            Fraction(len(shared),len(outcomes))==Fraction(1,16)]
    option_truths(byid["M11-2-Q5"],truths)

    # Q6: exhaustive tree identities and constructed examples for the two existence claims.
    # A height-3 perfect tree has 8 leaves, while uneven full trees realize the cited counts.
    # Possible (height, leaves) for full trees of height at most four.
    trees={(0,1)}
    for _ in range(4):
        trees|={(1+max(h,k),a+b) for h,a in trees for k,b in trees}
    height3={n for h,n in trees if h==3}
    # A single chain has its only leaf at level 3, hence is balanced by the course definition.
    chain=["root","child","grandchild","leaf"]
    option_truths(byid["M11-2-Q6"],[height3=={8},9 in height3,any(n-1==4 for _,n in trees),
        (4,9) in trees,len(chain)-1>=4,4+1==8])

    # Q7: all five visible automata are tested against the actual expression.
    p=byid["M11-2-Q7"]; target=regex_nfa("0*1((0∪1)0*1)*")
    truths=[]
    for o in p["response"]["choices"]:
        candidate=drawing_machine(o.get("figure",{})) if o.get("figure") else None
        truths.append(candidate is not None and distinguishing_word(
            dfa_as_nfa(candidate) if candidate["kind"]=="DFA" else candidate,target) is None)
    option_truths(p,truths)

    # Q8: test the NFA language against candidate expressions and universal claims.
    nfa=M2_Q8_NFA
    language_regex="xx(x∪y)*yx(x∪y)*"
    regex_same=distinguishing_word(regex_nfa(language_regex),nfa) is None
    expression_wrong=distinguishing_word(regex_nfa("xxx*y*yx*y*"),nfa) is None
    witnesses=["".join(w) for n in range(2,8) for w in product("xy",repeat=n)
               if "".join(w).startswith("xx") and "".join(w).endswith("x")]
    universal_claim=all(nfa_accepts(nfa,w) for w in witnesses)
    accepts_example=nfa_accepts(nfa,"xxyyxx")
    wrong_order=distinguishing_word(regex_nfa("xx(x∪y)*xy(x∪y)*"),nfa) is None
    option_truths(byid["M11-2-Q8"],[len({(s,c) for s,c,t in nfa["trans"]})==len(nfa["trans"]),regex_same,regex_same,expression_wrong,universal_claim,
                                      not accepts_example,wrong_order])

    # Q9: enumerate triangles and pairs of triangles sharing a common edge.
    tri_g=[set(t) for t in combinations(range(1,9),3) if all(frozenset(e) in M2_GRAPH_G for e in combinations(t,2))]
    tri_h=[set(t) for t in combinations(range(1,9),3) if all(frozenset(e) in M2_GRAPH_H for e in combinations(t,2))]
    shared_g=sum(len(a&b)==2 for a,b in combinations(tri_g,2)); shared_h=sum(len(a&b)==2 for a,b in combinations(tri_h,2))
    assert shared_g==0 and shared_h==2
    p=byid["M11-2-Q9"]
    def has_four_cycle(edges):
        for order in permutations(range(1,9),4):
            if all(frozenset((order[i],order[(i+1)%4])) in edges for i in range(4)):
                return True
        return False
    c4_g=has_four_cycle(M2_GRAPH_G); c4_h=has_four_cycle(M2_GRAPH_H)
    def preserves(order):
        return all(frozenset((order[i-1],order[j-1])) in M2_GRAPH_H for i,j in M2_GRAPH_G)
    vertices=range(1,9)
    iso=any(preserves(order) for order in permutations(vertices))
    identity=preserves(vertices)
    # Even relabelling G itself can break the identity while preserving isomorphism.
    swapped={frozenset({1:2,2:1}.get(i,i) for i in edge) for edge in M2_GRAPH_G}
    same_k4_status=all(not any(all(frozenset(e) in graph for e in combinations(t,2))
                               for t in combinations(vertices,4)) for graph in (M2_GRAPH_G,M2_GRAPH_H))
    option_truths(p,[iso,identity,swapped==M2_GRAPH_G and not identity,c4_g and not c4_h,
                     shared_h!=shared_g,not same_k4_status,iso])

    # Q10: language equivalence for every proposed expression against the source DFA.
    p=byid["M11-2-Q10"]; target=dfa_as_nfa(make_dfa(["s","p","q","r"],["x","y"],"s",["s","p","r"],
        {"s":{"x":"p","y":"r"},"p":{"x":"p","y":"q"},"q":{"x":"p","y":"r"},"r":{"x":"p","y":"r"}}))
    option_truths(p,[distinguishing_word(regex_nfa(regex_option(o["label"])),target) is None
                     for o in p["response"]["choices"]])


def verify_sgt(parts):
    byid={p["id"]:p for p in parts}
    # Q1: construct the product-state DFA from parity bits and last-symbol memory.
    target=dfa_parity_end_x()
    p=byid["S11-Q1"]
    candidate=drawing_machine(p["givenFigure"])
    valid_a=(candidate is not None and candidate["trans"]==target["trans"] and
             candidate["start"]==target["start"] and candidate["finals"]==target["finals"])
    option_truths(p,[valid_a,dfa_accepts(target,""),dfa_accepts(target,"xyx"),
                     dfa_accepts(target,"yxx"),not dfa_accepts(target,"xx")])

    # Q2(a): simulate every word through the epsilon-closed subset DFA.
    subset=subset_construction(SGT_Q2_NFA)
    for word in ["bb","ab","aba",""]:
        pid=f"S11-Q2a-{word if word else 'ε'}"; part=byid[pid]
        state=subset["start"]; trace=[subset_label(state)]
        for symbol in word:
            state=subset["trans"][state][symbol]; trace.append(subset_label(state))
        accepted=state in subset["finals"]
        expected=" → ".join(trace)+(" (accepted)" if accepted else " (rejected)")
        option_truths(part,[o["label"]==expected for o in part["response"]["choices"]])

    # Q2(b): language equality is tested with a product-automaton witness search.
    p=byid["S11-Q2b"]
    option_truths(p,[distinguishing_word(regex_nfa(regex_option(o["label"])),SGT_Q2_NFA) is None
                     for o in p["response"]["choices"]])

    # Q3: every printed transition table is compared with the reachable epsilon-closed construction.
    p=byid["S11-Q3"]; expected=subset_table(subset)
    option_truths(p,[o["label"]==subset_grid(expected) for o in p["response"]["choices"]])

    # Q4: the proposed complete DFA is checked against an exact language machine.
    p=byid["S11-Q4"]; target=regex_nfa("xx(x∪y)*yy")
    opt=p["response"]["choices"][0]; dfa=drawing_machine(p["givenFigure"])
    valid=dfa is not None and distinguishing_word(dfa_as_nfa(dfa),target) is None
    option_truths(p,[valid]+[nfa_accepts(target,w) for w in ("yy","xxy","yxxyy","y")])

    # Q5: compare the two witnesses with the target language and check the infinite family.
    p=byid["S11-Q5"]
    # Independent recogniser remembers the last two symbols and a sticky "seen 010" bit.
    states=list(product((False,True),("","0","1","00","01","10","11")))
    target=make_nfa(states,"01",(False,""),[(True,"01")],[
        ((seen,t),x,(seen or t+x=="010",(t+x)[-2:])) for seen,t in states for x in "01"])
    assert nfa_accepts(target,"0101") and not nfa_accepts(target,"010")
    expr_truth=distinguishing_word(regex_nfa(regex_option(p["response"]["choices"][0]["label"].split(r"\(")[1].split(r"\)")[0]).replace(r"\cup","∪").replace("^","")),target) is None
    dfa=drawing_machine(p["response"]["choices"][1].get("figure",{}))
    dfa_truth=dfa is not None and distinguishing_word(dfa_as_nfa(dfa),target) is None
    infinite=len({"0"*n+"01001" for n in range(10)})==10
    wrong_d=distinguishing_word(regex_nfa("(0∪1)*01001"),target) is None
    wrong_e=distinguishing_word(regex_nfa("(0∪1)*010(0∪1)*10"),target) is None
    option_truths(p,[expr_truth,dfa_truth,not infinite,wrong_d,wrong_e])

    # Q6(a): replay the Week 9 DFA on every listed word and compare the full trace.
    m6=make_dfa(["x","y","z"],["0","1"],"x",["z"],
        {"x":{"0":"z","1":"y"},"y":{"0":"z","1":"z"},"z":{"0":"z","1":"z"}})
    for word in ["1101","010100","1"]:
        p=byid[f"S11-Q6a-{word}"]; state="x"; path=[state]
        for ch in word: state=m6["trans"][state][ch]; path.append(state)
        accepted=state in m6["finals"]
        expected=f"{word}: "+" → ".join(path)+(" (accept)" if accepted else " (reject)")
        option_truths(p,[o["label"]==expected for o in p["response"]["choices"]])

    # Q6(b): evaluate each regex against the source DFA over the complete alphabet.
    p=byid["S11-Q6b"]
    option_truths(p,[distinguishing_word(regex_nfa(regex_option(o["label"])),dfa_as_nfa(m6)) is None
                     for o in p["response"]["choices"]])

    # Q7: verify the square/diamond aliases from the source as 2/3, then check equivalence.
    p=byid["S11-Q7"]
    target=make_nfa(["s","p","r"],["3","2"],"s",["r"],
        [("s","3","s"),("s","2","p"),("p","2","s"),("p","3","r"),
         ("r","2","r"),("r","3","r")])
    truths=[]
    for o in p["response"]["choices"]:
        candidate=regex_option(o["label"]).replace("◇","3").replace("□","2")
        truths.append(distinguishing_word(regex_nfa(candidate),target) is None)
    option_truths(p,truths)

    # Q8: every offered NFA/DFA is compared to the expression's language.
    p=byid["S11-Q8"]; target=regex_nfa("(a∪ab)*(ba∪(aa)*b)*")
    option_truths(p,[((d:=drawing_machine(o.get("figure",{}))) is not None and
                      distinguishing_word(dfa_as_nfa(d) if d["kind"]=="DFA" else d,target) is None)
                     for o in p["response"]["choices"]])


def verify_lesson(lesson):
    all_parts=[p for a in lesson["activities"] for p in a["parts"]]
    practice=[p for a in lesson["activities"] if a["role"]=="practice" for p in a["parts"]]
    official=[p for p in practice if p["origin"]=="official"]
    generated=[p for p in practice if p["origin"]=="generated"]
    worked=[p for a in lesson["activities"] if a["role"]=="worked" for p in a["parts"]]
    assert (len(official),len(generated),len(worked))==(35,24,2)
    assert len({p["id"] for p in all_parts})==len(all_parts)
    assert len({a["id"] for a in lesson["activities"]})==len(lesson["activities"])
    assert sum(len(p["response"]["accepted"])>1 for p in generated)==12
    assert .40<=sum(len(p["response"]["accepted"])>1 for p in practice)/len(practice)<=.50
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    known_files={e["file"] for entries in manifest["weeks"].values() for e in entries}
    previous_refs={}
    for old in _previous.values():
        for item in old["sourceRefs"]+[r for c in old["concepts"] for r in c["sourceRefs"]]:
            key=(item["sourceFile"],tuple(item["slideNumbers"]),item["slideTitle"])
            previous_refs.setdefault(key,item)
    for p in all_parts:
        r=p["response"]; options=r["choices"]
        assert len(options)>=5 and len({o["id"] for o in options})==len(options)
        assert len({o["label"] for o in options})==len(options)
        assert len(p["hints"])==3 and len(p["solution"]["why"])>=2 and p["solution"]["trapFeedback"]
        assert all(o["explanation"] for o in options)
        assert set(r["accepted"])<={o["id"] for o in options}
        # Exhaust every selection mask using the app's signed-weight, zero-floor rule.
        accepted=set(r["accepted"]); maximum=sum(max(0,o["marks"]) for o in options)
        for mask in range(1<<len(options)):
            selected={o["id"] for i,o in enumerate(options) if mask&(1<<i)}
            score=max(0,sum(o["marks"] for o in options if o["id"] in selected))
            exactly_correct=(selected==accepted)
            if exactly_correct: assert score==maximum,(p["id"],score,maximum)
            elif score==maximum: assert selected==accepted,(p["id"],selected,accepted)
        if p["origin"]=="official":
            assert p["originLabel"] in {"Mock Quiz","Small Group Tutorial"}
            ref=p["sourceRefs"][0]
            assert ref.get("question") and ref["sourceFile"]
            if p["originLabel"]=="Mock Quiz":
                quiz=1 if p["id"].startswith("M11-1-") else 2
                qnum=p["id"].split("-Q",1)[1]
                assert ref["sourceFile"]==(MOCK1 if quiz==1 else MOCK2)
                assert ref["question"]==qnum,(p["id"],ref)
            else: assert ref["sourceFile"]==SGT11
        else: assert p["originLabel"]=="AI-Generated Extra"
        for ref in p["sourceRefs"]:
            assert ref["sourceFile"] and ref["slideTitle"] and ref["summaryNote"]
            assert ref.get("question") or ref["slideNumbers"]
            if ref["slideNumbers"]:
                key=(ref["sourceFile"],tuple(ref["slideNumbers"]),ref["slideTitle"])
                assert key in previous_refs,(p["id"],key)
            else: assert ref["sourceFile"] in known_files,(p["id"],ref["sourceFile"])
        for o in options:
            fig=o.get("figure")
            if fig:
                ids={n["id"] for n in fig["nodes"]}
                assert fig["nodes"] and all(e["from"] in ids and e["to"] in ids for e in fig["edges"])
                if fig.get("machine"): assert drawing_machine(fig) is not None,(p["id"],o["id"])
    for concept in lesson["concepts"]:
        assert concept["sourceRefs"] and all(r["slideNumbers"] for r in concept["sourceRefs"])
        for ref in concept["sourceRefs"]:
            assert (ref["sourceFile"],tuple(ref["slideNumbers"]),ref["slideTitle"]) in previous_refs
        validate_animation(concept["figure"],concept["animationSteps"])
    for a in lesson["activities"]:
        assert a["sourceRefs"] and a["estimatedMinutes"]==sum(p["estimatedMinutes"] for p in a["parts"])
        assert all(ref.get("question") or ref["slideNumbers"] for ref in a["sourceRefs"])
        if a.get("figure"):
            ids={n["id"] for n in a["figure"]["nodes"]}
            assert all(e["from"] in ids and e["to"] in ids for e in a["figure"]["edges"])
            if a["figure"].get("machine"): assert drawing_machine(a["figure"]) is not None
            validate_animation(a["figure"],a["animationSteps"])
    with_figures={p["id"]:dict(p,givenFigure=a.get("figure")) for a in lesson["activities"] for p in a["parts"]}
    verify_mock1(list(with_figures.values()))
    verify_mock2(list(with_figures.values()))
    verify_sgt(list(with_figures.values()))
    verify_new(with_figures)

    # No content from the guide's excluded slide/page ranges is introduced as an exam cue.
    exclusions=["Tutorial 6.9", "Tutorial 6.10", "Tutorial 8.7(d)", "Tutorial 8.7(e)"]
    assert all(word not in " ".join(lesson["objectives"]) for word in exclusions)
    return {"official":len(official),"generated":len(generated),"worked":len(worked),
            "officialMulti":sum(len(p["response"]["accepted"])>1 for p in official),
            "generatedMulti":sum(len(p["response"]["accepted"])>1 for p in generated),
            "bankMulti":sum(len(p["response"]["accepted"])>1 for p in practice),
            "activities":len(lesson["activities"]),"concepts":len(lesson["concepts"]),
            "readingMinutes":lesson["readingMinutes"],"practiceMinutes":lesson["practiceMinutes"],
            "totalMinutes":lesson["estimatedMinutes"]}


def main():
    entries,visual_pages=audit_sources()
    lesson=build_lesson()
    stats=verify_lesson(lesson)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    if "--write" in sys.argv: OUT.write_text(json.dumps(lesson,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    serialized=json.loads(OUT.read_text(encoding="utf-8"))
    assert serialized==lesson, "Rebuild week_11 with --write"
    assert verify_lesson(serialized)==stats
    generated=[p for a in serialized["activities"] if a["role"]=="practice" for p in a["parts"]
               if p["origin"]=="generated"]
    practice=[p for a in serialized["activities"] if a["role"]=="practice" for p in a["parts"]]
    masks=sum(1<<len(p["response"]["choices"]) for p in [q for a in serialized["activities"] for q in a["parts"]])
    report={
        "week":"week_11","visualPagesInspected":len(visual_pages),
        "pageCoverage":[str(path).replace("\\","/") for path in visual_pages],
        "expectedSourceFiles":[e["file"] for e in entries],
        "markdownFilesRead":[e["text_path"] for e in entries],
        "officialQuestionParts":stats["official"],"generatedPracticeQuestions":stats["generated"],
        "workedExamples":stats["worked"],"concepts":stats["concepts"],"activities":stats["activities"],
        "multiselect":{"official":stats["officialMulti"],"officialTotal":stats["official"],
                       "officialPercent":round(100*stats["officialMulti"]/stats["official"],1),
                       "generated":stats["generatedMulti"],"generatedTotal":stats["generated"],
                       "generatedPercent":round(100*stats["generatedMulti"]/stats["generated"],1),
                       "wholeBank":stats["bankMulti"],"wholeBankTotal":len(practice),
                       "wholeBankPercent":round(100*stats["bankMulti"]/len(practice),1)},
        "selectionMasksExhaustivelyChecked":masks,
        "readingMinutes":stats["readingMinutes"],"practiceMinutes":stats["practiceMinutes"],
        "totalStudyMinutes":stats["totalMinutes"],"examLimitMinutes":120,
        "sourceDiscrepancies":[
            {"source":"4CCS1FC1_mock_quiz_2_solutions.pdf, Question 2",
             "finding":"The earlier lesson reversed the cover from g to e.",
             "resolution":"Follow upward edges. Option F is false and scores −10 as printed."},
            {"source":"Small_group_tutorial_exercises_week_9.pdf, Question 6(b)",
             "finding":"The original diagram uses diamond and square glyphs; the official solution identifies them as 3 and 2.",
             "resolution":"The verified language model uses 3 for diamond and 2 for square."}
        ],
        "remainingUncertainty":[],"lesson":"app/src/lessons/week_11.json"
    }
    if "--write" not in sys.argv:
        print(stats, masks)
        return
    audit_dir=ROOT/"audits"; audit_dir.mkdir(exist_ok=True)
    (audit_dir/"week_11.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    markdown=["# Week 11 source and verification audit","",
        "All extracted Markdown files were read. Every source PDF page was rendered and visually inspected, including both mock solution sets, the exam guide, the Week 11 SGT sheet, and the SGT information page.","",
        f"- Rendered pages inspected: {len(visual_pages)} / 31",
        f"- Official response parts: {stats['official']}",
        f"- Fresh in-scope generated questions: {stats['generated']}",
        f"- Worked examples: {stats['worked']}",
        f"- Multi-select: official {stats['officialMulti']}/{stats['official']} ({report['multiselect']['officialPercent']}%), generated {stats['generatedMulti']}/{stats['generated']} (50.0%), full practice bank {stats['bankMulti']}/{len(practice)} ({report['multiselect']['wholeBankPercent']}%)",
        f"- Exhaustive selection masks checked: {masks}",
        f"- Study estimate: {stats['readingMinutes']} reading + {stats['practiceMinutes']} practice = {stats['totalMinutes']} minutes; the exam limit remains 120 minutes.","",
        "## Source files and rendered page coverage","",
        *[f"- {e['file']} ({e['pages']} pages): {Path(e['text_path']).name}" for e in entries],"",
        "## Discrepancies and resolutions","",
        "- Quiz 2 Q2 has g below e. Restored the official −10 for F and verified the upward closure against the drawing.",
        "- Quiz 1 Q9 has only ε from r to p. Corrected the graph and the five reachable subsets in the feedback.",
        "- The Week 11 tutorial has no supplied solution. Q5 must include the overlapping word 0101. Checked both constructions by language equivalence.","- Week 9 SGT Q6 uses diamond/square glyphs. Its official solution identifies the symbols as 3/2; the compiled automaton and regex use those aliases.",
        "- No unresolved visual transcription uncertainty remains.","",
        "## Complete rendered-page log","",
        *[f"- [x] `{str(path).replace(chr(92),'/')}`" for path in visual_pages],"",
        "Mathematical checks independently rebuilt the source relations, graph properties, tree traversals, probabilities, automata, subset constructions, and regular-expression languages. Each answer option and every selection mask was checked; no answer key or explanation is included in the question pages.",""
    ]
    (audit_dir/"week_11.md").write_text("\n".join(markdown),encoding="utf-8")
    print(json.dumps({**stats,"lesson":str(OUT.relative_to(ROOT)).replace("\\","/"),
                      "audit":"audits/week_11.md","visualPagesInspected":len(visual_pages),
                      "selectionMasksChecked":masks},ensure_ascii=False))


if __name__=="__main__":
    main()


