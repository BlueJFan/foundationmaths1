from weekly import *
from weekly import init
init(6,'Graphs','different kinds of graphs|basic terminology for undirected graphs|basic terminology for directed graphs|paths and cycles (simple, Hamiltonian)|n-cliques (complete graphs), n-cycles|subgraphs|connected graphs, connected components of graphs|isomorphic and not isomorphic graphs|isomorphisms between graphs|invariants|how to decide YES or NO','Read edges, degrees and adjacency matrices.|Check paths, cycles and components.|Test isomorphism with a bijection or an invariant.')
from weekly import acts,cs
def graph(V,E,xy=None,d=False,labels=None):
    if xy==None:xy=[(round(150*cos(2*pi*i/len(V))),round(150*sin(2*pi*i/len(V)))) for i in range(len(V))]
    return fig(labels or list(V),[(V.index(x),V.index(y)) for x,y in E.split()],d,xy)
def pair(g,h):
    from copy import deepcopy
    g,h=deepcopy(g),deepcopy(h)
    dx=max(n['x'] for n in g['nodes'])-min(n['x'] for n in h['nodes'])+170
    for n in h['nodes']:n.update(x=n['x']+dx,id='r'+n['id'])
    for e in h['edges']:e.update({'from':'r'+e['from'],'to':'r'+e['to']})
    return dict(nodes=g['nodes']+h['nodes'],edges=g['edges']+h['edges'],directed=False,alt='Left. '+g['alt']+'. Right. '+h['alt'])
def G(k,slides,title,idea,rule,note,trap,cue,d,caps,excluded=False):
    concept(k,slides,title,idea,rule,note,trap,cue,'',caps,d,minutes=4 if excluded else 6,scope='not-exam' if excluded else 'unmarked')
tri=[(0,120),(100,0),(200,120)]
sq=[(0,0),(170,0),(170,160),(0,160)]
G('types',[110,111,112,113,114],'Graph models','Dots are vertices or nodes. Lines and arrows are edges.','A simple graph is undirected with no loops or multiple edges. An undirected multigraph permits both. FC1 directed graphs permit loops but no repeated arrow with the same ordered endpoints.','A loop joins a vertex to itself.','A crossing is a vertex only if marked.','Check direction, multiplicity and loops.',graph('ABC','AB AB BC',[(0,0),(160,0),(320,0)]),'Start with three cities.|One route joins A and B.|3~Add another A to B service and one from B to C. The multigraph keeps both parallel edges.')
G('deg',[115,116],'Undirected degree','Count the ends of incident edges.','Vertices joined by an edge are adjacent. The edge is incident with both. A loop contributes twice to degree. Degree 0 means isolated and degree 1 means pendant.','Handshaking theorem ∙ sum of degrees = 2|E|.','Two parallel edges contribute twice even with only one neighbour.','Double loops for degree. Sum degrees = 2|E|.',graph('abc','aa ab',[(0,0),(150,0),(300,0)]),'Initially all three are isolated.|The loop gives a two ends.|Edge ab raises a to 3 and makes b pendant. c stays isolated.')
G('dir',[117,118,119,120],'Directions and matrices','Rows send edges. Columns receive them.','For u → v, u is adjacent to v, u is initial and v terminal. Count initial occurrences for out-degree and terminal occurrences for in-degree. A loop adds one to each. Each sum equals |E|.','Mᵢⱼ counts edges i to j. Use the same order on both axes. Undirected matrices are symmetric.','A diagonal entry counts the loop once, even for undirected graphs.','Order both axes alike. Record each loop once.',graph('abc','ab bc bb',[(0,0),(150,0),(300,0)],True),'Fix the order a,b,c.|The arrow a to b contributes at row a, column b.|b to c gives b its first exit.|The loop raises both degrees at b to 2.')
G('path',[121],'Paths','Travel along an edge at every step.','A path is a sequence of vertices travelling along edges. Length counts edges. A simple path never uses the same edge twice. A Hamiltonian path is simple and passes through every vertex exactly once.','(a,b,c,a,d) has length 4 in the diagram.','Traversing an undirected edge backwards still reuses it.','Simple means distinct edges. Hamiltonian visits all vertices once.',graph('abcd','ab bc ca ad',[(100,110),(200,0),(300,110),(0,110)]),'Start at a.|Go to b along ab.|Continue to c, using a second edge.|Return to a on a new edge. The path stays simple.|Take ad. All edges differ but a repeats, ruling out Hamiltonian.')
G('cycle',[122],'Cycles','Return to the starting vertex.','A cycle is a path beginning and ending at the same vertex. It is simple when no edge repeats. A Hamiltonian cycle is simple and visits each vertex once before closing.','(a,b,c,d,a) has length 4.','Ignore only the final return when checking Hamiltonian coverage.','Check closure, distinct edges and full coverage.',graph('abcd','ab bc cd da',sq),'Start at a.|Use ab.|Use bc. Two edges are now taken.|Visit d to cover all vertices.|Close via da. No edge repeats, giving a Hamiltonian cycle.')
G('sub',[123,124],'Cliques, cycles and subgraphs','Keep both endpoints of every edge you retain.','Kₙ is the complete simple graph or n-clique, joining every pair of distinct vertices. Cₙ denotes the n-cycle for n ≥ 4. A subgraph is obtained by deleting edges and vertices without losing an endpoint of a retained edge.','Kₙ has n(n−1)/2 edges.','Deleting an edge need not delete its endpoints.','Kₙ joins every pair. Cₙ has n edges.',graph('abcd','ab bc cd da ac bd',sq),'Four vertices can form a ring.|4~The four perimeter edges form C₄.|6~Add both diagonals to get K₄. Removing them recovers the subgraph.')
G('conn',[125,126],'Connectivity','Group vertices by where a path can take you.','A simple graph is connected if there is a path between every pair of distinct vertices. A connected component is a maximal connected subgraph.','One connected graph has one component.','An isolated vertex is a component by itself.','Flood from a vertex, then restart at an unseen one.',graph('abcd','ab bc',[(0,0),(110,0),(220,0),(370,0)]),'Begin at a.|Reach b along ab.|Reach c from b. No edge continues to d, so d forms a second component.')
G('iso',[127,128,129,134],'Isomorphisms','Try relabelling the vertices.','An isomorphism is a bijection between the vertex sets that takes edges to edges and non-edges to non-edges. Its existence means the graphs are isomorphic.','xy is an edge iff f(x)f(y) is an edge.','Degree matching alone can miss an adjacency failure.','For YES supply a bijection and check every pair.',pair(graph('abc','ab bc',tri),graph('123','13 32',tri)),'Compare labels only after tracing the lines.|2~b is the unique middle vertex on the left.|4~Map b to 3, a to 1 and c to 2. Both edges and the missing pair agree.')
G('inv',[130,131,132,133,136],'Invariants','A mismatch can rule out every possible relabelling.','An invariant is a property preserved under isomorphism. Examples include vertex count, edge count, number of vertices of each degree and existence of a triangle.','Different invariant values imply no isomorphism.','A shared list of easy invariants need not settle the question.','For NO give one differing invariant.',pair(graph('abc','ab bc ca',tri),graph('123','12 23',tri)),'Both sides have three vertices.|3~The left graph has a triangle.|5~The right has just two edges, so the edge counts differ.')
G('proof',[128,130,132],'Why properties survive relabelling','Transport a witness through the bijection.','To transfer connectedness, lift any two target vertices and map a path forward. To transfer a triangle, map three distinct mutually adjacent vertices.','f(u), f(v), f(w) stay distinct.','A single pictured example cannot prove a general invariant.','Map the witness.',graph('uvw','uv vw wu',tri),'Choose three distinct vertices.|2~An isomorphism preserves both steps of the path.|3~The closing edge also survives, producing a triangle.',True)
# Original layouts. A marked point splits a stroke, an unmarked crossing does not.
P=graph('1234567','12 16 23 24 26 27 45 56 57 67',[(0,0),(185,0),(370,0),(370,200),(185,200),(0,200),(185,100)],labels=['v'+v for v in '₁₂₃₄₅₆₇'])
A=graph('abcdefgh','ab ad ae ag de dg eg cf ch fh',[(0,0),(215,0),(430,0),(105,110),(215,110),(320,110),(0,220),(430,220)])
B=graph('12345','14 15 23 24 25 34 35',[(0,0),(180,0),(360,0),(90,235),(270,235)])
Q=offer
def show(f):return dict(figure=f)
def routes(f,route):
    node={n['label']:n['id'] for n in f['nodes']}
    E=[{e['from'],e['to']} for e in f['edges']]
    steps=[dict(activeNodes=[node[route[0]]],activeEdges=[],caption='Start at '+route[0]+'.',revealThrough=len(E))]
    for i,(x,y) in enumerate(zip(route,route[1:]),1):
        key={node[x],node[y]}
        edge=[E.index(key)] if key in E else []
        cap=f'Step {i}. '+(f'{x} to {y} uses a fresh edge.' if edge else f'No edge connects {x} to {y}. Stop here.')
        if edge and y==route[0]:cap+=' The route returns to its start.'
        steps.append(dict(activeNodes=sorted(key),activeEdges=edge,caption=cap,revealThrough=len(E)))
        if not edge:break
    return dict(figure=f,animationSteps=steps)
