"""Prove a finite list of short-cycle deletion bounds. Python 3.10+."""
from functools import lru_cache
from pathlib import Path
import sys


def require(condition, detail):
    if not condition:
        raise ArithmeticError(detail)


def graph(n, edges):
    adj = [[] for _ in range(n)]
    for i, j, length in edges:
        adj[i].append((j, length))
        adj[j].append((i, length))
    return adj


def distances(adj, i):
    """Bit r at j records a simple i-j path of weight r."""
    reach = [0] * len(adj)

    def visit(x, seen, value):
        reach[x] |= value
        for y, length in adj[x]:
            if not (seen >> y) & 1:
                visit(y, seen | (1 << y), value << length)

    visit(i, 1 << i, 1)
    return reach


def closed_skeleton(S, t, A, B, C, u, v, y, z):
    """Return True only when this candidate endpoint configuration is excluded."""
    p = A - u
    b = p + B - A + u - y
    c = p + C - A + v - z
    end = max(b, c)
    require(0 < p - v < p < min(b, c), 'bad endpoint order')
    anchors = {0, p - v, p, b, c}
    available = set(range(p - v + 1)) | set(range(p, end + 1))
    edges = [(i, i+1, 1) for i in range(end) if i < p-v or i >= p]
    edges.append((p - v, p, v))
    chords = [(0, p, u), (0, b, y), (p - v, c, z)]
    mask = sum(1 << x for x in S)
    for i, j, weight in chords:
        prior = graph(end + 1, edges)
        if (distances(prior, i)[j] << weight) & ~mask:
            return True
        edges.append((i, j, weight))
    adj = graph(end + 1, edges)
    reach = {}

    @lru_cache(None)
    def lengths(i, j):
        if i not in reach:
            reach[i] = distances(adj, i)
        D = reach[i][j]
        largest = D.bit_length() - 1
        return tuple(q - largest for q in S if q > largest and
                     not ((D << (q - largest)) & ~mask))

    def partner(i, j):
        possibilities = lengths(i, j)
        if not possibilities:
            return False
        # A two-terminal bridge, tested on a longest terminal path.
        if min(possibilities) <= t or max(possibilities) >= S[0] + (S[0]+1)//2 - 2*t:
            return True
        # A bridge with at least three terminals contains a tripod.
        for k in available - {i, j}:
            for r in lengths(i, k):
                for s in lengths(j, k):
                    for q in possibilities:
                        if abs(r-s) < q < r+s and (r+s+q) % 2 == 0:
                            return True
        return False

    while True:
        bad = {i for i in available - anchors
               if not any(partner(i, j) for j in available if i != j)}
        if not bad:
            break
        available -= bad
    positions = sorted(available)
    if any(r-l > t for l, r in zip(positions, positions[1:])):
        return True
    if S[-1] < B + S[0] - 2*t:
        if u + y + positions[1] > 2*t + 1:
            return True
    if S[-1] < C + S[0] - 2*t:
        w = p - v - max(i for i in positions if i < p-v)
        if v + z + w > 2*t + 1:
            return True
    return False


def density(S, t):
    """Certify e <= (1+1/t)(n-1) by the longest path and bridge tests."""
    require(S[0] > 2*t, 'suppression requires girth > 2t')
    if S[-1] < 3*S[0] - 6*t:
        return True
    for A in S:
        pairs = [(B, u) for B in S if B > A for u in range(1, t+1)
                 if B - A + 2*u in S]
        for B, u in pairs:
            for C, v in pairs:
                for y in range(1, t+1):
                    for z in range(1, t+1):
                        delta = B - C - y + z + u - v
                        if u + v + y + z + abs(delta) not in S:
                            continue
                        if not closed_skeleton(S, t, A, B, C, u, v, y, z):
                            return False
    return True


def main():
    # Edge-subdivided K8 has v=36, e=56 and fails the density bound for t=2.
    require(not density(tuple(range(6,17,2)), 2), 'negative density control')
    # Likewise for the edge-subdivided incidence graph over the field of order 7.
    require(not density(tuple(range(12,229,4)), 2), 'negative bridge control')
    rows = []
    for line in Path(__file__).with_name('support.txt').read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        t, *letters = map(int, line.split())
        S = tuple(letters)
        require(t >= 2 and S and S[0] > 2*t, 'invalid parameters')
        require(S == tuple(sorted(set(S))), 'invalid alphabet')
        require(density(S, t), ('inconclusive density test', S, t))
        rows.append((t, len(S), *S))
    print(len(rows))
    for row in rows:
        print(*row)
    print(f'Checked {len(rows)} supporting density bounds.', file=sys.stderr)


if __name__ == '__main__':
    main()
