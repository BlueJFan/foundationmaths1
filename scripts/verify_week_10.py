"""Build Week 10 from the audited sources and independently verify its questions."""
from __future__ import annotations

from collections import deque
from itertools import product
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "app/src/lessons/week_10.json"
WEEK_DIR = ROOT / "extracted/week_10"
MANIFEST = ROOT / "extracted/course_manifest.json"

EXPECTED_FILES = {
    "Keywords_week_10.pdf": "Keywords_week_10.md",
    "Lecture_slides_week_10.pdf": "Lecture_slides_week_10.md",
    "Practice_work_10.pdf": "Practice_work_10.md",
    "Solutions_to_practice_work_10.pdf": "Solutions_to_practice_work_10.md",
    "Solutions_to_tutorial_exercises_10.pdf": "Solutions_to_tutorial_exercises_10.md",
    "Tutorial_exercises_10.pdf": "Tutorial_exercises_10.md",
}

SLIDE_TITLE_MARKERS = {
    229: "Recursive cases: NFA whose language is Language of(R ∪",
    233: "Step 2: NFA whose language is Language of",
    234: "Step 3: NFA whose language is Language of",
    235: "Step 4: NFA whose language is Language of",
}

SLIDES = {
    215: ("Regular expressions: what for?", "See common pattern-matching uses and why the course fixes a precise regex syntax."),
    216: ("Finite representation of languages – an example", "Build a finite pattern for an infinite language by describing its word blocks."),
    217: ("Describing regular expressions by recursion", "Define the regex grammar from symbols, empty language, empty word, choice, concatenation and star."),
    218: ("Regular expressions: notational conventions", "Use star-before-concatenation precedence and parentheses where grouping matters."),
    219: ("From language to regular expression", "Translate a parity constraint into a repeated pair followed by a fixed symbol."),
    220: ("How regular expressions represent languages", "Give the recursive semantics of empty language, empty word, symbols, choice, concatenation and star."),
    221: ("From regular expression to language", "Interpret a regex inside out and compare grouped patterns."),
    222: ("From regular expression to language: Example 7", "Interpret a repeated choice as finite concatenations of its allowed blocks."),
    223: ("From regular expression to language: Example 8", "Expand a choice and then concatenate the resulting word sets."),
    224: ("From regular expression to language: Example 9", "Read a union and concatenation in precedence order and test excluded words."),
    225: ("Summary: regular expressions represent languages", "Distinguish a finite expression string from the possibly infinite set it denotes."),
    226: ("Regular languages", "Define a regular language as one denoted by some regular expression."),
    227: ("Regular languages and non-deterministic finite automata", "State the equivalence between regular expressions and finite-automaton languages; mark Kleene's reverse algorithm out of scope."),
    228: ("From regular expressions to NFA", "Introduce Thompson's recursive conversion, including the base automata for ∅, ε and a symbol."),
    229: ("Recursive cases: NFA whose language is Language of(R ∪ Z)", "Join two NFAs with a new start and ε-branches, keeping both accepting sets."),
    230: ("Recursive cases: NFA whose language is Language of(RZ)", "Concatenate NFAs by ε-links from the first accepting states to the second start."),
    231: ("Recursive cases: NFA whose language is Language of(R∗)", "Wrap an NFA with a new initial accepting state and ε-links for zero or more repetitions."),
    232: ("Example: how the procedure works", "Start a Thompson construction from literal NFAs and combine subexpressions inside out."),
    233: ("Step 2: NFA whose language is Language of(a ∪ ab)", "Branch by ε into the one-symbol and two-symbol alternatives."),
    234: ("Step 3: NFA whose language is Language of((a ∪ ab)*)", "Add the zero-copy route and the loop that repeats either alternative."),
    235: ("Step 4: NFA whose language is Language of((a ∪ ab)*ba)", "Append the fixed ba suffix after the repeated choice."),
    236: ("Final step of the procedure", "Add the outer star so the whole repeated block can occur zero or more times."),
    237: ("Another example", "Trace a second Thompson construction and check its final NFA against the expression."),
    238: ("How about backwards? - Exercise 10.1", "The general Kleene algorithm is excluded, while describing a familiar machine's language remains a direct exercise."),
    239: ("Finite automata and regular languages: summary", "Summarize recognition, fixed state memory, nondeterminism and regular-language equivalence."),
    240: ("Nonregular languages: an example", "Introduce a nonregular language and distinguish awareness of its existence from a formal proof."),
}

def ref(slide: int) -> dict:
    title, note = SLIDES[slide]
    return {"sourceFile": "Lecture_slides_week_10.pdf", "slideNumbers": [slide],
            "slideTitle": title, "summaryNote": note}

def keyword_ref() -> dict:
    return {"sourceFile": "Keywords_week_10.pdf", "slideNumbers": [],
            "slideTitle": "Week 10: Regular languages – keywords",
            "question": "Official Week 10 keyword list",
            "summaryNote": "Review the official Week 10 terms, Thompson's construction and stated exclusions."}

def worksheet_ref(file: str, question: str, title: str, note: str) -> dict:
    return {"sourceFile": file, "slideNumbers": [], "slideTitle": title,
            "question": question, "summaryNote": note}

def audit_sources() -> tuple[dict, list[Path]]:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = manifest["weeks"]["week_10"]
    assert {entry["file"]: Path(entry["text_path"]).name for entry in entries} == EXPECTED_FILES
    assert {p.name for p in WEEK_DIR.glob("*.md")} == set(EXPECTED_FILES.values())
    for entry in entries:
        assert Path(entry["source_path"]).is_file(), f"Original PDF missing: {entry['file']}"
        assert (ROOT / entry["text_path"]).is_file(), f"Markdown missing: {entry['text_path']}"
    expected_pngs = {Path(p) for entry in entries for p in entry["visual_pages"]}
    actual_pngs = {p.relative_to(ROOT) for p in (WEEK_DIR / "pages").rglob("*.png")}
    assert actual_pngs == expected_pngs, (actual_pngs - expected_pngs, expected_pngs - actual_pngs)
    assert len(actual_pngs) == 22
    slide_text = (WEEK_DIR / "Lecture_slides_week_10.md").read_text(encoding="utf-8")
    normalized = re.sub(r"\s+", " ", slide_text)
    for number, (title, _note) in SLIDES.items():
        page = number - 214
        section = slide_text.split(f"--- PAGE {page} ---", 1)[1].split("--- PAGE ", 1)[0]
        section = re.sub(r"\s+", " ", section)
        marker = SLIDE_TITLE_MARKERS.get(number, title)
        assert marker in section, f"Printed slide {number} title not found in extracted heading: {title}"
    return manifest, sorted(actual_pngs)

class RegexParser:
    """Parser for the FC1 regex syntax; each non-operator character is one symbol."""
    def __init__(self, text: str):
        self.tokens = [c for c in text if not c.isspace()]
        self.i = 0

    def parse(self):
        result = self.union()
        assert self.i == len(self.tokens), f"Unexpected regex token in {self.tokens}"
        return result

    def union(self):
        terms = [self.concat()]
        while self.i < len(self.tokens) and self.tokens[self.i] == "∪":
            self.i += 1
            terms.append(self.concat())
        return terms[0] if len(terms) == 1 else ("union", tuple(terms))

    def concat(self):
        terms = []
        while self.i < len(self.tokens) and self.tokens[self.i] not in {")", "∪"}:
            terms.append(self.repeat())
        assert terms, "Empty concatenation must be written ε"
        return terms[0] if len(terms) == 1 else ("cat", tuple(terms))

    def repeat(self):
        node = self.atom()
        while self.i < len(self.tokens) and self.tokens[self.i] == "*":
            self.i += 1
            node = ("star", node)
        return node

    def atom(self):
        token = self.tokens[self.i]
        self.i += 1
        if token == "(":
            node = self.union()
            assert self.i < len(self.tokens) and self.tokens[self.i] == ")"
            self.i += 1
            return node
        if token == "∅": return ("empty",)
        if token == "ε": return ("eps",)
        assert token not in {"*", ")", "∪"}, token
        return ("lit", token)

def parse_regex(text: str):
    return RegexParser(text).parse()

def regex_nfa(expression: str) -> dict:
    ast = parse_regex(expression)
    transitions: list[tuple[int, str | None, int]] = []
    next_state = 0
    def state() -> int:
        nonlocal next_state
        result = next_state
        next_state += 1
        return result
    def build(node):
        kind = node[0]
        start, end = state(), state()
        if kind == "empty":
            return start, end
        if kind == "eps":
            transitions.append((start, None, end))
        elif kind == "lit":
            transitions.append((start, node[1], end))
        elif kind == "union":
            for child in node[1]:
                a, b = build(child)
                transitions.extend(((start, None, a), (b, None, end)))
        elif kind == "cat":
            parts = [build(child) for child in node[1]]
            transitions.append((start, None, parts[0][0]))
            for (_a, b), (c, _d) in zip(parts, parts[1:]):
                transitions.append((b, None, c))
            transitions.append((parts[-1][1], None, end))
        elif kind == "star":
            a, b = build(node[1])
            transitions.extend(((start, None, end), (start, None, a),
                                (b, None, a), (b, None, end)))
        else:
            raise AssertionError(kind)
        return start, end
    start, final = build(ast)
    return {"states": tuple(range(next_state)), "start": start, "finals": frozenset((final,)),
            "trans": tuple(transitions)}

def closure(nfa: dict, states) -> frozenset[int]:
    seen = set(states)
    stack = list(seen)
    eps = {}
    for a, symbol, b in nfa["trans"]:
        if symbol is None:
            eps.setdefault(a, set()).add(b)
    while stack:
        state = stack.pop()
        for nxt in eps.get(state, ()):
            if nxt not in seen:
                seen.add(nxt); stack.append(nxt)
    return frozenset(seen)

def move(nfa: dict, states, symbol: str) -> frozenset[int]:
    return frozenset(b for a, label, b in nfa["trans"] if label == symbol and a in states)

def nfa_accepts(nfa: dict, word: str) -> bool:
    active = closure(nfa, (nfa["start"],))
    for symbol in word:
        active = closure(nfa, move(nfa, active, symbol))
    return bool(active & nfa["finals"])

def nfa_alphabet(nfa: dict) -> tuple[str, ...]:
    return tuple(sorted({label for _a, label, _b in nfa["trans"] if label is not None}))

def distinguishing_word(left: dict, right: dict) -> str | None:
    alphabet = tuple(sorted(set(nfa_alphabet(left)) | set(nfa_alphabet(right))))
    start = (closure(left, (left["start"],)), closure(right, (right["start"],)))
    queue = deque([(start, "")]); seen = {start}
    while queue:
        (a, b), word = queue.popleft()
        if bool(a & left["finals"]) != bool(b & right["finals"]):
            return word
        for symbol in alphabet:
            nxt = (closure(left, move(left, a, symbol)), closure(right, move(right, b, symbol)))
            if nxt not in seen:
                seen.add(nxt); queue.append((nxt, word + symbol))
    return None

def equivalent_regex(left: str, right: str) -> bool:
    return distinguishing_word(regex_nfa(left), regex_nfa(right)) is None

def words_over(alphabet: str, max_length: int) -> list[str]:
    return ["".join(chars) for n in range(max_length + 1) for chars in product(alphabet, repeat=n)]

def shortest_signature(expression: str, alphabet: str, member: bool, count: int = 3) -> tuple[int, ...]:
    nfa = regex_nfa(expression)
    matches = []
    for n in range(13):
        matches.extend(w for chars in product(alphabet,repeat=n)
                       if nfa_accepts(nfa,(w:="".join(chars))) == member)
        if len(matches)>=count: break
    assert len(matches) >= count
    return tuple(sorted(len(w) for w in matches[:count]))

def shortest_choice_valid(expression: str, alphabet: str, member: bool, words: tuple[str, ...]) -> bool:
    if len(words) != 3 or len(set(words)) != 3:
        return False
    nfa = regex_nfa(expression)
    if any(nfa_accepts(nfa, word) != member for word in words):
        return False
    signature = shortest_signature(expression, alphabet, member)
    return tuple(sorted(len(word) for word in words)) == signature

def all_language_words(expression: str, alphabet: str, bound: int) -> set[str]:
    nfa = regex_nfa(expression)
    return {word for word in words_over(alphabet, bound) if nfa_accepts(nfa, word)}

