"""Targeted editorial revisions and first-pass study estimates for FC1 Weeks 1–8."""
import re
from study_edits import calibrate, answer

# Explicit ID budgets keep reordered sheets and newly authored tasks from inheriting times.
BUDGET = {
    1: [
        {'listing': 5,
         'numbers': 6,
         'builder': 7,
         'recursion': 9,
         'subset': 7,
         'power': 7,
         'combine': 6,
         'remove': 7,
         'russell': 6},
        {'W1': 6,
         'W2': 8,
         'T1.1a': 3,
         'T1.1b': 3,
         'T1.1c': 3,
         'T1.1d': 3,
         'T1.2a': 3,
         'T1.2b': 4,
         'T1.2c': 3,
         'T1.3a': 5,
         'T1.3b': 6,
         'T1.4a': 5,
         'T1.4b': 6,
         'T1.5': 7,
         'T1.6a': 4,
         'T1.6b': 6,
         'T1.6c': 5,
         'T1.7': 7,
         'T1.8': 8,
         'T1.8-explain': 8,
         'P1.1a': 4,
         'P1.1b': 4,
         'P1.1c': 6,
         'P1.2': 7,
         'N01': 2,
         'N02': 4,
         'N03': 3,
         'N04': 3,
         'N05': 4,
         'N06': 4,
         'N07': 3,
         'N08': 6,
         'N09': 5,
         'N10': 4,
         'N11': 4,
         'N12': 4,
         'X08': 4,
         'N13': 4,
         'N14': 2,
         'N15': 5,
         'N16': 4,
         'N17': 6,
         'N18': 4,
         'N19': 5,
         'N20': 5},
    ],
    2: [
        {'pair': 6, 'rel': 6, 'mat': 8, 'prop': 9, 'war': 14, 'eq': 11, 'ord': 12, 'lin': 8},
        {'T2.1a': 4,
         'T2.1b': 3,
         'T2.1c': 4,
         'T2.2a': 5,
         'T2.2b': 6,
         'T2.2c': 5,
         'P2.1': 6,
         'T2.3a': 6,
         'T2.3b': 5,
         'T2.3c': 6,
         'T2.4': 9,
         'T2.5': 7,
         'T2.6-0': 5,
         'T2.6-1': 6,
         'T2.6-2': 7,
         'T2.6-3': 7,
         'T2.7': 8,
         'T2.8': 9,
         'P2.2-pairs': 8,
         'P2.2-covers': 7,
         'T2.9a': 9,
         'T2.9b': 8,
         'E2.1': 5,
         'W2': 9,
         'X01': 2,
         'X02': 3,
         'X03': 4,
         'X04': 4,
         'X05': 5,
         'X06': 5,
         'X07': 4,
         'X08': 5,
         'X09': 4,
         'X10': 5,
         'X11': 4,
         'X12': 4,
         'X13': 5,
         'X14': 6,
         'X15': 6,
         'X16': 6,
         'X17': 6,
         'X18': 4,
         'X19': 5,
         'X20': 4,
         'X21': 7,
         'X22': 5},
    ],
    3: [
        {'map': 7,
         'class': 10,
         'round': 6,
         'args': 7,
         'rec': 8,
         'comp': 9,
         'size': 10,
         'laws': 9,
         'diag': 12,
         'sets': 6,
         'order': 11,
         'war': 13},
        {'T3.1a': 3,
         'T3.1b': 4,
         'T3.1c': 4,
         'T3.2': 5,
         'T3.3a': 5,
         'T3.3b': 5,
         'T3.4a': 6,
         'T3.4b': 7,
         'T3.4c': 6,
         'T3.4d': 6,
         'T3.5a': 4,
         'T3.5b': 4,
         'T3.5c': 4,
         'T3.5d': 4,
         'T3.6a': 7,
         'T3.6b': 5,
         'T3.7': 7,
         'T3.8': 8,
         'P3.1a': 7,
         'P3.1b': 7,
         'P3.1c': 8,
         'P3.2a': 5,
         'P3.2b': 5,
         'P3.2c': 6,
         'P3.2d': 6,
         'S1a': 5,
         'S1b': 3,
         'S1c': 6,
         'S2a': 5,
         'S2b': 5,
         'S3a': 4,
         'S3b': 6,
         'S3c': 5,
         'S4a': 5,
         'S4b': 5,
         'S4c': 5,
         'S4d': 5,
         'S4e': 5,
         'S5-0': 5,
         'S5-1': 6,
         'S5-2': 7,
         'S5-3': 8,
         'S5-4': 8,
         'S6': 8,
         'S7': 9,
         'W3': 6,
         'X01': 4,
         'X02': 4,
         'X03': 5,
         'X04': 5,
         'X05': 3,
         'X06': 6,
         'X07': 2,
         'X08': 2,
         'X09': 2,
         'X10': 2,
         'X11': 3,
         'X12': 3,
         'X13': 3,
         'X14': 2,
         'X15': 4,
         'X16': 5,
         'X17': 5,
         'X18': 4,
         'X19': 3,
         'X20': 5,
         'X21': 5,
         'X22': 3,
         'E3': 5},
    ],
    4: [
        {'sum': 8, 'prod': 7, 'box': 8, 'perm': 8, 'choose': 9, 'bag': 10, 'word': 8},
        {'T4.1': 8,
         'T4.2a': 3,
         'T4.2b': 4,
         'T4.2c': 4,
         'T4.3': 6,
         'T4.4': 7,
         'T4.5': 8,
         'T4.6': 6,
         'T4.7a': 4,
         'T4.7b': 3,
         'T4.7c': 6,
         'T4.7d': 7,
         'T4.7e': 6,
         'T4.7f': 7,
         'T4.8': 5,
         'T4.9a': 6,
         'T4.9b': 8,
         'P4.1a': 3,
         'P4.1b': 4,
         'P4.1c': 4,
         'P4.1d': 5,
         'P4.1e': 5,
         'P4.2a': 3,
         'P4.2b': 4,
         'P4.2c': 5,
         'P4.2d': 4,
         'E4': 5,
         'W4': 8,
         'X01': 2,
         'X02': 4,
         'X03': 3,
         'X04': 4,
         'X05': 2,
         'X06': 3,
         'X07': 3,
         'X08': 4,
         'X09': 3,
         'X10': 4,
         'X11': 5,
         'X12': 5,
         'X13': 4,
         'X14': 5,
         'X15': 5,
         'X16': 3,
         'X17': 6,
         'X18': 4,
         'X19': 6,
         'X20': 5,
         'X21': 3,
         'X22': 4},
    ],
    5: [
        {'dist': 7,
         'event': 6,
         'union': 8,
         'cond': 9,
         'ind': 9,
         'bayes': 13,
         'spam': 10,
         'doors': 8,
         'class': 9,
         'comp': 8,
         'prod': 7,
         'box': 7},
        {'T5.1': 3,
         'T5.2a': 4,
         'T5.2b': 5,
         'T5.2c': 3,
         'T5.2d': 5,
         'T5.2e': 4,
         'T5.3a': 5,
         'T5.3b': 4,
         'T5.4': 4,
         'T5.5': 6,
         'T5.6a': 5,
         'T5.6b': 6,
         'T5.6c': 6,
         'T5.7a': 5,
         'T5.7b': 6,
         'T5.8a': 9,
         'T5.8b': 8,
         'T5.8c': 9,
         'T5.8d': 8,
         'P5.1': 9,
         'P5.2': 6,
         'S1a': 5,
         'S1b': 5,
         'S2a': 4,
         'S2b': 6,
         'S2c': 7,
         'S2d': 8,
         'S3': 6,
         'S4a': 4,
         'S4b': 5,
         'S4c': 5,
         'S5a': 4,
         'S5b': 8,
         'S6': 5,
         'S7a': 4,
         'S7b': 5,
         'X01': 3,
         'X02': 3,
         'X03': 4,
         'X04': 3,
         'X05': 3,
         'X06': 3,
         'X07': 5,
         'X08': 4,
         'X09': 5,
         'X10': 3,
         'X11': 5,
         'X12': 3,
         'X13': 6,
         'X14': 5,
         'X15': 6,
         'X16': 3,
         'X17': 5,
         'X18': 7,
         'X19': 4,
         'X20': 7,
         'X21': 5,
         'X22': 4,
         'W5': 9,
         'E5': 5},
    ],
    6: [
        {'types': 7, 'deg': 7, 'dir': 9, 'path': 7, 'cycle': 8, 'sub': 8, 'conn': 8, 'iso': 12, 'inv': 11, 'proof': 9},
        {'W6': 7,
         'P6.1a': 6,
         'P6.1b': 4,
         'P6.1c': 5,
         'P6.1d': 9,
         'P6.2': 10,
         'T6.1a': 6,
         'T6.1b': 7,
         'T6.1c': 7,
         'T6.2a-degrees': 6,
         'T6.2a-components': 6,
         'T6.2a-cycle': 5,
         'T6.2b-degrees': 5,
         'T6.2b-components': 5,
         'T6.2b-cycle': 6,
         'T6.3-draw': 7,
         'T6.3-simple': 5,
         'T6.4': 5,
         'T6.5': 10,
         'T6.6': 7,
         'T6.7': 6,
         'T6.8': 6,
         'T6.9': 8,
         'T6.10': 7,
         'E6.1': 6,
         'E6.2': 7,
         'E6.3': 9,
         'X01': 4,
         'X02': 3,
         'X03': 5,
         'X04': 3,
         'X05': 5,
         'X06': 6,
         'X07': 3,
         'X08': 5,
         'X09': 5,
         'X10': 5,
         'X11': 4,
         'X12': 6,
         'X13': 4,
         'X14': 5,
         'X15': 4,
         'X16': 9,
         'X17': 6,
         'X18': 5,
         'X19': 5,
         'X20': 4,
         'X21': 5,
         'X22': 6},
    ],
    7: [
        {'tree': 8, 'kin': 7, 'depth': 8, 'full': 10, 'syntax': 8, 'bst': 13, 'order': 12, 'ind': 10, 'deg': 9},
        {'W1': 10,
         'W2': 7,
         'W3': 7,
         'T7.1-G1': 5,
         'T7.1-G2': 5,
         'T7.1-G3': 5,
         'T7.1-G4': 5,
         'T7.2(a)': 3,
         'T7.2(b)': 5,
         'T7.2(c)': 5,
         'T7.2(d)': 4,
         'T7.2(e)': 3,
         'T7.2(f)': 3,
         'T7.2(g)': 5,
         'T7.2(h)': 5,
         'T7.3': 5,
         'T7.4-M1': 7,
         'T7.4-M2': 7,
         'T7.4-M3': 7,
         'T7.5(a)': 8,
         'T7.5(b)': 5,
         'T7.5(c)': 8,
         'T7.6': 7,
         'T7.7': 9,
         'T7.7(a)': 5,
         'T7.7(b)': 5,
         'T7.8(a)': 6,
         'T7.8(b)': 7,
         'T7.8(c)': 6,
         'P7.1(a)': 6,
         'P7.1(b)': 5,
         'P7.1(c)': 8,
         'P7.2(a)': 6,
         'P7.2(b)': 7,
         'P7.2(c)': 6,
         'S1': 7,
         'S2(a)': 5,
         'S2(b)': 6,
         'S3': 9,
         'S4(a)': 7,
         'S4(b)': 6,
         'S4(c)': 5,
         'S5-H': 6,
         'S5-all': 8,
         'S6': 10,
         'X01': 4,
         'X02': 3,
         'X03': 5,
         'X04': 6,
         'X05': 4,
         'X06': 5,
         'X07': 6,
         'X08': 5,
         'X09': 4,
         'X10': 4,
         'X11': 5,
         'X12': 4,
         'X13': 5,
         'X14': 5,
         'X15': 8,
         'X16': 6,
         'X17': 4,
         'X18': 4,
         'X19': 6,
         'X20': 6,
         'X21': 5,
         'X22': 7},
    ],
    8: [
        {'words': 6, 'sets': 7, 'parts': 8, 'run': 9, 'find': 10, 'pattern': 12, 'counts': 11, 'proof': 10},
        {'W1': 8,
         'W2': 9,
         'W3': 9,
         'T8.1(a)': 2,
         'T8.1(b)': 2,
         'T8.2': 4,
         'T8.3(a)': 5,
         'T8.3(b)': 6,
         'T8.3(c)': 6,
         'T8.4(a)': 4,
         'T8.4(b)': 4,
         'T8.4(c)': 6,
         'T8.5': 5,
         'T8.6(a)': 7,
         'T8.6(b)-1': 5,
         'T8.6(b)-2': 5,
         'T8.6(b)-3': 5,
         'T8.6(c)': 9,
         'T8.7(a)': 8,
         'T8.7(b)-1': 5,
         'T8.7(b)-2': 6,
         'T8.7(b)-claim': 6,
         'T8.7(c)-1': 5,
         'T8.7(c)-2': 5,
         'P8.1-accept': 5,
         'P8.1-only': 6,
         'P8.2(a)': 7,
         'P8.2(b)-1': 4,
         'P8.2(b)-2': 5,
         'P8.2(b)-3': 5,
         'P8.2(c)': 9,
         'P8.3': 9,
         'X01': 3,
         'X02': 4,
         'X03': 4,
         'X04': 3,
         'X05': 5,
         'X06': 3,
         'X07': 3,
         'X08': 5,
         'X09': 3,
         'X10': 3,
         'X11': 4,
         'X12': 5,
         'X13': 6,
         'X14': 7,
         'X15': 5,
         'X16': 5,
         'X17': 5,
         'X18': 6,
         'X19': 5,
         'X20': 6,
         'X21': 5,
         'X22': 6,
         'T8.7(d)': 9,
         'T8.7(e)': 10},
    ],
}