def V(s):return ['v'+'₁₂₃₄₅₆₇'[int(ch)-1] for ch in s]
Q('P6.1a','deg','Select the correct degree list in v₁ to v₇ order and all correct classifications.','2,5,1,2,3,4,3|2,5,1,2,4,4,2|Only v₃ is pendant|There are no isolated vertices|v₇ is isolated|v₁ is pendant','023','The sum is 20 for ten edges.|v₇ meets v₂,v₅,v₆.|Its only neighbour is v₂.|Every degree is positive.|Three edges meet v₇.|v₁ meets v₂ and v₆.','Trace the edges incident with each dot. The vertical stroke at v₇ splits into two.|The degrees sum to 20. Only v₃ has degree 1 and none have degree 0.',extra=show(P))
Q('P6.1b','path','Is (v₁,v₆,v₂,v₅,v₄) a path?','Yes, length 4|No, v₁v₆ missing|No, v₆v₂ missing|No, v₂v₅ missing|No, v₅v₄ missing','3','Step three fails.|Left side exists.|The diagonal exists.|v₇ intervenes.|The bottom edge exists.','The first two steps reach v₂.|The next step would need to skip the marked vertex v₇.',extra=routes(P,V('16254')))
Q('P6.1c','cycle','Classify (v₆,v₇,v₅,v₆,v₂,v₁,v₆).','Simple cycle|Length 6|Hamiltonian cycle|Repeats an edge|Revisits v₆ before the end','014','All six edges differ.|Seven entries give six steps.|Misses v₃ and v₄.|The two triangles share just a vertex.|v₆ is also the fourth entry.','Trace the two triangles sharing v₆.|The route closes with six distinct edges. Repeating v₆ does not violate simplicity.',2,extra=routes(P,V('6756216')))
pr=['0100010','1011011','0100000','0100100','0001011','1100101','0100110']
def matrix_q(id,f,order,rows,changes,why,**kw):
    opts=[]
    for change in ['']+changes:
        t=[list(row) for row in rows]
        for x,y in change.split():
            i,j=order.index(x),order.index(y)
            t[i][j]=str(1-int(t[i][j]))
            if not f['directed']:t[j][i]=t[i][j]
        opts.append((matrix(order,t),not change,'Every entry matches the stated order.' if not change else f'Recheck ({x},{y}). The entry should be {rows[i][j]}.'))
    q(id,'dir','Which adjacency matrix uses order '+','.join(order)+' on both axes?'+(' Each index denotes the corresponding v vertex.' if id=='P6.1d' else ''),opts,why,extra=show(f),nums=[119,120],**kw)
matrix_q('P6.1d',P,'1234567',pr,['25','67','27 25','46'],'Use one row per vertex. Reflect each edge across the diagonal.|The row sums are 2,5,1,2,3,4,3. Entry (2,5) is zero and (2,7) is one.',level=2)
# Each candidate spells out a bijection in domain order.
L=graph('abcdef','af ae ef ad be bc bd cd cf',[(100,0),(300,0),(400,115),(300,230),(100,230),(0,115)])
R=graph('123456','12 13 23 15 26 34 45 46 56',[(0,0),(225,0),(112,65),(112,185),(0,250),(225,250)])
U=graph('12345','12 13 23 24 45 15',[(95,200),(0,100),(95,0),(335,100),(240,200)])
H=graph('abcde','ab ac bc cd de ae',[(95,200),(0,100),(95,0),(295,0),(295,200)])
D=graph('ABCDEF','AE AF ED DB BC CF AD EC',[(135,0),(135,300),(270,215),(0,215),(0,85),(270,85)])
J=graph('123456','12 13 23 15 26 45 46 56',[(0,0),(240,0),(120,80),(120,195),(0,275),(240,275)])
def raw(f):
    V=[n['label'] for n in f['nodes']]
    return V,{frozenset([V[int(e['from'])],V[int(e['to'])]]) for e in f['edges']}