def determinize(nfa: dict, alphabet: tuple[str, ...]) -> dict:
    start = closure(nfa, (nfa["start"],))
    states = [start]; index = {start: 0}; transitions = {}
    for active in states:
        row = {}
        for symbol in alphabet:
            target = closure(nfa, move(nfa, active, symbol))
            if target not in index:
                index[target] = len(states); states.append(target)
            row[symbol] = index[target]
        transitions[index[active]] = row
    finals = {index[s] for s in states if s & nfa["finals"]}
    return {"states": tuple(range(len(states))), "start": 0, "finals": frozenset(finals),
            "trans": transitions, "alphabet": alphabet}

def minimize_dfa(dfa: dict) -> dict:
    states, alphabet = list(dfa["states"]), dfa["alphabet"]
    groups = [set(dfa["finals"]), set(states) - set(dfa["finals"])]
    groups = [group for group in groups if group]
    while True:
        owner = {state: i for i, group in enumerate(groups) for state in group}
        changed = False; refined = []
        for group in groups:
            buckets = {}
            for state in group:
                signature = tuple(owner[dfa["trans"][state][symbol]] for symbol in alphabet)
                buckets.setdefault(signature, set()).add(state)
            refined.extend(buckets.values())
            changed |= len(buckets) > 1
        groups = refined
        if not changed:
            break
    owner = {state: i for i, group in enumerate(groups) for state in group}
    root = owner[dfa["start"]]
    order = [root]; canonical = {root: 0}
    for group in order:
        representative = next(iter(groups[group]))
        for symbol in alphabet:
            target_group = owner[dfa["trans"][representative][symbol]]
            if target_group not in canonical:
                canonical[target_group] = len(order); order.append(target_group)
    transitions = {}
    finals = set()
    for group in order:
        q = canonical[group]
        representative = next(iter(groups[group]))
        transitions[q] = {symbol: canonical[owner[dfa["trans"][representative][symbol]]]
                           for symbol in alphabet}
        if groups[group] & set(dfa["finals"]):
            finals.add(q)
    return {"states": tuple(range(len(order))), "start": 0, "finals": frozenset(finals),
            "trans": transitions, "alphabet": alphabet}

def regex_dfa(expression: str, alphabet: tuple[str, ...] | None = None) -> dict:
    nfa = regex_nfa(expression)
    alphabet = alphabet or nfa_alphabet(nfa)
    return minimize_dfa(determinize(nfa, alphabet))

def dfa_nfa(dfa: dict) -> dict:
    transitions = tuple((state, symbol, target)
                        for state, row in dfa["trans"].items()
                        for symbol, target in row.items())
    return {"states": dfa["states"], "start": dfa["start"], "finals": dfa["finals"], "trans": transitions}

def regex_latex(expression: str) -> str:
    replacements = {"∅": r"\varnothing", "ε": r"\varepsilon", "∪": r"\cup ",
                   "□": r"\square", "◇": r"\diamond"}
    body = "".join(replacements.get(char, char) for char in expression)
    return f"\\({body}\\)"

def dfa_label(dfa: dict) -> str:
    alphabet = dfa["alphabet"]
    symbol_tex = {chr(9633): r"\square", chr(9671): r"\diamond", chr(949): r"\varepsilon"}
    cols = " & ".join(symbol_tex.get(symbol, symbol) for symbol in alphabet)
    rows = []
    for state in dfa["states"]:
        marker = r"\to " if state == dfa["start"] else ""
        star = "*" if state in dfa["finals"] else ""
        cells = " & ".join(str(dfa["trans"][state][symbol]) for symbol in alphabet)
        rows.append(f"{marker}{state}{star} & {cells}" + r"\\")
    table = (r"\begin{array}{c|" + "c" * len(alphabet) + "} & " + cols +
             r" \\ \hline " + " ".join(rows) + r"\end{array}")
    return f"\\({table}\\)"

def drawing(nodes, edges, alt, machine=None) -> dict:
    result = {"directed": True, "nodes": nodes, "edges": edges, "alt": alt}
    if machine:
        result["machine"] = machine
    return result

def n(id: str, label: str, x: int, y: int) -> dict:
    return {"id": id, "label": label, "x": x, "y": y}

def edge(source: str, target: str, label: str) -> dict:
    return {"from": source, "to": target, "label": label}

def lecture_refs(numbers) -> list[dict]:
    return [ref(number) for number in numbers]

def merge_refs(*groups) -> list[dict]:
    result, seen = [], set()
    for group in groups:
        for item in group:
            key = (item["sourceFile"], tuple(item["slideNumbers"]), item.get("question"), item["slideTitle"])
            if key not in seen:
                seen.add(key); result.append(item)
    return result

def nfa_diagram(machine: dict, labels: dict[str, str], positions: dict[str, tuple[int, int]], alt: str) -> dict:
    nodes = [n(state, labels.get(state, state), *positions[state]) for state in machine["states"]]
    edges = [edge(source, target, "ε" if symbol is None else symbol)
             for source, symbol, target in machine["trans"]]
    return drawing(nodes, edges, alt,
                   {"kind": machine.get("kind", "NFA"), "alphabet": list(machine["alphabet"]),
                    "initial": machine["start"], "favourable": sorted(machine["finals"])})

def validate_drawing(fig: dict) -> None:
    ids = [node["id"] for node in fig["nodes"]]
    assert len(ids) == len(set(ids))
    assert all(edge["from"] in ids and edge["to"] in ids for edge in fig["edges"])
    machine = fig.get("machine")
    if not machine:
        return
    assert machine["initial"] in ids and set(machine["favourable"]) <= set(ids)
    alphabet = set(machine["alphabet"])
    if machine["kind"] == "DFA":
        transitions = [(e["from"], e["label"]) for e in fig["edges"]]
        assert all(label != "ε" and label in alphabet for _state, label in transitions)
        assert len(transitions) == len(set(transitions))
        assert set(transitions) == {(state, symbol) for state in ids for symbol in alphabet}
    else:
        assert all(e["label"] == "ε" or e["label"] in alphabet for e in fig["edges"])

def machine(kind: str, states, alphabet, start, finals, transitions) -> dict:
    states = tuple(states.split()) if isinstance(states, str) and " " in states else tuple(states)
    finals = tuple(finals.split()) if isinstance(finals, str) and " " in finals else tuple(finals)
    return {"kind": kind, "states": states, "alphabet": tuple(alphabet), "start": start,
            "finals": frozenset(finals), "trans": tuple(transitions)}

def source_machine_figures() -> dict[str, dict]:
    figures = {}
    figures["T10.8(a)"] = nfa_diagram(
        machine("DFA", "sqrpt", "ab", "s", "sqrp",
                [("s","a","q"),("s","b","t"),("q","a","q"),("q","b","r"),
                 ("r","a","p"),("r","b","r"),("p","a","p"),("p","b","t"),
                 ("t","a","t"),("t","b","t")]),
        {"s":"s","q":"q","r":"r","p":"p","t":"t"},
        {"s":(0,60),"q":(150,0),"r":(300,0),"p":(450,60),"t":(225,145)},
        "Tutorial 10.8(a) DFA: initial s; favourable s, q, r and p; t is a rejecting sink.")
    figures["T10.8(b)"] = nfa_diagram(
        machine("DFA", "sqr", "ab", "s", "r",
                [("s","a","q"),("s","b","s"),("q","a","r"),("q","b","s"),
                 ("r","a","r"),("r","b","q")]),
        {"s":"s","q":"q","r":"r"}, {"s":(0,50),"q":(180,50),"r":(360,50)},
        "Tutorial 10.8(b) DFA: s is initial, r is favourable; s loops on b and r loops on a.")
    figures["T10.8(c)"] = nfa_diagram(
        machine("DFA", "sqf", "ab", "s", "f",
                [("s","a","q"),("s","b","f"),("q","a","f"),("q","b","s"),
                 ("f","a","f"),("f","b","f")]),
        {"s":"s","q":"q","f":"f"}, {"s":(0,40),"q":(180,40),"f":(90,170)},
        "Tutorial 10.8(c) DFA: initial s, favourable f; from f both letters loop.")
    figures["T10.9"] = nfa_diagram(
        machine("NFA", "spqrhtd", "ab", "s", "d",
                [("s",None,"p"),("s","a","h"),("p","a","q"),("q","b","p"),
                 ("p","b","r"),("q","b","r"),("r","a","r"),("r","b","d"),
                 ("h","a","h"),("h","a","t"),("t","b","t"),("t",None,"d")]),
        {"s":"s","p":"p","q":"q","r":"r","h":"h","t":"t","d":"d"},
        {"s":(0,110),"p":(150,20),"q":(330,20),"r":(240,120),
         "h":(150,220),"t":(330,220),"d":(500,120)},
        "Tutorial 10.9 NFA: initial s, favourable d; ε-branch to p or an a-path through h,t.")
    return figures

SOURCE_FIGURES = source_machine_figures()

# Independent transcription of the NFA drawn in the official Practice Work
# 10.2 solution page; this is checked against the worksheet expression below.
OFFICIAL_P102_NFA = machine("NFA", "i q u v c x y z h f", "ab", "i", "f",
    [("i","b","q"),("q","a","u"),("u","b","v"),("v",None,"q"),
     ("q",None,"c"),("c","b","x"),("x","b","y"),("y",None,"c"),
     ("c","a","z"),("z","a","h"),("h",None,"c"),("c","b","f0"),
     ("f0","a","f")])
OFFICIAL_P102_NFA["states"] = (*OFFICIAL_P102_NFA["states"], "f0")

NO_DOUBLE_X = machine("DFA", "sxd", "xy", "s", "sx",
                      [("s","x","x"),("s","y","s"),("x","x","d"),("x","y","s"),
                       ("d","x","d"),("d","y","d")])
NO_DOUBLE_X_FIGURE = nfa_diagram(
    NO_DOUBLE_X,
    {"s":"s","x":"x","d":"xx"}, {"s":(0,50),"x":(180,50),"d":(360,50)},
    "DFA for strings over {x,y} without the substring xx; state xx is rejecting.")

UNION_NFA = machine("NFA", "q0 q1 q2 q3 q4 q5", "ab", "q0", "q2 q5",
                    [("q0",None,"q1"),("q1","a","q2"),("q0",None,"q3"),
                     ("q3","a","q4"),("q4","b","q5")])
UNION_NFA_FIGURE = nfa_diagram(
    UNION_NFA, {state: state for state in UNION_NFA["states"]},
    {"q0":(0,80),"q1":(150,0),"q2":(310,0),"q3":(150,160),"q4":(310,160),"q5":(470,160)},
    "Thompson NFA for a union ab: ε branches from q0; q2 and q5 are favourable.")

REGEX_TREE = drawing(
    [n("root","·",180,0),n("left","a",70,100),n("right","·",290,100),
     n("a2","a",220,200),n("star","*",360,200),n("b","b",360,300)],
    [edge("root","left",""),edge("root","right",""),edge("right","a2",""),
     edge("right","star",""),edge("star","b","")],
    "Syntax tree for aa b*: concatenation has an a, then a, then b-star factor.")
LANGUAGE_MAP = drawing(
    [n("expr","R",0,60),n("words","L(R)",240,60),
     n("finite","finite",480,0),n("set","words",480,120)],
    [edge("expr","words",""),edge("finite","expr",""),edge("words","set","")],
    "A finite regular-expression pattern denotes a set of words, which may be infinite.")
EQUIVALENCE_MAP = drawing(
    [n("regex","R",0,0),n("fa","FA",300,0)],
    [edge("regex","fa","equivalent")],
    "Regular languages are exactly the languages represented by regular expressions and finite automata.")

def no_double_x_steps() -> list[dict]:
    return [
        {"caption":"Start in s: no x has just been read, so either symbol is still possible.","activeNodes":["s"],"activeEdges":[0,1],"revealThrough":2},
        {"caption":"Reading x moves to x; one x is a safe suffix, but a second x would fail.","activeNodes":["s","x"],"activeEdges":[0],"revealThrough":2},
        {"caption":"From x, y resets the suffix memory to s; it cannot create xx.","activeNodes":["x","s"],"activeEdges":[3],"revealThrough":4},
        {"caption":"From x, another x reaches the rejecting sink because xx has appeared.","activeNodes":["x","d"],"activeEdges":[2],"revealThrough":3},
        {"caption":"Once xx has appeared, either later symbol keeps the machine rejecting.","activeNodes":["d"],"activeEdges":[4,5],"revealThrough":6},
    ]