COVERS = "Climb one step at a time. For divisibility on {1,2,4}, climb from 1 to 2 and then to 4. The path already tells you that 1 divides 4."
CLASS = "Look for collisions and gaps. If a and b both point to 1 and nobody points to 2, the map fails both tests."
PRODUCT = "Count the choices that remain at each step. Two shirts and three hats make six outfits because each shirt works with all three hats."
INDEPENDENT = "Ask whether learning one result changes the odds of the other. After a head on one fair coin, an independent fair coin still has a one-half chance of heads."
DEGREE = "Count edge ends at the vertex. One ordinary edge and one loop put three ends there because the loop comes back."
IDEAS = {
    2: {"ord": COVERS, "lin": "Try putting everything in one line. Under divisibility, 1, 2 and 4 fit. Adding 3 breaks the line because neither 2 nor 3 divides the other."},
    3: {
        "map": "Each input needs one destination. Both a and b may go to 1. Sending a to both 1 and 2 breaks the rule.",
        "class": CLASS,
        "round": "Find the integers on either side. At −1.5 the floor is −2 and the ceiling is −1. At 3 both are 3.",
        "args": "Treat the pair as one input. Addition takes (2,3) and gives 5. Subtraction shows why the order matters.",
        "rec": "Build the next value from one you know. Once 2! is 2, multiply by 3 to get 3! = 6.",
        "laws": "An inverse undoes a step. Add one to 2, then subtract one from 3 to recover 2.",
        "diag": "List pairs in short batches. After (0,0), list the pairs adding to one, (0,1) and (1,0). Each batch is finite.",
        "order": COVERS,
    },
    4: {
        "sum": "Add the lists, then remove double counts. If two clubs have 5 and 4 people and share 2, there are 7 different people.",
        "prod": PRODUCT,
        "bag": "Record how many of each type you took. Two apples and a pear make the same bag whichever fruit went in first.",
        "word": "Swapping identical letters changes nothing. In AAB the B has three possible positions, so there are three different words.",
    },
    5: {
        "union": "Count any overlap just once. On a fair die, even or above 4 gives 2, 4, 5 and 6. The 6 passes both tests.",
        "cond": "Narrow the sample space first. Given an even roll on a fair die, only 2, 4 and 6 remain. One of those three is above 4.",
        "ind": INDEPENDENT, "class": CLASS, "prod": PRODUCT,
        "doors": "Switching wins whenever your first pick loses. If you choose door 1, a prize behind either 2 or 3 makes switching win.",
    },
    6: {
        "deg": DEGREE,
        "dir": "Read across to see where you can go. An arrow from a to b puts a 1 in row a, column b. Check the reverse separately.",
        "cycle": "Start and finish at the same vertex. A trip a,b,c,a round a triangle uses three different edges, so it is simple.",
        "iso": "Change the names and keep every connection. If a maps to 1 and b to 2, an edge ab must become an edge 12.",
        "proof": "Follow the same route using the new names. If a,b,c becomes 1,2,3, both edges of that path must still exist.",
    },
    7: {
        "full": "Check each parent separately. In a full binary tree each parent has two children. A single child anywhere rules it out.",
        "syntax": "Put the last operation at the top. For (a+b)×c, the root is ×. Its left child is + and its right child is c.",
        "ind": INDEPENDENT, "deg": DEGREE,
    },
}
HINTS = {
    "S4(a)": "Six vertices of degree three need 18 edge ends. Check each vertex as well as the total.",
    "S4(b)": "Count undirected edges once. Four edges must have eight ends in total.",
    "S4(c)": "Add the requested degrees and compare the total with twice the number of edges.",
    "S5-H": "Cross off each vertex on the first visit. Return to the start only after visiting every vertex.",
    "S5-all": "Mark each edge as you use it. Going back along the same edge still counts as a repeat.",
    "S6": "Find the two vertices of degree two in each graph. Compare the lengths of paths joining them.",
}


