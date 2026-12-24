# Short-cycle deletion tests

The aim of each test is to remove all cycles of length at most \(K\) by deleting at most \(e/(t+1)\) edges of a graph with \(e\) edges. Throughout, the girth lower bound \(g\) satisfies \(g>2t\). Graphs and their subgraphs are finite and simple. We call a cycle *selected* if it has length at most \(K\). An alphabet can contain extra lengths.

## 1. Separation and density

Suppose there is a cutoff \(M\) such that every selected cycle has length at most \(M\) and there is no cycle length in \((M,2M-2]\). Partition the cycles of length at most \(M\) into classes under the transitive closure of sharing an edge. Their support graphs are pairwise edge-disjoint, though they may share vertices.

Each support graph is 2-connected and has circumference at most \(M\). Add the cycles of a class one at a time, each sharing an edge with the previous union. New edges on the incoming cycle form ears, meaning paths joining distinct old vertices and having all internal vertices outside the current graph. Their lengths are at most \(M-1\). Add the ears one at a time. This preserves 2-connectivity.

Suppose the previous union has circumference at most \(M\). In it the ends of the next ear lie on a common cycle by 2-connectivity, so there is a connecting path of length at most \(M/2\). Together with the ear this gives a cycle of length at most \(2M-2\), hence at most \(M\). Every other simple connecting path in the old graph can be reached from this one by replacing one subpath at a time along a simple cycle. Indeed, follow the desired path up to the first divergence from the current one and then to its next meeting with the current path. The replacement extends the common initial part, keeps the path simple and changes its length by at most \(M-2\). The forbidden gap cannot be crossed. This proves the assertion inductively.

For a finite alphabet \(S\) of allowed lengths at most \(M\), we use several tests for the density bound
\[
 e(J)\le (1+1/t)\bigl(v(J)-1\bigr) \tag{4}
\]
on every nonempty graph \(J\) whose cycle lengths lie in \(S\). Whenever this holds, replace each support graph by a spanning tree. At least \(t/(t+1)\) of the edges remain in each class and all selected cycles are destroyed. Edges in no class can be kept.

## 2. A necessary endpoint configuration

Take a counterexample to (4) with the fewest vertices. It is connected, and a cut vertex would split it into smaller graphs for which the bounds add. Its minimum degree is at least two by vertex deletion. It cannot have a path of \(t\) degree-two vertices, since deleting these vertices costs at most \(t+1\) edges. Suppress every chain of degree-two vertices and give each resulting edge its length as weight, from 1 to \(t\). The result is a simple graph of minimum degree at least three. Loops and parallel edges would violate the girth condition. The hypotheses also exclude a component which is a cycle. Every cycle in the suppressed graph has weight in \(S\).

Take an oriented path \(P\) with the largest possible number of vertices in this suppressed graph. All neighbours of the first vertex \(x\) lie on \(P\), so there are at least two chords from \(x\) to later vertices. Each chord and the initial path segment to its other end determine a fundamental cycle. The weights of these cycles strictly increase along the path. Indeed, for two such chords in order, of weights \(u,y\), write \(A,B\) for the corresponding cycle weights. The two chords and the path between their ends give a cycle of weight \(B-A+2u\ge g>2u\).