def union_nfa_steps() -> list[dict]:
    captions = [
        "Create q0 as the new initial state for the union; no input symbol is consumed yet.",
        "The first ε-edge chooses the one-symbol a branch without consuming input.",
        "Reading a on that branch reaches favourable q2, accepting exactly the word a on that route.",
        "The second ε-edge chooses the ab branch; nondeterministic choice keeps both routes available.",
        "The first a of ab moves to q4, which is not yet favourable.",
        "Reading b reaches favourable q5, so this route accepts ab.",
    ]
    active = [["q0"],["q0","q1"],["q1","q2"],["q0","q3"],["q3","q4"],["q4","q5"]]
    steps = [{"caption":captions[0],"activeNodes":active[0],"activeEdges":[],"revealThrough":0}]
    for i in range(1, len(captions)):
        steps.append({"caption":captions[i],"activeNodes":active[i],"activeEdges":[i-1],"revealThrough":i})
    return steps

QUESTIONS: list[dict] = []

def add_question(id: str, prompt: str, kind: str, target, options: list, *,
                 activity: str, activity_title: str, givens: str, slides: tuple[int, ...],
                 concept_ids: tuple[str, ...], difficulty: str, minutes: int,
                 multi: bool = False, origin: str = "generated", question: str | None = None,
                 question_file: str | None = None, question_refs: list | None = None,
                 figure: dict | None = None, animation_steps: list | None = None,
                 extra: dict | None = None):
    record = {"id": id, "prompt": prompt, "kind": kind, "target": target,
              "options": options, "activity": activity, "activityTitle": activity_title,
              "givens": givens, "slides": slides, "conceptIds": concept_ids,
              "difficulty": difficulty, "minutes": minutes, "multi": multi,
              "origin": origin, "question": question, "questionFile": question_file,
              "questionRefs": question_refs or [], "figure": figure,
              "animationSteps": animation_steps, "extra": extra or {}}
    if id.startswith("T10.5("):
        record["prompt"] = "Choose the expression" + ("s" if multi else "") + " for " + extra["meaning"] + "."
    if kind == "regex" and origin == "generated" and multi:
        # Distribute equivalent forms among the near misses.
        import random
        random.Random(id).shuffle(options)
    QUESTIONS.append(record)

def regex_options(expressions: list[str]) -> list[dict]:
    return [{"label": regex_latex(expression), "claim": expression} for expression in expressions]

def word_options(words: list[str]) -> list[dict]:
    return [{"label": f"\\({r'\\varepsilon' if word == '' else ''.join({'□':r'\\square','◇':r'\\diamond'}.get(c,c) for c in word)}\\)",
             "claim": word} for word in words]

def word_set_options(sets: list[tuple[str, ...]]) -> list[dict]:
    def display(word: str) -> str:
        return r"\varepsilon" if word == "" else "".join({"□":r"\square","◇":r"\diamond"}.get(c,c) for c in word)
    return [{"label": r"\(\{" + ",".join(display(w) for w in words) + r"\}\)", "claim": words}
            for words in sets]

def status_options(vectors: list[tuple[bool, ...]], words: tuple[str, ...]) -> list[dict]:
    def display(word):
        return r"\varepsilon" if word == "" else "".join({"□":r"\square","◇":r"\diamond"}.get(c,c) for c in word)
    return [{"label":"; ".join(f"\\({display(word)}\\): {'yes' if result else 'no'}"
                                for word, result in zip(words, vector)),
             "claim":vector} for vector in vectors]

def table_options(expressions: list[str], alphabet: tuple[str, ...]) -> list[dict]:
    options = []
    for expression in expressions:
        dfa = regex_dfa(expression, alphabet)
        options.append({"label": dfa_label(dfa), "claim": expression})
    return options

def fact_options(items: list[tuple[str, bool, str]]) -> list[dict]:
    return [{"label": label, "claim": {"truth": truth, "reason": reason}}
            for label, truth, reason in items]

def exact_nfa_language(nfa: dict, target: str) -> bool:
    return distinguishing_word(nfa, regex_nfa(target)) is None

def figure_nfa(fig: dict) -> dict:
    metadata = fig["machine"]
    transitions = tuple((edge_item["from"], None if edge_item.get("label") == "ε"
                         else edge_item.get("label", ""), edge_item["to"])
                        for edge_item in fig["edges"])
    return {"states":tuple(node["id"] for node in fig["nodes"]),
            "start":metadata["initial"],"finals":frozenset(metadata["favourable"]),
            "trans":transitions}

def fact_truth(claim: dict) -> bool:
    predicate = claim.get("predicate")
    if predicate == "epsilon_only":
        return all(nfa_accepts(regex_nfa("ε"), w) == (w == "") for w in ("", "a", "b", "aa"))
    if predicate == "empty_language":
        return all(not nfa_accepts(regex_nfa("∅"), w) for w in ("", "a", "b", "aa"))
    if predicate == "symbol_only":
        return nfa_accepts(regex_nfa("a"), "a") and not any(nfa_accepts(regex_nfa("a"), w) for w in ("", "b", "aa"))
    if predicate == "star_zero_or_more":
        return equivalent_regex(claim["left"], claim["right"])
    if predicate == "regex_regular":
        return equivalent_regex(claim["regex"], "(0∪1)*0110")
    if predicate == "thompson_existence":
        return equivalent_regex(claim["regex"], "(0∪1)*0110") and exact_nfa_language(regex_nfa(claim["regex"]), claim["regex"])
    if predicate == "thompson_union":
        return exact_nfa_language(claim["candidate"], claim["target"])
    if predicate == "language_infinite":
        return is_infinite_regex(claim["regex"])
    if predicate == "infinite_regular_claim":
        # The displayed regular expression is an explicit infinite regular
        # counterexample to the universal statement in this option.
        return not is_infinite_regex(claim["regex"])
    if predicate == "kleene_required":
        return not source_scope_excludes_kleene()
    if predicate == "suffix_unrepresentable":
        return not equivalent_regex(claim["counterexample"], claim["target"])
    if predicate == "finite_automaton_fixed_memory":
        return claim["value"] is True
    if predicate == "nonregular_awareness":
        return claim["value"] is True
    if predicate == "not_exam_scope":
        return claim["value"] is True
    raise AssertionError(f"Unknown fact predicate {predicate!r}")

def has_any_word(node) -> bool:
    kind = node[0]
    if kind == "empty": return False
    if kind in {"eps","lit","star"}: return True
    if kind == "union": return any(has_any_word(child) for child in node[1])
    if kind == "cat": return all(has_any_word(child) for child in node[1])
    raise AssertionError(kind)

def has_nonempty_word(node) -> bool:
    kind = node[0]
    if kind == "empty" or kind == "eps": return False
    if kind == "lit": return True
    if kind == "union": return any(has_nonempty_word(child) for child in node[1])
    if kind == "cat":
        return all(has_any_word(child) for child in node[1]) and any(has_nonempty_word(child) for child in node[1])
    if kind == "star": return has_nonempty_word(node[1])
    raise AssertionError(kind)

def is_infinite_regex(expression: str) -> bool:
    def infinite(node) -> bool:
        kind = node[0]
        if kind in {"empty","eps","lit"}: return False
        if kind == "union": return any(infinite(child) for child in node[1])
        if kind == "cat":
            return all(has_any_word(child) for child in node[1]) and any(infinite(child) for child in node[1])
        if kind == "star": return has_nonempty_word(node[1])
        raise AssertionError(kind)
    return infinite(parse_regex(expression))

def source_scope_excludes_kleene() -> bool:
    text = " ".join((WEEK_DIR/"Keywords_week_10.md").read_text(encoding="utf-8").lower().split())
    return "but we do not cover that in fc1" in text

def evaluate_option(question: dict, option: dict) -> bool:
    kind, claim, target = question["kind"], option["claim"], question["target"]
    if kind == "regex":
        return equivalent_regex(target, claim)
    if kind in {"membership", "nonmembership"}:
        belongs = nfa_accepts(regex_nfa(target), claim)
        return belongs if kind == "membership" else not belongs
    if kind == "difference":
        left, right = target
        return nfa_accepts(regex_nfa(right), claim) and not nfa_accepts(regex_nfa(left), claim)
    if kind == "bounded_set":
        return set(claim) == all_language_words(target, question["extra"]["alphabet"], question["extra"]["bound"])
    if kind in {"shortest_in", "shortest_out"}:
        return shortest_choice_valid(target, question["extra"]["alphabet"], kind == "shortest_in", tuple(claim))
    if kind == "status_vector":
        expected = tuple(nfa_accepts(regex_nfa(target), word) for word in question["extra"]["words"])
        return tuple(claim) == expected
    if kind == "automaton":
        dfa = regex_dfa(claim, tuple(question["extra"]["alphabet"]))
        return distinguishing_word(dfa_nfa(dfa), regex_nfa(target)) is None
    if kind == "valid_regex":
        try:
            parse_regex(claim)
            symbols = {node[1] for node in walk_ast(parse_regex(claim)) if node[0] == "lit"}
            return symbols <= set(question["extra"]["alphabet"])
        except (AssertionError, IndexError):
            return False
    if kind == "fact":
        if "predicate" in claim:
            return fact_truth(claim)
        raise AssertionError("A fact needs a mathematical predicate")
    raise AssertionError(kind)

def walk_ast(node):
    yield node
    if node[0] in {"union", "cat"}:
        for child in node[1]:
            yield from walk_ast(child)
    elif node[0] == "star":
        yield from walk_ast(node[1])

def shortest_explanation(question: dict, option: dict, valid: bool) -> str:
    target, words = question["target"], tuple(option["claim"])
    member = question["kind"] == "shortest_in"
    nfa = regex_nfa(target)
    if valid:
        lengths = ", ".join(str(len(word)) for word in words)
        shown = ", ".join("ε" if word == "" else word for word in words)
        return f"All three words ({shown}) have the required membership, and their lengths ({lengths}) match the first three by increasing length."
    for word in words:
        if nfa_accepts(nfa, word) != member:
            state = "belongs" if nfa_accepts(nfa, word) else "does not belong"
            wanted = "belongs" if member else "does not belong"
            return f"The candidate includes {word!r}, which {state} to the language; this task requires a word that {wanted}."
    signature = shortest_signature(target, question["extra"]["alphabet"], member)
    actual = tuple(sorted(len(word) for word in words))
    return f"The selected lengths are {actual}, but the first three valid word lengths are {signature}; this set is not among the three shortest."

def explain_option(question: dict, option: dict, valid: bool) -> str:
    kind, target, claim = question["kind"], question["target"], option["claim"]
    if kind == "regex":
        if valid:
            return f"It denotes the required language: {question['extra']['meaning']}"
        witness = distinguishing_word(regex_nfa(target), regex_nfa(claim))
        left, right = nfa_accepts(regex_nfa(target), witness), nfa_accepts(regex_nfa(claim), witness)
        return f"Counterexample {witness or 'ε'}: the requested language {'accepts' if left else 'rejects'} it, while this expression {'accepts' if right else 'rejects'} it."
    if kind in {"membership", "nonmembership"}:
        belongs = nfa_accepts(regex_nfa(target), claim)
        if belongs:
            detail = f"A complete NFA run consumes {claim!r} and ends in a favourable state."
        else:
            detail = f"After the final symbol of {claim!r}, the NFA has no favourable reachable state."
        return detail
    if kind == "difference":
        left, right = target
        lvalue = nfa_accepts(regex_nfa(left), claim)
        rvalue = nfa_accepts(regex_nfa(right), claim)
        return f"On {claim!r}, the left language {'accepts' if lvalue else 'rejects'} and the right language {'accepts' if rvalue else 'rejects'} it; the requested direction is right-only."
    if kind == "bounded_set":
        expected = all_language_words(target, question["extra"]["alphabet"], question["extra"]["bound"])
        given = set(claim)
        missing, extras = sorted(expected-given), sorted(given-expected)
        return f"Through length {question['extra']['bound']}, {'the set is complete' if valid else f'missing {missing} and adding nonmembers {extras}'} according to direct NFA enumeration."
    if kind in {"shortest_in", "shortest_out"}:
        return shortest_explanation(question, option, valid)
    if kind == "status_vector":
        expected = tuple(nfa_accepts(regex_nfa(target), word) for word in question["extra"]["words"])
        for i, (actual, correct) in enumerate(zip(claim, expected)):
            if actual != correct:
                return f"At position {i+1}, {question['extra']['words'][i]!r} is {'in' if correct else 'outside'} the regex language, not the claimed status."
        return "Each yes/no result matches an ε-NFA evaluation of the printed expression."
    if kind == "automaton":
        dfa = regex_dfa(claim, tuple(question["extra"]["alphabet"]))
        witness = distinguishing_word(dfa_nfa(dfa), regex_nfa(target))
        if witness is None:
            return f"Its transition table recognizes the required expression; product-state equivalence found no distinguishing word."
        expected = nfa_accepts(regex_nfa(target), witness)
        actual = nfa_accepts(dfa_nfa(dfa), witness)
        return f"Counterexample {witness or 'ε'}: the candidate table {'accepts' if actual else 'rejects'} it, but the requested expression {'accepts' if expected else 'rejects'} it."
    if kind == "valid_regex":
        try:
            ast = parse_regex(claim)
            symbols = {node[1] for node in walk_ast(ast) if node[0] == "lit"}
            if not symbols <= set(question["extra"]["alphabet"]):
                outside = sorted(symbols-set(question["extra"]["alphabet"]))
                return f"The expression is grammatical but uses symbols {outside} outside the stated alphabet."
            return "Every operator is in the FC1 grammar and all literal symbols belong to the stated alphabet."
        except (AssertionError, IndexError):
            return "The expression cannot be parsed by the recursive FC1 grammar; choice, concatenation and star are not arranged as valid expressions."
    if kind == "fact":
        return claim.get("reason", "The claim follows from the stated course rule." )
    raise AssertionError(kind)