def mapping(id,f,h,correct,wrong,why,nums=[128,134]):
    v,e=raw(f);w,t=raw(h)
    opts=[]
    for s in correct+wrong:
        m=dict(zip(v,s))
        missed=[x+y for x,y in combinations(v,2) if (frozenset([x,y]) in e)!=(frozenset([m[x],m[y]]) in t)]
        assert (not missed)==(s in correct),(id,s,missed)
        opts.append((s,not missed,'All '+str(comb(len(v),2))+' pairs agree, including non-edges.' if not missed else 'Adjacency of '+missed[0]+' disagrees with that of '+''.join(m[z] for z in missed[0])+'.'))
    opts.append(('No isomorphism',False,'The mapping '+correct[0]+' gives a bijection preserving every pair.'))
    q(id,'iso','Which isomorphisms work from left to right? List images in order '+','.join(v)+'.',opts,why,extra=show(pair(f,h)),level=2,nums=nums)
mapping('P6.2',L,R,['146532','245631'],['123456','145632','146235'],'The left triangles aef and bcd must map to 123 and 456 in some order.|Match the three joining edges ad, be and cf. For 146532 they become 15,43 and 62.')
mapping('T6.5',U,H,['acbde','cabed'],['abcde','acbed','baced'],'Match the degree-three pair 1,2 with a,c.|Vertex 3 is the common triangle tip b. Follow the remaining square to place 4 and 5.')

flights='Daily flights ∙ B Boston, N Newark, M Miami, D Detroit, W Washington. BN means B to N. BN 4, NB 2, NM 3, MN 2, MD 1, DN 2, NW 3, WN 2, WM 1.'
def air(s,d=False):return graph('DNBMW',s,[(-260,-190),(0,0),(410,-130),(-345,170),(80,325)],d)
links='BN NM MD DN NW WM'
multi='BN '*6+'NM '*5+'MD DN DN '+'NW '*5+'WM'
arrows='BN NB NM MN MD DN NW WN WM'
models=[
 ('Simple • six pairs',air(links),'One link for each of BN, NM, MD, DN, NW and WM.'),
 ('Multigraph • 6,5,1,2,5,1 in BN,NM,MD,DN,NW,WM order',air(multi),'Combine both directions separately for each city pair, keeping all 20 flights.'),
 ('Directed • nine routes',air(arrows,True),'Keep both arrows on BN, NM and NW and one on each remaining pair.'),
 ('Simple • five pairs',air('BN NM MD DN NW'),'The flight from Washington to Miami is missing.'),
 ('Directed • nine routes with MW',air(arrows[:-2]+'MW',True),'The only flight on that pair starts at W.'),
 ('Multigraph • 6,5,1,1,5,1 in BN,NM,MD,DN,NW,WM order',air(multi.replace('DN DN','DN')),'Detroit sends two flights to Newark.')]
for j,(task,why,bad) in enumerate([
 ('one edge per serviced city pair','Ignore direction and merge repeats.|The nine routes collapse to six unordered pairs without loops.','Extra edges overcount pairs.'),
 ('one undirected edge per individual flight','Add the service counts in both directions.|The six totals 6,5,1,2,5,1 require 20 edges, including parallel ones.','This loses individual services.'),
 ('one arrow per distinct ordered route','Merge only flights with the same start and end.|The three reciprocal pairs give six arrows. MD, DN and WM give three more.','The model loses travel direction.')]):
    opts=[(v,i==j,reason if i==j or i>2 else bad+' '+reason,f) for i,(v,f,reason) in enumerate(models) if i!=[5,4,3][j]]
    q('T6.1'+'abc'[j],'types','Choose the graph and type with '+task+'.',opts,why,g=flights,nums=[111,113])
def degrees(id,f,opts,why):
    v=','.join(n['label'] for n in f['nodes'])
    def err(s):
        i=next(i for i,x in enumerate(s) if x!=opts[0][i])
        return 'Count incident ends at '+v.split(',')[i]+'. There are '+opts[0][i]+'.'
    q(id,'deg','Give the degrees in order '+v+'.',[(','.join(s),s==opts[0],err(s) if i else why.split('|')[-1]) for i,s in enumerate(opts)],why,extra=show(f))
degrees('T6.2a-degrees',A,['41233232','41223332','42233232','41233222','31233232'],'The four vertices a,d,e,g form a clique and b attaches to a.|Add degree 2 at each of c,f,h from their triangle. The sum is 20.')
Q('T6.2a-components','conn','Identify isolated and pendant vertices and the components.','No isolated vertices|Only b is pendant|Components abdeg and cfh|b forms a separate component|Only c is isolated|Both b and h are pendant','012','All eight have neighbours.|Only b has one edge.|No edge crosses between the two sets.|ab links b to a.|c meets f and h.|h has two neighbours.','Mark the vertices reachable from a, including b.|The remaining triangle is a second component. Only b has degree below 2.',extra=show(A),nums=[115,126])
Q('T6.2a-cycle','cycle','Which verdict on Hamiltonian cycles has a valid reason?','Yes, every degree is positive|Yes, there is a triangle|No, two components cannot be joined by a path|No, a has odd degree|Yes, the degree sum is even','2','Positive degree does not join the components.|A triangle misses five vertices.|A single cycle cannot cover both sets.|a has degree 4.|Handshaking holds for disconnected graphs too.','Starting in either component confines the path to that component.|A Hamiltonian cycle would have to visit vertices in both.',extra=show(A),nums=[122,125])
degrees('T6.2b-degrees',B,['23333','22333','23322','33333','23234'],'Vertex 1 meets just 4 and 5.|Each remaining vertex has three neighbours. The sum is 14.')
Q('T6.2b-components','conn','Which statements about components and special vertices hold?','Only 1 is pendant|No pendant vertices|No isolated vertices|Two components 145 and 23|One component 12345','124','1 has degree 2.|All degrees exceed 1.|All vertices have neighbours.|Edge 24 crosses this split.|4 reaches 1,2,3 directly and 5 via 1.','Start at 4 and mark its three neighbours.|Reach 5 via 1. Every vertex is reached and every degree is at least two.',extra=show(B),nums=[115,126])
def traceq(id,f,seqs,yes,errors,why,task='Hamiltonian cycles',c='cycle',level=2,**kw):
    labels=[' → '.join(s) for s in seqs]
    Q(id,c,'Which sequences are '+task+'?',labels,yes,errors,why,level,extra=show(f),**kw)