Among all such oriented paths, minimise the weight \(A\) of the first fundamental cycle. Let its chord run from \(x\) to \(a\) with weight \(u\). Let \(x'\) be the predecessor of \(a\) on the path, with edge weight \(v\) to \(a\). Let the second chord run from \(x\) to \(b\) with weight \(y\) and fundamental weight \(B\).

Rotate the path about \(a\), starting at \(x'\), following the reversed initial segment to \(x\), then using the chord to \(a\) and continuing to the old final vertex. This still has the maximum number of vertices. The old edge \(x'a\) is now a chord with fundamental weight \(A\). It must be the first chord, by minimality and strict increase. The new second chord from \(x'\) goes to some \(c\) beyond \(a\), with weight \(z\) and fundamental weight \(C\). In particular
\[
 B,C>A,\qquad A,B,C,B-A+2u,C-A+2v\in S .
\]
The distances from \(a\) to \(b,c\) along the old path are \(R=B-A+u-y\) and \(R'=C-A+v-z\). The chords to \(b,c\), the subpath between them, and \(x'a,ax\) give
\[
 \Delta=u+v+y+z+|R-R'|\in S. \tag{5}
\]
This is a simple cycle also when \(b=c\). If \(R\ge R'\), then \(g\le\Delta=2u+2z+B-C\), giving \(B\ge C+g-4t\ge 3g-6t\). Otherwise the same bound holds for \(C\). The function *endpoint_test* rules out a density counterexample when this size bound or the full set of necessary equations is impossible.

Three useful consequences follow.

* A singleton alphabet suffices for (4) when \(g>2t\), since \(B>A\).
* At most two lengths suffice for (4) when \(g>4t\). In that case \(B=C\) and (5) is at most \(4t\).
* **Every graph of minimum degree at least three and girth at least five has at least four distinct cycle lengths.** Apply the endpoint argument directly to that graph with unit edge weights. If there are at most three lengths, \(B\ne C\) by (5), and we can suppose \(A<B<C\) by interchanging the two orientations. The rotated path attains the same minimum \(A\), and rotating back at the same pivot exchanges \(B\) and \(C\). Then \(B-A+2=A\), and \(C-A+2=B\). This forces \(B=2A-2,\ C=3A-4\), and \(\Delta=A+2\) strictly between \(A\) and \(B\). The contradiction uses only minimum degree and the girth bound.

## 3. Testing more of the longest path

Here we use a **new choice** of oriented path in the suppressed graph, again of maximum vertex count, this time with minimum total weight among paths of that vertex count. Let its weight be \(W\). Put \(h=\lfloor(g-1)/(2t)\rfloor\) and \(M=\max S\).

Repeatedly rotate at a chord from the current first vertex, avoiding the chord that would undo the preceding rotation. Always such a choice exists. In the first step choose the earliest chord. The sequence of endpoints and pivots
\[
 x_0,a_0,x_1,a_1,\ldots,a_{h-1},x_h
\]
is a non-backtracking walk. It is simple, since any repetition would give a cycle of weight at most \(2ht<g\). In the first \(h\) rotations each removed predecessor edge is an edge of the original path. An edge introduced by a previous rotation has both ends already visited. Each chosen chord is outside the original path. Indeed, at \(x_i\) for \(i>0\), its original path edges consist of the first edge of the current path and the forbidden reverse chord. The other end of the original path stays fixed.

Give each original path vertex its weighted distance from \(x_0\) as coordinate. All visited vertices have coordinate less than \(M\). To see this inductively, the suffix beyond the furthest pivot is unchanged. For a pivot further along that suffix, its current path distance is its original coordinate plus the change in total path weight, which is nonnegative by the choice of \(W\). Its fundamental cycle has weight at most \(M\). Its predecessor is also in the covered prefix. The same coordinate bound applies to the pivot of one further available chord at \(x_h\), without making a simplicity claim for the extra rotation.

Order \(x_0,\ldots,x_h\) by increasing coordinate. Two consecutive entries \(x_i,x_j\) have coordinate distance at least \(g-2t|i-j|\). The intervening walk segment is a simple path containing a non-original chord. Together with the original path interval it contains a cycle. The sum of \(|i-j|\) along any such ordering is at most \(h(h+1)/2\). Indeed, across the cut separating indices below \(r\) from the others, the sequence starts on the lower side and crosses at most \(\min(2r-1,2(h-r+1))\) times. Sum this over \(1\le r\le h\). It follows that
\[
 M\ge h\bigl(g-t(h+1)\bigr)+1. \tag{6}
\]

The exact bounded search in *rotation.hpp* tests further necessary conditions. It is useful when (6) alone is insufficient.

1. Represent the original path by unit coordinates \(0,\ldots,M\). If \(W>M\), the suffix outside these coordinates is never needed. If \(W<M\), pad by a dummy tail. In the latter case the dummy tail cannot belong to any simple path between actual chord endpoints in the recorded graph. The algorithm may admit extra choices on this tail.
2. The current ordered path is a list of positions, with dummy symbols in the interiors of inserted chords. For each fundamental weight \(l\in S\) and chord weight \(u\le t\), its pivot is at current distance \(l-u\). It must be an original coordinate and must differ from the forbidden reverse pivot. Enumerate simple paths to it through the original interval and all previously recorded chords. Each path weight plus \(u\) must be in \(S\). The table of legal weights for this check belongs to the current recursion frame.
3. For each of the first \(h\) rotations take a predecessor edge of weight \(v\in[1,t]\). Its ends are new in the displayed walk, the interval consists of original positions, and the coordinate difference is \(v\). Reverse the segment up to the predecessor, insert the new chord, and keep the suffix from the pivot. The list cannot drop below its initial length because the actual path weight cannot drop below \(W\).
4. In the first rotation also record a second chord from \(x_0\). Enumerate its fundamental weight \(B>l\) with \(B-l+2u\in S\), its weight \(y\in[1,t]\) and its coordinate \(B-y\). This additional chord is called *spare* in the code. No rotation in the simple walk can use it, as \(x_0\) would recur. It can participate in the simple paths tested in step 2.
5. At \(x_h\) only the existence of another chord is tested. This chord could itself be the spare chord when \(x_h\) is its second endpoint, in which case the search immediately retains this possibility. Otherwise the extra chord is distinct from the original path edges, the forbidden chord and all previously recorded chords.

Every genuine configuration survives at least one branch. Hitting the search cap also retains a possibility, so only a completely excluded search can certify (4).

## 4. A bridge check for the supporting alphabets

The finite list in *support.txt* supplies additional instances of (4). Each row is proved from scratch by *support.py*. It uses Section 2, starting with the path that minimises the first fundamental weight. The position of \(a\) is \(p=A-u\). The five distinguished positions of \(x,x',a,b,c\) are
\[
  0,\ p-v,\ p,\ p+R,\ p+R'.
\]
Let \(Q\) be the union of the original path through the furthest of these positions and the three chords \(xa,xb,x'c\), now expanded according to their weights. The interiors of the three chords and of \(x'a\) have graph degree two. All integer positions on the original path interval, except those strictly between \(p-v\) and \(p\), are initially available as possible branching vertices. The code checks every cycle in \(Q\) by adding the chords one at a time.

An internal path position other than the distinguished ones can be a branching vertex only if it has an edge outside \(Q\). That edge leads to a bridge of \(Q\), either a single chord or a component of the graph outside \(Q\) together with its incident edges to \(Q\). By 2-connectivity the bridge has at least two distinct terminals in \(Q\), necessarily among the actual branching positions. For a pair \(i,j\) of candidate terminals enumerate all possible lengths \(q>0\) of an external \(i,j\)-path. Every simple \(i,j\)-path of weight \(D\) in \(Q\) must satisfy \(D+q\in S\). It suffices to try \(q\) obtained from the largest such \(D\) and the letters of \(S\).

A bridge with three or more terminals contains a tripod joining any chosen three, with three positive arm lengths. Its three pairwise route lengths thus have even sum and satisfy the strict triangle inequalities. These are tested on the allowed lengths just computed.

For a bridge with precisely two terminals, the weight \(q\) of its longest terminal path satisfies
\[
  q\le t\qquad\text{or}\qquad q\ge g+\lceil g/2\rceil-2t. \tag{7}
\]
Here is a proof. Write \(b_0=\lceil g/2\rceil\) and suppose \(q<g+b_0-2t\). Induct on \(q\). On a longest terminal path each internal branch position has an incident detour, either a chord or a subbridge of the path. Such a subbridge attaches at two or more positions, since a single attachment would give a cut vertex. Any two attachments have distance at least \(b_0\) along the path. Indeed a detour between them is no longer than the interval it replaces, by maximality, and together they form a cycle.

If there are at least three attachments, each lies either at position at most \(q-2b_0\), in \([b_0,q-b_0]\), or at position at least \(2b_0\). With two attachments, one of them internal, the maximum detour length is smaller than \(q\). Induction gives length at most \(t\), so their distance is at least \(g-t\). This also holds for a single chord. The induction applies because all neighbours of the interior of this two-terminal subbridge lie within it or at its two terminal positions. Therefore every internal branch position lies in
\[
 [0,q-(g-t)]\ \cup\ [b_0,q-b_0]\ \cup\ [g-t,q].
\]
If \(q<g-t\) there is no internal branching and \(q\le t\). Otherwise the distance from \(q-(g-t)\) to \(b_0\) exceeds \(t\), forcing \(t\) consecutive degree-two vertices. This proves (7), including the base case.

Repeatedly remove any nondistinguished position without a possible partner by these tests. No actual branching position can be removed. Consecutive remaining positions cannot be more than \(t\) apart. Finally if \(M<B+g-2t\) there is no third chord at \(x\) by strict growth of fundamental weights. For a degree-three vertex of the suppressed graph with incident weights summing to \(w\), removing that vertex and the interiors of its incident chains removes \(w-2\) vertices and \(w\) edges. Minimality of a counterexample to (4) forces \(w>(1+1/t)(w-2)\), or \(w\le 2t+1\). Use the nearest possible next position to lower bound the third weight. The corresponding test at \(x'\) uses \(C\) and the nearest position to its left.

## 5. A filter before applying separation

The density tests need a gap. We can sometimes prove that a suitable gap would exist in a minimal obstruction to the edge deletion itself.

Suppose a graph fails the desired deletion bound and let \(J\) be an edge-minimal failing subgraph. Every edge is on a selected cycle. On any simple cycle \(C\), every run of \(t\) consecutive vertices contains a vertex where a selected cycle uses one of the two incident \(C\)-edges and an edge outside \(C\). Call this a switch. Indeed, if the \(t\) internal vertices of a segment of \(t+1\) edges have no switch, any selected cycle meeting the segment contains the entire segment. Delete one edge to hit all such cycles. In the graph with all \(t+1\) edges removed use minimality for the rest. The total cost is at most \(1+(e(J)-t-1)/(t+1)\), a contradiction.

At a switch follow the selected cycle outside \(C\) until its next meeting with \(C\). This gives an ear of length \(p\le K-1\) joining distinct positions at circular distance \(d\le L/2\), where \(L=|C|\). Thus
\[
 x=p+d,\quad y=p+L-d
\]
are cycle lengths. The file *crossing.hpp* tests a candidate length \(L\) only if all such lengths must be known, namely \(L+K-1<a\) for the lower bound \(a\) on the unknown tail. It enumerates ear parameters from pairs \(x,y\), excluding \(p=d=1\). Let \(p_0\) be the least raw candidate ear length. If \(p+d>K\), the rest of the selected cycle cannot follow just the circle. It must include another ear and at least one circle edge, so \(p+p_0<K\). Also \(L\) cannot be the shortest cycle in \(J\) in this case. If it were, the return path has length at least \(d\), since any shorter route between the two positions, together with the short circle arc, would contain a cycle of length less than \(L\).

Take a switch ear with minimum \(d\) and put its ends at \(0,d\). If \(d\le t\), retain this possibility. Otherwise every \(t\) consecutive positions strictly inside the arc must contain a switch \(r\). Its ear of length \(q\) joins \(r\) to a position \(y=r+e\) or \(y=L+r-e\) with \(d\le e\le L/2\). These satisfy \(0<r<d<y<L\).

* If the two ears are internally disjoint, the interlacing gives two cycles of lengths \(p+q+r+y-d\) and \(p+q+L-r-y+d\). Both must be allowed.
* If the ears meet internally, follow the second ear from \(r\) up to its first meeting with the first ear. This takes at most \(q-1\) steps. The two routes from \(r\) through this meeting to \(0,d\) have lengths \(s_1,s_2\ge2\) with \(s_1+s_2\le p+2q-2\). For separation \(j=r\) or \(d-r\), each corresponding route length \(s\) must satisfy \(j+s,\ L-j+s\in S(J)\) and \(j+s>K\). Otherwise the route and the arc of length \(j\) would give a selected cycle switching at a smaller distance than \(d\).

For each separation \(j\) the program computes a lower bound on such \(s\) in *contact*. It enumerates known pairs, a known smaller length with the larger length at least \(a\), and the possibility that both are at least \(a\). All lengths at least \(a\) are allowed. The initial cap \(2K+1\) only decreases the lower bound. If a run of \(t\) positions has neither possibility for any second ear, the chosen first ear is impossible.

A length \(L\) is removed only if every possible minimum-distance ear is excluded. Iterating this deletion never removes a length of \(J\). Consequently one may use the separated-class and density tests on the remaining alphabet of \(J\). If it has no selected length left, that also contradicts minimal failure. The original graph need not have the reduced alphabet.