def hints_for(question: dict) -> list[str]:
    kind = question["kind"]
    if kind in {"membership", "nonmembership", "difference", "status_vector", "bounded_set"}:
        return ["Start with the innermost parentheses and identify each literal block.",
                "Use ∪ for an inclusive choice, concatenation for order, and star for zero or more copies.",
                "Trace each candidate through the NFA or enumerate the requested length bound; only a complete accepting run counts."]
    if kind in {"regex", "valid_regex"}:
        return ["Translate each word condition into a prefix, middle block or suffix.",
                "Use the stated precedence: star, then concatenation, then union; add parentheses to change grouping.",
                "Compare the candidate against the exact condition, including the empty word and boundary cases."]
    if kind in {"shortest_in", "shortest_out"}:
        return ["Check the shortest possible word lengths first.",
                "Enumerate accepted or rejected words in increasing length, preserving ties.",
                "Choose three distinct candidates whose membership and length ranks match that list."]
    if kind == "automaton":
        return ["Read each row as the next state for one alphabet symbol.",
                "Follow the whole input, including the state after the final symbol.",
                "Look for a short word on which a candidate table disagrees with the regex."]
    return ["Identify the exact course definition or construction step being tested.",
            "Check the empty word, accepting states and direction of each transition.",
            "Reject any statement that changes a zero-copy star, consumes ε, or claims an excluded proof is examinable."]

def reasoning_for(question: dict, accepted: list[dict]) -> tuple[list[str], str, str]:
    kind = question["kind"]
    labels = [option["label"] for option in accepted]
    answer = " and ".join(labels)
    if kind in {"membership", "nonmembership", "difference", "status_vector", "bounded_set"}:
        why = ["Read the expression from its innermost groups, respecting union, concatenation and Kleene-star precedence.",
               "Evaluate the candidates with an ε-NFA; the correct choice has exactly the requested membership or length-bounded set."]
        trap = "Do not confuse the empty word ε with the empty language ∅, or let a star consume a symbol by itself."
    elif kind in {"regex", "valid_regex"}:
        why = ["Translate the English condition into the required blocks and their order.",
               "The accepted expression matches the full condition; exact product-state comparison checks all word lengths."]
        trap = "A plausible-looking expression can change the language when a star or parentheses move."
    elif kind in {"shortest_in", "shortest_out"}:
        why = ["Enumerate words in increasing length and record whether the NFA accepts each one.",
               "The correct triple contains three distinct valid words with the first three length ranks, including any ties."]
        trap = "Do not list three arbitrary examples or skip another word of shorter length."
    elif kind == "automaton":
        why = ["Interpret the expression as a language using the recursive meanings of union, concatenation and star.",
               "The correct deterministic table is equivalent to that language; a product search detects any distinguishing input for the others."]
        trap = "A transition table must preserve the whole accepted language, not just one example string."
    else:
        why = ["Apply the named course rule to the precise claim in the option.",
               "Check the base case or input boundary that determines whether the claim holds."]
        trap = "Do not substitute a familiar but different theorem or an out-of-scope proof for the taught construction."
    return why, trap, answer

def qref(file: str, q: str, title: str, note: str) -> dict:
    return worksheet_ref(file, q, title, note)

def add_tutorial(id: str, subpart: str, prompt: str, kind: str, target, options: list,
                 *, activity: str, activity_title: str, givens: str, slides: tuple[int, ...],
                 concepts: tuple[str, ...], difficulty: str, minutes: int, multi: bool = False,
                 extra: dict | None = None, additional_refs: list | None = None,
                 figure: dict | None = None):
    refs = [qref("Tutorial_exercises_10.pdf", subpart, "Tutorial Exercise",
                 f"Original task and givens for {subpart}.")]
    refs += [qref("Solutions_to_tutorial_exercises_10.pdf", subpart,
                  "Solutions · Tutorial Exercise", f"Check the computed result for {subpart}.")]
    refs += additional_refs or []
    add_question(id, prompt, kind, target, options, activity=activity,
                 activity_title=activity_title, givens=givens, slides=slides,
                 concept_ids=concepts, difficulty=difficulty, minutes=minutes,
                 multi=multi, origin="official", question=subpart,
                 question_file="Tutorial_exercises_10.pdf", question_refs=refs,
                 figure=figure, extra=extra)

def add_practice(id: str, subpart: str, prompt: str, kind: str, target, options: list,
                 *, activity: str, activity_title: str, givens: str, slides: tuple[int, ...],
                 concepts: tuple[str, ...], difficulty: str, minutes: int, multi: bool = False,
                 extra: dict | None = None):
    refs = [qref("Practice_work_10.pdf", subpart, "Practice Work",
                 f"Original task and givens for {subpart}."),
            qref("Solutions_to_practice_work_10.pdf", subpart,
                 "Solutions · Practice Work", f"Compare the candidate expression or automaton for {subpart}.")]
    add_question(id, prompt, kind, target, options, activity=activity,
                 activity_title=activity_title, givens=givens, slides=slides,
                 concept_ids=concepts, difficulty=difficulty, minutes=minutes,
                 multi=multi, origin="official", question=subpart,
                 question_file="Practice_work_10.pdf", question_refs=refs, extra=extra)

# Official tutorial and practice tasks. Regex text uses the visible PDF symbols;
# the original PDF's square and diamond glyphs are rendered faithfully below.
EXPR_T101 = "a(ab∪ba*)b*(ab)*"
add_tutorial("T10.1", "10.1",
             f"Which option gives every string of length at most 3 in {regex_latex(EXPR_T101)}?",
             "bounded_set", EXPR_T101,
             word_set_options([
                 ("ab","aba","abb","aab"),
                 ("ab","aba","abb"),
                 ("ab","abb","aab","aa"),
                 ("ab","aba","abb","aab","abab"),
                 ("","ab","aba","abb","aab"),
             ]), activity="T10.1", activity_title="Tutorial 10.1 · bounded language",
             givens=f"The regular expression is {regex_latex(EXPR_T101)}; list all its words of length ≤ 3.",
             slides=(220,221,218), concepts=("meaning","syntax"), difficulty="Warmup", minutes=4,
             extra={"alphabet":"ab","bound":3})

EXPR_T102 = "(□◇∪◇)*□(◇◇)*"
T102_WORDS = ("□◇□□◇◇","□◇◇◇◇","□◇◇□")
add_tutorial("T10.2", "10.2",
             f"For {regex_latex(EXPR_T102)}, which option correctly classifies the three printed words?",
             "status_vector", EXPR_T102,
             status_options([(False,True,True),(False,False,True),(True,True,False),
                             (True,False,True),(False,True,False)], T102_WORDS),
             activity="T10.2", activity_title="Tutorial 10.2 · membership checks",
             givens=f"Use {regex_latex(EXPR_T102)} over the visibly printed square/diamond alphabet and classify {', '.join(regex_latex(w) for w in T102_WORDS)}.",
             slides=(220,221,218), concepts=("meaning","syntax"), difficulty="Warmup", minutes=4,
             extra={"words":T102_WORDS})

EXPR_T103A = "a*(b∪abb)b*b"
add_tutorial("T10.3(a)", "10.3(a)",
             f"Choose three of the shortest words in {regex_latex(EXPR_T103A)}.",
             "shortest_in", EXPR_T103A,
             word_set_options([("bb","bbb","abb"),("bb","bbb","abbb"),
                               ("b","bb","bbb"),("bb","abb","bba"),
                               ("bb","abb","aaab")]),
             activity="T10.3", activity_title="Tutorial 10.3 · shortest members",
             givens="For each printed expression, select three shortest words in its language.",
             slides=(218,220,221), concepts=("syntax","meaning"), difficulty="Warmup", minutes=4,
             extra={"alphabet":"ab"})
EXPR_T103B = "(a∪ab)(a*∪ab)*b"
add_tutorial("T10.3(b)", "10.3(b)",
             f"Choose three of the shortest words in {regex_latex(EXPR_T103B)}.",
             "shortest_in", EXPR_T103B,
             word_set_options([("ab","abb","aab"),("b","ab","abb"),
                               ("ab","aab","aaab"),("ab","abb","bab"),
                               ("abb","aab","abab")]),
             activity="T10.3", activity_title="Tutorial 10.3 · shortest members",
             givens="For each printed expression, select three shortest words in its language.",
             slides=(218,220,221), concepts=("syntax","meaning"), difficulty="Warmup", minutes=4,
             extra={"alphabet":"ab"})

for subpart, expression, claims, multi in [
    ("10.4(a)","a*aabb*",[("","a","b"),("a","b","aa"),("","aa","bb"),
                           ("","a","bb"),("b","ab","ba")],False),
    ("10.4(b)","(aa)*(bba)*(bb)*",[("a","b","ab"),("a","b","ba"),
                                    ("a","b","aa"),("a","ab","bb"),("b","ab","ba")],False),
    ("10.4(c)","a*(bba)*b*",[("ba","aba","bab"),("ba","aba","baa"),
                               ("ba","bab","baa"),("ab","aba","bab"),
                               ("ba","aa","bb")],True),
]:
    label = subpart[-2]
    add_tutorial("T10.4("+label+")", subpart,
                 f"Which triples give three shortest nonmembers of {regex_latex(expression)}.",
                 "shortest_out", expression, word_set_options(claims),
                 activity="T10.4", activity_title="Tutorial 10.4 · shortest nonmembers",
                 givens="Alphabet {a,b}. Each option is a triple. Allow ties at the third shortest length.",
                 slides=(218,220,221), concepts=("syntax","meaning"), difficulty="Exam-Level", minutes=4,
                 multi=(multi or subpart == "10.4(b)"), extra={"alphabet":"ab"})

