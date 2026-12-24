# Why the arithmetic covers unbounded orders

Write \(S\) for the actual spectrum of the initial graph of minimum degree at least three, and assume \(\sum_{l\in S}1/l\le 2501/10000\). The checks exclude all possibilities of girth at least five and, after replacing the four-cycle classes, the high-girth graph obtained in the four-cycle argument. They enumerate possible initial segments of the spectrum. There is no cutoff on the order of the graph or the number of lengths in its spectrum.

## 1. Pruning after deletion

If a graph on \(n>2(D+1)\) vertices has at least \((1+1/D)(n-2)\) edges and no cycle shorter than \(h>3D+2\), it has a nonempty subgraph as in [the weighted tree bound](BOUND.md). Delete vertices of degree zero or one and paths of \(D\) consecutive degree-two vertices. At most \(D+1\) edges are lost in a path deletion, so the edge inequality persists. At the start the edge count forces a cycle, so there are at least \(h\) vertices. Every deletion now leaves more than \(2(D+1)\) vertices, forcing a cycle and at least \(h\) vertices again. The procedure stops with minimum degree at least two, no \(D\)-vertex degree-two path and some vertex of degree at least three.

In the initial graph the edge count is at least \(2(n-2)\). A deletion with parameter \(t\) from [the deletion tests](REMOVAL.md) retains a fraction at least \(t/(t+1)\) of the edges. Successive deletions multiply these fractions. The graph retains its original vertex set up to the pruning step.

## 2. A prefix and an unrestricted tail

The input to a score test consists of a known increasing prefix \(P\), a lower bound \(a>\max P\) for all remaining lengths, and an upper bound \(b\) for the remaining sum of reciprocals. Missing known lengths following deletion can still be counted in the score. The budget charged in the original graph remains valid, because all letters of its original prefix were actually present there.

For a known length \(l\), count the known even letters below \(2l\). Bound the additional number by fitting the largest eligible even lengths below \(2l\) into the remaining budget, taking them from largest to smallest. Their reciprocals have the least possible total cost.

For each possible unknown length \(l\) in the finite part of the test consider its rank \(i\) in the unknown tail, starting at rank 1. A feasible tail pays for \(l\) and its \(i-1\) distinct predecessors, then for any additional even letters strictly between \(l\) and \(2l\). Once these have been bounded, so has \(k_l\), after adding the even prefix. Take the largest allowed term in the tree score for each rank, then sum those maxima. It is harmless for these maxima to be attained by different hypothetical spectra.

To cover every remaining length \(l\ge L_0\) in the infinite part, let \(k\) be the number of unknown even lengths below \(2l\). Then
\[
 2b\ge\sum_{j=l-k}^{l-1}\frac1j\ge\log\frac l{l-k}.
\]
Thus \(k\le cl\), where \(c\) can be any upper bound on \(1-e^{-2b}\). For \(0\le b\le 2501/10000\) both \(2b\) and \(2b-2b^2+4b^3/3\) are valid, by Taylor's inequality. The latter is increasing on this interval and at \(2501/10000\) is less than \(2/5\).

Let \(E\) be the number of retained known even letters. Choose \(r<1\) with \(r^2\lambda\ge2^{2c}\). Since \(m_l\ge l/2-1\), the entire infinite part of the right side of (1) is bounded by
\[
 2^E c_* \lambda^2\,\frac{r^{L_0}}{1-r}, \tag{8}
\]
where \(c_*=1\) for the ordinary bound and \(c_*=3/2\) if the improved depth is used for every even length. The code rounds \(c\) upward to a multiple of \(1/1000\) and verifies the condition on \(r\) using only integer powers. Failing to obtain \(r<1\) gives no certificate at this rate.

## 3. Girth four, five, six, or at least 68

The script *small_large.py* uses the ordinary bound, with just the extension to \(m_6=3\) when the only even length below 12 is 6. Costs of unknown letters are rounded down in units of \(10^{-12}\), the available integer budget being \(\lfloor10^{12}b\rfloor\). For each rank the code enumerates how many predecessors are even and how many odd, and uses the cheapest available predecessors of each parity. Each summand is rounded upward in units of \(10^{-12}\). The gap \(B_D(\lambda)\) and (8) are rational. Each successful test certifies a score strictly below the gap.