def explain(n, p, option):
    k = p["id"]
    reason = option["explanation"].replace("1 distinct images.", "1 distinct image.")
    reason = reason.replace("1 targets go unused.", "1 target goes unused.")
    if reason in DETAILS.get(n,{}):
        return DETAILS[n][reason]
    if len(reason) >= 25:
        return reason
    label = option["label"]
    if n == 2:
        for prop, rule in [
            ("irreflexive", "Irreflexivity forbids every loop."),
            ("reflexive", "Reflexivity needs a loop at every vertex."),
            ("antisymmetric", "Antisymmetry forbids two-way links between distinct vertices."),
            ("symmetric", "Symmetry needs a reverse for every arrow."),
            ("transitive", "Every two-step route needs a direct shortcut."),
        ]:
            if prop in label.lower():
                return f"{reason} {rule}"
        if k == "X18":
            return reason + (" This is divisible by 4, so the remainders agree." if option["marks"]>0
                             else " This leaves a remainder on division by 4, so the residues differ.")
        if k in ("P2.2-pairs","T2.9a"):
            return reason+" A complete row may contain only multiples of its first entry."
        if k == "X19":
            return reason+" A cover leaves no intervening element in the order."
        if k in ("X03","X20"):
            return reason+(" Both numbers must be natural and the first must divide the second."
                           if k=="X03" else " Every pair needs a divisibility comparison.")
    if n==3 and k.startswith("S5-"):
        x,y,value=re.findall(r"\d",reason)
        pivots="4132"[:int(k[-1])]
        edges=set("13 14 24 32 41".split())
        for z in pivots:
            edges|={u+v for u in "4132" for v in "4132" if u+z in edges and z+v in edges}
        assert int(value)==int(x+y in edges)
        return reason+(" Use only the original arrows in M0." if not pivots else
                       f" With pivots {', '.join(pivots)}, "+("there is" if int(value) else "there is no")+f" route from {x} to {y}.")
    if n==3 and k.startswith("T3.1"):
        return reason+" Each of a, b, c and d must appear exactly once as a first coordinate."
    if n==3 and k in ("X01","X02","X03","X04","X05"):
        return reason+" Onto means the number of unused targets is zero."
    if n==3 and k=="X15":
        return reason+" The characteristic value is 1 only for members of {1,4}."
    if n==3 and k=="X17":
        return reason+" Match the inner codomain to the outer domain before composing."
    if n==5 and k=="S2a":
        return reason+" The composition should give 2 raised to 1, which is 2."
    if n==6 and k=="T6.3-simple":
        return reason+(" This loop violates simplicity." if "Diagonal" in reason else " This indicates parallel edges.")
    if n==6 and k=="X19":
        return reason+" Entry (i,j) records an arrow from i to j."
    if n==6 and k=="P6.1b":
        return ["The third step needs a direct edge from v₂ to v₅. The route via v₇ uses two edges.",
                "The left edge joins v₁ to v₆. The failure comes after v₂.",
                "The diagonal joins v₆ to v₂. The next pair is the problem.",
                "The line from v₂ to v₅ passes through v₇. It represents two edges.",
                "The bottom edge joins v₅ to v₄. The preceding step already fails."][ord(option["id"])-97]
    if n==6 and k in ("X08","X09","X10") or n==7 and k.startswith("S5"):
        return reason+(" A Hamiltonian cycle must visit every vertex once before returning."
                       if k in ("X09","S5-H") else " A simple route must use existing edges without repeating any edge.")
    if n==5 and k=="X22":
        return reason+" All probabilities must be nonnegative and sum to 1."
    if n==8 and k=="X08":
        return reason+" A DFA needs exactly one destination per state and input symbol."
    if n==8 and k.startswith("P8.1"):
        return reason+(" Only the initial state matters on empty input." if k.endswith("accept") else
                       " Accept ε at the start and reject every nonempty input.")
    if n==8 and k=="T8.2":
        return reason+" Every symbol must belong to {a,b}."
    # Keep precise counterexamples. For a numerical discrepancy give the calculation too.
    if re.fullmatch(r"This is .* too (small|large)\.",reason):
        return p["solution"]["why"][-1]+" "+reason
    return reason