EXPR_T105 = {
    "a":"◇*□◇*",
    "b":"□□(□∪◇)*",
    "c":"□□(□∪◇)*◇◇",
    "d":"(□∪◇)*(□□□∪◇◇◇)(□∪◇)*",
    "e":"□*(◇□*◇□*)*",
}
T105_OPTIONS = {
    "a":["◇*□◇*","(◇∪ε)*□◇*","◇*□□◇*","□*◇□*","◇*□*"],
    "b":["□□(□∪◇)*","□□□(□∪◇)*","(□∪◇)*□□","□□◇*","□(□∪◇)*"],
    "c":["□□(□∪◇)*◇◇","□□◇◇∪□□(□∪◇)(□∪◇)*◇◇",
         "(□∪◇)*□□◇◇","□□(□∪◇)*◇","□□(□∪◇)*"],
    "d":["(□∪◇)*(□□□∪◇◇◇)(□∪◇)*",
         "(□∪◇)*□□□(□∪◇)*∪(□∪◇)*◇◇◇(□∪◇)*",
         "(□∪◇)*□□□","(□∪◇)*◇◇◇(□∪◇)*",
         "(□∪◇)*(□□□◇◇◇)(□∪◇)*"],
    "e":["□*(◇□*◇□*)*","(□∪◇◇)*","□*(◇◇□*)*",
         "□*◇□*◇□*","(□∪◇)*"],
}
for subpart, target in EXPR_T105.items():
    add_tutorial("T10.5("+subpart+")", "10.5("+subpart+")",
                 f"Which expressions satisfy condition ({subpart})?",
                 "regex", target, regex_options(T105_OPTIONS[subpart]),
                 activity="T10.5", activity_title="Tutorial 10.5 · describe by expression",
                 givens="Alphabet {□,◇}.",
                 slides=(216,219,218), concepts=("design","syntax"), difficulty="Exam-Level", minutes=5,
                 multi=(subpart in {"a", "c", "d"}), extra={"meaning": {
                     "a":"exactly one square, with any number of diamonds on either side",
                     "b":"two initial squares followed by any word over the alphabet",
                     "c":"two initial squares and two final diamonds, with any middle word",
                     "d":"words containing □□□ or ◇◇◇ (or both)",
                     "e":"an even number of diamonds and any placement of squares",
                 }[subpart]})

T106_FACTS = [
    ("A regular expression for the language is (0∪1)*0110; it denotes all words ending in 0110.",
     {"predicate":"regex_regular","regex":"(0∪1)*0110","reason":"The expression allows any binary prefix and then requires exactly the suffix 0110."}),
    ("Thompson's construction converts that regular expression to an equivalent finite automaton.",
     {"predicate":"thompson_existence","regex":"(0∪1)*0110","reason":"Thompson's construction supplies an equivalent NFA for every regular expression."}),
    ("Every infinite language is nonregular.",
     {"predicate":"infinite_regular_claim","regex":"(0∪1)*","reason":"The language of (0∪1)* is infinite and regular, so it is a counterexample to the universal claim."}),
    ("The proof must use Kleene's reverse algorithm.",
     {"predicate":"kleene_required","reason":"The keyword sheet explicitly says Kleene's reverse algorithm is not covered; the expression and Thompson construction suffice."}),
    ("The suffix condition cannot be represented by a finite expression.",
     {"predicate":"suffix_unrepresentable","counterexample":"(0∪1)*0110","target":"(0∪1)*0110","reason":"The exact suffix is represented by a fixed concatenated block after a starred binary prefix."}),
]
add_tutorial("T10.6", "10.6",
             "Which reasons correctly establish that the binary words with suffix 0110 form a regular language?",
             "fact", None, [{"label":label,"claim":claim} for label,claim in T106_FACTS],
             activity="T10.6", activity_title="Tutorial 10.6 · show regularity",
             givens="The language is {w | w is over {0,1} and 0110 is a suffix of w}.",
             slides=(226,227,228), concepts=("regular","design"), difficulty="Exam-Level", minutes=4,
             multi=True, extra={"factClaims":[claim for _label,claim in T106_FACTS]})

EXPR_T107 = {
    "a":"(a∪b)*ab",
    "b":"(0∪10)*(11)*∪0",
    "c":"(0(0∪11)*(01∪10))*1",
}
T107_CANDIDATES = {
    "a":["(a∪b)*ab","(a∪b)*ba","ab(a∪b)*","(a∪b)*a","(a∪b)*a(a∪b)*"],
    "b":["(0∪10)*(11)*∪0","(0∪10)*(11)*0*","(0∪10)*(11)*0",
         "(0∪10)*(11)*∪1","(0∪10)*(1)*∪0"],
    "c":["(0(0∪11)*(01∪10))*1","(0(0∪11)*(01∪10))*(0∪1)",
         "(0(0∪11)*(01∪10))*0","(0(0∪1)*(01∪10))*1",
         "(0(0∪11)*(00∪10))*1"],
}
for subpart, target in EXPR_T107.items():
    alphabet = tuple(sorted(set("01" if subpart!="a" else "ab")))
    qref_num = "10.7("+subpart+")"
    add_tutorial("T10.7("+subpart+")", qref_num, 
                 f"Choose the DFA table whose language is {regex_latex(target)}. An arrow marks the initial state; * marks favourable states.",
                 "automaton", target, table_options(T107_CANDIDATES[subpart], alphabet),
                 activity="T10.7", activity_title="Tutorial 10.7 · expression to automaton",
                 givens="Convert each printed regular language to a finite automaton accepting it.",
                 slides=(228,229,230,231), concepts=("thompson","syntax"), difficulty="Exam-Level", minutes=7,
                 extra={"alphabet":alphabet})

T108_EXPRESSIONS = {
    "a":("ε∪aa*b*a*",["ε∪aa*b*a*","a*∪aa*bb*a*","aa*b*a*",
                         "ε∪aa*b*","ε∪aa*b*a*b*"]),
    "b":("(a∪b)*aa(ba)*",["(a∪b)*aa(ba)*","(a∪b)*aa∪(a∪b)*aaba(ba)*",
                            "(a∪b)*ab(ba)*","(a∪b)*aa","a*(ba)*"]),
    "c":("b(a∪b)*∪(a∪b)*(aa∪bb)(a∪b)*",
         ["b(a∪b)*∪(a∪b)*(aa∪bb)(a∪b)*",
          "b(a∪b)*∪(a∪b)*aa(a∪b)*∪(a∪b)*bb(a∪b)*",
          "(a∪b)*aa(a∪b)*","b(a∪b)*","(a∪b)*(aa∪bb)"]),
}
PRIOR_TUTORIAL_REFS = {
    "a":[qref("Tutorial_exercises_8.pdf","8.6","Tutorial Exercise","Original DFA reused by Tutorial 10.8(a).")],
    "b":[qref("Tutorial_exercises_8.pdf","8.7","Tutorial Exercise","Original DFA reused by Tutorial 10.8(b).")],
    "c":[qref("Tutorial_exercises_9.pdf","9.1","Tutorial Exercise","Original DFA reused by Tutorial 10.8(c).")],
}
for subpart, (target, candidates) in T108_EXPRESSIONS.items():
    q = "10.8("+subpart+")"
    add_tutorial("T10.8("+subpart+")", q,
                 "Select every regular expression that denotes the language of the read-only automaton.",
                 "regex", target, regex_options(candidates),
                 activity="T10.8("+subpart+")", activity_title="Tutorial 10.8("+subpart+") · automaton to expression",
                 givens="Use the machine shown.",
                 slides=(238,227,226), concepts=("regular","meaning"), difficulty="Tricky", minutes=6,
                 multi=True, additional_refs=PRIOR_TUTORIAL_REFS[subpart], figure=SOURCE_FIGURES["T10.8("+subpart+")"],
                 extra={"meaning":"the same set of words as the displayed deterministic automaton"})

EXPR_T109 = "aaa*b*∪(ab)*ba*b∪(ab)*aba*b"
T109_CANDIDATES = [EXPR_T109,"aaa*b*∪(ab)*(b∪ab)a*b",
                   "aaa*b*∪(ab)*ba*b","aaa*b*∪(ab)*(a∪b)a*b",
                   "aaa*b*∪(ab)*ba*∪(ab)*aba*b"]
add_tutorial("T10.9", "10.9",
             "Select every expression that denotes the language of the read-only NFA.",
             "regex", EXPR_T109, regex_options(T109_CANDIDATES),
             activity="T10.9", activity_title="Tutorial 10.9 · NFA to expression",
             givens="Start at s. Only d is favourable.",
             slides=(238,227,226), concepts=("regular","meaning"), difficulty="Tricky", minutes=7,
             multi=True, additional_refs=[qref("Tutorial_exercises_9.pdf","9.5","Tutorial Exercise",
                                             "Original NFA also referenced by Tutorial 10.9.")],
             figure=SOURCE_FIGURES["T10.9"],
             extra={"meaning":"the same set of words as the displayed nondeterministic automaton"})

EXPR_P101A = "(y∪xy)*(ε∪x)"
add_practice("P10.1(a)", "10.1(a)",
             "Choose every regular expression for strings over {x,y} that do not contain xx.",
             "regex", EXPR_P101A,
             regex_options([EXPR_P101A,"(y∪xy)*∪(y∪xy)*x","(y∪xy)*x",
                            "(x∪y)*","y*(xy)*"]),
             activity="P10.1", activity_title="Practice Work 10.1 · no xx",
             givens="Let S={x,y}. Find a regular expression for strings that do not contain the substring xx.",
             slides=(216,219,218), concepts=("design","syntax"), difficulty="Exam-Level", minutes=5,
             multi=True, extra={"meaning":"all strings over {x,y} with no two consecutive x symbols"})
EXPR_P101B = "y∪(x∪y)*(yy∪xy∪yx)"
add_practice("P10.1(b)", "10.1(b)",
             "Choose every regular expression for strings over {x,y} with at least one y that do not end in xx.",
             "regex", EXPR_P101B,
             regex_options([EXPR_P101B,"(x∪y)*y∪(x∪y)*yx","(x∪y)*y",
                            "y∪(x∪y)*yx","(x∪y)*(yy∪yx)"]),
             activity="P10.1", activity_title="Practice Work 10.1 · contains y and avoids xx suffix",
             givens="Let S={x,y}. Find a regular expression for strings with at least one y and not ending in xx.",
             slides=(216,219,218), concepts=("design","syntax"), difficulty="Exam-Level", minutes=6,
             multi=True, extra={"meaning":"at least one y and the last two characters are not xx"})

EXPR_P102 = "b(ab)*(bb∪aa)*ba"
P102_CANDIDATES = [EXPR_P102,"b(ab)*(bb∪aa)*b","b(a∪b)*(bb∪aa)*ba",
                   "b(ab)*(bb∪aa)ba","b(ab)*(bb∪aa)*(ba)*"]
add_practice("P10.2", "10.2",
             f"Which DFA table accepts exactly {regex_latex(EXPR_P102)}? An arrow marks the initial state; * marks favourable states.",
             "automaton", EXPR_P102, table_options(P102_CANDIDATES, tuple("ab")),
             activity="P10.2", activity_title="Practice Work 10.2 · expression to automaton",
             givens=f"Convert {regex_latex(EXPR_P102)} to a finite automaton accepting it.",
             slides=(228,229,230,231), concepts=("thompson","syntax"), difficulty="Exam-Level", minutes=7,
             extra={"alphabet":tuple("ab")})

# Fresh, independently evaluated exam-style material. Exactly half of these
# practice questions use select-all scoring.
def add_extra(number: int, prompt: str, kind: str, target, options: list,
              *, slides: tuple[int, ...], concepts: tuple[str, ...], difficulty: str,
              minutes: int, multi: bool, extra: dict | None = None,
              title: str = "Regular-language practice"):
    part_id = f"G10-{number:02d}"
    add_question(part_id, prompt, kind, target, options,
                 activity=f"extra-{number:02d}",
                 activity_title=f"AI-Generated Extra · {title}",
                 givens="",
                 slides=slides, concept_ids=concepts, difficulty=difficulty,
                 minutes=minutes, multi=multi, origin="generated", extra=extra)

def extra_regex(number: int, target: str, candidates: list[str], meaning: str,
                *, slides=(216,218,220,221), concepts=("syntax","meaning"),
                difficulty="Exam-Level", multi=True, title="Equivalent expressions"):
    add_extra(number, f"Which expressions describe {meaning}?",
              "regex", target, regex_options(candidates), slides=slides,
              concepts=concepts, difficulty=difficulty, minutes=5, multi=multi,
              extra={"meaning":meaning}, title=title)

extra_regex(1, "(a∪b)*ab",
            ["(a∪b)*ab", "(a*b*)*ab", "ab∪(a∪b)(a∪b)*ab", "(a∪b)*a", "(a∪b)*ba"],
            "all words over {a,b} that end in ab", slides=(216,219,220,221),
            title="A fixed suffix")
extra_regex(2, "a*", ["a*", "(aa)*", "a*a", "a*∪b", "(a∪b)*"],
            "zero or more a symbols", slides=(217,218,220,221), multi=False,
            difficulty="Warmup", title="Zero or more copies")
add_extra(3, "Which listed words belong to the language of a*ba*?", "membership", "a*ba*",
          word_options(["b","ab","baa","aa","abb"]), slides=(220,221),
          concepts=("meaning","syntax"), difficulty="Warmup", minutes=4, multi=True,
          title="Exactly one b")