traceq('T6.2b-cycle',B,['143251','142351','123451','143521','14251'],'01','Every step exists and covers all five before closing.|This swaps the middle two vertices legally.|12 is absent.|21 cannot close the cycle.|3 is missing.','Both edges at 1 must be used.|Join 4 to 5 through 2 and 3 in either order, then close at 1.')
tm=['1201','2030','0311','1010']
mfig=graph('1234','11 33 12 12 23 23 23 14 34',[(0,0),(0,200),(280,0),(280,200)])
def matrixgraph():
    opts=[]
    for s,note in [('11 33 12 12 23 23 23 14 34','Both loops and every multiplicity agree.'),('11 33 12 23 14 34','This merges parallel edges.'),('12 12 23 23 23 14 34','Both diagonal ones require loops.'),('11 33 12 12 12 23 23 14 34','The multiplicities on 12 and 23 are exchanged.'),('11 33 12 12 23 23 23 13 34','Entry 13 is zero. Entry 14 is one.')]:
        opts.append(('Drawing '+str(len(opts)+1),not opts,note,graph('1234',s,[(0,0),(0,200),(280,0),(280,200)])))
    q('T6.3-draw','dir','Choose the undirected graph for this matrix.',opts,'Read the diagonal for loops at 1 and 3.|Read the upper triangle once. Use 12 twice, 23 three times and 14 and 34 once each.',g=matrix('1234',tm),level=2,nums=[119,120])
