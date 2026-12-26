# A second computation of the uniform gap for Erdős 65(ii)

[Paper, §2 and Appendices A–C](../paper.pdf) · [Verification guide](../VERIFICATION-GUIDE-jnef9s.md) · [EPAD review](https://erdosproblemaday.com/submission/jnef9s)

These programs test the arithmetic for $2n-4$ edges and reciprocal budget $2501/10000$, conditional on the mathematical reductions in the paper. They use a separate partition of possible cycle spectra and bounds for the whole unexamined tail. No graph order cutoff is imposed. The alternative proof in §3 is outside their scope.

**Provenance.** A separate OpenAI Codex agent working for the submitter implemented the middle-girth search and branch checks from the mathematical specifications. The agent knew the published total number of prefixes and control graphs. It did not consult the previous source code, support list, generated tables, or detailed prefix results. The coordinating Codex agent implemented the [other girths](OUTER.md) from §C.3 with a second optimization check, reviewed both implementations, and prepared this package. This is a replication within the submitting team. An external reviewer still needs to assess the common graph lemmas. The computations run outside Lean.

## Reproduction

From the repository root, run

```bash
bash second/run.sh
```

This requires Python 3.10+, Bash and a C++20 compiler supporting unsigned 128-bit integers and the trailing-zero builtin. The script uses only standard libraries, builds under a fresh `second/replay.*` directory and does not need network access. The files with expected results are for comparison only. The script does not read them. Require **exit status 0** and both `PASS outer cases=71` and `PASS 7..67` in the output.

| Part | Local result |
|---|---|
| Other girths, C.3 | [71 cases and 4,208 small checks](outer.txt) with two exact rank optimizers. The [note on these tests](OUTER.md) explains the finite cuts and infinite estimate. |
| Three branches, A.4 and A.6 | Seven rules with 3,375 supports each. |
| Cross-check on the middle-girth arithmetic | All 63 rate tables and 315 full sample tail values. |
| Girths 7 to 67, C.4 | [61 girths](all.txt), 2,576,295 visited prefixes, 552,207 subdivisions and 7,706,428 probes. Every branch closed. |

The initial local run of the middle search used Apple Clang 21 on arm64 with `-O3` and took 176 seconds. Table generation used Python 3.14.5. The original implementation visited 2,748,465 prefixes. Here the cutoff is 416, the budget grid has denominator 1,024 and a successful trial covers a suffix before recursive splitting. The two partitions need not have the same size.

### Diagnostic runs

```bash
python3 -I -B second/outer.py         # only girths 4, 5, 6, and 68 or more
bash second/run.sh --controls         # branch, arithmetic and graph controls
SANITIZE=1 bash second/run.sh 7 12    # short ASan and UBSan check
SANITIZE=1 bash second/run.sh 7 67    # all 61 starting girths under both tools
bash second/run.sh 22 22 1 67         # incomplete on purpose, expect exit 1
```

An explicit girth range runs the middle search only, along with its controls. The bounds are inclusive. The third argument caps the number of failed branches reported per girth. The fourth lowers the largest allowed split letter. A cap cannot turn an incomplete run into a pass. In the [negative test](failure.txt), the prefix $(22,23,24,32,38,40,42)$ and tail starting at 77 remain unresolved. The program returns 1. An open branch by itself gives no graph.

The [short sanitizer run](sanitizer-final.txt) covered girths 7 through 12 and 15,053 prefixes. A full local run with both sanitizers covered 7 through 67 in 19 minutes 21 seconds. The middle-search output from `controls passed` onward matched [all.txt](all.txt) byte for byte. Neither tool reported an error.

In the logs, `D=` counts successful probes in order $1,2,3,5$, including intermediate cutoff trials that may be superseded. These counts can sum to more than the number of prefixes.

## Why this enumeration covers the continuations

### Budget and branching — middle.cpp

Use $Q=10^{13}$ and charge each actual prefix letter $q$ only $\lfloor Q/q\rfloor$. The integer balance $B$ divided by $Q$ bounds all remaining reciprocal cost from above. Any affordable new letter is at least $\lfloor Q/(B+1)\rfloor+1$. Clip this threshold down to 417 and take the maximum with one more than the last letter to obtain $a$.

A trial at $s$ seeks to exclude **every** continuation with next letter at least $s$, including no continuation. The node is resolved in three steps.

1. Try $a$. On success, stop that branch.
2. Otherwise require a certificate from 417. If unavailable, record failure. A successful upper endpoint is retained across a binary search for a smaller one. Neither correctness nor coverage depends on monotonicity of the trial procedure.
3. For the resulting certified endpoint $h$, recurse once on each exact next letter in $[a,h)$, subtracting its charge. Every possible continuation either has one of those next letters or was already excluded by the successful trial at $h$.

The recursion is finite. No 105 letters at most 416 are affordable even at the initial budget, since $105\lfloor Q/416\rfloor>2501Q/10000$. The threshold 416 is for splitting only, with no bound on graph order or eventual largest cycle. This partition uses different constants, a different rate grid, adaptive split endpoints and direct on-demand density checks. Its node count has no reason to equal the submitted partition's count.

### The normalized score — rates.py, envelope.hpp

For rational $\lambda>1$ and $D$ use the positive gap

$$
 B_D=1+\frac{1}{1+2\sum_{j=1}^{D-1}\lambda^{-j}}-\lambda .
$$

Inequality (1) requires a sum strictly greater than 1 after normalization. Each contribution is

$$
 2^{k_l}\frac{c_l(\lambda-1)}{(\lambda^{m_l}-1) B_D},
 \qquad k_l=\#\{q<2l:q\ \mathrm{even},\ q\in S\}.
$$

The ordinary depth is $\lfloor(l-1)/2\rfloor$, coefficient 1. For even $l$ the alternative uses depth $l/2$, coefficient $3/2$, reduced to 1 under the sufficient conditions of Appendix A. The heavy row takes the smaller of the ordinary and always available alternative. The light row uses coefficient 1 at the deeper level.

For each known $l$, count the known evens below $2l$, then buy additional evens from $2l-2$ down to the trial cutoff, cheapest first. After deleting a prefix, subtract its even count exactly once. Every such deleted letter lies below $2l$ for the retained terms. An even letter with count bounded by 1 gets the light row. Further improvements use A.4 and A.6 only before any deletion and only when the cutoff is at least $2l$. Thus the cut distances $l-q/2$ are fully known. An absent-length test only accepts a number strictly below the cutoff and missing from the actual prefix. The recursive test advances to the next listed distance.

Round the remaining budget upwards to $b=z/1024$, $z\le256$ since the first letter is at most 67. The finite tail from the cutoff through 416 uses ranks. If the $i$-th unknown letter is $l$, undercharge the first $i$ letters by using $l-i+1,\ldots,l$. Treat all $i-1$ predecessors as even, count $l$ itself if even, then buy extra even letters strictly between $l$ and $2l$, cheapest first. Maximize the contribution separately for each rank. An event for $(l,i)$ is eligible at any cutoff at most $l-i+1$. The descending sweep adds each event exactly there. There are at most 104 ranks by the same budget check.

### Infinite tail by a 180-step recurrence

Let $k$ count unknown even lengths below $2l$. The harmonic integral of Appendix C.2 gives

$$
 k\le l(1-e^{-2b})\le l(2b-2b^2+4b^3/3).
$$

Round the last slope up to $w/180$. Use $\lfloor wl/180\rfloor$ in the exponent at every integer $l\ge417$, regardless of whether $l$ occurs. Under $l\mapsto l+180$ the parity is unchanged, the exponent increases by $w$, and each admissible depth increases by 90. Since

$$
 \lambda^{m+90}-1 \ge \lambda^{90}(\lambda^m-1),
$$

each of the heavy alternatives grows by a factor at most $2^w/\lambda^{90}$. Their minimum obeys the same bound. Sum the first block 417 through 596 and multiply by the upward-rounded geometric factor $(1-2^w/\lambda^{90})^{-1}$. If the ratio is not below 1 or the multiplier is too large, discard that rate. Multiply the combined finite and infinite unknown contributions by $2^E$ for the retained known even count $E$. Their lengths all precede the unknown tail.

### Arithmetic safeguards and cross-check — spot.cpp, spot.py

Python Fraction generates positive upward-rounded mantissas over powers of two. C++ rounds terms upward at scale $U=2^{60}$. Saturation at $U$ is safe because a trial requires the final sum **strictly below** $U$. The shift checks saturate before any risky left shift. Right shifts use $1+\lfloor(m-1)/2^s\rfloor$ or return 1 for $s\ge64$ and $0<m<2^{62}$. Two saturated numbers sum to at most $2^{61}$. The raw rank sum is at most $105U$ in unsigned 128-bit arithmetic. The geometric multiplier has 24 fractional bits and is below $2^{40}$, so its product is also within 128 bits. The largest cumulative price is bounded by $832Q$, within unsigned 64-bit arithmetic.

The separate Python cross-check uses an integer recurrence for geometric sums to verify every mantissa and multiplier. For 315 sample rows it also recomputes the full tail independently by rank-first loops and direct sums, with binary search on separate lists of feasible succeeding even charges. It compares with the C++ cached entries. This computation uses no numerical tables or data from the submitted verifier.

### Deletion certificates — delete.hpp, path.hpp, bridge.hpp

The initial order is at least 22 by the depth-three tree in girth at least 7. The graph initially supports $D=1$. A deletion with parameter $t=3$ or $t=2$ retains at least $3/4$ or $2/3$ of the edges, giving $D=2$ or $D=3$ respectively. Two deletions with parameters $3,4$ retain at least $3/5$ overall, giving $D=5$. The code requires the next possible girth above $3D+2$, and above 8 before the second deletion. These are precisely the pruning hypotheses of Appendix C.1.

The switch filter implements B.5 on the alphabet of a hypothetical edge-minimal obstruction. It only examines $L$ if $L+K-1<a$, tries both orientations of interlacing ears, and for contacts allows all unknown lengths from $a$. The contact search caps its lower bound at $2K+1$, which can only admit extra cases. Removed letters are used **only inside that deletion test**. The next score drops just the selected prefix, never refunds costs and never assumes that other letters vanished.

A density certificate requires a gap after $M$, covering every selected letter with next possible length above $2M-2$. The checks use B.2–B.4 directly, without a file of favorable alphabets.

- The endpoint test enforces the two size bounds and the necessary chord weights. It also checks the simple cycle that travels from the initial endpoint to the predecessor of the first pivot, takes the new second chord, follows the interval between the two later chord ends, and returns by the original second chord. Its weight is $p-v+y+z+|L-R|$ in code coordinates. Both later ends lie strictly beyond the pivot. Coincident ends give an empty interval and still a simple cycle.
- The rotation recursion uses a separately chosen longest path of minimum weight. It pads inserted chords with interior markers, keeps the spare chord, and rebuilds the compressed path graph for every route test. It checks all simple routes between candidate chord ends. A 4,000-state limit retains a possibility if exhausted. No exclusion uses an interrupted search.
- When the largest letter is at most 120 the bridge test can also certify density. It adds the three distinguished chords in turn, rejects forbidden cycles, and lazily intersects the allowed lengths of external paths over all simple internal routes. A 128-bit mask suffices. For $i<j$ and a chord $u<v$ with $i<v, u<j$, the fast preliminary test uses the disjoint path intervals from $i$ to $u$ and $v$ to $j$. Remaining tests enforce the two-terminal length alternative, tripod constraints, consecutive live positions and degree-three weight bounds of B.4. Above 120 this test is skipped.

### Finite branch tests and controls

`cells.py` treats the three families as cyclically ordered. For each of the $15^3$ nonempty triples of cell supports it seeks a cover costing at most eight eighths of the common bound in Appendix A. It takes the union of cells constrained by one fixed opposite cell. When at least one of two outer cells costs at most one eighth, **both** assignments must succeed unless the bound is already established independently. For A.6, an equal-symbol triple has cost four eighths. Covering by overlapping subsets is safe since all contributions are nonnegative.

The seven labels follow Appendix A.4 and A.6. “Wide” uses $y>2x$ and absent $T$. “Third”, “zero-one” and “recursive” use $y=2x$ and absent $T$, with respectively $w<2y$, the additional absence $3l-4x-2y$, or the recursive triple bound. “Next” uses $y=2x+1$ and absence of $3l-4x-2y$. “One-third” and “one-two” use $y=2x$, absence of $3l-4x-2y$ and respectively $w<2y$ or absence of $3l-2x-4y$.

The C++ controls retain the Petersen spectrum in the tree test and the once-subdivided $K_8$ and projective-plane incidence examples in the applicable density and deletion tests. Only $K_8$'s alphabet is within the bridge mask limit. The tests also require singleton density certificates for all relevant parameters.

## Inputs and remaining limitations

For the middle-girth search, the mathematical inputs were the manuscript, [BOUND](https://github.com/Javilop/erdos-65-cycle-gap/blob/132c94dec45eade329fba9ee0caecb73ed5d9f57/checks/BOUND.md), [REMOVAL](https://github.com/Javilop/erdos-65-cycle-gap/blob/132c94dec45eade329fba9ee0caecb73ed5d9f57/checks/REMOVAL.md), [NUMERICS](https://github.com/Javilop/erdos-65-cycle-gap/blob/132c94dec45eade329fba9ee0caecb73ed5d9f57/checks/NUMERICS.md), the checking guide and the [supplemental guide for jnef9s](../VERIFICATION-GUIDE-jnef9s.md). [`ORIGINAL-INPUTS.sha256`](ORIGINAL-INPUTS.sha256) identifies these six files at [26070e68](https://github.com/Javilop/erdos-65-cycle-gap/tree/26070e68e109066486be8e30434f2d87981e848c), before the paper was revised. Check that list against a checkout of that exact commit. [`INPUTS.sha256`](INPUTS.sha256) covers the same paths in the present checkout. Only the manuscript changed among these six files. The descriptions of the original method in those notes were available. The arithmetic, branch traversal and supporting searches were written afresh.

A second implementation can still share a mistaken mathematical premise or interpretation with the first. The endpoint, pruning, weighted tree, bridge and switch lemmas remain obligations for the mathematical referee. All source files, including the independent arithmetic comparisons, are provided for inspection. No change of EPAD status is implied.
