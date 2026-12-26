# Rechecking the remaining girths in Appendix C.3

Run `python3 -I -B second/outer.py` from the repository root. This standalone Python program reads no files. The [local transcript](outer.txt) gives the actual prefix `P`, lower bound `a` on the unseen letters, number of removed prefix letters, degree parameter `D`, start `L` of the infinite estimate, rational rate and largest affordable finite rank. The margin is a **lower** bound on the gap between the left side of (1) and the upper bound on the right, in units of $10^{-24}$. It measures numerical slack in a certificate. It is unrelated to the size of the claimed improvement over $1/4$.

## Which cases are checked?

The original graph has minimum degree at least three. Charge every known length once, including letters whose cycles will be removed. The budget for unseen lengths is $b=2501/10000-\sum_{p\in P}1/p$. A new length must be at least $\lceil1/b\rceil$ and exceed the last known one. Each split tests this exact lower endpoint, then tries each possible next letter below a cutoff and one last branch for **all** continuations above or at that cutoff, including the empty continuation. The program checks the endpoint before branching.

| Starting condition | Split or estimate |
|---|---|
| A four-cycle | Use the class replacement in §2, $D=4$, $a=10000$. |
| Girth 5 | The next possible length is 20. Use $D=1$. |
| Girth at least 68 | Use the empty prefix, $D=1$, $\lambda=1.94$. |
| Girth 6 | Its second length exists by the endpoint argument. Test 12 through 26, then the whole range from 27. |
| Second length 16 | Third length from 48 through 79, then the whole range from 80. |
| Second length 20 | Third length from 30 through 39, then the whole range from 40. |
| Second length 22 or 26 | Third length from 27 through 31, then the whole range from 32. |

This gives $3+16-4+33+11+6+6=71$ branches. In particular $(6,22,27)$ is included. Only the starting cutoffs and the grouping of cases matter here. There is no upper bound on the order.

For $(6,12),(6,14),(6,16)$ delete 6 with parameter 2 and the following length $l$ with parameter $l/2-1$. For the seven pairs $(l,q)$ listed in C.3, delete 6 as before and then the pair using parameter 4. Every other girth-six branch uses the direct inequality. The function `deletion` verifies the separation gaps and the numerical hypotheses for the one- and two-letter density results. The at-least-four-lengths argument of B.2 guarantees an actual length beyond the deleted prefix, giving an order bound for pruning. The second density factor is $t/(t+1)$. Applying it to $2(2/3)$ gives $D=9,7,6,15$ respectively. All four values meet the order and remaining-girth requirements. In the direct $D=1$ branches the initial graph already has minimum degree three.

## Comparing the 174 original calls and the 71 new cases

The [parameter table](../checks/branches.tsv) has **180 rows** for the common partition. The original implementation uses one bound for seven exceptional pairs. Its 174 calls cover all 180 rows because one call serves seven rows. The new calculation treats the seven pairs separately but starts to bound entire tails earlier. Each row has an ID for each calculation. IDs follow execution order, starting at 1.

| Part of the partition | Original rows before grouping the seven pairs | New cases | Common rows |
|---|---:|---:|---:|
| Girth 4, 5 or at least 68 | 3 | 3 | 3 |
| Girth 6 with second length 12, 14 or at least 27, or one of the nine direct tests | 12 | 12 | 12 |
| Second length 16 | 48–100 and ≥101 | 48–79 and ≥80 | 54 |
| Second length 20 | 30–63 and ≥64 | 30–39 and ≥40 | 35 |
| Second length 22 | 27–63 and ≥64 | 27–31 and ≥32 | 38 |
| Second length 26 | 27–63 and ≥64 | 27–31 and ≥32 | 38 |

The last four lines specify the third length. The 15 common unsplit cases and the new splits give $15+33+11+6+6=71$. The seven exceptions are $(20,30),(20,32),(20,34),(20,36),(20,38),(22,28),(22,30)$. Original call 174 covers them all. For example, $(6,22,27)$ uses calls 43 and 56, while $(6,16,80)$ uses the first implementation's call 153 and the second implementation's call 40 covering the entire range from 80.

### Reproducing the comparison

Run from the root after the independent calculations.

~~~bash
python3 -I -B checks/compare_c3.py | diff -u checks/branches.tsv -
~~~