matrixgraph()
Q('T6.3-simple','types','Which features of this matrix rule out a simple graph?','Loop at 1|Loop at 3|Parallel edges on 23|Zero at 24|Symmetry|Parallel edges on 12','0125','Diagonal one at 1.|Diagonal one at 3.|Entry 23 is three.|A missing edge is allowed.|Symmetry is required for simple graphs.|Entry 12 is two.','Check the diagonal for any nonzero entry.|Also check whether any off-diagonal count exceeds one. Both tests fail simplicity.',g=matrix('1234',tm),nums=[111,119])
Q('T6.4','sub','Which formulas count the edges of Kₙ for every n ≥ 2?','n(n−1)|n(n−1)/2|n²/2|C(n,2)|n(n+1)/2','13','Each edge is counted at both ends.|Divide the degree sum by two.|This includes self-pairs in the numerator.|An edge is an unordered pair of distinct vertices.|This adds n loops.','Every vertex has n−1 neighbours.|Divide n(n−1) by two by handshaking, equivalently choose two endpoints.',nums=[115,123])
Q('T6.6','inv','Which differences prove these graphs non-isomorphic?','Different edge counts|Only the right has two vertex-disjoint triangles|Only the left has a length-two path between its degree-two vertices|Different degree lists after sorting|Only the left is connected','12','Both have eight edges.|123 and 456 are disjoint. Only ADE forms a triangle on the left.|B and F share C. The neighbours of 3 and 4 are disjoint.|Each list is 2,2,3,3,3,3.|Each is connected.','Compare the neighbourhoods of B,F and of 3,4.|A common neighbour exists on the left only. Alternatively check for disjoint triangles.',2,extra=show(pair(D,J)),nums=[130,132,136])
q('T6.7','inv','Select a complete list of simple graphs on three vertices up to isomorphism. Choose one drawing per class.',[(name,i<4,reason,graph('abc',s,tri)) for i,(name,s,reason) in enumerate([('Empty','','All degrees zero.'),('Single edge','ab','Degree list 0,1,1.'),('Two-edge path','ab bc','The two edges must meet.'),('Triangle','ab bc ca','All three pairs are joined.'),('Loop and link','aa ab','A loop breaks simplicity.'),('Double edge','ab ab','Parallel edges break simplicity.')])],'Three distinct pairs are available.|Choose zero, one, two or three. Within each count every choice is equivalent by relabelling.',nums=[111,128,130])
G8=graph('1234567','12 17 13 34 35 46 56',[(0,0),(330,0),(110,110),(220,110),(110,220),(220,220),(0,330)])
H8=graph('tuvwxyz','tz tx tw xy zy yu uv',[(0,0),(220,220),(220,110),(110,110),(0,330),(330,330),(330,0)])
Q('T6.8','inv','Must graphs with these counts be isomorphic? Choose the valid argument using the candidate pair.','Yes, equal degree lists suffice|No, only the left has adjacent degree-three vertices|No, only the right has seven edges|Yes, each is connected|No, only the left has two leaves','1','Degrees do not determine adjacency.|13 exists, ty does not.|Both have seven.|Connection alone does not fix adjacency.|The right has leaves w and v.','Check the seven degrees in each. On the left 1 and 3 have degree three. On the right t and y do.|Only the first pair is adjacent. An isomorphism must preserve both degree and adjacency.',2,g='Each graph has seven vertices and seven edges. Two vertices have degree 1, three have degree 2 and two have degree 3.',extra=show(pair(G8,H8)),nums=[130,132,136])
Q('T6.9','proof','Let f map a connected G isomorphically onto H. Which steps establish that H is connected?','Take arbitrary distinct x,y in H|Lift x,y to distinct u,v by bijectivity|Assume u,v must be adjacent|Map each edge of a u to v path to obtain an x to y path|Conclude every vertex in H has degree two','013','The claim quantifies over all pairs.|Surjectivity supplies both preimages. Different outputs force distinct inputs.|A path may need intermediate vertices.|Each consecutive pair stays adjacent.|A single edge gives degree one.','Choose any two distinct targets and lift them through f.|Connectivity supplies a path between the preimages. Its image links the targets edge by edge.',2,proof=True)
Q('T6.10','proof','Given an isomorphism f from G to H and triangle abc in G, which claims justify triangle containment in H?','Injectivity keeps the three images distinct|All three image pairs are adjacent|The triangle must be a whole component|The images must have degree exactly two|A fourth vertex cannot touch the images','01','No two vertices merge.|The three source edges survive.|A triangle may sit in a clique.|In K₄ each degree is three.|A fourth vertex can meet all three.','Take distinct a,b,c and use injectivity to obtain three distinct images.|Preserve ab,bc,ca. This exhibits a copy of K₃ even if other edges exist.',2,proof=True)
e1=graph('abcde','ab bc cd de ea ad',[(90,200),(240,200),(330,100),(165,0),(0,100)])
e2=graph('xyzw','xy yz zw wx',sq)
e3=graph('abcdef','ab bc ae ad cd de df ef cf ce',[(0,0),(150,0),(300,0),(95,95),(0,290),(300,290)])
e4=graph('ghijkl','gh hi gi gj gk ij ik jk jl kl',[(0,100),(120,0),(240,100),(0,240),(240,240),(120,340)])
e5=graph('abcde','ab ac ad ae bd ce de',[(85,250),(255,250),(340,125),(170,0),(0,125)])
e6=graph('12345','12 14 15 24 34 35 45',[(0,0),(180,0),(360,0),(90,235),(270,235)])
Q('E6.1','inv','Exercise 6.1 ∙ Which verdict is justified?','Yes, both have a cycle|No, five vertices versus four|Yes, both connected|No, only the right has a cycle|No, only the left is connected','1','Cycle existence alone is insufficient.|The vertex counts rule out a bijection.|Many connected graphs differ.|abcdea closes on the left.|The right is a connected square.','Count five marked points on the left.|The four on the right cannot be their distinct images.',0,extra=show(pair(e1,e2)),nums=[131])
Q('E6.2','inv','Exercise 6.2 ∙ Which argument settles isomorphism?','Yes, six vertices each|No, unequal edge counts|No, degree 3 occurs only on the left|Yes, both contain triangles|No, only the right has a vertex of degree 4','2','Equal order is necessary only.|Each has ten edges.|a and f have degree three. Right degrees are two or four.|A shared triangle cannot settle the question.|c on the left also has four neighbours.','Count neighbours at a and f to find degree 3.|No possible image has degree 3, so no isomorphism exists.',extra=show(pair(e3,e4)),nums=[133])
mapping('E6.3',e5,e6,['42315'],['42135','43215','12345','52413'],'The unique degree-four vertex a must go to 4.|Map d,e to 1,5 and check b,c against their neighbours. All seven edges and three missing pairs agree.',[134])
Q('W6','cycle','In the graph with edges ab,bc,cd,da, classify abcda.','Open path|Length 5|Hamiltonian cycle|Repeats an edge|Skips a vertex','2','The endpoints coincide.|Four steps join five entries.|All vertices occur before returning to a.|Each perimeter edge occurs once.|The route contains all four.','Walk around the four sides once.|All vertices occur once before the final return to a.',0)
# Fresh questions
M=graph('abcd','aa ab ab bc',sq)
Z=graph('pqrs','pq qp qr rr sr',[(0,160),(170,160),(170,0),(0,0)],True)
Y=graph('abcdef','ab bc ca cd de ef',[(0,120),(80,0),(160,120),(270,120),(380,120),(490,120)])
K=graph('abcde','ab bc cd de ea ac')
Q('X01','types','What does the drawing show?','Simple graph|Multigraph|Loop|Parallel edges|Directed graph','123','The loop alone rules this out.|This model allows loops and repeats.|aa starts and ends at a.|ab occurs twice.|There are no arrows.','Check for arrowheads and loops.|Two distinct curves also have endpoints a and b.',0,extra=show(M))
integer('X02','deg','What is the degree of a?',[4,1,2,3,5],'The two edges to b each contribute one.|The loop adds two more, giving four.',0,extra=show(M))
Q('X03','deg','Which statements hold in this multigraph?','d is isolated|c is pendant|b has degree 2|The degree sum is 8|a has degree 3','013','No edge reaches d.|Only bc reaches c.|Both ab edges contribute in addition to bc.|Four edges give eight ends.|The loop contributes two.','List degrees 4,3,1,0 in alphabetical order.|The sum is twice the edge count. Classify degrees zero and one.',extra=show(M))
integer('X04','deg','A simple graph has eight vertices of degree 3 and two of degree 2. How many edges?',[14,10,12,16,28],'Sum all degrees to get 8 × 3 + 2 × 2 = 28.|Every edge contributes two ends, giving 14 edges.')
Q('X05','dir','Which directed counts are correct?','r has in-degree 3|r has out-degree 0|p has in-degree 2|q has out-degree 2|The in-degrees sum to 5','034','qr, rr and sr enter r.|rr also leaves r.|Only qp enters p.|qp and qr leave q.|Each of the five arrows contributes one arrival.','Separate heads from tails at each vertex.|Count rr in both lists. The in-degrees are 1,1,3,0.',extra=show(Z))
matrix_q('X06',Z,'pqrs',['0100','1010','0010','0010'],['rs sr','rr','qr rq','qp'],'Record the outgoing arrows by row.|Rows r and s coincide because both send only to r.',level=1)
integer('X07','dir','A directed graph has 17 arrows. Five of its six vertices have in-degrees 1,4,2,3,3. What is the sixth?',[4,2,3,5,6],'Every arrow has one terminal vertex, so the in-degrees total 17.|Subtract the known sum 13 to get 4.',0)
traceq('X08',Y,['abcde','bacdef','abcade','abcdcb','cabcd'],'014','Four distinct edges.|ba,ac,cd,de,ef all differ.|ad is missing.|dc repeats cd backwards.|The two visits to c use different edges.','Test consecutive pairs for adjacency.|Reject an edge reused in either direction. Repeating c alone is allowed.',task='simple paths',c='path')
traceq('X09',K,['abcdea','abca','acdea','abcba','abceda'],'0','Five vertices once before closure.|Misses d and e.|Misses b.|bc is reused backwards.|ce is absent.','The degree-two vertices b,d,e force the perimeter edges.|Only the perimeter tour covers every vertex and closes without repetition.',level=1)
Q('X10','cycle','Classify the route a,c,b,a,e,d,c in the diagram.','Path|Simple path|Cycle|Hamiltonian path|Length 6|Repeats an edge','014','Each consecutive pair is present.|The six edges differ.|a and c differ.|a and c each occur twice.|Six moves connect seven entries.|ac is used only once.','List ac,cb,ba,ae,ed,dc.|No edge repeats. The route ends away from its start and repeats vertices.',2,extra=routes(K,'acbaedc'))
integer('X11','sub','How many edges must be added to C₈ on the same vertices to get K₈?',[20,8,16,24,28],'K₈ has 8 × 7 / 2 = 28 edges.|The ring already has eight. Add the remaining twenty.',nums=[115,123])
Q('X12','sub','On vertices a,b,c,d,e of the diagram, which lists can be the entire edge set of a subgraph?','ab bc ca|ac cd de ea|ad de ea|ab ab|bc cd|ae eb','014','The triangle exists.|Every side of this four-cycle exists.|ad is missing.|The parent has only one ab.|Both occur. Other vertices may remain isolated.|eb is missing.','Keep all five vertices and check each proposed edge.|You may delete edges freely. You cannot introduce new edges or copies.',extra=show(K))
integer('X13','conn','Delete cd and ef, retaining every vertex. How many connected components remain?',[3,1,2,4,5],'The triangle stays connected and d stays joined to e.|f becomes isolated, giving three components.',extra=show(Y))
Q('X14','conn','Which single edge deletions disconnect this graph?','ab|bc|cd|de|ef|ca','234','Use acb instead.|Use bac instead.|This separates the triangle from def.|This cuts off e and f.|This isolates f.|Use cba instead.','Each triangle edge has a detour.|Every edge after c is the only link across its cut.',2,extra=show(Y))
integer('X15','conn','A simple graph has connected components of sizes 4,3,2. What is the largest possible number of edges?',[10,6,9,12,36],'No edge can join separate components.|Make each component complete to get 6 + 3 + 1 edges.',2,nums=[123,126])
F1=graph('abcd','ab bc cd',sq)
F2=graph('1234','13 32 24',sq)
mapping('X16',F1,F2,['1324','4231'],['1234','1432','3124'],'Endpoints a and d map to 1 and 4 in either order.|Follow the unique chain from the chosen endpoint to fix the middle two images.')
I1=graph('abcdef','ab bc cd de ef fa')
I2=graph('123456','12 23 31 45 56 64',[(0,100),(90,0),(180,100),(0,300),(90,200),(180,300)])
Q('X17','inv','Which comparisons certify non-isomorphism?','Only the left is connected|Only the right contains a triangle|Different numbers of edges|Different sorted degree lists|Only the left has a Hamiltonian cycle','014','The right splits into triples.|The six-cycle lacks a triangle.|Each has six.|Every degree is two.|The left perimeter works. The right has no path between components.','Check the full ring on the left against the two smaller rings.|A bijection cannot preserve connectivity, triangle existence or Hamiltonian coverage across this pair.',2,extra=show(pair(I1,I2)),nums=[122,125,132])
integer('X18','iso','How many isomorphisms from the square C₄ to itself fix a specified vertex?',[2,1,4,6,8],'The opposite vertex is forced since it is the unique non-neighbour among the others.|The two neighbours may exchange or stay put. Both choices preserve the square.',2,extra=show(graph('abcd','ab bc cd da',sq)))
Q('X19','dir','In order p,q,r,s which entries of M equal 1?','M₁₂|M₁₃|M₂₃|M₃₄|M₃₃|M₄₁','024','pq exists.|No arrow goes from p to r.|qr exists.|sr goes the other way.|The loop contributes one.|s sends only to r.','Use row as start and column as end.|Inspect pq, qr and rr. The arrow sr contributes to row 4, column 3.',0,extra=show(Z))
integer('X20','sub','A complete simple graph has 45 edges. How many vertices?',[10,9,11,15,46],'Double 45 to obtain n(n−1) = 90.|The consecutive positive factors 10 and 9 give n = 10.',nums=[115,123])
Q('X21','inv','Which changes to a labelled triangle with an isolated vertex produce an isomorphic graph?','Swap two vertex names throughout|Delete one triangle edge|Move the isolated point on the page|Join the isolated point to one corner|Replace the triangle by a three-edge path','02','A permutation is a relabelling.|Edge count drops.|Coordinates have no effect on adjacency.|Edge count rises.|The path has no isolated vertex.','Record the degree list 0,2,2,2.|Relabelling and moving points preserve adjacency. The other changes alter degrees or edge count.',0)
integer('X22','path','How many Hamiltonian paths start at f? Count different vertex sequences.',[2,1,3,4,6],'The initial segment f,e,d,c is forced by the tail.|The remaining pair a,b can be visited in either order.',2,extra=show(Y))
from weekly import lesson
notes=[
'Vertices are marked dots. Edges are lines or arrows.',
'Compare direction, parallel edges and loops in the three graph types.',
'A shared food resource gives an undirected competition edge.',
'Separate roads can require parallel edges.',
'Model each ordered pair of a relation with an arrow.',
'Count both ends of a loop and use the handshaking theorem.',
'Compare incident edges at a pendant and an isolated vertex.',
'Count incoming and outgoing arrows separately, including loops.',
'Check degree sums by tracking both ends of each arrow.',
'Fix one vertex order for rows and columns and count edges from row to column.',
'Reordering vertices permutes both axes. A loop gives one diagonal entry.',
'Check each edge and distinguish simple paths from Hamiltonian paths.',
'Check closure and test repeated edges separately from repeated vertices.',
'Compare complete graphs Kₙ with rings Cₙ.',
'Retain only edges whose endpoints remain in the subgraph.',
'Test reachability for every pair of distinct vertices.',
'Find maximal connected subgraphs, including singleton components.',
'Compare graphs drawn with different vertex names.',
'Use a bijection preserving both edges and non-edges.',
'Test a proposed function for adjacency failures.',
'An invariant survives every isomorphism.',
'Exercise 6.1 uses unequal vertex counts.',
'Compare structural properties that relabelling cannot change.',
'Exercise 6.2 uses the presence of a degree-three vertex.',
'Exercise 6.3 builds an isomorphism using degree constraints.',
'Consider the difficulty of deciding graph isomorphism.',
'Prove YES by a bijection or NO by a differing invariant.']
for a in [*cs.values(),*acts,*(a['parts'][0] for a in acts)]:
    for ref in a['sourceRefs']:
        if ref['slideNumbers']:ref['summaryNote']=notes[ref['slideNumbers'][0]-110]
