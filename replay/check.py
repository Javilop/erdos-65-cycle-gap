"""Replay the attached Appendix B deletion certificates for girths 7 through 67."""

import argparse
import lzma
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from functools import lru_cache
from itertools import chain, combinations_with_replacement, pairwise, product


def _endpoints(S, t):
    """B.2. Return p, predecessor and chord data for the bridge check."""
    for A in S:
        # B-A+2u is another letter, so we can solve for 2u.
        pairs = [(B, (A+D-B)//2) for B in S if B > A for D in S
                 if 2 <= A+D-B <= 2*t and (A+D-B) % 2 == 0]
        for (B, u), (C, v) in product(pairs, repeat=2):
            # Delta = max(B-C+2u+2z, C-B+2v+2y).
            base = max(B-C+2*u, C-B+2*v)
            for delta in S:
                if not (2 <= delta-base <= 2*t and (delta-base) % 2 == 0):
                    continue
                # Close via the prefix from x to x' instead of via a.
                if delta+A-2*(u+v) in S:
                    yield A-u, v, u, B, C, delta


def _paths(i, j, chords):
    """Simple path weights on the original line plus the listed chords."""
    points = {i, j}
    for a, b, _ in chords:
        points.update((a, b))
    edges = {p: [] for p in points}
    for a, b in pairwise(sorted(points)):
        edges[a].append((b, b-a))
        edges[b].append((a, b-a))
    for a, b, w in chords:
        edges[a].append((b, w))
        edges[b].append((a, w))

    def visit(a, seen, length):
        if a == j:
            yield length
        else:
            for b, w in edges[a]:
                if b not in seen:
                    yield from visit(b, seen | {b}, length+w)

    return visit(i, {i}, 0)


@lru_cache(maxsize=32768)
def _weights(i, j, chords):
    return tuple(set(_paths(i, j, chords)))


def _lengths(i, j, chords):
    """Try the line and one-chord paths first, then the exhaustive list."""
    if i > j:
        i, j = j, i
    yield j-i
    for a, b, w in chords:
        if a > b:
            a, b = b, a
        # The intervals from i to a and from b to j must be disjoint.
        if i < b and j > a:
            yield abs(i-a)+w+abs(b-j)
    if chords:
        yield from _weights(i, j, chords)


def _rotation(S, t, h):
    """True if all B.3 walks fail. A stopped search cannot prove anything."""
    M = S[-1]
    if M >= 500 or h <= 1:
        return False
    letters = set(S)
    budget = 8000

    def survives(path, visited, chords, step, undo, spare):
        nonlocal budget
        budget -= 1
        if budget < 0:
            return True
        x = path[0]
        if step == h and x == spare:
            return True
        for ell in S:
            for u in range(1, t+1):
                d = ell-u
                pivot = path[d]
                if pivot is None or pivot == undo or pivot >= M:
                    continue
                if step < h and pivot in visited:
                    continue
                if abs(x-pivot)+u not in letters:
                    continue
                if any(w+u not in letters for w in _lengths(x, pivot, chords)):
                    continue
                if step == h:
                    return True
                new = (*chords, (x, pivot, u))
                for v in range(1, t+1):
                    if d < v or len(path)+u-v < M+1:
                        continue
                    prev = path[d-v]
                    if prev is None or prev in visited or abs(prev-pivot) != v:
                        continue
                    if None in path[d-v:d]:
                        continue
                    rotated = path[d-v::-1] + (None,)*(u-1) + path[d:]
                    used = visited | {pivot, prev}
                    if step:
                        if survives(rotated, used, new, step+1, pivot, spare):
                            return True
                    else:
                        for B in S:
                            if B <= ell or B-ell+2*u not in letters:
                                continue
                            for y in range(1, t+1):
                                b = B-y
                                if b > pivot and survives(rotated, used,
                                        (*new, (0, b, y)), 1, pivot, b):
                                    return True
        return False

    return not survives(tuple(range(M+1)), {0}, (), 0, None, None)


def _bridge_possible(S, t, p, v, u, B, C, y, z):
    """B.4. Retain any Q that may have all required branch positions."""
    xp, b, c = p-v, B-y, C-u+v-z
    fixed = {0, xp, p, b, c}
    chords = ((0, p, u), (0, b, y), (xp, c, z))
    for i, (a, end, w) in enumerate(chords):
        if any(D+w not in S for D in _paths(a, end, chords[:i])):
            return False

    g, M = S[0], S[-1]
    limit = g+(g+1)//2-2*t
    positions = [i for i in range(max(b, c)+1) if not xp < i < p]
    spectrum = sum(1 << x for x in S)
    routes = {}

    def lengths(i, j):
        if i > j:
            i, j = j, i
        if (i, j) in routes:
            return routes[i, j]
        # Bit q survives precisely when D+q is allowed for each path weight D.
        # Start with every positive offset, not just letters of S.
        candidates = (1 << M)-2
        for D in _lengths(i, j, chords):
            candidates &= spectrum >> D
            if not candidates:
                break
        result = [q for q in range(1, candidates.bit_length()) if candidates >> q & 1]
        routes[i, j] = result
        return result

    def possible(i, live):
        neighbours = []
        for j in live:
            if j == i:
                continue
            ij = lengths(i, j)
            if not ij:
                continue
            if ij[-1] >= limit or ij[0] <= t:
                return True
            for k in neighbours:
                for a, b_, c_ in product(ij, lengths(i, k), lengths(j, k)):
                    if (a+b_+c_) % 2 == 0 and abs(a-b_) < c_ < a+b_:
                        return True
            neighbours.append(j)
        return False

    while True:
        if any(j-i > t for i, j in pairwise(positions)):
            return False
        if M < B+g-2*t and u+y+positions[1] > 2*t+1:
            return False
        before = positions[positions.index(xp)-1]
        if M < C+g-2*t and v+z+xp-before > 2*t+1:
            return False
        live = set(positions)
        smaller = []
        for i in positions:
            if smaller and i-smaller[-1] > t:
                return False
            if i in fixed or possible(i, live):
                smaller.append(i)
            else:
                live.remove(i)
        if smaller == positions:
            return True
        positions = smaller


def density(S, t, method):
    """Prove e <= (1+1/t)(v-1) for the given cycle alphabet, or return False."""
    if method not in ('endpoint', 'rotation', 'bridge'):
        raise ValueError('unknown density method')
    g, M = S[0], S[-1]
    if g <= 2*t:
        return False
    h = (g-1)//(2*t)
    if M < 3*g-6*t or M < h*(g-t*(h+1))+1:
        return True
    if method == 'rotation':
        return _rotation(S, t, h)
    for p, v, u, B, C, delta in _endpoints(S, t):
        if method == 'endpoint':
            return False
        for y, z in product(range(1, t+1), repeat=2):
            if max(B-C+2*u+2*z, C-B+2*v+2*y) == delta:
                if _bridge_possible(S, t, p, v, u, B, C, y, z):
                    return False
    return True


def discard(S, t, K, a, L):
    """B.5. Prove that L is absent from an edge-minimal obstruction."""
    if L + K - 1 >= a:
        return False
    # Raw ears from x=p+d, y=p+L-d, ordered x <= y.
    raw = set()
    for x, y in combinations_with_replacement(S, 2):
        p, rem = divmod(x+y-L, 2)
        d = x-p
        if not rem and 1 <= p < K and 1 <= d <= L//2 and (p, d) != (1, 1):
            raw.add((p, d))
    least = min((p for p, d in raw), default=K)
    ears = [(p, d) for p, d in raw
            if p+d <= K or (L > S[0] and p+least < K)]

    def allowed(n):
        return n >= a or n in S

    def contact(j):
        # j < L/2. If the shorter closure n=j+s is unknown, both are.
        for n in S:
            if n > K and n >= j+2 and allowed(n+L-2*j):
                return n-j
        return max(2, a-j)

    def possible(r, p, d):
        total = contact(r) + contact(d-r)
        for q, e in ears:
            if e < d:
                continue
            for y in (r+e, L+r-e):
                if allowed(p+q+r+y-d) and allowed(p+q+L-r-y+d):
                    return True
            if total <= p+2*q-2:
                return True
        return False

    for p, d in ears:
        # Without a run of t impossible positions this candidate survives.
        gap = 0
        for r in range(1, d):
            gap = 0 if possible(r, p, d) else gap+1
            if gap == t:
                break
        else:
            return False
    return True


METHOD = {'E': 'endpoint', 'R': 'rotation', 'B': 'bridge'}
Q = 10**13
HEAD = 'g n D1 D2 D3 D5 S X E R B'
checked = lru_cache(65536)(density)


def stage(P, a, tokens, stats):
    """One deletion. P is the original still-allowed prefix, S is local."""
    t, K = int(next(tokens)), int(next(tokens))
    assert t in (2, 3, 4) and K in P and min(P) > 2*t
    S = P
    op = next(tokens)
    while op == 'S':
        L = int(next(tokens))
        assert L in S and discard(S, t, K, a, L), ('switch', S, t, K, a, L)
        S = tuple(x for x in S if x != L)
        stats['S'] += 1
        op = next(tokens)
    if op == 'X':
        assert not S or S[0] > K
    else:
        M = int(next(tokens))
        assert M in S
        after = min((x for x in S if x > M), default=a)
        assert after > max(K, 2*M-2), ('gap', S, a, K, M)
        short = S[:S.index(M)+1]
        assert checked(short, t, METHOD[op]), (op, short, t)
    stats[op] += 1
    # Forget every local removal, including unselected lengths.
    return t, P[P.index(K)+1:]


def row(P, a, tokens, stats):
    stages = []
    rest = P
    for head in tokens:
        t, rest = stage(rest, a, chain((head,), tokens), stats)
        stages.append(t)
    D = {(): 1, (3,): 2, (2,): 3, (3, 4): 5}[tuple(stages)]
    assert (rest[0] if rest else a) > 3*D+2
    return D, len(P)-len(rest)


def replay(lines, scores=False, show=None):
    total, trace = Counter(), sha256()
    dest = sys.stderr if scores else sys.stdout

    def summary(g, counts):
        print(g, *(counts[k] for k in HEAD.split()[1:]), file=dest, flush=True)

    def visit(P, budget):
        assert budget >= 0
        lo = max(P[-1]+1, min(417, Q//(budget+1)+1))
        line = next(lines)
        tokens = iter(line.split())
        a = lo + int(next(tokens))
        assert lo <= a <= 417
        D, skip = row(P, a, tokens, stats)
        score = f"{a-lo} {D} {skip}\n"
        trace.update(score.encode('ascii'))
        if scores:
            sys.stdout.write(score)
        if show == P[0]:
            print(P, "tail >=", a, "D =", D, "record", line.strip())
        stats["n"] += 1
        stats["D"+str(D)] += 1
        for q in range(lo, a):
            visit(P+(q,), budget-Q//q)

    print(HEAD, file=dest)
    for g in range(7, 68):
        assert next(lines) == f"g {g}\n"
        stats = Counter()
        visit((g,), Q//4+Q//10000-Q//g)
        summary(g, stats)
        total.update(stats)
    assert next(lines, None) is None
    # Pin the split and score requests. The arithmetic replay checks them separately.
    assert trace.hexdigest() == "219a8370508fcff147a76c724c8cf1384c166e6fe6f289d74d5e2f0bcb02a12d"
    summary("total", total)
    print("PASS Appendix B 7..67", file=dest)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O or -OO")
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", type=Path,
                        default=Path(__file__).with_name("deletions.txt.xz"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--scores", action="store_true")
    mode.add_argument("--show", type=int, choices=range(7, 68))
    args = parser.parse_args()
    with lzma.open(args.file, "rt", encoding="ascii") as lines:
        replay(lines, args.scores, args.show)