add_extra(4, "Choose three of the shortest words in a*b*.", "shortest_in", "a*b*",
          word_set_options([("","a","b"),("a","b","aa"),("","a","aa"),
                            ("","b","ab"),("","a","ba")]),
          slides=(218,220,221), concepts=("syntax","meaning"), difficulty="Warmup",
          minutes=4, multi=False, extra={"alphabet":"ab"}, title="Shortest members")
extra_regex(5, "(ab)*", ["(ab)*", "ab(ab)*", "ε∪ab", "a*b*", "(ab)"],
            "zero or more repetitions of the block ab", slides=(217,220,221),
            multi=False, title="Star and a repeated block")
add_extra(6, "Which set lists every word of length at most 2 in (ab∪ba)*?", "bounded_set",
          "(ab∪ba)*", word_set_options([("","ab","ba"),("ab","ba"),("","ab","ba","abab"),
                                      ("","a","b"),("","ab","ba","aa")]),
          slides=(220,221,222), concepts=("meaning","syntax"), difficulty="Warmup",
          minutes=4, multi=False, extra={"alphabet":"ab","bound":2}, title="Bounded enumeration")
extra_regex(7, "(0∪1)*0110",
            ["(0∪1)*0110", "(1*0*)*0110", "0110∪(0∪1)(0∪1)*0110", "(0∪1)*110", "(0∪1)*0"],
            "binary words ending in 0110", slides=(219,220,221,226),
            concepts=("design","meaning","regular"), title="A binary suffix")
add_extra(8, "For the language (a∪b)*ab, choose the correct membership vector for ab, aa, bab.",
          "status_vector", "(a∪b)*ab",
          status_options([(True,False,True),(True,True,True),(False,False,True),
                          (True,False,False),(False,True,True)], ("ab","aa","bab")),
          slides=(220,221,224), concepts=("meaning","syntax"), difficulty="Warmup",
          minutes=4, multi=False, extra={"words":("ab","aa","bab")}, title="Trace membership")
add_extra(9, "Select every word in a*b but not in a*.", "difference", ("a*","a*b"),
          word_options(["b","ab","aa","aab","ba"]), slides=(220,221,224),
          concepts=("meaning","syntax"), difficulty="Exam-Level", minutes=4,
          multi=True, title="Language difference")
add_extra(10, "Which single word is not in a*b*?", "nonmembership", "a*b*",
          word_options(["","a","b","ab","ba"]), slides=(220,221,224),
          concepts=("meaning","syntax"), difficulty="Warmup", minutes=3,
          multi=False, title="A boundary counterexample")
extra_regex(11, "(a∪b)*a(a∪b)*",
            ["(a∪b)*a(a∪b)*", "b*a(a∪b)*", "(a∪b)*ab*",
             "(a∪b)*a", "(a∪b)*"],
            "all words over {a,b} containing at least one a", slides=(216,219,220,221),
            concepts=("design","meaning"), title="A required symbol")
add_extra(12, "Choose the DFA table whose language is exactly (0∪1)*01. An arrow marks the initial state; * marks favourable states.", "automaton",
          "(0∪1)*01", table_options(["(0∪1)*01","(0∪1)*10","01(0∪1)*",
                                     "(0∪1)*0","(0∪1)*0(0∪1)*"], tuple("01")),
          slides=(228,229,230), concepts=("thompson","syntax"), difficulty="Exam-Level",
          minutes=7, multi=False, extra={"alphabet":tuple("01")}, title="Regex to DFA")
extra_regex(13, "a*b*", ["a*b*", "a*∪a*bb*", "b*∪aa*b*", "(a∪b)*", "b*a*"],
            "any number of a symbols followed by any number of b symbols", slides=(217,218,220,221),
            difficulty="Exam-Level", title="Concatenated stars")
add_extra(14, "Choose the DFA table that accepts exactly the words ending in b. An arrow marks the initial state; * marks favourable states.", "automaton",
          "(a∪b)*b", table_options(["(a∪b)*b","(a∪b)*a","b(a∪b)*","a*b*","(a∪b)*"], tuple("ab")),
          slides=(228,229,230,231), concepts=("thompson","design"), difficulty="Exam-Level",
          minutes=7, multi=False, extra={"alphabet":tuple("ab")}, title="A DFA for a suffix")
extra_regex(15, "(a∪ba)*(ε∪b)",
            ["(a∪ba)*(ε∪b)", "(a∪ba)*∪(a∪ba)*b", "(ε∪b)(a∪ab)*", "(a∪b)*", "a*b*"],
            "all words over {a,b} without the substring bb", slides=(216,219,220,221),
            concepts=("design","meaning"), difficulty="Tricky", title="Avoiding a substring")
extra_regex(16, "a(a∪b)*b", ["(a∪b)*b","ab(a∪b)*","a*b*","a(a∪b)*b","a(ba)*b","a(a∪b)*"],
            "words over {a,b} that start with a and end in b", slides=(216,219,220,221),
            difficulty="Warmup", multi=False, title="Fixing both endpoints")
extra_regex(17, "0*10*", ["0*10*","(00)*(ε∪0)10*","0*1(ε∪00*0∪0)","(0∪1)*1(0∪1)*","(0∪1)*"],
            "binary words with exactly one 1", slides=(216,219,220,221),
            concepts=("design","meaning"), title="Exactly one symbol")
add_extra(18, "Choose three of the shortest words not in a*b*.", "shortest_out", "a*b*",
          word_set_options([("ba","aba","baa"),("ba","ab","baa"),("ba","aba","bba"),
                            ("aba","baa","bab"),("ba","aa","baa")]),
          slides=(218,220,221), concepts=("syntax","meaning"), difficulty="Tricky",
          minutes=5, multi=True, extra={"alphabet":"ab"}, title="Shortest nonmembers")
add_extra(19, "Which listed words belong to (ab∪ba)*?", "membership", "(ab∪ba)*",
          word_options(["","ab","baab","aa","aba"]), slides=(220,221,222),
          concepts=("meaning","syntax"), difficulty="Exam-Level", minutes=4,
          multi=True, title="Repeated alternatives")
add_extra(20, "For (0∪1)*0110, choose the membership vector for 0110, 10110, 011.",
          "status_vector", "(0∪1)*0110",
          status_options([(True,True,False),(True,False,False),(False,True,True),
                          (True,True,True),(False,False,False)], ("0110","10110","011")),
          slides=(220,221,224), concepts=("meaning","syntax"), difficulty="Exam-Level",
          minutes=4, multi=False, extra={"words":("0110","10110","011")}, title="Suffix checks")
extra_regex(21, "(0∪1)*1", ["(0∪1)*1","(00*∪1)*1","1∪(0∪1)(0∪1)*1","(0∪1)*0","1(0∪1)*"],
            "all nonempty binary words ending in 1", slides=(216,219,220,221),
            concepts=("design","meaning"), title="Binary words ending in 1")
add_extra(22, "Which single word is not in (a∪b)*ab?", "nonmembership", "(a∪b)*ab",
          word_options(["ab","aab","baab","bbab","aba"]), slides=(220,221,224),
          concepts=("meaning","design"), difficulty="Tricky", minutes=4,
          multi=False, title="A forbidden repeated block")
extra_regex(23, "(0∪1)*01(0∪1)*",
            ["(0∪1)*01(0∪1)*","0*1(0∪1)*","(0∪1)*0(0∪1)*0(0∪1)*",
             "(0∪1)*10(0∪1)*","(0∪1)*01"],
            "all binary words containing the substring 01", slides=(216,219,220,221),
            concepts=("design","meaning"), multi=False, title="An internal substring")
extra_regex(24, "(00)*11",
            ["0*11","(00∪11)*","(00)*11","(0011)*","(00)*1*","00*11"],
            "binary words with an even number of zeros followed by exactly two ones", slides=(216,219,220,221),
            concepts=("design","meaning"), difficulty="Exam-Level", multi=False,
            title="Pairing zeros before a suffix")

# Two guided MCQ walkthroughs use the same response format as practice.
REGEX_AB_TREE = drawing(
    [n("root","·",230,0),n("star","*",110,90),n("union","∪",110,180),
     n("a","a",35,270),n("b","b",185,270),n("tail_a","a",330,90),n("tail_b","b",430,90)],
    [edge("root","star",""),edge("root","tail_a",""),edge("root","tail_b",""),
     edge("star","union",""),edge("union","a",""),edge("union","b","")],
    "Syntax tree for (a∪b)*ab: any prefix over a,b followed by the fixed suffix ab.")
add_question("W10-R1", "Which strings are accepted by (a∪b)*ab?", "membership", "(a∪b)*ab",
             word_options(["ab","aab","bab","ba","abb"]), activity="worked-suffix",
             activity_title="Worked example · read a regular expression",
             givens="Read (a∪b)*ab as any prefix over {a,b}, followed by the exact suffix ab.",
             slides=(218,220,221,224), concept_ids=("syntax","meaning"), difficulty="Warmup",
             minutes=5, multi=True, origin="worked", figure=REGEX_AB_TREE,
             animation_steps=[
                 {"caption":"The root is concatenation, so both factors must be matched in order.","activeNodes":["root"],"activeEdges":[],"revealThrough":0},
                 {"caption":"The left factor is a starred union; each repeated choice contributes either a or b.","activeNodes":["star","union","a","b"],"activeEdges":[0,3,4,5],"revealThrough":4},
                 {"caption":"After the arbitrary prefix, the two right-hand concatenated leaves require a then b.","activeNodes":["root","tail_a","tail_b"],"activeEdges":[1,2],"revealThrough":6},
                 {"caption":"A word is accepted exactly when the final two symbols are ab; the earlier prefix is unrestricted.","activeNodes":["star","tail_a","tail_b"],"activeEdges":[0,1,2],"revealThrough":6}],
             extra={"meaning":"all words over {a,b} that end in ab"})
add_question("W10-T1", "Which strings are accepted by the Thompson NFA for a∪ab?", "membership",
             "a∪ab", word_options(["a","ab","","b","aba"]), activity="worked-thompson",
             activity_title="Worked example · Thompson union", givens="The NFA branches by ε into an a path and an ab path.",
             slides=(228,229,232,233), concept_ids=("thompson","meaning"), difficulty="Exam-Level",
             minutes=6, multi=True, origin="worked", figure=UNION_NFA_FIGURE,
             animation_steps=union_nfa_steps(),
             extra={"meaning":"the two words a and ab"})

def machine_animation(fig: dict) -> list[dict]:
    edges = fig["edges"]
    result = [{"caption":"Begin at the marked initial state; no input has been consumed.",
               "activeNodes":[fig["machine"]["initial"]],"activeEdges":[],"revealThrough":0}]
    for index, item in enumerate(edges):
        source, target, label = item["from"], item["to"], item.get("label", "")
        if label == "ε":
            caption = f"The ε-jump from {source} to {target} changes state without consuming input."
        else:
            caption = f"When {label} is read at {source}, this transition leads to {target}."
        result.append({"caption":caption,"activeNodes":[source,target],
                       "activeEdges":[index],"revealThrough":index+1})
    return result

def regex_tree_steps() -> list[dict]:
    return [
        {"caption":"The root concatenation means its left and right expressions are read in sequence.",
         "activeNodes":["root"],"activeEdges":[],"revealThrough":0},
        {"caption":"The left subtree is a star over a union, so it supplies any prefix over a and b.",
         "activeNodes":["star","union","a","b"],"activeEdges":[0,3,4,5],"revealThrough":6},
        {"caption":"The right subtree is the fixed concatenation ab, so the whole word must end in those two symbols.",
         "activeNodes":["tail_a","tail_b"],"activeEdges":[1,2],"revealThrough":6},
    ]