acts.sort(key=lambda a:({'worked':0,'official':1,'extension':2,'generated':3}[a['parts'][0]['origin']],a['id'].startswith('activity-T'),int(re.search(r'6\.(\d+)',a['id'])[1]) if '6.' in a['id'] else 0))
# Independent checks on the serialized SVG data. A multiset of ordered pairs
# stores loops once and symmetrizes all other undirected edges.
from functools import lru_cache
class Network:
    def __init__(self,f,side=None,omit=()):
        names={n['id']:n['label'] for n in f['nodes'] if side==None or n['id'].startswith('r')==side}
        self.v=''.join(names.values())
        if self.v.startswith('v₁'):
            assert list(names.values())==V('1234567')
            names=dict(zip(names,'1234567'));self.v='1234567'
        self.arcs=Counter()
        self.dir=f['directed']
        self.size=0
        for e in f['edges']:
            if e['from'] not in names:continue
            x,y=names[e['from']],names[e['to']]
            if x+y in omit or y+x in omit:continue
            self.arcs[x+y]+=1;self.size+=1
            if x!=y and not self.dir:self.arcs[y+x]+=1
        self.rows=[''.join(str(self.arcs[x+y]) for y in self.v) for x in self.v]
        self.out={x:sum(self.arcs[x+y] for y in self.v) for x in self.v}
        self.inc={x:sum(self.arcs[y+x] for y in self.v) for x in self.v}
        self.deg={x:self.out[x]+self.arcs[x+x] for x in self.v}
        self.seq=sorted(self.deg.values())
        if not self.dir:assert sum(self.seq)==2*self.size
        else:assert sum(self.inc.values())==self.size==sum(self.out.values())
        self.loops=any(self.arcs[x+x] for x in self.v)
        self.parallel=max(self.arcs.values(),default=0)>1
        self.simple=not (self.dir or self.loops or self.parallel)
        self.components=set()
        for x in self.v:
            seen={x}
            for _ in self.v:seen.update(y for y in self.v if any(z+y in self.arcs for z in seen))
            self.components.add(''.join(sorted(seen)))
        self.connected=len(self.components)==1
        self.tris=[set(t) for t in combinations(self.v,3) if all(x+y in self.arcs for x,y in combinations(t,2))]
    def vertices(self,d):return ''.join(x for x in self.v if self.deg[x]==d)
    def trace(self,s):
        moves=[x+y for x,y in zip(s,s[1:])]
        valid=all(e in self.arcs for e in moves)
        unique=len(set(map(frozenset,moves)))==len(moves)
        cycle=valid and s[0]==s[-1]
        return valid,valid and unique,cycle,valid and unique and sorted(s)==sorted(self.v),cycle and unique and sorted(s[:-1])==sorted(self.v)
    def ham(self):return any(self.trace(t+(t[0],))[4] for t in permutations(self.v))
    def maps(self,h):
        return isos(self.v,h.v,tuple(self.rows),tuple(h.rows))
