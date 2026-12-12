"""Named papers use regular lesson tasks. Recompute each new option from its model."""
from fractions import Fraction as F
from itertools import product, combinations
from study_edits import verify_masks, answer

PAPERS = {
    101: "01/SetAudit 02/PivotTrace 03/ReverseMap 05/FilterRates 06/P6.2 07/InsertTrace 08/WordCount 09/T9.7 10/BlockLanguage 11/M11-2-Q10",
    202: "01/NestedSets 02/OrderAudit 04/AccessCodes 05/TestRates 06/T6.5 07/Traversal 08/MachineRepair 09/P9.2(b) 10/BinaryBlocks 11/M11-2-Q9",
}
PAPERS = {seed:["week_"+item for item in ids.split()] for seed,ids in PAPERS.items()}


def powerset(s):
    return {frozenset(t) for k in range(len(s)+1) for t in combinations(s,k)}


def rows(options, truths, reasons):
    return list(zip(options,truths,reasons,strict=True))


def records(n):
    if n==1:
        universe=set(range(13))
        a={x for x in universe if x%2==0}
        b={x for x in universe if x%3==1}
        c={0,1,2,4,5,7,8,10,11}
        d=a^b
        e=universe-c|b
        pd,pe=powerset(d),powerset(e)
        target=len(d&e),len(pd-pe),len(pd|pe)
        options=[(4,124,380),(4,112,384),(6,64,320),(4,112,368),
                 (4,8,368),(4,240,368),(3,120,376),(4,112,16)]
        assert target==(4,2**len(d)-2**len(d&e),2**len(d)+2**len(e)-2**len(d&e))
        yield ("SetAudit",10,"builder power combine remove",
            "U = {0,1,…,12}. A contains the even members of U. B contains the members of U of the form 3n+1 for n ∈ ℕ. C = {0,1,2,4,5,7,8,10,11}.",
            "Let D = (A ∪ B) − (A ∩ B) and E = (U − C) ∪ B. Which triple gives |D ∩ E|, |P(D) − P(E)| and |P(D) ∪ P(E)| in that order?",
            rows(map(str,options),[v==target for v in options],[
                "Four common elements give sixteen common subsets. Subtracting four confuses the two counts.",
                "384 counts each common subset twice. Deduct the sixteen extras.",
                "The shared members 4 and 10 of A and B drop out of D before the intersection with E.",
                "The intersection has four members. Its sixteen subsets must be deducted in both power-set calculations.",
                "Eight counts subsets of D − E. A subset may also use shared elements and still lie outside P(E).",
                "240 subtracts the common subsets from the larger power set P(E), reversing the difference.",
                "Recheck the endpoints. Both 6 and 12 lie outside C and belong to D.",
                "Sixteen counts the intersection of the power sets. The union also contains subsets unique to either side."]),
            ["List B = {1,4,7,10}. Remove 4 and 10 from the union with A to get D = {0,1,2,6,7,8,12}.",
             "E = {1,3,4,6,7,9,10,12}. Its overlap with D is {1,6,7,12}.",
             "P(D) and P(E) have 128 and 256 elements. They share 2⁴ = 16 subsets.",
             "Subtract 16 from 128 for the difference and from 128 + 256 for the union."],
            "A subset of D can contain both shared and unshared elements.",
            ["List A and B, including zero where allowed.","Count D and E separately before intersecting.","A common subset uses only common members."])
        empty=frozenset()
        x=frozenset("a")
        y=frozenset("ab")
        a={empty,"a",x,"b"}
        b={empty,x,y,"b"}
        c={empty,frozenset([empty]),x,y,frozenset([x]),frozenset([empty,"b"]),"a"}
        u,v=powerset(a)&c,powerset(b)&c
        yield ("NestedSets",10,"listing power combine remove",
            "A = {∅, a, {a}, b} and B = {∅, {a}, {a,b}, b}. C = {∅, {∅}, {a}, {a,b}, {{a}}, {∅,b}, a}. The letters denote distinct non-set objects.",
            "Put U = P(A) ∩ C and V = P(B) ∩ C. Which statements hold?",
            rows(["|U| = 5","|V| = 4","{a,b} ∈ V","{{a}} ∈ U ∩ V","U − V = {{a}, {a,b}}",
                  "∅ ∈ V − U","|P(U) ∩ P(V)| = 16","{a} ⊆ B"],
                 [len(u)==5,len(v)==4,y in v,frozenset([x]) in u&v,u-v=={x,y},empty in v-u,
                  len(powerset(u)&powerset(v))==16,x<=b],
                 ["Six entries qualify. The empty set is a subset too.",
                  "The entries are ∅, {∅}, {{a}} and {∅,b}.",
                  "B contains the set {a,b} but lacks the individual a needed for this subset.",
                  "The sole member of {{a}} is {a}, which belongs to both A and B.",
                  "These two subsets need a as an individual member. Only A supplies it.",
                  "The empty set belongs to both power sets and survives both intersections with C.",
                  "Four common members supply two choices each, giving sixteen subsets.",
                  "This would require a ∈ B. B contains {a} instead."]),
            ["Test the members of C one at a time. The letter a alone cannot be a subset.",
             "All six set entries are subsets of A. For B, remove {a} and {a,b} because they need a.",
             "This leaves V ⊆ U with four members. The shared subsets are exactly P(V)."],
            "An outer pair of braces changes what must pass the membership test.",
            ["Separate the individual letters from sets.","For each candidate subset, test its members one level down.","Count the subsets of U ∩ V."])
    if n==2:
        order="31524"
        edges=set("12 23 31 34 45 54".split())
        counts=[]
        for pivot in order:
            edges|={u+v for u in order for v in order if u+pivot in edges and pivot+v in edges}
            counts.append(len(edges))
        opts=[(8,10,11,15,18),(8,10,11,15,19),(8,10,11,14,19),(7,9,10,14,19),
              (8,9,10,15,19),(8,10,10,14,19),(11,13,14,18,19),(8,10,11,15,25)]
        yield ("PivotTrace",11,"mat war",
            "On {1,2,3,4,5}, R = {(1,2),(2,3),(3,1),(3,4),(4,5),(5,4)}. Use 3,1,5,2,4 on both axes.",
            "Run Warshall’s algorithm starting with M₀ for R. Which row gives the number of ones in M₁ through M₅, in order?",
            rows(map(str,opts),[list(o)==counts for o in opts],[
                "The last pivot adds four entries, including the loop at 5.",
                "The five rounds add 2, 2, 1, 4 and 4 entries to the starting six.",
                "At pivot 2 include the return from 3 to 3 as well as the new destinations from 1.",
                "Both edges from 3 extend the route from 2. Round one adds two entries.",
                "Pivot 1 supplies both (2,2) and (3,2) because 2 can already reach 1.",
                "The cycle between 4 and 5 adds (4,4) when 5 is the pivot.",
                "Start with only the six given pairs. The diagonal must be earned by return routes.",
                "Neither 4 nor 5 can reach 1, 2 or 3. Six entries stay zero."]),
            ["Write the six starting arrows. Via 3 add (2,1) and (2,4), giving eight.",
             "Via 1 add (2,2) and (3,2). Via 5 add (4,4). The totals reach ten and eleven.",
             "Via 2 add (1,1), (1,3), (1,4) and (3,3). That makes fifteen.",
             "Via 4 add destination 5 from 1, 2, 3 and 5. The final count is nineteen."],
            "Keep earlier entries. A pivot can use a link added in a previous round.",
            ["Write the pivot order above your grid.","Pair each incoming row with every outgoing column.","Count only cells that change from zero to one."])
        direct=set("ab bc bd ce de ef".split())
        strict=direct.copy()
        for _ in range(6):
            strict|={x+z for x,y in strict for t,z in direct if y==t}
        nodes="abcdef"
        rel=strict|{u+u for u in nodes}
        covers={x+y for x,y in strict if not any(x+z in strict and z+y in strict for z in nodes)}
        incomparable={x+y for x,y in combinations(nodes,2) if x+y not in rel and y+x not in rel}
        reverse=sum(x+y in rel and y+x in rel for x,y in product(nodes,repeat=2))
        target=len(rel),len(covers),len(incomparable),reverse
        opts=[(14,6,1,0),(20,8,1,6),(21,6,0,6),(20,6,2,6),(19,6,2,6),(20,6,1,6),(20,6,1,0),(20,14,1,6)]
        yield ("OrderAudit",10,"ord prop war",
            "On {a,b,c,d,e,f}, let R be the smallest partial order containing (a,b), (b,c), (b,d), (c,e), (d,e), (e,f), (a,e) and (b,f).",
            "Which tuple gives the size of R, number of Hasse edges, number of unordered incomparable pairs, and number of ordered pairs (x,y) with both xRy and yRx?",
            rows(map(str,opts),[o==target for o in opts],[
                "The fourteen strict pairs leave out all six reflexive pairs.",
                "The shortcuts (a,e) and (b,f) have intermediate vertices, so neither is a cover.",
                "There is no upward route between c and d in either direction.",
                "The two directions of the c,d comparison give just one unordered pair.",
                "Only one of the fifteen unordered pairs is incomparable. Add six loops to the other fourteen.",
                "Fourteen strict comparisons and six loops give twenty pairs. Six are covers.",
                "Each diagonal pair satisfies both directions, even under antisymmetry.",
                "The Hasse diagram leaves out all eight strict comparisons that have intermediate points."]),
            ["Draw a below b. Split at b into c and d, join them at e, then put f above e.",
             "Only c and d are incomparable. Of 15 possible strict comparisons, 14 belong. Include six loops.",
             "Keep only the six immediate upward steps. The two supplied shortcuts are redundant.",
             "Antisymmetry allows both directions exactly when the endpoints coincide."],
            "Count comparisons in the order separately from edges in its Hasse diagram.",
            ["Arrange the six elements in levels.","Count missing comparisons without regard to direction.","Add the diagonal when counting ordered pairs."])
    if n==3:
        f=lambda x:x+5 if x%2 else x-3
        g=lambda x:2*x*x-x
        inv={f(x):x for x in range(-40,41)}
        # Each branch is affine before squaring. Three distinct inputs per parity
        # decide equality of the resulting quadratics.
        candidates=[(3,-5),(5,-3)]
        truths=[all(g(inv[x])==g(x+delta) for x in range(-8,9) if x%2==1-j)
                for pair in candidates for j,delta in enumerate(pair)]
        yield ("ReverseMap",11,"class comp",
            "On ℤ, f(x) = x+5 for odd x and x−3 for even x. Let g(x) = 2x²−x. Put h = g ∘ f⁻¹.",
            "Which statements about the inverse and the composition hold?",
            rows(["For odd x, h(x) = 2(x+3)²−(x+3).","For even x, h(x) = 2(x−5)²−(x−5).",
                  "For odd x, h(x) = 2(x+5)²−(x+5).","For even x, h(x) = 2(x−3)²−(x−3).",
                  "h(−2) = 105","h(1) = 36","f⁻¹(0) = 3","h(3) = h(−2)"],
                truths+[g(inv[-2])==105,g(inv[1])==36,inv[0]==3,g(inv[3])==g(inv[-2])],
                ["An odd output came from an even input three larger. Apply g to that input.",
                 "An even result came from an odd integer five smaller. Substitute it in g.",
                 "Adding five applies the forward odd branch. Undo the even branch instead.",
                 "Subtracting three goes forward from an even input. Recover an odd input by subtracting five.",
                 "The preimage of −2 is −7. Then 2 × 49 + 7 gives 105.",
                 "The preimage of 1 is 4. Its image under g is 32 − 4 = 28.",
                 "An even zero came from −5. In fact f(3) = 8.",
                 "The preimages are 6 and −7, giving 66 and 105 respectively."]),
            ["Both branches flip parity. Each reaches every integer of the opposite parity exactly once.",
             "Recover an odd output’s preimage by adding 3. For even outputs subtract 5.",
             "Apply g to each recovered input. In particular g(−7)=105 and g(4)=28."],
            "Choose the inverse branch by the parity of the output of f.",
            ["Track which branch produces even outputs.","Solve each linear equation for the old input.","Substitute the whole recovered input into both terms of g."])
    if n==4:
        words=[''.join(w) for w in product("xyz",repeat=7)]
        good=[w for w in words if w.count("x")==2 and "xx" not in w and len(set(w))==3]
        positions={tuple(i for i,c in enumerate(w) if c=="x") for w in good}
        yield ("AccessCodes",11,"prod sum choose",
            "A seven-letter code uses only x, y and z. It contains exactly two x’s, never adjacent. Both y and z must appear.",
            "Which counts of valid codes or intermediate choices are correct?",
            rows(["There are 15 possible pairs of x positions.","There are 480 valid codes.",
                  "Exactly 150 valid codes start with x.","Exactly 30 valid codes start and end with x.",
                  "There are 630 valid codes.","Exactly 90 valid codes have the x’s two positions apart.",
                  "Exactly 150 valid codes use y once.","There are 450 valid codes."],
                [len(positions)==15,len(good)==480,sum(w[0]=="x" for w in good)==150,
                 sum(w[0]==w[-1]=="x" for w in good)==30,len(good)==630,
                 sum(w.rfind("x")-w.find("x")==2 for w in good)==90,sum(w.count("y")==1 for w in good)==150,len(good)==450],
                ["Remove the six adjacent pairs from the 21 possible pairs.",
                 "This keeps both constant fillings of the remaining five places.",
                 "With x first, the second x has five possible slots. Each allows 30 fillings.",
                 "Fixing both ends leaves five binary choices with two constant strings forbidden.",
                 "This still counts adjacent x positions. Six such pairs must be removed.",
                 "There are five such pairs, from (1,3) to (5,7), so 150 codes qualify.",
                 "One y can occupy five places per pair. That gives 75, not the combined count for either minority letter.",
                 "Fifteen choices of positions times thirty valid fillings gives 450."]),
            ["Choose two of seven places. Remove the six adjacent pairs to leave fifteen.",
             "Of the 32 binary fillings, discard all y and all z. This leaves thirty per pair.",
             "For a fixed initial x the second x can appear in positions 3 through 7. For a single y choose one of five free positions."],
            "A fixed pair of x positions still needs both other letters.",
            ["Count position pairs before assigning letters.","Subtract adjacent pairs once.","Count constant fillings separately."])
    if n==5:
        spam=F(1,4)
        hit=F(240,1200)
        false_alarm=F(20,400)
        word=spam*hit+(1-spam)*false_alarm
        posterior=spam*hit/word
        absent=spam*(1-hit)/(1-word)
        yield ("FilterRates",10,"spam bayes cond",
            "A word occurs in 240 of 1200 spam messages and 20 of 400 genuine messages. Use these rates for new mail. Only a quarter of incoming messages are spam.",
            "Let S mean spam and W mean the word occurs. Which probability statements are true?",
            rows(["P(W) = 13/80","P(S ∩ W) = 1/20","P(S | W) = 12/13","P(W) = 7/80",
                  "P(S | W) = 4/7","P(S | W absent) = 16/73","P(W | S) = 1/4","P(genuine | W) = 1/5"],
                [word==F(13,80),spam*hit==F(1,20),posterior==F(12,13),word==F(7,80),posterior==F(4,7),
                 absent==F(16,73),hit==spam,1-posterior==F(1,5)],
                ["260/1600 is the training frequency. Incoming mail has a different spam proportion.",
                 "Multiply the prior 1/4 by the spam hit rate 1/5.",
                 "240/260 uses the training mix. Use the incoming prior before conditioning.",
                 "The spam and genuine contributions are 4/80 and 3/80.",
                 "Of seven expected hits per 80 messages, four are spam.",
                 "Of the 73 messages without the word, sixteen are spam.",
                 "The spam hit rate is 240/1200 = 1/5. One quarter is the prior.",
                 "Three of seven hits are genuine. One fifth would result from equal priors."]),
            ["In 80 new messages expect 20 spam and 60 genuine.",
             "The word occurs in one fifth of spam and one twentieth of genuine messages. Expect 4 and 3 hits.",
             "For mail with the word use 7 as denominator. For mail without it use 73, with 20 − 4 spam messages."],
            "Use the training data for rates within each class. Use the new prior for the mix.",
            ["Separate the two training groups.","Imagine 80 incoming messages.","Keep a second column for messages without the word."])
        # Count each branch out of a common population, independently of the fraction derivation.
        bad,good=200,1800
        first=(bad*9//10,good//10)
        second=(first[0]*4//5,first[1]//5)
        target=(F(first[0],sum(first)),F(sum(second),bad+good),F(second[0],sum(second)))
        options=[("1/2","9/50","4/5"),("9/10","9/100","4/5"),("1/2","9/100","1/2"),
                 ("1/2","9/100","1/5"),("1/2","1/2","4/5"),("1/2","9/100","4/5"),
                 ("1/2","9/125","4/5"),("9/10","9/50","9/10")]
        yield ("TestRates",11,"cond bayes",
            "One part in ten is faulty. Test A flags 90% of faulty parts and 10% of sound parts. Only flagged parts reach test B. Among those tested by B, it flags 80% of faulty parts and 20% of sound ones.",
            "For a random incoming part, which triple gives P(faulty | A flags), P(both flag) and P(faulty | both flag), in order?",
            rows([f"({a}, {b}, {c})" for a,b,c in options],[tuple(map(F,o))==target for o in options],[
                "9/50 reaches B. Only half of that group is flagged again.",
                "90% is the chance of an A flag given a fault. Reversing the condition changes the denominator.",
                "The second flag favours faulty parts four to one, so the original tie changes.",
                "One fifth of double flags are sound. The requested fraction counts faulty ones.",
                "One half is conditional on reaching B. Multiply by the chance of getting there.",
                "Per 1000 incoming parts, 90 faulty and 90 sound reach B. Then 72 faulty and 18 sound are flagged twice.",
                "9/125 counts only faulty double flags. Include sound double flags too.",
                "The 90% sensitivity of A is neither posterior. Both flag groups include sound parts."]),
            ["Use 1000 parts. A flags 90 of 100 faulty and 90 of 900 sound parts, so half of A’s flags are faulty.",
             "B flags 72 of the first group and 18 of the second. Thus 90 of 1000 parts get two flags.",
             "Restrict to those 90. The fraction faulty is 72/90 = 4/5."],
            "The second test rates already refer to the selected group.",
            ["Start with 1000 parts.","Keep the faulty and sound branches apart through both tests.","Use the full population only for the middle probability."])
    if n==7:
        for code,keys,extra,post in [
            ("InsertTrace",[42,18,65,27,54,75,11,22,33,49,58],25,True),
            ("Traversal",[50,30,75,20,41,67,82,38,46,64,70,39],68,False)]:
            # First implementation inserts into explicit child slots.
            tree={}
            for z in keys+[extra]:
                node=keys[0]
                route=[]
                while node in tree:
                    route.append(node)
                    side=int(z>node)
                    if tree[node][side] is None:
                        tree[node][side]=z
                        break
                    node=tree[node][side]
                tree[z]=[None,None]
            def visit(x):
                if x is None:return []
                children=visit(tree[x][0])+visit(tree[x][1])
                return children+[x] if post else [x]+children
            # Independent derivation partitions the insertion stream around each root.
            def partition(words):
                if not words:return []
                x=words[0]
                children=partition([i for i in words if i<x])+partition([i for i in words if i>x])
                return children+[x] if post else [x]+children
            traversal=visit(keys[0])
            assert traversal==partition(keys+[extra])
            mode="postorder" if post else "preorder"
            indexes=[3,6,9] if post else [6,9,11]
            result=(len(route),route[-1],*(traversal[i-1] for i in indexes))
            options=([(5,22,22,18,54),(4,27,22,18,54),(4,22,25,18,54),(4,22,22,27,54),
                      (4,22,22,18,58),(4,22,22,18,54),(3,22,22,18,54),(4,22,33,49,75)]
                     if post else [(4,70,39,67,70),(4,70,38,67,70),(4,70,39,64,68),(4,67,39,67,70),
                                   (5,70,39,67,70),(4,70,39,67,68),(3,70,39,67,70),(4,70,46,67,70)])
            assert result in options
            reasons=[]
            for o in options:
                if o[0]!=len(route): reasons.append(f"Compare at {', '.join(map(str,route))}. The empty slot costs no comparison.")
                elif o[1]!=route[-1]:reasons.append(f"Continue one level farther. The first empty slot belongs to {route[-1]}.")
                else:
                    mismatch=next((j for j,v in zip(indexes,o[2:]) if traversal[j-1]!=v),None)
                    reasons.append(f"Visit {mismatch} is {traversal[mismatch-1]}. Finish each subtree in {mode}." if mismatch
                                   else f"All three visits match the updated tree. The new node is a child of {route[-1]}.")
            yield (code,11,"bst order",
                f"Insert {', '.join(map(str,keys))} into an empty binary search tree, in order. Then insert {extra}. Count one comparison per existing key visited during this last insertion.",
                f"Choose the row giving the comparison count, the new parent, then the keys at visits {indexes[0]}, {indexes[1]} and {indexes[2]} in {mode} of the updated tree. Start counting visits at 1.",
                rows(map(str,options),[o==result for o in options],reasons),
                [f"Split around {keys[0]}. Its left and right children are {keys[1]} and {keys[2]}. Keep the insertion order inside each branch.",
                 f"Follow {', '.join(map(str,route))}. Place {extra} on the {'right' if extra>route[-1] else 'left'} of {route[-1]}.",
                 f"Visit each root {'after' if post else 'before'} its subtrees. The sequence is {', '.join(map(str,traversal))}."],
                "The root counts as a comparison. The new node counts only in the traversal.",
                ["Build the original tree first.","Record the keys compared on the last search.","Number every visit after inserting the extra key."])
    if n==8:
        trans=dict(zip("spqrt","pq qr tp rs qt".split()))
        words=["001101","1010110","0101001"]
        def run(w):
            path="s"
            for x in w:path+=trans[path[-1]][int(x)]
            return path
        paths=[run(w) for w in words]
        count=sum(run(w)[-1] in "rt" for w in product("01",repeat=5))
        pop={q:int(q=="s") for q in trans}
        for _ in range(5):
            pop={q:sum(pop[p]*row.count(q) for p,row in trans.items()) for q in trans}
        assert count==pop["r"]+pop["t"]
        target="".join(path[-1] for path in paths)
        cases=[("srp",7),("rrp",14),("srt",14),("srp",14),("srp",16),("sqp",14),("srp",18),("prp",14)]
        yield ("WordCount",11,"run find",
            r"Start at s. The favourable states are r and t. \(\begin{array}{c|cc}&0&1\\s&p&q\\p&q&r\\q&t&p\\r&r&s\\t&q&t\end{array}\)",
            "Give the final states on 001101, 1010110 and 0101001, in order. Then count all accepted binary words of length five. Which row matches?",
            rows([", ".join(z)+f" · {v} words" for z,v in cases],[z==target and v==count for z,v in cases],
                [next((f"On {w} the path is {' → '.join(path)}." for w,path,y in zip(words,paths,z) if y!=path[-1]),
                      f"The length-five counts at r and t are {pop['r']} and {pop['t']}. Their sum is {count}.") for z,v in cases]),
            [f"Restart at s for each word. The paths are {', '.join(paths)}.",
             "Keep one count per state in table order. Begin with (1,0,0,0,0). Send each count down both outgoing arrows.",
             f"After five rounds the counts are {tuple(pop.values())}. Add only the entries at r and t."],
            "A run may leave a favourable state. Count words only after the last symbol.",
            ["Trace each of the three inputs separately.","Count paths of each length by destination.","The five final counts should add to 32."])
        tables=["qp qp sr sp","qp qp sr sr","qp qp sr qr","qp pp sr sr","qp sp sr sr","qp qp sp sr","qp qp sr ss","pq pq rs rs"]
        def separate(table):
            # Independent product with the literal parity and last-symbol condition.
            pending=[("s",False,False,"")]
            reached=set()
            while pending:
                state,odd,last,w=pending.pop(0)
                if (state,odd,last) in reached:continue
                reached.add((state,odd,last))
                if (state=="p")!=(not odd and last):return w
                for j,x in enumerate("01"):
                    pending.append((table[state][j],odd^(x=="0"),x=="1",w+x))
        diffs=[separate(dict(zip("spqr",t.split()))) for t in tables]
        assert diffs.count(None)==1
        yield ("MachineRepair",10,"parts pattern run",
            "A binary DFA starts in s. Only p is favourable. Read each option as four rows for s, p, q, r in that order. The pair qp means 0 goes to q and 1 goes to p.",
            "Which complete table accepts exactly the words with an even number of zeros and final symbol 1?",
            rows([t.replace(" "," · ") for t in tables],[w is None for w in diffs],
                 [f"Try {w}. The target {'accepts' if w.count('0')%2==0 and w.endswith('1') else 'rejects'} this word but this table disagrees."
                  if w is not None else "The pair s,p stores even parity and q,r stores odd parity. Reading 1 keeps parity and records the suffix." for w in diffs]),
            ["Start with even parity and no final 1. Reading 1 must go to p from either even state.",
             "A zero flips parity and clears the suffix flag. From s or p it enters q.",
             "From q or r a zero returns to s and a one goes to r. Thus both odd rows are sr."],
            "Check after reading 01 and 011 as well as the single-symbol cases.",
            ["Track two facts, zero parity and the last symbol.","Compare what a zero does from both even states.","Trace one more 1 after reaching an odd state."])
    if n==10:
        from verify_week_10 import regex_nfa, distinguishing_word, nfa_accepts, regex_latex
        for code,expr,options,steps in [
            ("BlockLanguage","(a∪bb)*ab(a∪b)*",
             ["(a∪b)*ab(a∪b)*","(a∪bb)*a(a∪b)*b","(a∪bb)*ab(a∪b)*b","(a*bb)*a*ab(a∪b)*",
              "(abb)*ab(a∪b)*","(a∪bb)*ba(a∪b)*","(a∪bb)*ab(aa∪b)*","(a∪bb)*a*b(a∪b)*"],
             ["Before the required ab, every b in the chosen prefix must come as part of a bb block.",
              "Group the a symbols before each bb into a run. Allow a final run of a symbols before the required ab.",
              "This gives (a*bb)*a* for the prefix. The tail after ab remains unrestricted."]),
            ("BinaryBlocks","(0∪10)*1",
             ["(0∪1)*1","(0*10)*0*1","(0∪10)*11","0*(100*)*1","(0∪10)*01","(0∪10)*10*","1∪(0∪10)(0∪10)*1","(00∪10)*1"],
             ["Save the final 1. The prefix consists of single zeros and blocks 10.",
              "Group spare zeros before each 10 and at the end, or at the start and after each 10.",
              "Alternatively split into the empty prefix and a first block followed by any allowed prefix."]) ]:
            model=regex_nfa(expr)
            diffs=[distinguishing_word(model,regex_nfa(x)) for x in options]
            reasons=[]
            for i,w in enumerate(diffs):
                if w is None:
                    reasons.append(steps[2] if i==6 or code=="BlockLanguage" else
                                   "Gather spare zeros before each 10 and allow a final zero run." if i==1 else
                                   "Each nonfinal 1 is followed by at least one zero. Leading zeros remain free.")
                else:
                    reasons.append(f"Try {w or 'ε'}. The given expression {'accepts' if nfa_accepts(model,w) else 'rejects'} it and this option does the opposite.")
            yield (code,11,"meaning design","Target language given by "+regex_latex(expr)+".",
                   "Which expressions describe exactly the target language?",
                   rows(map(regex_latex,options),[w is None for w in diffs],reasons),steps,
                   "A few matching words do not establish equality. Check both containment directions.",
                   ["Mark the compulsory symbols.","Group successive repetitions into runs.","Test the shortest words and a word with a longer run."])


def extend(lesson):
    n=int(lesson["week"][-2:])
    concepts={c["id"]:c for c in lesson["concepts"]}
    for pid,minutes,topics,givens,prompt,options,why,trap,hints in records(n):
        ids=topics.split()
        refs=[r for k in ids for r in [ref for ref in concepts[k]["sourceRefs"] if ref["slideNumbers"]][:3]]
        assert all(concepts[k]["scope"]=="unmarked" for k in ids)
        choices=[dict(id=chr(97+i),label=label,marks=1 if valid else -1,explanation=reason)
                 for i,(label,valid,reason) in enumerate(options)]
        good={c["id"] for c,(_,valid,_) in zip(choices,options) if valid}
        response=dict(kind="recall",choices=choices,accepted=sorted(good))
        part=dict(id=pid,prompt=prompt,estimatedMinutes=minutes,sourceRefs=refs,origin="generated",
                  originLabel="AI-Generated Extra",scope="unmarked",mockEligible=True,difficulty="Exam-Level",
                  response=response,hints=hints,solution=dict(why=why,trapFeedback=trap))
        answer(part," · ".join(c["label"] for c in choices if c["id"] in good))
        verify_masks(part,good)
        lesson["activities"].append(dict(id="challenge-"+pid,conceptIds=ids,role="practice",
            estimatedMinutes=minutes,sourceRefs=refs,givens=givens,parts=[part]))
        lesson["practiceMinutes"]+=minutes
        lesson["estimatedMinutes"]+=minutes


def manuscript(lesson):
    """Separate the original manuscript for existing source fingerprints and independent oracles."""
    from copy import deepcopy
    base=deepcopy(lesson)
    for a in lesson["activities"]:
        if a["id"].startswith("challenge-"):
            base["activities"].remove(a)
            for k in ("practiceMinutes","estimatedMinutes"):
                base[k]-=a["estimatedMinutes"]
    return base
