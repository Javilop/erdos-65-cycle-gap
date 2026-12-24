# Verification guide

## What each check establishes

Start at the [theorem on page 1](paper.pdf) and the minimum-degree argument on page 2. There are two ways to continue.

* For the **uniform gap**, read Section 2, then the three appendices. The programs supply the exact finite checks in the appendices. They do not prove the graph reductions.
* For **uniqueness alone**, read Section 3 and the cited proof of Psykovsky. The [Lean development](formal/Audit.lean) supplies the graph lemma used to extend his certificate to equality. The article explains the transfer to that certificate. His files are not used in the gap computation.

## Exact computation for the gap

Use Python 3.10 or later, a C++17 compiler and a POSIX shell. The computation runs locally using the standard libraries. It creates a temporary directory, builds the checker, removes the temporary files on exit and requires no network connection. Use the environment variable `CXX` to select the compiler.

```sh
bash checks/check.sh
# Optional, with AddressSanitizer and UndefinedBehaviorSanitizer available
CHECK_SANITIZERS=1 bash checks/check.sh
```

[Appendix A](checks/BOUND.md) gives the weighted tree inequality. [Appendix B](checks/REMOVAL.md) justifies the short-cycle deletions, and [Appendix C](checks/NUMERICS.md) describes the rounding, the infinite tails and the branch coverage.

| File in [checks](checks) | What to inspect |
| --- | --- |
| [divisors.py](checks/divisors.py) | Separate check of Section 3. Among 332 divisors at least five, 16 triples survive, with least mass 201/800 after deduplication. |
| [cutoffs.py](checks/cutoffs.py) | Exact thresholds, bounds on the tables, and an independent computation of the Petersen spectrum. |
| [small_large.py](checks/small_large.py) | Four-cycle deletion output, girths five and six and all girths at least 68. |
| [patterns.py](checks/patterns.py) | Finite checks for the counting argument. |
| [tables.py](checks/tables.py) | Directed rounding of the rational bounds. |
| [support.py](checks/support.py) | Derives and checks the density bounds for all 43 rows in [support.txt](checks/support.txt). |
| [verify.cpp](checks/verify.cpp) | Covers the prefixes for girths 7 to 67 and checks controls. Includes [crossing.hpp](checks/crossing.hpp) and [rotation.hpp](checks/rotation.hpp). |

Require a zero exit status. The last line should be

    All middle girths passed, 2748465 prefixes.

The count concerns the finite partition of potential spectra. The tail estimates cover the lengths beyond it. Both ordinary and sanitized runs produced the same output in local tests.

### Controls

* The Petersen graph has minimum degree three. Its complete spectrum is 5, 6, 8, 9. The tree test must leave it possible.
* Subdividing each edge of the complete graph on eight vertices once gives 36 vertices and 56 edges, exceeding $3(36-1)/2$. Its spectrum is contained in the even lengths from 6 to 16. The supporting density test must leave it possible.
* The incidence graph of the projective plane over the field of seven elements has 57 vertices in each part, all of degree eight. Two points have a unique joining line, so the bipartite graph has no four-cycle. Subdividing its 456 edges once gives 570 vertices and 912 edges. All cycle lengths are multiples of four from 12 to 228. The proposed density estimate at $t=2$ would fail since $912>3(570-1)/2$. The endpoint, rotation, bridge and deletion tests must respect this example.
* The prefix $(8,12)$ with subsequent lengths at least 761 is left unresolved by the main test before the supporting bounds are read. It must pass afterwards.

A development version reused a chord compatibility table across recursive branches. The projective-plane control revealed that error. The current version allocates a separate table per recursion frame and requires the control to pass on every run.

## Lean 4.36.0

Use the [pinned toolchain](formal/lean-toolchain), [manifest](formal/lake-manifest.json) and the build steps in the [workflow](.github/workflows/check.yml). With `elan` installed the local commands are

```sh
cd formal
lake exe cache get
bash ci/check.sh
```

The CI workflow fetches just the Mathlib imports needed by the proof. [Paths.lean](formal/Paths.lean) defines a cycle of length $m+1$ as an injective path on indices 0 through $m$, with $m\ge2$ and an edge joining its endpoints. This counts distinct lengths in a finite simple graph.

The seven targets in [Audit.lean](formal/Audit.lean) specify the following checks.

| Target | Conclusion |
| --- | --- |
| `spectrumBound` | Minimum degree at least three, girth at least five and sum at most one quarter imply that some length fails to divide 1,200,000,000,000 and the total rounded price is strictly below 300,000,000,000. |
| `everyPrefix` | For every subset of that spectrum, the remaining rounded price, threshold for the next length and real tail mass obey the bounds needed in Section 3. |
| `different`, `twice` | At least four distinct cycle lengths at minimum degree three and girth at least five, and at least two at minimum degree three alone. |
| `retained` | A lower bound for retained edges given the class sizes, degree incidence conditions and total edge count in Section 2.1. |
| `gap` | When 4 is present and the sum is at most 2501/10000, each other positive length is at least 10,000. |
| `arithmetic` | The divisor calculation for a spectrum containing the seven indicated lengths, allowing coincidences. |

[verify.py](formal/verify.py) checks 51 axiom reports, including the seven targets, and allows only `propext`, `Classical.choice` and `Quot.sound`. It changes 32 hypotheses, constants or conclusions and requires the corresponding proofs to fail on their proof lines. A mutation failure detects a mismatch with the proof. It need not make the modified proposition false. The final step runs `leanchecker --fresh` on Audit and its imports.

The four-cycle class decomposition, the weighted tree inequality, the remaining graph reductions, the large prefix calculation and the transfer of the earlier argument are outside this Lean development.

## Earlier certificate for Section 3

For the optional shorter proof, we ran the six original Python checks from the [Psykovsky v1.0 supplement](https://doi.org/10.5281/zenodo.25189121) separately. The source archive we used has SHA-256

    5f69d0a423239340e3d8398c3743c9e630bccd08ff1068d7581ac189d28fe2d3

From its `replay` directory, we ran `python3 -I -B` on Charge17.py, Constants.py, Control.py, Forks.py, CheckTree.py and Density.py, keeping tree.bin alongside the scripts. We compared output with the corresponding records under `evidence` (TreeCheck.txt for CheckTree.py). The traversal covered 116 roots and 1,497,204 nodes. The density checker accepted 379,349 requests with the matching digest. We do not redistribute those files.

## Article

Run `bash checks/build.sh` from the repository root with Tectonic or pdfLaTeX, the Latin Modern fonts, TikZ and Poppler. It checks text in the supplied PDF, builds a second copy in a temporary directory and checks that copy. The workflow verifies the committed files against `SHA256SUMS` before building.