@lru_cache(None)
def isos(v,w,m,n):
    if len(v)!=len(w):return set()
    return {''.join(w[i] for i in t) for t in permutations(range(len(w))) if all(m[i][j]==n[t[i]][t[j]] for i,j in product(range(len(v)),repeat=2))}
def verify_sources():
    # Neighbour lists independently transcribed from the inspected drawings.
    for f,lists in [(P,'26 13467 2 25 467 1257 256'),(A,'bdeg a fh aeg adg ch ade cf'),(B,'45 345 245 123 123'),
      (L,'def cde bdf abc abf ace'),(R,'235 136 124 356 146 245'),(U,'235 134 12 25 14'),(H,'bce ac abd ce ad'),
      (D,'DEF CD BEF ABE ACD AC'),(J,'235 136 12 56 146 245'),(G8,'237 1 145 36 36 45 1'),(H8,'wxz vy u t ty uxz ty'),
      (e1,'bde ac bd ace ad'),(e2,'wy xz wy xz'),(e3,'bde ac bdef acef acdf cde'),(e4,'hijk gi ghjk gikl gijl jk'),(e5,'bcde ad ae abe acd'),(e6,'245 14 45 1235 134')]:
        z=Network(f)
        assert [''.join(sorted(y for y in z.v if x+y in z.arcs)) for x in z.v]==lists.split() and z.simple,(z.v,z.rows,lists)
    assert Network(P).rows==pr and Network(mfig).rows==tm
    assert '146532' in Network(L).maps(Network(R)) and 'acbde' in Network(U).maps(Network(H)) and '42315' in Network(e5).maps(Network(e6))
    assert Network(B).trace('143251')[4]
    assert [p['id'] for a in acts for p in a['parts'] if p['scope']!='unmarked']==['T6.9','T6.10']
    assert all(not p['mockEligible'] for a in acts for p in a['parts'] if p['scope']!='unmarked' or p['origin'] in ('worked','extension'))
    # Partition all eight labelled graphs by relabelling. Require one
    # representative of every orbit among the simple drawings.
    samples=[Network(x['figure']) for a in acts if a['id']=='activity-T6.7' for x in a['parts'][0]['response']['choices']]
    for bits in product(range(2),repeat=3):
        test=Network(graph('abc',' '.join(edge for edge,b in zip(['ab','ac','bc'],bits) if b)))
        assert sum(bool(test.maps(z)) for z in samples)==1
verify_sources()

# For T6.9 and T6.10, lifting a pair uses a bijection's inverse.
# The image of a path follows by induction on the number of edges:
# the base is the image of the first vertex and each step uses the
# edge implication. Check the implication, distinctness and counterexamples
# exhaustively over all four-vertex graphs and relabellings.
def transport():
    v='abcd';pairs=list(combinations(v,2))
    checks=[True]*5;triangle=[True]*5
    for bits in product(range(2),repeat=6):
        z=Network(graph(v,' '.join(x+y for (x,y),b in zip(pairs,bits) if b)))
        for t in permutations(v):
            m=dict(zip(v,t));inv=dict(zip(t,v))
            target={m[x]+m[y] for x,y in z.arcs}
            if z.connected:
                for x,y in pairs:
                    u,w=inv[x],inv[y]
                    checks[0]&=x+y in target or any(x+k in target and k+y in target for k in v) or any(x+k in target and k+l in target and l+y in target for k,l in pairs+[(b,a) for a,b in pairs])
                    checks[1]&=u!=w and m[u]==x and m[w]==y
                    checks[2]&=u+w in z.arcs
                checks[3]&=all(m[x]+m[y] in target for x,y in z.arcs)
                checks[4]&=all(z.deg[x]==2 for x in v)
            for triad in z.tris:
                images={m[x] for x in triad}
                triangle[0]&=len(images)==3
                triangle[1]&=all(x+y in target for x,y in combinations(images,2))
                triangle[2]&=''.join(sorted(triad)) in z.components
                triangle[3]&=all(z.deg[x]==2 for x in triad)
                triangle[4]&=all(x+y not in target for x in images for y in set(v)-images)
    return checks,triangle