CONCEPTS = [
    {"id":"syntax","title":"Regular-expression syntax",
     "plainEnglish":"A short pattern can be built from symbols and a few repeatable operations.",
     "courseRule":"The base expressions are ∅, ε and each alphabet symbol. If R and Z are regular expressions, then (R∪Z), RZ and R* are regular expressions.",
     "watchOut":"Star binds more tightly than concatenation, which binds more tightly than union; (aa)*b and aa*b mean different things.",
     "notation":["∅: empty language","ε: empty word","∪: choice","juxtaposition: concatenation","*: zero or more repetitions"],
     "minutes":10,"slides":[217,218],"figure":REGEX_TREE,
     "steps":[
       {"caption":"The root node combines two expressions by concatenation.","activeNodes":["root"],"activeEdges":[],"revealThrough":0},
       {"caption":"Read the left a first, then enter the right concatenation.","activeNodes":["root","left","right"],"activeEdges":[0,1],"revealThrough":2},
       {"caption":"The next factor is a, followed by b*; the star may contribute zero b symbols.","activeNodes":["a2","star","b"],"activeEdges":[2,3,4],"revealThrough":5}],
     "cheat":{"text":"Star > concatenation > union; parenthesize when changing the grouping.","rank":1}},
    {"id":"meaning","title":"The language of an expression",
     "plainEnglish":"An expression is finite text that describes a set of words, sometimes an infinite set.",
     "courseRule":"L(∅)=∅, L(ε)={ε}, L(a)={a}, L(R∪Z)=L(R)∪L(Z), L(RZ)=L(R)L(Z), and L(R*) is zero or more concatenated copies of words from L(R).",
     "watchOut":"ε is one word and ∅ is no words; a starred expression always includes ε.",
     "notation":["L(R): the language denoted by R","R*: zero or more copies, including zero"],
     "minutes":10,"slides":[220,221,225],"figure":LANGUAGE_MAP,
     "steps":[
       {"caption":"Start with a finite written expression R.","activeNodes":["expr"],"activeEdges":[],"revealThrough":0},
       {"caption":"Its meaning is the language L(R), a set of words.","activeNodes":["expr","words"],"activeEdges":[0],"revealThrough":1},
       {"caption":"A finite pattern can denote an infinite set, such as all repetitions of one symbol.","activeNodes":["finite","expr","words","set"],"activeEdges":[0,1,2],"revealThrough":3}],
     "cheat":{"text":"For star, include zero copies: ε is always present in L(R*).","rank":2}},
    {"id":"design","title":"Translate a language condition",
     "plainEnglish":"Break a word condition into its prefix, repeated middle and suffix.",
     "courseRule":"Construct the expression from the exact order and allowed repetition of blocks, then check boundary cases such as ε and the shortest words.",
     "watchOut":"A union permits alternatives at that exact point; it does not mean arbitrary interleaving.",
     "notation":["(R∪Z): choose either expression","RZ: a word from R followed by a word from Z"],
     "minutes":11,"slides":[216,219,222,223,224],"figure":NO_DOUBLE_X_FIGURE,
     "steps":no_double_x_steps(),
     "cheat":{"text":"Translate required order first; test ε and shortest boundary strings.","rank":3}},
    {"id":"thompson","title":"Thompson’s construction",
     "plainEnglish":"Build an NFA for a complex expression by joining smaller NFAs with ε-jumps.",
     "courseRule":"Use base NFAs for ∅, ε and symbols; recursively combine for union, concatenation and star. ε consumes no input.",
     "watchOut":"Union branches to both alternatives; concatenation links the first machine’s accepting state to the second; star also allows zero copies.",
     "notation":["NFA: nondeterministic finite automaton","ε-edge: transition consuming no symbol"],
     "minutes":14,"slides":[227,228,229,230,231,232],"figure":UNION_NFA_FIGURE,
     "steps":union_nfa_steps(),
     "cheat":{"text":"Thompson converts expressions to equivalent NFAs using ε-links for union, concatenation and star.","rank":4}},
    {"id":"regular","title":"Regular languages and automata",
     "plainEnglish":"A language is regular exactly when some regular expression or finite automaton describes it.",
     "courseRule":"The class of languages represented by regular expressions equals the class recognized by finite automata.",
     "watchOut":"The course covers Thompson’s expression-to-NFA construction; it does not cover Kleene’s reverse algorithm.",
     "notation":["regular language: a language represented by a regular expression; equivalently, a finite-automaton language"],
     "minutes":9,"slides":[226,227,239],"figure":EQUIVALENCE_MAP,
     "steps":[
       {"caption":"A regular expression denotes a language.","activeNodes":["regex","fa"],"activeEdges":[0],"revealThrough":1},
       {"caption":"The same class of languages is recognized by finite automata.","activeNodes":["regex","fa"],"activeEdges":[0],"revealThrough":1}],
     "cheat":{"text":"Regular expression languages and finite-automaton languages are the same class.","rank":5}},
    {"id":"not-exam-scope","title":"Scope note: two topics not covered",
     "plainEnglish":"The course notes that nonregular languages exist, without teaching their formal proof here.",
     "courseRule":"Kleene’s automaton-to-expression algorithm and the formal proof of nonregularity are not covered in FC1.",
     "watchOut":"Do not treat a mention of a theorem or algorithm as an examinable construction.",
     "notation":[],"minutes":3,"slides":[227,238,240],"figure":EQUIVALENCE_MAP,
     "steps":[
       {"caption":"FC1 teaches Thompson’s construction from expressions to automata.","activeNodes":["regex","fa"],"activeEdges":[0],"revealThrough":1},
       {"caption":"The reverse Kleene algorithm is explicitly outside the covered material.","activeNodes":["fa","regex"],"activeEdges":[0],"revealThrough":1},
       {"caption":"Know that nonregular languages exist; a formal nonregularity proof is not required.","activeNodes":["regex","fa"],"activeEdges":[0],"revealThrough":1}],
     "scope":"not-exam"},
]

OFFICIAL_IDS = {
    "T10.1","T10.2","T10.3(a)","T10.3(b)","T10.4(a)","T10.4(b)","T10.4(c)",
    *(f"T10.5({part})" for part in "abcde"),"T10.6",
    *(f"T10.7({part})" for part in "abc"),*(f"T10.8({part})" for part in "abc"),
    "T10.9","P10.1(a)","P10.1(b)","P10.2"
}

OFFICIAL_SOLUTION_REGEXES = {
    "T10.5(a)":"◇*□◇*",
    "T10.5(b)":"□□(□∪◇)*",
    "T10.5(c)":"□□(□∪◇)*◇◇",
    "T10.5(d)":"(□∪◇)*(□□□∪◇◇◇)(□∪◇)*",
    "T10.5(e)":"□*(◇□*◇□*)*",
    "T10.6":"(0∪1)*0110",
    "T10.8(a)":"ε∪aa*b*a*",
    "T10.8(b)":"(a∪b)*aa(ba)*",
    "T10.8(c)":"b(a∪b)*∪(a∪b)*(aa∪bb)(a∪b)*",
    "T10.9":"aaa*b*∪(ab)*ba*b∪(ab)*aba*b",
    "P10.1(a)":"(y∪xy)*(ε∪x)",
    "P10.1(b)":"y∪(x∪y)*(yy∪xy∪yx)",
}

OFFICIAL_WORD_SOLUTIONS = {
    "T10.3(a)":("bb","bbb","abb"),
    "T10.3(b)":("ab","abb","aab"),
    "T10.4(a)":("","a","b"),
    "T10.4(b)":("a","b","ab"),
    "T10.4(c)":("ba","aba","bab"),
}

def verify_official_solutions() -> None:
    by_id = {question["id"]:question for question in QUESTIONS}
    for part_id, expression in OFFICIAL_SOLUTION_REGEXES.items():
        lesson_expression = (by_id[part_id]["options"][0]["claim"]["regex"]
                             if part_id == "T10.6" else by_id[part_id]["target"])
        assert equivalent_regex(lesson_expression, expression), part_id
    assert all_language_words(by_id["T10.1"]["target"],"ab",3) == {"ab","aba","abb","aab"}
    t102 = by_id["T10.2"]
    assert tuple(nfa_accepts(regex_nfa(t102["target"]), word)
                 for word in t102["extra"]["words"]) == (False,True,True)
    for part_id, words in OFFICIAL_WORD_SOLUTIONS.items():
        question = by_id[part_id]
        in_language = question["kind"] == "shortest_in"
        assert shortest_choice_valid(question["target"], question["extra"]["alphabet"],
                                     in_language, words), (part_id, words)
    # Number the unlabelled nodes of the three solution diagrams from the start.
    for part, finals, arrows in [
        ("T10.7(a)", "h", "a-b b-c cad d-a b-e ebf f-a aag gbh"),
        ("T10.7(b)", "bj", "a0b a-c c-d d-e e0f f-c d-g g1h h0i i-c c-j j1k k1l l-j"),
        ("T10.7(c)", "b", "a1b a-c c0d d-e e1f f1g g-d e0h h-d d0i i1j j-k d1l l0m m-k k-a")
    ]:
        diagram=dict(start="a",finals=set(finals),trans=[(u,None if x=="-" else x,v) for u,x,v in arrows.split()])
        assert distinguishing_word(diagram,regex_nfa(by_id[part]["target"])) is None
    assert distinguishing_word(OFFICIAL_P102_NFA, regex_nfa(EXPR_P102)) is None

def verify_questions() -> dict[str, list[str]]:
    assert len(QUESTIONS) == 49, f"Expected 23 official + 24 new + 2 worked items, got {len(QUESTIONS)}"
    assert len({question["id"] for question in QUESTIONS}) == len(QUESTIONS)
    official = {question["id"] for question in QUESTIONS if question["origin"] == "official"}
    generated = [question for question in QUESTIONS if question["origin"] == "generated"]
    assert official == OFFICIAL_IDS, (official - OFFICIAL_IDS, OFFICIAL_IDS - official)
    assert len(generated) == 24
    assert sum(question["multi"] for question in generated) == 11
    assert sum(question["multi"] for question in QUESTIONS if question["origin"] == "official") == 12
    answers = {}
    for question in QUESTIONS:
        if question.get("figure") and question["figure"].get("machine"):
            source_machine = figure_nfa(question["figure"])
            if question["kind"] == "regex":
                witness = distinguishing_word(source_machine, regex_nfa(question["target"]))
                assert witness is None, (question["id"], "diagram/solution mismatch", witness)
        labels = [option["label"] for option in question["options"]]
        assert len(labels) >= 5 and len(labels) == len(set(labels)), (question["id"], labels)
        correct = []
        for index, option in enumerate(question["options"]):
            assert isinstance(option["label"], str) and option["label"].strip()
            is_correct = evaluate_option(question, option)
            if is_correct:
                correct.append(chr(ord("A") + index))
        assert len(correct) >= 2 if question["multi"] else len(correct) == 1, (question["id"], correct)
        answers[question["id"]] = correct
    assert sum(len(answer) > 1 for answer in answers.values() if answer) / len(answers) >= .40
    assert .40 <= sum(question["multi"] for question in generated) / len(generated) <= .50
    return answers

def validate_animation(fig: dict, steps: list[dict]) -> None:
    validate_drawing(fig)
    nodes = {item["id"] for item in fig["nodes"]}
    edge_count = len(fig["edges"])
    assert steps
    for step in steps:
        assert set(step["activeNodes"]) <= nodes
        assert all(0 <= edge_index < edge_count for edge_index in step["activeEdges"])
        assert step.get("revealThrough", edge_count) <= edge_count
        assert step["caption"].strip()

