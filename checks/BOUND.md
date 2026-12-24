# Weighted tree bound

All graphs in this argument are finite and simple. For a graph \(F\), let \(S(F)\) denote its set of distinct cycle lengths. In an application we may use an alphabet \(S\) containing \(S(F)\). A missing letter in \(S\) rules out that length in \(F\). A letter present in \(S\) need not occur.

## 1. The inequality

Let \(D\) be a positive integer. Suppose \(F\) is nonempty, has minimum degree at least two, has a vertex of degree at least three, and has no path consisting of \(D\) consecutive degree-two vertices. We only need graphs of girth at least five. Write
\[
  k_l=\#\{q\in S:q<2l,\ q\text{ even}\},\qquad
  B_D(\lambda)=1+\frac{1}{1+2\sum_{j=1}^{D-1}\lambda^{-j}}-\lambda.
\]
For \(\lambda>1\) our obstruction is
\[
  B_D(\lambda)<
  \sum_{l\in S}\frac{c_l 2^{k_l}}{1+\lambda+\cdots+\lambda^{m_l-1}}. \tag{1}
\]
For each length independently one can use \(c_l=1,\ m_l=\lfloor(l-1)/2\rfloor\). For even \(l\) one may instead take \(m_l=l/2,\ c_l=3/2\). The latter coefficient drops to 1 when \(k_l=1\), or under the further sufficient conditions in Section 4.

