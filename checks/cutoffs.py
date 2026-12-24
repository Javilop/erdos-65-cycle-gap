"""Independent finite controls and the numerical case boundaries in the article."""
from fractions import Fraction as F
from itertools import combinations
from math import ceil

B = F(2501, 10000)
eps = B - F(1, 4)
assert eps == F(1, 10000)
assert 2*B - 2*B**2 + F(4,3)*B**3 < F(2,5)

def left(*prefix):
    return B - sum(F(1, i) for i in prefix)

def first(*prefix):
    assert left(*prefix) > 0
    return ceil(1/left(*prefix))

assert [first(i) for i in (4,5,6)] == [10000,20,12]
assert [first(6,i) for i in (12,14,16,20,22,26)] == [10000,84,48,30,27,23]
exceptional = [(20,30),(20,32),(20,34),(20,36),(20,38),(22,28),(22,30)]
assert all(F(0) < left(6,l,k) <= F(2,285)+eps for l,k in exceptional)
assert min(first(6,l,k) for l,k in exceptional) == 141
assert all(2*k-2 < first(6,l,k) for l,k in exceptional)
assert all(2*l-2 < first(6,l) for l in (12,14,16))
assert all(2*F(2,3)*F(t,t+1) >= 1+F(1,d)
           for t,d in [(5,9),(6,7),(7,6),(4,15)])
# A first prefix letter of at most 67 leaves z<=250 by a wide margin.
Q = 10**14
assert (Q*B-Q//67)//(Q//1000) + 1 <= 250
assert 96*(Q//380) > Q*B

# Enumerate closed simple paths in the disjoint-pair model of the Petersen graph.
vs = list(map(frozenset, combinations(range(5), 2)))
adj = [[j for j,v in enumerate(vs) if not v&w] for w in vs]
assert all(len(row) == 3 for row in adj)
cycles = set()
def search(s, u, seen):
    for v in adj[u]:
        if v == s and len(seen) >= 3:
            cycles.add(len(seen))
        elif v not in seen and v > s:
            search(s,v,seen|{v})
for s in range(len(vs)):
    search(s,s,{s})
assert cycles == {5,6,8,9}
if not __debug__:
    raise SystemExit("Run without -O.")
print('Exact cutoffs and Petersen spectrum checked.')