def revise(lesson, n):
    calibrate(lesson,*BUDGET[n])
    cs={c["id"]:c for c in lesson["concepts"]}
    acts={p["id"]:a for a in lesson["activities"] for p in a["parts"]}
    parts={p["id"]:p for a in lesson["activities"] for p in a["parts"]}
    for k,text in IDEAS.get(n,{}).items():
        cs[k]["plainEnglish"]=text
    if n==1:
        for a in lesson["activities"]:
            for part in a["parts"]:
                if part["origin"]=="official":
                    part["sourceRefs"].sort(key=lambda r: bool(r["slideNumbers"]))
                    a["sourceRefs"]=part["sourceRefs"]
                if part["origin"] in ("worked","extension"):
                    part["mockEligible"]=False
    if n==2:
        acts["T2.4"]["givens"]=acts["T2.4"]["givens"].replace("} (a)", "}. Relation (a)").replace("}, (","}. Relation (")
        for k,total in [("P2.2-pairs",19),("T2.9a",33)]:
            answer(parts[k],f"These rows give all {total} ordered pairs, including the diagonal.")
        q=parts["T2.4"]
        table=q["prompt"].split("$")[1]
        q["prompt"]=f"Which relation and axis order produce this matrix? Use the same order on both axes. The positions are i, j, k, l. ${table}$"
    if n==3:
        parts["T3.4d"]["prompt"]="Which rule from ℕ to ℕ repeats an output and also misses a target?"
        for k in ("X01","X02","X03","X04","X05"):
            t=parts[k]
            t["solution"]["why"][0]=t["solution"]["why"][0].replace("1 hits.","1 hit.")
            for o in t["response"]["choices"]:
                o["explanation"]=o["explanation"].replace("1 distinct images","1 distinct image")
    if n==4:
        parts["P4.1c"]["prompt"]="Mary and Peter both sit out. How many committees can you form?"
    if n==5:
        parts["T5.2d"]["prompt"]="What is the probability that all five spins avoid both 0 and 00?"
    if n==6:
        answer(parts["T6.9"],"Lift both endpoints, connect them in G and map the path back to H.")
    if n==7:
        cs["deg"]["courseRule"]=("Adjacent vertices share an edge incident with both. A loop adds two to degree. "
            "Isolated vertices have degree 0 and pendant vertices have degree 1. A cycle is a closed path. "
            "A simple cycle repeats no edge. A Hamiltonian cycle is simple and visits every vertex once before closing.")
        cs["deg"]["notation"].append("An isomorphism is a bijection on vertices preserving edges and non-edges. Graphs with such a map are isomorphic.")
        for k,hint in HINTS.items():
            parts[k]["hints"][2]=hint
        groups=acts["S6"]["givens"].split("are ")[1].rstrip(".").split(" / ")
        acts["S6"]["givens"]="Left to right. "+" ".join(f"G{i} has edges {', '.join(g.split())}." for i,g in enumerate(groups,1))
    if n==8:
        answer(parts["T8.7(e)"],"The last aa forces r. Only complete ba pairs can follow it in an accepting run.")
    for p in parts.values():
        for option in p["response"]["choices"]:
            option["explanation"]=explain(n,p,option)