Write \(\epsilon=1/10000\) and use the exact budget \(1/4+\epsilon\) before paying for known lengths. The file *cutoffs.py* checks the breakpoints below by exact fractions. The proof uses each bound only after the indicated deletions.

* After replacing the classes of 4-cycles, use \(D=4\), girth at least 10000 and budget \(\epsilon\). The original order is at least 10000 by the two-chord argument.
* For girth at least 68 in the original graph apply (1) with \(D=1,\ \lambda=194/100\) and no known letters.
* For girth 5 the next length is at least 20. Test the single prefix \((5)\) with this lower cutoff, including equality.
* For girth 6 the second length \(l\) is at least 12. It exists by the endpoint argument in the deletion tests. If \(l=12\), the budget for all remaining lengths is at most \(\epsilon\). At least one such length exists by the four-length bound, hence \(n\ge10000\). Remove the 6-cycles and then the 12-cycles by the separated singleton test with \(t=2,5\) successively. The gaps hold because \(12>10\) and \(10000>22\). At least \(2(2/3)(5/6)(n-2)=(10/9)(n-2)\) edges remain. Apply the estimate for \(D=9\), girth at least 10000, budget \(\epsilon\).
* If \(l\ge27\), test the single prefix \((6)\) directly. For \(13\le l\le26\) test \((6,l)\) except for the following cases.
* For \(l=20,22,26\) split according to the third length \(q\), trying all possibilities below 64 and the remaining range together. Seven pairs are treated below.
* For \(l=14,16\), remove the 6-cycles using the separated singleton bound with \(t=2\). Remove the \(l\)-cycles using \(t=l/2-1\). The remaining girth is at least 84 or 48, respectively, since the budgets left are \(1/84+\epsilon\) and \(1/48+\epsilon\). These cutoffs justify the two gaps. The remaining edge bound gives \(D=7\) or 6 respectively. For the latter split according to whether the next length is below 101, using \(\lambda=104/100\) when it is 48.
* For \((l,q)\) equal to \((20,30),(20,32),(20,34),(20,36),(20,38),(22,28),(22,30)\), remove the 6-cycles as before, then remove the cycles in \(\{l,q\}\) together using \(t=4\). Indeed \(l>4t\). The harmonic budget is at most \(1/30-1/38+\epsilon=2/285+\epsilon\), so any further length is at least 141. This justifies the gap after \(q\). At least \(2(2/3)(4/5)(n-2)=(16/15)(n-2)\) edges remain, giving \(D=15\).

For the order checks in these deletions, Appendix B.2 gives at least four distinct cycle lengths in the original graph. When \(l=14\) or 16 there is a third length, so \(n\ge84\) or \(n\ge48\), respectively. For the seven pairs there is a fourth length, so \(n\ge141\). These bounds imply \(n>2(D+1)\) in each case.

## 4. Girth 7 through 67

Start the branch for girth \(g\) with prefix \((g)\). The original graph has at least \(1+3+6+12=22\) vertices by growing to depth three from one vertex. This meets the order condition in all the following tests.

* Test (1) directly with \(D=1\).
* Try deleting a prefix using \(t=3\) or 2, leaving respectively \(D=2\) or 3. Require the remaining girth to exceed \(3D+2\).
* For some small starting girths also try two successive deletions using \(t=3\) and 4. Their product of retention fractions is \(3/5\), giving \(D=5\). Require girth greater than 8 before the second deletion and greater than 17 afterwards.

Within a deletion the selected letters are exactly those through its cutoff which might still occur. The function *eraseOK* uses [the deletion tests](REMOVAL.md). For an entry of *support.txt* with parameter at least the requested \(t\), its alphabet may contain extra letters provided it covers the selected lengths, all letters up to its maximum are allowed by the entry, and the required gap holds. The function also tries larger cutoff alphabets with a gap, and repeats these tests on lengths left by the switch filter. The score is evaluated on the surviving prefix after the selected lengths only have been deleted. Lengths discarded inside the switch filter are never assumed to disappear from the original graph.