pathproof,triproof=transport()
def oracle(id,a,p,ch):
    f=a.get('figure');s=ch['label'];i=option_index(ch)
    if f and any(n['id'].startswith('r') for n in f['nodes']):
        z,h=Network(f,False),Network(f,True)
        if id in ('P6.2','T6.5','E6.3','X16'):
            valid=z.maps(h)
            return not valid if s=='No isomorphism' else s in valid
        assert not z.maps(h)
        if id=='E6.1':return [bool(z.maps(h)),len(z.v)!=len(h.v),bool(z.maps(h)),h.ham() and not z.tris,z.connected and not h.connected][i]
        if id=='E6.2':return [bool(z.maps(h)),z.size!=h.size,3 in z.seq and 3 not in h.seq,bool(z.maps(h)),4 in h.seq and 4 not in z.seq][i]
        if id=='T6.6':
            dis=lambda g:any(not x&y for x,y in combinations(g.tris,2))
            via=lambda g:any(g.trace(g.vertices(2)[0]+x+g.vertices(2)[1])[0] for x in g.v)
            return [z.size!=h.size,dis(h) and not dis(z),via(z) and not via(h),z.seq!=h.seq,z.connected and not h.connected][i]
        if id=='T6.8':
            assert z.seq==h.seq==[1,1,2,2,2,3,3] and z.size==h.size==7
            return [bool(z.maps(h)),z.vertices(3) in z.arcs and h.vertices(3) not in h.arcs,z.size!=7==h.size,bool(z.maps(h)),len(z.vertices(1))==2!=len(h.vertices(1))][i]
        if id=='X17':return [z.connected and not h.connected,bool(h.tris and not z.tris),z.size!=h.size,z.seq!=h.seq,z.ham() and not h.ham()][i]
    if f:z=Network(f)
    if id=='P6.1a':return [list(z.deg.values())==list(map(int,t.split(','))) for t in ['2,5,1,2,3,4,3','2,5,1,2,4,4,2']][i] if i<2 else [z.vertices(1)=='3',0 not in z.seq,z.deg['7']==0,z.deg['1']==1][i-2]
    if id=='P6.1b':return z.trace('16254')[0] if i==0 else '16254'[i-1:i+1] not in z.arcs
    if id=='P6.1c':
        t='6756216';path,simple,closed,_,ham=z.trace(t)
        return [simple and closed,len(t)-1==6 and path,ham,path and not simple,t[0] in t[1:-1]][i]
    if id in ('P6.1d','X06'):return readmatrix(s)==z.rows
    if id.startswith('T6.1') and id!='T6.10':
        flights=Counter({xy:int(n) for xy,n in re.findall(r'([BNMDW]{2}) (\d)',a['givens'])})
        assert len(flights)==9 and sum(flights.values())==20
        g=Network(ch['figure'])
        if id=='T6.1c':return g.dir and g.arcs==Counter(flights.keys())
        service=flights+Counter({xy[::-1]:n for xy,n in flights.items()})
        return not g.dir and g.arcs==(service if id=='T6.1b' else Counter(service.keys()))
    if id.endswith('-degrees'):return list(map(int,s.split(',')))==list(z.deg.values())
    if id=='T6.2a-components':return [0 not in z.seq,z.vertices(1)=='b',z.components=={'abdeg','cfh'},'b' in z.components,z.vertices(0)=='c',z.vertices(1)=='bh'][i]
    if id=='T6.2b-components':return [z.vertices(1)=='1',1 not in z.seq,0 not in z.seq,z.components=={'145','23'},z.components=={'12345'}][i]
    if id=='T6.2a-cycle':
        possible=z.connected and z.ham()
        return [possible and min(z.seq)>0,possible and bool(z.tris),len(z.components)==2,z.deg['a']%2==1,possible and sum(z.seq)%2==0][i]
    if id in ('T6.2b-cycle','X08','X09'):return z.trace(s.replace(' → ',''))[1 if id=='X08' else 4]
    if id=='T6.3-draw':return readmatrix(a['givens'])==Network(ch['figure']).rows
    if id=='T6.3-simple':
        m=readmatrix(a['givens'])
        return [int(m[0][0])>0,int(m[2][2])>0,int(m[1][2])>1,int(m[1][3])>1,any(m[x][y]!=m[y][x] for x,y in combinations(range(4),2)),int(m[0][1])>1][i]
    if id=='T6.4':
        # Each candidate is quadratic or lower.
        return all([n*(n-1),F(n*(n-1),2),F(n*n,2),comb(n,2),F(n*(n+1),2)][i]==len(list(combinations(range(n),2))) for n in [2,3,4])
    if id=='T6.7':return Network(ch['figure']).simple
    if id=='T6.9':return pathproof[i]
    if id=='T6.10':return triproof[i]
    if id=='W6':
        path,simple,closed,_,ham=z.trace('abcda')
        return [path and not closed,len('abcda')-1==5,ham,not simple,set(z.v)!=set('abcda')][i]
    if id=='X01':return [z.simple,not z.dir and (z.loops or z.parallel),z.loops,z.parallel,z.dir][i]
    if id=='X02':return int(s)==z.deg['a']
    if id=='X03':return [z.deg['d']==0,z.deg['c']==1,z.deg['b']==2,sum(z.seq)==8,z.deg['a']==3][i]
    if id=='X04':return int(s)*2==sum([3]*8+[2]*2)
    if id=='X05':return [z.inc['r']==3,z.out['r']==0,z.inc['p']==2,z.out['q']==2,sum(z.inc.values())==5][i]
    if id=='X07':return sum([1,4,2,3,3,int(s)])==17
    if id=='X10':
        t='acbaedc';path,simple,closed,hpath,_=z.trace(t)
        return [path,simple,closed,hpath,len(t)-1==6,not simple][i]
    if id=='X11':return int(s)==sum((j-k)%8 not in [1,7] for j,k in combinations(range(8),2))
    if id=='X12':return all(n<=z.arcs[edge] for edge,n in Counter(s.split()).items())
    if id=='X13':return int(s)==len(Network(f,omit=['cd','ef']).components)
    if id=='X14':return not Network(f,omit=[s]).connected
    if id=='X15':return int(s)==sum(1 for group in ('abcd','efg','hi') for _ in combinations(group,2))
    if id=='X18':return int(s)==sum(t[0]=='a' for t in z.maps(z))
    if id=='X19':return z.rows['₁₂₃₄'.index(s[1])]['₁₂₃₄'.index(s[2])]=='1'
    if id=='X20':return len(list(combinations(range(int(s)),2)))==45
    if id=='X21':
        before=Network(graph('abcd','ab bc ca'))
        after=Network(graph('abcd',['db bc cd','ab bc','ab bc ca','ab bc ca ad','ab bc cd'][i]))
        return bool(before.maps(after))
    if id=='X22':return int(s)==sum(z.trace('f'+''.join(t))[3] for t in permutations('abcde'))
    raise ValueError(id)
finish('P6.1a P6.1b P6.1c P6.1d P6.2 T6.1a T6.1b T6.1c T6.2a-degrees T6.2a-components T6.2a-cycle T6.2b-degrees T6.2b-components T6.2b-cycle T6.3-draw T6.3-simple T6.4 T6.5 T6.6 T6.7 T6.8 T6.9 T6.10',oracle)