def build_lesson() -> dict:
    verify_official_solutions()
    answers = verify_questions()
    for concept in CONCEPTS:
        validate_animation(concept["figure"], concept["steps"])
    grouped: dict[str, list[dict]] = {}
    for question in QUESTIONS:
        grouped.setdefault(question["activity"], []).append(question)
    activities = []
    reading_minutes = sum(concept["minutes"] for concept in CONCEPTS)
    practice_minutes = 0
    for activity_id, questions in grouped.items():
        is_worked = all(question["origin"] == "worked" for question in questions)
        assert is_worked or all(question["origin"] != "worked" for question in questions)
        first = questions[0]
        part_objects = []
        refs = []
        for question in questions:
            lecture = lecture_refs(question["slides"])
            question_sources = merge_refs(question["questionRefs"], lecture)
            refs = merge_refs(refs, question_sources)
            correct_ids = answers[question["id"]]
            choices = []
            for index, option in enumerate(question["options"]):
                choice_id = chr(ord("A") + index)
                is_correct = choice_id in correct_ids
                choices.append({"id":choice_id,"label":option["label"],
                                "marks":1 if is_correct else -1,
                                "explanation":explain_option(question, option, is_correct)})
            why, trap, _ = reasoning_for(question,
                      [option for index, option in enumerate(question["options"])
                       if chr(ord("A") + index) in correct_ids])
            labels = [question["options"][ord(choice)-ord("A")]["label"] for choice in correct_ids]
            part = {"id":question["id"],"prompt":question["prompt"],
                    "origin":question["origin"],
                    "originLabel":"Practice Work" if question.get("questionFile") == "Practice_work_10.pdf"
                                  else "Tutorial Exercise" if question["origin"] == "official"
                                  else "AI-Generated Extra",
                    "scope":"unmarked","difficulty":question["difficulty"],
                    "estimatedMinutes":question["minutes"],"sourceRefs":question_sources,
                    "hints":hints_for(question),
                    "response":{"kind":"recall","choices":choices,"accepted":correct_ids},
                    "solution":{"finalAnswer":", ".join(correct_ids)+" · "+" / ".join(labels),
                                "why":why,"trapFeedback":trap}}
            if question["origin"] == "worked":
                part["mockEligible"] = False
            part_objects.append(part)
        duration = sum(question["minutes"] for question in questions)
        activity_refs = refs
        activity = {"id":f"activity-{activity_id}","conceptIds":list(first["conceptIds"]),
                    "role":"worked" if is_worked else "practice", "givens":first["givens"],
                    "estimatedMinutes":duration,"sourceRefs":activity_refs,"parts":part_objects}
        figures = [question["figure"] for question in questions if question.get("figure")]
        if figures:
            activity["figure"] = figures[0]
            if figures[0].get("machine"):
                steps = machine_animation(figures[0])
            else:
                steps = next((question.get("animationSteps") for question in questions
                              if question.get("animationSteps")), None)
            if steps:
                validate_animation(figures[0], steps)
                activity["animationSteps"] = steps
        activities.append(activity)
        if is_worked:
            reading_minutes += duration
        else:
            practice_minutes += duration

    concepts = []
    for source in CONCEPTS:
        item = {"id":source["id"],"title":source["title"],
                "plainEnglish":source["plainEnglish"],"courseRule":source["courseRule"],
                "watchOut":source["watchOut"],"notation":source["notation"],
                "scope":source.get("scope","unmarked"),"figure":source["figure"],
                "animationSteps":source["steps"],"estimatedMinutes":source["minutes"],
                "sourceRefs":lecture_refs(source["slides"])}
        if "cheat" in source:
            item["cheat"] = source["cheat"]
        concepts.append(item)

    keywords = [
        "representing (possibly infinite) languages by (finite) regular expressions",
        "from language to regular expression",
        "from regular expression to language",
        "Thompson’s construction: algorithm for turning regular expressions to NFAs (Kleene’s algorithm, going backwards, is not covered in FC1)",
        "regular languages: those that can be represented by regular expressions, equivalently languages of finite automata",
        "just to know: nonregular languages exist (the proof is not covered in FC1)",
    ]
    lesson_refs = merge_refs(lecture_refs(tuple(SLIDES)), [keyword_ref()])
    lesson_minutes = reading_minutes + practice_minutes
    lesson = {"id":"week_10","week":"week_10","title":"Regular languages",
              "keywords":keywords,
              "objectives":[
                  "Build regular expressions using the FC1 grammar and precedence rules.",
                  "Interpret expressions as languages and enumerate or test their words.",
                  "Translate a language constraint into an expression and check boundary cases.",
                  "Apply Thompson’s construction from regular expressions to NFAs.",
                  "Recognize the equivalence between regular-expression and finite-automaton languages.",
                  "Keep Kleene’s reverse algorithm and formal nonregularity proofs outside exam scope."],
              "estimatedMinutes":lesson_minutes,"readingMinutes":reading_minutes,
              "practiceMinutes":practice_minutes,"sourceRefs":lesson_refs,
              "concepts":concepts,"activities":activities}
    assert lesson["estimatedMinutes"] == lesson["readingMinutes"] + lesson["practiceMinutes"]
    assert len({item["id"] for item in concepts}) == len(concepts)
    concept_ids = {item["id"] for item in concepts}
    for activity in activities:
        assert set(activity["conceptIds"]) <= concept_ids
        for part in activity["parts"]:
            assert len(part["hints"]) == 3
            assert set(part["response"]["accepted"]) <= {choice["id"] for choice in part["response"]["choices"]}
            assert len(part["sourceRefs"]) and any(ref_item["slideNumbers"] for ref_item in part["sourceRefs"])
            if part["origin"] == "official":
                assert any(ref_item["sourceFile"] in {
                    "Tutorial_exercises_10.pdf","Practice_work_10.pdf"}
                    and ref_item.get("question") for ref_item in part["sourceRefs"])
    assert sum(1 for activity in activities for part in activity["parts"]
               if part["origin"] == "generated") == 24
    from study_edits import calibrate, answer
    budgets = dict(zip(sorted(OFFICIAL_IDS), [
        8,8,12, 7,7,6,7,5,7,8,5,5,6,8,8,5,10,11,12,10,10,10,12
    ],strict=True))
    budgets.update({f"G10-{k:02}":v for k,v in enumerate(
        [7,3,4,4,4,4,7,4,5,3,7,10,6,8,8,5,7,7,5,4,6,4,6,6],1)})
    budgets.update({"W10-R1":6,"W10-T1":8})
    calibrate(lesson,dict(zip([x["id"] for x in concepts],[7,9,10,14,8,4],strict=True)),budgets)
    for item,example in zip(concepts,[
        "In ab*, only b can repeat.", "For example, a* includes ε, a and aa.",
        "For a suffix ab, allow anything first and fix ab at the end.",
        "For a∪b, jump to either branch before reading a letter.",
        "For instance, (aa)* describes all even-length runs of a.",
        "You can recognise equal counts in aⁿbⁿ as the course example without proving nonregularity."]):
        item["plainEnglish"] += " " + example
    for activity in activities:
        for part in activity["parts"]:
            pid=part["id"]
            if pid in STEPS:
                part["solution"]["why"]=STEPS[pid].split("|")
                if "array" in part["solution"]["finalAnswer"] or len(part["solution"]["finalAnswer"])>135:
                    answer(part,part["solution"]["why"][-1])
    return lesson


STEPS = {
    "W10-R1":"The star allows any prefix, even an empty one.|Read the last two letters. Only ab, aab and bab finish with ab.",
    "W10-T1":"At the start take one of two ε-jumps. Neither consumes a symbol.|The upper branch reads a. The other reads ab. Neither branch can consume any more letters.",
    "T10.1":"Start with a. Choosing ab gives aab, already at the limit.|Choosing ba* gives ab or aba. A trailing b can extend ab to abb. The final ab block would be too long.",
    "T10.2":"Reserve a square before an even tail of diamonds.|The first word leaves a stray square. The second uses an empty prefix and four final diamonds. The third uses □◇ then ◇ before its last square.",
    "T10.5(a)":"Place one compulsory square.|Only diamonds can appear on either side. Both sides may be empty.",
    "T10.5(b)":"Reserve the first two squares.|The rest is unrestricted, including a third square or no further symbol.",
    "T10.5(c)":"Fix □□ at the start and ◇◇ at the end.|The middle may be empty or any word over the two symbols.",
    "T10.5(d)":"Allow any prefix and suffix around one required block.|The block is □□□ or ◇◇◇. Either surrounding part can also contain the other block.",
    "T10.5(e)":"Pair successive diamonds. Allow any run of squares between them.|Repeat the pair zero or more times and allow squares at the start and after each pair.",
    "T10.7(a)":"Keep track of the longest suffix that could start ab.|Only a completed ab accepts. A further a starts a new match and a further b clears it.",
    "T10.7(b)":"Split the input into blocks 0 or 10, then pairs 11. An isolated 0 is already allowed.|Test ε, 10 and 11 as members. Reject 1 and 110. Once the final pairs start, no zero can follow.",
    "T10.7(c)":"With no blocks the word is 1. Inside each block read 0, then any sequence of 0 or 11.|Finish a block with 01 or 10. Start another block or finish with a single 1. Both 0011 and 0101 must accept.",
    "T10.8(a)":"The start accepts ε. An initial b enters the trap.|After an initial a, read more a symbols, then b symbols, then a symbols. A later b enters the trap.",
    "T10.8(b)":"The first aa takes the machine to r. Extra a symbols keep it there.|After the last aa, each b needs an a to return to r. The tail consists of ba pairs.",
    "T10.8(c)":"A leading b enters f. Until f is reached the machine can only alternate a and b starting with a.|Either a leading b or the first repeated letter reaches f. Every continuation then accepts.",
    "T10.9":"Through h, read at least two a symbols, then any number of b symbols and jump to d.|Through p, repeat ab, then reach r by b or ab. Loop on a and finish with b.",
    "P10.2":"Reserve the first b and the final ba. The shortest accepted word is bba.|Read zero or more ab pairs before switching to pairs aa or bb. You cannot switch back."
}


def printed_table(label):
    header, rows = label.split(r"\hline ")
    symbols = re.findall(r"& (\w)",header)
    transitions = []
    starts, finals, states = [], set(), set()
    for row in rows.split(r"\\")[:-1]:
        state,*cells = row.strip().split(" & ")
        number = int(re.search(r"\d+",state)[0])
        assert number not in states
        states.add(number)
        if "*" in state: finals.add(number)
        if r"\to" in state: starts.append(number)
        transitions.extend((number,x,int(y)) for x,y in zip(symbols,cells,strict=True))
    assert len(starts)==1 and len(set(symbols))==2 and all(t in states for _,_,t in transitions)
    return dict(states=states,trans=transitions,start=starts[0],finals=finals)


def verify_published(lesson):
    from study_edits import verify_masks
    questions={q["id"]:q for q in QUESTIONS}
    checked=set()
    masks=0
    for activity in lesson["activities"]:
        for part in activity["parts"]:
            pid=part["id"]
            q=questions[pid]
            assert pid not in checked
            checked.add(pid)
            accepted=set()
            for c,opt in zip(part["response"]["choices"],q["options"],strict=True):
                assert c["label"]==opt["label"]
                if q["kind"]=="automaton":
                    candidate=printed_table(c["label"])
                    valid=distinguishing_word(candidate,regex_nfa(q["target"])) is None
                elif q["kind"]=="regex":
                    expr=c["label"][2:-2]
                    for macro,sym in ((r"\diamond","◇"),(r"\square","□"),(r"\varepsilon","ε"),(r"\cup ","∪")):
                        expr=expr.replace(macro,sym)
                    assert expr==opt["claim"]
                    valid=equivalent_regex(q["target"],expr)
                else:
                    valid=evaluate_option(q,opt)
                if valid: accepted.add(c["id"])
            masks+=verify_masks(part,accepted)
    assert checked==OFFICIAL_IDS | {f"G10-{n:02}" for n in range(1,25)} | {"W10-T1","W10-R1"}
    print(len(checked),"canonical items checked,",masks,"selection masks")


def main() -> None:
    manifest, visual_pages = audit_sources()
    lesson = build_lesson()
    from synthesis import extend, manuscript
    extend(lesson)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    import sys
    if "--write" in sys.argv:
        OUT.write_text(json.dumps(lesson, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    published=json.loads(OUT.read_text(encoding="utf8"))
    assert published==lesson
    verify_published(manuscript(published))
    report = {"week":"week_10","visualPagesInspected":len(visual_pages),
              "pageCoverage":[str(path) for path in visual_pages],
              "expectedSourceFiles":sorted(EXPECTED_FILES),
              "officialQuestionParts":len(OFFICIAL_IDS),"generatedPracticeQuestions":26,
              "workedExamples":2,"readingMinutes":lesson["readingMinutes"],
              "practiceMinutes":lesson["practiceMinutes"],
              "totalMinutes":lesson["estimatedMinutes"],
              "multiselect":{"official":12,"generated":12,"wholeBank":24},
              "sourceDiscrepancy":"The tutorial PDF visibly prints square and diamond symbols in T10.2/T10.5; OCR Markdown maps these glyphs to 2/3. The figures were used to settle the alphabet. T10.4(a) was read from its rendered original page as a*aabb*. No remaining source uncertainty.",
              "lesson":"app/src/lessons/week_10.json"}
    audit_dir = ROOT/"audits"; audit_dir.mkdir(exist_ok=True)
    (audit_dir/"week_10.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"lesson":str(OUT),"official":23,"generated":26,"worked":2,
                      "readingMinutes":lesson["readingMinutes"],"practiceMinutes":lesson["practiceMinutes"],
                      "totalMinutes":lesson["estimatedMinutes"]},ensure_ascii=False))

if __name__ == "__main__":
    main()