The test can skip any proposed certificate to save work. If it has no successful certificate, it splits into more cases.

### Integer costs and the exhaustive split

In *verify.cpp* let \(Q=10^{14}\), \(w_l=\lfloor Q/l\rfloor\), and \(B=Q/4+Q/10000-\sum_{l\in P}w_l\). The real remaining budget is at most \(B/Q\). An unknown length \(q\) must satisfy \(w_q\le B\), so \(q>\lfloor Q/(B+1)\rfloor\). Taking the maximum with one more than the last letter gives the initial lower bound \(a\). The code may cap this lower bound, which only admits more cases.

If a prefix with this arbitrary tail passes, stop that branch. Otherwise try every possible first unknown letter \(q\) from \(a\) to \(380\) as an actual additional letter, subtracting its integer cost. Before adding \(q\), the code may instead certify the entire remaining tail starting at \(q\) and stop. If all these choices have been exhausted, the last check must cover all unknown letters at least \(\max(381,a)\), including the possibility of no further letter. Failure at this point stops the program with a nonzero exit code. This is a finite exhaustive recursion with no assumption that the largest cycle length is at most 380.

### Table construction

For each known \(l\), *Data.compute* bounds the additional even letters below \(2l\) with integer budget \(B\). For even \(l\) use the coefficient 1 when the upper bound on \(k_l\) is one, otherwise \(3/2\) unless the three-branch test applies. The latter test uses the known alphabet only when \(a\ge 2l\), and treats any proposed length at or above \(a\) as possible. After deleting a prefix the program uses only the one-even-letter refinement. The count of deleted even letters is subtracted from all relevant \(k_l\).

For unknown \(l\le380\), round the remaining budget upward to \(z/1000\), where \(z=\lfloor B/(Q/1000)\rfloor+1\). The table includes every possibility \(1\le z\le250\). The known first letter is at most 67, so \(B\le Q/4+Q/10000-\lfloor Q/67\rfloor\), well within the table. For rank \(i\), charge the \(i\) cheapest distinct lengths ending at \(l\), namely \(l-i+1,\ldots,l\). They may go below the lower bound \(a\), a relaxation. Allow all \(i-1\) predecessors to be even, count \(l\) if even, then buy the cheapest possible even successors strictly below \(2l\) with what remains. This gives the upper bound on \(k_l\) apart from the known even prefix. Scanning \(l\) downwards maintains the largest contribution per rank for all choices at least the current \(l\). The infinite part (8) starts at 381, even if a larger starting point would suffice. Multiply this whole tail estimate by \(2^E\).

The script *tables.py* produces the base coefficients using exact rational arithmetic. Normalise all scores by \(B_D(\lambda)>0\) and let \(U=2^{50}\). At the improved depth \(m_l=\lfloor l/2\rfloor\), a coefficient with the factor \(2^{k_l}\) still omitted is
\[
  U\,c_l \frac{\lambda-1}{(\lambda^{\lfloor l/2\rfloor}-1) B_D(\lambda)}.
\]
Use \(c_l=3/2\) for even \(l\) and 1 for odd \(l\). When the improved even coefficient 1 is proved, use the row for \(l+1\), which has the same depth. Each coefficient is stored as an upward-rounded integer mantissa divided by a power of two. After multiplication by \(2^{k_l}\) round upward again. A value at or above \(U\) may safely be replaced by \(U\), as a test is accepted only when the resulting total is strictly below \(U\).

The mantissa is smaller than \(2^{62}\). A right shift of 63 or more has positive rounded result 1. For shorter shifts addition of the rounding offset fits in an unsigned 64-bit integer. Left shifts are saturated before multiplication. The cost of any 96 lengths at most 380 is at least \(96\lfloor Q/380\rfloor>2501Q/10000\), exceeding even the initial budget. Thus the array bounds allowing 95 lengths suffice. The unsaturated sum of rank bounds, including the omitted part, is at most \(96U\). Integer prefix costs are at most \(760Q\) even using the crude bound \(w_l\le Q\). Both fit in 64 bits.
