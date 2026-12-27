# An isolated minimum for the reciprocal sum of cycle lengths at 2n−4 edges

**Partial result on [Erdős problem 65(ii)](https://erdosproblemaday.com/problem/65).** This is a computer-assisted proof for a smaller side of size two. It covers every order. The question for general part sizes remains open.

[Article](paper.pdf) · [Proof and verification guide](CHECKING.md) · [Lean targets](formal/Audit.lean) · [Public builds](https://github.com/Javilop/erdos-65-cycle-gap/actions)

## Statement

Let $G$ be a simple graph on $n\ge4$ vertices with at least $2n-4$ edges. Count each distinct simple cycle length once, regardless of the number of cycles with that length. Write $s(G)$ for the sum of their reciprocals.

* If $G$ is isomorphic to $K_{2,n-2}$, its only length is four and $s(G)=1/4$.
* Every other such graph satisfies **$s(G)>2501/10000$**.

This gives both uniqueness and a gap independent of the order. The constant need not be optimal. In the equal-edge formulation in [Formal Conjectures](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/65.lean) the edge-to-vertex parameter here is $2-4/n$.

## What was known

[Vasily Psykovsky, 14 December 2026](https://doi.org/10.5281/zenodo.25189121) had already given a computer-assisted proof of the bound $1/4$ for these graphs. His text expressly leaves the equality case aside. [jartox11](https://erdosproblemaday.com/submission/xy4hdv) proved uniqueness for this side size through order 72 and for all orders at Euler genus at most 28. [Fernando Moreno Ruiz](https://erdosproblemaday.com/submission/xxykjm) treated the nearly balanced range. See also the [EPAD report](https://erdosproblemaday.com/report/65), [Proof Foundry, P12](https://az9713.github.io/proof-foundry/#erdos-065) for a single cycle length and [Milojević, Montgomery, Pokrovskiy and Sudakov](https://arxiv.org/abs/2609.26401) for sufficiently large smaller sides.

Our claims beyond the bound are all-order uniqueness and a quantitative separation. Both arguments draw on earlier methods, particularly the binary-tree argument of Gyárfás, Prömel, Szemerédi and Voigt (1985) and Psykovsky's restrictions on spectra.

## Two proofs of different strength

1. **The gap.** Section 2 and Appendices A–C of the [article](paper.pdf) are self-contained with the programs in [checks](checks). The key issue near equality is that a four-cycle can coexist with other lengths. They must be at least 10,000. We classify the supports of the four-cycles, replace them by trees, and prove that enough edges survive for a high-girth bound. When the girth is at least five, we combine a weighted tree inequality with deletions and exact upper bounds on all unlisted lengths. The finite computation covers 2,748,465 prefixes for girths 7 to 67. These are possible beginnings of lists of lengths, so there is no cutoff on the graph order.
2. **Uniqueness only.** Section 3 gives a shorter proof using Psykovsky's original certificate. We rotate a longest path to force seven cycle lengths, allowing coincidences. If they all divide a specific rounding denominator, their mass is at least $201/800$. Thus at the equality boundary the sum of rounded prices is strictly below the integer allowance. This restores the strictness required by the earlier certificate. The graph lemma and the resulting prefix estimates are [formalized in Lean](formal/Audit.lean). The transfer of the earlier argument is explained in the article. Its files are unnecessary for the proof of the gap.

## Checking the proof of the uniform gap

[A guide to Appendices A–C](VERIFICATION-GUIDE-jnef9s.md) spells out the weighted tree and deletion arguments and explains the numerical upper bounds. It also clarifies how to pair endpoints and where propagation needs a shared edge. Run `python3 -I -B three_cuts.py` to check seven sufficient conditions by finite covers, independently of the submitted programs. The full argument also uses the other steps in the paper. These further checks and the guide were prepared using OpenAI Codex.

## Second implementation of the arithmetic in Appendices A–C

Run `bash second/run.sh` to check the uniform-gap argument with a [separate implementation](second/README.md) by OpenAI Codex agents working for the submitter. The middle-girth search covers 2,576,295 prefixes in a different partition. The [other girths](second/OUTER.md) use 71 cases with exact rank optimization. The programs depend on the graph lemmas of the paper. They do not use the first verifier or its tables. The computations are outside Lean.

## Deletion certificates for girths 7 to 67

For a standalone check, download [the deletion trace](replay/deletions.txt.xz) and [the Python checker](replay/check.py) into the same directory and run `python3 -IB check.py` there. The checker verifies the deletion witnesses and the subdivision of all 61 trees without running either search. The [replay guide](replay/README.md) maps each test to Appendix B and works through examples.

For an end-to-end check of the middle range, run `bash replay/run.sh` from the repository root. This also runs negative controls and evaluates all 2,576,295 score requests using the unchanged arithmetic from Appendix C.4 in `second/`. Both the trace and the new checker were prepared by OpenAI Codex agents for the submitting team. They rely on the graph lemmas in the article. The certificate concerns the case with smaller side two.

## Reproduction

Run these commands from the repository root. See [CHECKING.md](CHECKING.md) for dependencies, expected output, controls and scope.

```sh
sha256sum --check SHA256SUMS
bash checks/check.sh
bash checks/build.sh
(cd formal && lake exe cache get && bash ci/check.sh)
```

Lean covers specific steps, including the graph rotation, the divisor obstruction and the prefix estimates. The full gap proof combines mathematical arguments and exact computations outside Lean.

## Authorship and licenses

Javi Lopez directed the project. OpenAI Codex (GPT-6) developed and wrote the arguments, proofs, code and article. An exploratory note prepared with Claude motivated the minimal-core reduction and the separate treatment of small girths. Claude also assisted in checking the mathematics and code. No independent human review is claimed.

The original software is under [MIT](LICENSE). The article, explanatory notes and original data are under [CC BY 4.0](LICENSE-DATA). Other authors' work retains its own terms.