The [reporting script](../checks/compare_c3.py) runs both C.3 programs to collect the actual parameters and results. Neither computation uses the comparison, its output, or the other program. The script constructs the common partition separately. It checks every input region against both calls, pays for any exact third length grouped into a larger tail and verifies that every call ID is used. It checks the seven original deletions against the single relaxed budget. The comparison is a separate local check.

- `paid` gives the actual letters before deletion. `start` is the lower cut before taking the reciprocal budget into account. A dash denotes an empty tuple. The degree parameter `D` is common to both.
- `old_keep` records the retained prefix. `old_a`, `old_b` and `old_L0` give the effective lower bound on unseen letters, remaining budget and start of (8). Divide `old_rate_100` by 100 for the chosen rate and `old_ratio_up_1e6` by one million for an upper bound on the ratio to the gap. Every ratio is below 1.
- `new_paid` is the shorter or equal prefix paid for in the second calculation. Delete its first `new_drop` letters. The effective lower bound, remaining budget, start of the infinite estimate and rate are `new_a`, `new_b`, `new_L` and `new_rate`. The estimate can start before the first affordable unknown letter. This only enlarges the bound. Multiply `new_margin_down_1e24` by $10^{-24}$ for a lower bound on the unnormalised margin. Every margin is positive.

The two calculations use the same graph lemmas. C.3 uses the four-cycle reduction, single lengths and the seven two-length deletions justified by B.1 and B.2. The rotation search, bridge check and switch filter of B.3–B.5 are only needed in C.4.

## Exact finite-rank optimization

All finite costs are integers after multiplication by $\mathrm{lcm}(10000,1,\ldots,2(L-1))$. For each retained known length, count known retained evens below twice that length and buy further eligible evens from largest to smallest. Their reciprocals are the cheapest.

Fix rank $i$ and last unknown letter $l<L$. Begin with the cheapest $i$ letters ending there, the interval $[l-i+1,l]$. Among all ways of gaining another even below $2l$ there are two lists of incremental costs.

* Replace an earlier odd by an unused even below the interval. Keep $l$ fixed. Drop the smallest selected odd first and take the largest unused earlier even first.
* Add an even strictly between $l$ and $2l$, largest first.

Each list is nondecreasing. To see optimality, fix the number of earlier evens. For each parity the largest available predecessors minimize cost. More evens than in the starting interval therefore require exactly an initial segment of the first list. Fewer evens cost at least as much as the starting interval and give a weaker count. The later choices are disjoint from all predecessors. Merging both lists in increasing order maximizes the number of upgrades affordable at this rank. The routine `by_parity` checks every such result separately by enumerating the number of earlier evens and odds, then doing a binary search on the cumulative prices of later evens. Both routines are checked against all subsets of small alphabets at each payment breakpoint and one unit below, for 4,208 budgets.

Take a maximum for each rank separately and sum the maxima. At a fixed parity, increasing $l$ cannot increase a contribution with unchanged exponent. Increasing the exponent cannot weaken an upper bound, including the change from the one-even-letter refinement to the general bound. This justifies discarding dominated candidates. Retained known evens all precede the unknown tail and add the same exponent to every such term.

## Infinite estimate and rounding

For the unexamined part, use the integral bound of C.2 with $c=2b-2b^2+4b^3/3$. The unknown even count below $2l$ is at most $\lfloor cl\rfloor$. Use the ordinary depth $\lfloor(l-1)/2\rfloor$ at every integer from $L$ onwards, even if the actual next letter must be larger. A shift by 256 raises the depth by 128 and raises the exponent by at most $\lceil256c\rceil$. Hence each term one block later is at most $2^{\lceil256c\rceil}/\lambda^{128}$ times the previous bound. As in the [middle-girth test](README.md), sum one block and use the exact geometric factor. A ratio at least one discards the rate.

For the finite part the program may choose the smaller of the ordinary and deeper even estimates. For $k_l=1$ it uses coefficient one at the deeper level. Each summand is rounded upwards, the geometric multiplier uses rational arithmetic and the final difference is rounded down. The smallest certified margin is $872841670120823288741/10^{24}$ for prefix $(6,24)$ with the unknown tail starting at 25. The paper's mathematical reductions and inequality (1) remain necessary.
