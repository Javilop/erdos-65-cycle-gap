# Erdős 65(ii) · Deletion certificates for girths 7 to 67

This is a proof trace for the middle-girth calculation of the
[paper at 1fb9c59](https://github.com/Javilop/erdos-65-cycle-gap/blob/1fb9c59e5548826856d9082844260f9656ec1a1e/paper.pdf).
The paper proves a score strictly above 0.2501 for graphs on n ≥ 4
vertices with at least 2n−4 edges other than the complete bipartite graph
with parts of sizes 2 and n−2. The trace supplies the choices in Appendix C.4
and the witnesses for the four deletion tests in Appendix B.

**Standalone replay.** Copy just [check.py](check.py) and
[deletions.txt.xz](deletions.txt.xz) together. With Python 3.10+ and
its standard library, run from their directory

```sh
python3 -IB check.py
```

This checks all deletion steps, their contexts, both pruning thresholds,
the exhaustive subdivision and the identity of the score requests.
Require exit status zero and `PASS Appendix B 7..67`. To inspect the
records with their reconstructed prefixes and tail cutoffs, add
`--show 12` or any other girth. This still checks the entire trace.
[by-girth.txt](by-girth.txt) gives the expected counts for comparison.
It is never read by the checker.

**Replay including the scores.** Run the following in this directory,
next to the pinned `second/` directory, or pass its path as the first
argument. This is the recommended end-to-end check of C.4.

```sh
bash run.sh
```

The script also needs Bash and a C++20 compiler supporting unsigned
128-bit integers. It runs [negative.py](negative.py), checks the hashes of
the original **arithmetic only** (`second/rates.py` and
`second/envelope.hpp`), and feeds the actual sequence of score requests
from the Python checker to [scores.cpp](scores.cpp). That wrapper
reconstructs the whole subdivision again, checks each rounded score with
the original envelope and requires EOF. Require both the Appendix B pass
and `PASS C.4 scores 7..67 rows=2576295`, with exit status zero.
No network or third-party package is used.

Neither command runs the original search or any previous deletion code.
The arithmetic replay reuses the C.4 implementation, so its interpretation
of the analytic bounds remains a separate input. This package was prepared
by OpenAI Codex agents for the submitting team. It provides a separately
implemented, inspectable checker. It claims no outside human review.

## Certificate format

The entire certificate is one XZ stream of ASCII lines. It compresses
16,110,045 bytes to 768,216 bytes. There are 61 trees, in order, each
headed by `g G`. Each node contains exactly one line, in preorder.
The following grammar uses brackets for optional fields.

```text
node   = delta [stage [stage]]
stage  = t K (S L)* finish
finish = X | E M | R M | B M
```

All numbers are decimal. Each `K`, `L` or `M` is a literal cycle length.
These are the local steps of a stage.

| Token | Meaning | Local check |
|---|---|---|
| S L | Discard L only in a minimal obstruction to this deletion | B.5 switches |
| X | No selected length remains | B.5 minimality |
| E M | Use the alphabet through M | B.2 endpoint equations, size bound or (6) |
| R M | Use the alphabet through M | B.3 rotations |
| B M | Use the alphabet through M | B.4 bridges |

For the density endings E, R and B, if `M` is the specified last letter,
the next allowed length must exceed both `K` and `2M-2`. This is the gap
and coverage condition of B.1. All three checks may use the two scalar
size bounds before their local tests. The checker never tries other
deletions or other terminal methods to rescue a failed record.

## Coverage and scoring

The root prefix is `(G,)`. With the constants of the second calculation,
put `Q=10^13` and charge each known length `q` exactly `floor(Q/q)` units.
The balance starts at `Q/4+Q/10000` before the root charge. For prefix
`P` and remaining balance `b` compute

```text
lo = max(last(P)+1, min(417, floor(Q/(b+1))+1))
a  = lo + delta
```

A next length below `lo` is unaffordable or out of order. The cap only
admits more cases. This line certifies all continuations whose unknown
letters are at least `a`, including an empty continuation. It must have
exactly `delta` consecutive child trees, one for each possible next
length from `lo` through `a-1` in order. The checker demands
`lo <= a <= 417`. There is no cap on lengths in the remaining tail.

Each stage uses its own working alphabet. It starts with the undeleted
prefix and permits every unknown length from `a`. Every S step proves
absence in the hypothetical minimal obstruction. Once the deletion is
certified, forget *all* S steps and remove only the original letters
through K. No cost is refunded. A second stage starts afresh on the
suffix, with the same tail bound. These are the only allowed schedules.

| Stage parameters t | Retained fraction | D | Required next length |
|---|---:|---:|---|
| none | 1 | 1 | above 5 |
| 3 | 3/4 | 2 | above 8 |
| 2 | 2/3 | 3 | above 11 |
| 3 then 4 | 3/5 | 5 | above 8 between stages, above 17 finally |

The last column uses C.1. Each stage also requires girth greater than
`2t`. The output to the score wrapper is a decimal line
`delta D skip`, where `skip` counts exactly the original letters through
the final K, or zero with no deletion. The SHA-256 in `check.py` binds
standalone replay to this exact sequence of score requests. A digest
alone does not verify a score. The full command evaluates every one.

## Read one line by hand

At girth 12 the prefix **(12, 18, 22, 40, 58, 66)** has tail bound
120 and this actual record, with no child trees.

```text
0 3 12 S 40 B 22 4 58 S 18 S 58 S 40 E 22
```

1. For t = 3 and K = 12, the switch test rules out 40 locally. The
   alphabet through 22 is now (12, 18, 22), with next length 58 above
   42. The bridge check proves the density bound. Only 12 is deleted.
2. Start again with (18, 22, 40, 58, 66), including 40. For t = 4 and
   K = 58, rule out 18, 58 and 40 locally, in this order. The singleton
   through 22 is separated from 66, which exceeds both 58 and 42.
3. The surviving original prefix is (66). The score request is
   **0 5 5**. The first 5 is D and the second is the number of skipped
   letters. The original costs of all six letters remain charged.

## Mapping the local checks to Appendix B

* **B.2, `_endpoints`.** Write p = A−u and x′ = p−v. The two second
  chords end at b = B−y and c = C−u+v−z, both beyond p because
  B−A+2u and C−A+2v are at least g > 2t. Enumerate pairs (B,u) by
  solving B−A+2u = D for a letter D, and similarly for (C,v).
  Equation (5) gives Δ = max(B−C+2u+2z, C−B+2v+2y). If m is the
  maximum before adding 2z and 2y, Δ−m must be even and in [2,2t].
  A second necessary cycle uses the initial path from 0 to x′ in
  place of the two edges through p. Its weight is Δ+A−2(u+v). The
  initial interval is disjoint from the segment between b and c,
  even when b = c. For B the checker tries every y,z giving Δ.
* **Internal paths.** Between marked positions the original line can
  be compressed into weighted intervals. `_paths` visits all vertex-simple
  routes on this line plus the listed chords. `_lengths` first tries the
  line and single-chord routes for speed. For i < j and chord a < b,
  the two intervals joining i to a and b to j are disjoint if i < b and
  j > a. Only those routes are used in this shortcut. A cache entry
  includes both ends and the full tuple of chords.
* **B.3, `_rotation`.** This uses the separate minimum-total-weight path.
  At distance ℓ−u a pivot must be an original coordinate below M.
  Every old route to that pivot must close an allowed cycle. The first
  h rotations require fresh pivots and predecessors, an original
  predecessor interval and a rotated path at least as long as the initial
  one. The first rotation also records the spare chord. At depth h only
  a further chord is required and the spare can suffice. A surviving
  possibility, a skipped search or exhaustion of the 8,000-state limit
  defeats this exclusion.
* **B.4, `_bridge_possible`.** The three chords must close only allowed
  cycles when inserted in sequence. For terminals i,j, bit q in the
  allowed mask means that D+q is a letter for every internal path of
  weight D. The initial range is 1 through M−1 since D is positive.
  A two-terminal candidate must satisfy (7). For three terminals
  the three distances must have even sum and satisfy strict triangle
  inequalities. An unmarked position without either possibility
  may be dropped. A gap above t or a failed degree-three inequality
  excludes the configuration, including during this removal process.
* **B.5, discard.** Require L+K−1 < a. A raw ear has p = (x+y−L)/2,
  d = x−p and x ≤ y. Apply the shortest-cycle and second-ear restrictions
  of B.5. Every candidate of minimum separation d must have a run
  of t impossible positions strictly inside its arc, or the exclusion
  fails. Both orientations of the second ear and the possibility of
  internal contact are checked. For separation j < L/2 the shorter
  contact closure is n = j+s, the other n+L−2j. Scanning the remaining
  letters in order gives the shortest allowed contact with n > K and
  s ≥ 2. If the shorter closure is unknown, both are, so the exact
  minimum in this case is max(2,a−j).

## Scope of the file

The proof records came from instrumenting the pinned second search
to retain one successful choice at each visited prefix. Some local
witnesses were shortened by first removing more impossible lengths
inside the switch test. The subdivision, final deletion cutoffs and
score requests stay fixed. Only the successful covering branches are
recorded. The probe counts in the original search include unsuccessful
and superseded trials.

There are 2,576,295 prefix records, including 1,849,815 direct scores,
and 737,707 deletion stages at the other 726,480 records. The by-girth
columns D1, D2, D3 and D5 count records by final parameter. S counts
individual local removals. X, E, R and B count stage endings, one
per stage even when there are two stages at the same prefix.