DETAILS = {
    1:{
        "Input zero is missing.":"Since 0 belongs to ℕ, the list must include 3·0 − 1 = −1.",
        "This repeats S itself.":"This repeats S. The power set needs all four subsets, including {∅}.",
        "Order has no effect.":"Reordering a set changes none of its members.",
        "This cannot reach −1.":"Adding 6 from 5 only moves up. The case k = 0 needs −1.",
        "The first entry is s.":"The first entry really is s. The question asks about the singleton {s}.",
        "This includes day zero.":"The first day of July is 1. This also allows 0.",
        "The last day is missing.":"The upper bound must include 31 July.",
        "The basis includes zero.":"The basis already admits 0, which is even but fails positivity.",
        "A and B could be equal.":"Equality is allowed by ⊆. To conclude proper inclusion you need an extra member.",
    },
    2:{
        "Use 1 and −1.":"Take n=1 and m=−1. Then n=−m holds while m=n fails.",
        "Take n=k=1 and m=−1.":"Take n=k=1 and m=−1. The two minus signs cancel, giving n=k.",
        "Original arrow.":"The closure keeps every original edge, including this one.",
        "Use b as pivot.":"Joining a → b to b → c adds the shortcut a → c.",
        "Already in R.":"This pair is already in R. Subtracting R removes it from the closure.",
        "Length two.":"This sequence has only two entries. The target has three.",
        "2 is on both sides.":"The pair (2,2) is allowed because 2 belongs to both sets.",
        "Needs pivot c.":"This shortcut needs c as a pivot. The first step allows only a.",
        "Needs pivot b.":"This shortcut needs b as a pivot. The first step allows only a.",
    },
    3:{
        "Surjectivity fails.":"The smallest successor is 1, so target 0 has no preimage.",
        "Use (n,0).":"For every natural target n the pair (n,0) has sum n.",
        "Use (0,0).":"Both entries can be zero. Their sum reaches target 0.",
        "2k and 2k+1 both hit k.":"Every k is reached twice, from 2k and 2k+1. This is onto with collisions.",
        "Distinct outputs miss 0.":"Different inputs stay different after adding one. The outputs start at 1, so 0 is missed.",
        "1 gives 2.":"At 1 the square is odd, so g adds one to give 2.",
        "Subtract 3 first.":"Since 11 exceeds 10, subtract 3 first. The result 8 is even so g leaves it unchanged.",
        "64 is even.":"The square of −8 is 64. It is even, so g leaves it at 64.",
        "8 is even.":"Subtracting 3 from 11 gives 8. It is even, so g leaves it at 8.",
        "Expand the next square.":"Expanding (n+1)² gives n² + 2n + 1. The increment is the next odd number.",
        "Produces 2.":"This rule generates 2, which lies strictly between consecutive squares 1 and 4.",
        "One complete block.":"All three elements lie in one class, so all nine ordered pairs belong.",
        "This stops after g.":"The intermediate result is g(2)=5. Apply f once more to get 25.",
        "Both hit 1.":"Both inputs map to 1. Sharing an output is allowed when each input has only one image.",
        "Input 0 splits.":"Two different arrows leave 0. A function must assign just one output.",
        "Still sum two.":"This index is still in the batch for sum 2. The requested pair sums to 3.",
    },
    4:{
        "The third must match.":"The first two socks can have different colours. A third must repeat one.",
        "Multiply by four.":"At most four per count would allow only 4 × 200000 = 800000 residents.",
        "Too few targets.":"With fewer targets than inputs, at least two inputs must share a target.",
        "Round 25/2 up.":"Half of 25 is 12.5. An integer count at least this large must reach 13.",
        "One more forces three.":"Two per month accounts for 24 students. Student 25 forces a third in some month.",
        "Multiply to get 200.":"Each of 10 runner pairs can join any of 20 swimmer triples. That gives 200 teams.",
    },
    5:{
        "Take E empty.":"If E is empty then p(E ∩ F) is zero, although p(F) is positive.",
        "E₂ has four outcomes.":"Four of the eight equally likely sequences meet E₂, so its probability is 1/2.",
        "E₂ has two outcomes.":"Only HHT and THH qualify. These two outcomes have total probability 2/8.",
        "Both equal 5.":"Squaring 2 and −2 gives 4 in both cases. Adding one gives the same output 5.",
        "Cases reversed.":"At n=1 the inner function returns 6. The outer function must give 2⁶.",
        "f is exponential.":"The value of g belongs in the exponent. Doubling g instead gives a linear rule.",
        "Up to 8 the factor is 6.":"Through n=3 the inner value is at most 8, so g multiplies it by 6.",
        "From 16 the factor is 5.":"At n=4 the inner value reaches 16. From then on g multiplies by 5.",
        "5n still exceeds 10.":"Above 10 the first result 5n also exceeds 10. A second factor of 5 gives 25n.",
        "6n now exceeds 10.":"For n from 2 to 10 the inner value 6n exceeds 10. Multiplying by 5 gives 30n.",
        "6n stays at most 10.":"At n=0 or 1 both steps multiply by 6 because 6n stays at most 10.",
    },
    6:{
        "Both have seven.":"Both graphs have seven edges. This count cannot distinguish them.",
        "Each has six.":"Each graph has six edges. Two separate triangles use as many edges as a six-cycle.",
        "The endpoints coincide.":"The first and last vertex are both a. This closes the path.",
        "No two vertices merge.":"An isomorphism is injective, so the three triangle vertices remain distinct.",
        "This adds n loops.":"The n diagonal pairs would be loops. A simple complete graph excludes them.",
    },
    7:{
        "Root at position three.":"Number from 0 to 12. At 3 the farther end is 12, nine edges away.",
        "Root at position six.":"The middle vertex has six edges on each side. Its height is 6.",
        "Choose an end.":"Rooting at one end puts the other end 12 edges away.",
    },
    8:{
        "It has one member.":"The word ε has length zero, but the set containing it has size one.",
        "Both sides become w.":"The empty word adds no symbols, so both concatenations reduce to w.",
        "Both sides become www.":"Substitute w for both u and v. Each side becomes three copies of w.",
        "Both blocks read baa.":"Joining ba to a gives baa. Repeat it twice. The exponent zero adds no final symbols.",
        "bb gives r,q,s.":"After aa, two b symbols take r through q to s. A later aa is needed to return to r.",
    },
}