The tree construction and the counting by common-prefix distances build on the binary-tree method of [Gyárfás, Prömel, Szemerédi and Voigt (1985)](https://www.renyi.hu/~gyarfas/Cikkek/21_GyarfasPromelSzemerediVoigt_OnTheSumOfTheReciprocalsOfCycleLengthInSparseGraphs.pdf).

## 2. Child slots and the ordinary bound

Start a rooted tree at a vertex of degree at least three. Process discovered vertices by nondecreasing depth. Allow two child slots at vertices of graph degree at least three and one at vertices of degree two. Fill as many of these slots as possible with distinct undiscovered neighbours, which become children. For each unfilled slot at \(x\) choose a distinct incident edge \(xy\) to an already discovered vertex, excluding the parent edge and the tree edges to its children. Degree gives enough choices. Call the slot a *mark* of type \(l\) when the tree distance from \(x\) to \(y\) is \(l-1\). This gives a cycle in \(F\). The target depth satisfies \(d(y)\le d(x)+1\). The tree need not span the graph.

For every tree vertex \(v\), count marks of a fixed type \(l\) with source \(x\) in its subtree, including \(v\), and \(d(x)-d(v)\le m_l-1\). For the ordinary bound the target is outside the subtree, since otherwise the distance is at most \(2m_l-1<l-1\). Thus every marked path goes through the parent edge at \(v\), and each counted edge occurs only once.

Here is the counting principle used throughout. Suppose a family of distinct marked edges all have tree paths going through a common cut edge. Describe one endpoint on each side by the path from the cut to that endpoint. For two marks let \(s\) be the number of common tree edges in their tree paths. The two fundamental cycles give a simple cycle of length \(2l-2s\). The source-to-source and target-to-target paths are disjoint, and the two marked edges join them. One side may have length zero. Thus
\[
  s\in \mathcal D_l=\{l-q/2:q\in S,\ q<2l,\ q\text{ even}\}.
\]
Suppose the first endpoints can be represented as distinct terminal leaves of a binary tree, with the length of the common prefix for any two leaves equal to that of their actual endpoint paths. Here each missing slot is a new terminal leaf, simply appending its unused child direction to the path to its source.

Follow any root-to-leaf path in the representation after discarding all branches with no marks. At each split take the smallest common-prefix length among second endpoints of pairs in the current group. It is attained by a pair separated by this split. Indeed, if every cross pair agreed through one more step, all second endpoints would agree through that step, including when some of them coincide. This minimum cannot decrease when passing to a subgroup. The common-prefix length for the first endpoints strictly increases from one split to the next. Their sum, with the cut edge counted once, therefore gives distinct elements of \(\mathcal D_l\). There are at most \(k_l\) splits along each path, hence at most \(2^{k_l}\) leaves. If all pairs share at least \(b\) tree edges, this improves to
\[
  2^{\#\{s\in\mathcal D_l:s\ge b\}}. \tag{2}
\]
These bounds apply to any subfamily.

## 3. The extra layer for even lengths

Take \(l=2m,\ m_l=m\). A mark with its target in the subtree of \(v\) must start at relative depth \(m-1\), end at relative depth \(m\), and go through both child edges of \(v\) on its tree path. Call it a crossing mark. In the absence of a crossing mark the preceding argument still applies. If a crossing mark exists, \(v\) has both children and no unused slot. Every counted nontree edge occurs only once, since crossing marks are counted at their shallower ends and the remaining marks have their targets outside the subtree.

There are now up to three branches at \(v\), the left and right branches \(L,R\) and the parent branch \(P\). Each mark joins two different branches. For each one of the three branch edges, the family crossing its cut has size at most \(2^{k_l}\). For the parent edge the ordinary argument applies. For the left edge represent the endpoints on the left side. These are source slots as above, or actual targets at relative depth \(m\). The slots and distinct targets are prefix-free. If several marks share one such target, continue the binary representation there with the tree of their opposite endpoints, which are distinct right-side sources at depth \(m-1\). At the additional splits the first-endpoint prefix stays fixed at length \(m\) from \(v\) and the opposite prefix strictly increases. The first of these splits has a strictly greater first-endpoint prefix than any preceding split, and the opposite minimum still cannot decrease. Hence the same bound, including (2), remains valid. The right edge is identical.

Adding the three cut bounds counts each mark twice, giving \(3\cdot 2^{k_l}/2\). If at most two of the three branch pairs occur, all marks cross one common cut, giving \(2^{k_l}\). In particular when \(k_l=1\), the only possible common length in \(\mathcal D_l\) is \(m\). A crossing mark and a mark joining \(L\) or \(R\) to \(P\) would share at least one and at most \(m-1\) tree edges. They cannot coexist, proving the improvement in that case.

## 4. Refining the three-branch count

Write \(M=2^{k_l}\). We now assume all three families \(PL,LR,RP\) are present. Let \(x<y\) be the two smallest elements of \(\mathcal D_l\), and \(w\) the third if present. The following tests each suffice to bound the number of marks by \(M\).

1. \(y<2x\).
2. \(T=3l-6x\) is absent from \(S\), and at least one of the following holds.
   * \(y\ge m\).
   * \(y>2x\).
   * \(w\) exists and \(w<2y\).
   * \(3l-8x\) is absent from \(S\).
3. \(y=2x+1\) and \(3l-4x-2y\) is absent from \(S\).
4. \(y=2x\), \(3l-4x-2y\notin S\), and either \(w\) exists with \(w<2y\), or \(3l-2x-4y\notin S\).

For each branch take the minimum common-prefix length, measured from \(v\), between endpoints from the two incident families. This minimum belongs to \(\mathcal D_l\), by the two-mark cycle calculation. All endpoints in that branch have this common prefix, including within a single family, by comparison with an endpoint of the other family. Consequently any pair in a given family shares at least \(2x\) tree edges. By (2) each family has size at most \(M/2\), or \(M/4\) if \(y<2x\). If the minimum at any branch is at least \(y\), each of the two incident families is bounded by \(M/4\) since \(x+y>y\). This also suffices.

It remains to consider the case where every branch minimum is \(x\). In particular \(x<m\) by either child branch. Give every endpoint its binary direction just after this common prefix. A source at relative depth \(x\) uses the symbol of its missing slot. It cannot share that symbol with a different mark there. Targets have relative distance at least \(m\) from \(v\). In \(P\) the rooted tree away from \(v\) also has at most two children at each vertex. Thus, for two endpoints at a branch, different symbols mean common length exactly \(x\), equal symbols mean common length at least \(x+1\). When the marks are from different incident families the equal-symbol length is at least \(y\).

For a triple of marks, one per family, let \(s_P,s_L,s_R\) be the three common-prefix lengths. Taking the three nontree edges and the three paths between endpoints in the respective branches gives a simple cycle
\[
  3l-2(s_P+s_L+s_R). \tag{3}
\]
The three paths are disjoint and avoid \(v\). Zero-length paths are allowed. If \(y\ge m\), the child-branch common lengths in a triple must equal \(x\). Choosing a pair in \(P\) that attains the minimum forces \(T\), proving the first subcase of test 2.

For clarity the remaining elementary count is carried out in *patterns.py*. The program checks all \(15^3\) choices of nonempty supports of the three families in the four ordered pairs of symbols, called cells. Its count uses eighths of \(M\). A bound of one eighth is used on a nonempty set only when \(\mathcal D_l\) has at least three elements. In the first rule using \(w\) this is explicit. In each rule forcing a common length greater than \(y\), a third element must exist or the cell pattern is impossible. In that case even a positive upper bound for the cell is harmless. Here are all the rules of the check.

* At each branch both symbols occur in the union of the incident families. When \(y>2x\), a family cannot have two cells differing at both ends, since the corresponding common length would be \(2x\notin\mathcal D_l\).
* If \(T\) is absent, discard any support with a triple of cells having different symbols at all three branches, by (3).
* Any subset of a family has bound four eighths. If all its cells use a single symbol at a branch and this symbol is also used by the other family there, its marks have a common prefix of length at least \(y\) at that end. This follows by fixing one mark of the other family. The bound is then two eighths, by (2). If this happens at both ends and \(w<2y\), the bound is one eighth.
* When \(y\le 2x+1\), any single cell has bound two eighths, since \(2x+2>y\).
* When \(3l-4x-2y\) is absent, take any triple of cells having equal symbols at just one branch. The two incident cells there each have bound one eighth. Indeed, fixing any mark in the opposite cell, the common length must exceed \(y\) by (3). It is therefore at least \(w\). This gives the bound by (2) since \(x+w>w\). This argument applies also to the union of cells constrained by the same opposite cell. If \(w\) does not exist such a triple is impossible.
* When \(3l-2x-4y\) is also absent, consider a triple of cells with equal symbols at just two branches. Call the family incident to both branches the middle family. Fix one mark in its cell. At one of these two branches, all marks of the corresponding outer cell must have common length greater than \(y\) with the fixed mark. Otherwise choose a mark giving common length \(y\) at each branch independently. This gives the forbidden cycle by (3). Thus at least one of the two outer cells has bound one eighth. The program tries both possibilities and uses the worse bound, doing this for every such triple.
* For every subset use also the sum of the bounds on any two complementary parts of that subset.

For test 2 with \(y>2x\) only the first two rules and the basic subset bounds are needed. In the remaining subcases of test 2 we have \(y=2x\), so \(3l-4x-2y=3l-8x\). Tests 3 and 4 use the last rules without requiring that \(T\) be absent. For each test the sum over the three families is at most eight eighths.

## 5. Summation

Give each tree vertex weight \(\lambda^{-d(x)}\) and denote the total weight by \(W\). Every mark of type \(l\) is at depth at least \(m_l-1\), by the bound on target depth. Consequently its own weight is multiplied by \(1+\lambda+\cdots+\lambda^{m_l-1}\) when summing the local counts over ancestors with those weights. If \(V\) is the weight of the vertices of graph degree at least three, then
\[
 W\le V\left(1+2\sum_{j=1}^{D-1}\lambda^{-j}\right).
\]
Indeed, below a branching-capable vertex each child initiates at most one chain of degree-two vertices before the next branching-capable vertex. The total weighted number of missing slots is \(W+V-\lambda(W-1)\), because each existing child contributes its parent's weight. Dividing by \(W\) and dropping the strictly positive term \(\lambda/W\) proves (1).

## 6. Iterating the three-branch count

For the three nonempty families the argument of Section 4 works starting at any level \(x\in\mathcal D_l\), provided all endpoints in each branch already have a common prefix of length at least \(x\). Restrict \(\mathcal D_l\) to its elements at least \(x\), and define \(M\) anew as 2 to the power of the size of this restricted set. All uses of (2) concern deeper prefixes, so the same proof applies. When \(x\ge m\) the hypothesis itself is impossible by a child branch. When \(x<m\) the restricted set still contains \(m\), so its second element \(y\) exists.

This gives an additional recursive test when \(T\) is absent and \(y=2x\). For any triple of cells using the same symbol at each branch, the endpoints of those three cells at each branch have a common prefix of length at least \(y\). Indeed, compare endpoints from the two incident cells and use the minimum possible value strictly above \(x\). If the count starting at \(y\) succeeds, the sum of the three cell sizes is therefore at most \(M/2\). The check with *matching=True* in *patterns.py* verifies that this suffices. For each support it tries all choices of disjoint equal-symbol triples, using four eighths per triple and the previous subset bounds on the remaining cells. This induction terminates because each recursive test removes one value of the restricted set.
