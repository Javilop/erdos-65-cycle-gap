#!/usr/bin/env python3
"""A separate finite proof of the A.4 / A.6 support implications in jnef9s.

Run with Python 3.10+ and no arguments. No reads, network, or dependencies.
Cells are partial labellings of three branches. Prices are eighths of M.
We seek an overlapping cover by *whole* priced sets, without partitioning
families. Enumerate possible cells of size strictly greater than one eighth
where V gives a disjunction. See VERIFICATION-GUIDE-jnef9s.md for the geometry.
"""
from functools import lru_cache
from itertools import product

BRANCHES = range(3)
CELLS = tuple(v for v in product((-1, 0, 1), repeat=3) if v.count(-1) == 1)
def family(v):
    return v.index(-1)

def matches(v, w):
    return any(a == b >= 0 for a, b in zip(v, w))

def subsets(s):
    fixed = tuple(s)
    for bits in product((False, True), repeat=len(fixed)):
        yield frozenset(c for c, keep in zip(fixed, bits) if keep)

def all_supports():
    for active in subsets(CELLS):
        if len(set(map(family, active))) < 3:
            continue
        yield active

def cheap_cover(active, lots):
    # A branch is successful only after it has actually covered every cell.
    # Overlaps are allowed because the variable attached to a cell is nonnegative.
    available = {c: sorted(((cost, group) for group, cost in lots.items() if c in group),
                           key=lambda x: (x[0], -len(x[1]))) for c in active}

    @lru_cache(None)
    def fits(uncovered, budget):
        if not uncovered:
            return True
        first = min(uncovered, key=lambda x: (len(available[x]), x))
        for cost, group in available[first]:
            if cost <= budget and fits(uncovered - group, budget - cost):
                return True
        return False

    return fits(active, 8)

def allowed_statuses(conflicts):
    # There is no assumption that the sizes themselves are integers.
    # "Large" means strictly > M/8. No conflict can have two large endpoints.
    involved = frozenset().union(*conflicts)
    for large in subsets(involved):
        if any(pair <= large for pair in conflicts):
            continue
        # Maximal large sets suffice. A smaller large set can only add cheap lots.
        if all(any((pair - large) == {x} for pair in conflicts) for x in involved - large):
            yield involved - large

def prove(active, relation, features):
    # relation codes: "=" means y=2x, "+" means y=2x+1, ">" allows any y>2x.
    # T,U,V mean the corresponding length is absent, W means w<2y,
    # R means that the recursive test with x replaced by y succeeded.
    families = tuple(frozenset(v for v in active if family(v) == b) for b in BRANCHES)
    if any({v[b] for v in active} != {-1, 0, 1} for b in BRANCHES):
        return 0
    if relation != "=" and any(all(a != b or a < 0 for a, b in zip(v, w))
                               for f in families for v in f for w in f):
        return 0

    lots = {}
    def offer(group, cost):
        group = frozenset(group)
        if group:
            lots[group] = min(lots.get(group, 9), cost)

    conflicts = set()
    forced = {v: set() for v in active}
    for triple in product(*families):
        # The degree of each cell in this graph is the number of its
        # two ends where the symbols agree with another member of this triple.
        ends = {v: [w for w in triple if v != w and matches(v, w)] for v in triple}
        agreements = sum(map(len, ends.values())) // 2
        if agreements == 0 and "T" in features:
            return 0
        if agreements == 1 and "U" in features:
            for v, neighbors in ends.items():
                forced[v].update(neighbors)
        if agreements == 2 and "V" in features:
            conflicts.add(frozenset(v for v in triple if len(ends[v]) == 1))
        if agreements == 3 and "R" in features:
            offer(triple, 4)

    for f in families:
        offer(f, 4)
        for v in f:
            if relation != ">":
                offer({v}, 2)
            if "W" in features and all(any(matches(v, w) for w in g)
                                      for g in families if g != f):
                offer({v}, 1)
        for other in active - f:
            offer((v for v in f if matches(v, other)), 2)
            offer(forced[other] & f, 1)

    n = 0
    for small in allowed_statuses(conflicts):
        candidate = lots.copy()
        for v in small:
            candidate[frozenset([v])] = 1
        if not cheap_cover(active, candidate):
            raise ArithmeticError((relation, features, sorted(active), sorted(small)))
        n += 1
    if not n:
        raise ArithmeticError("Missing large/small cases")
    return n

def run():
    # A full family load 4+4+4 does not certify anything by itself.
    full = frozenset(CELLS)
    only_families = {frozenset(c for c in full if family(c) == b): 4 for b in BRANCHES}
    if cheap_cover(full, only_families):
        raise ArithmeticError("Negative cover control")
    if len(list(allowed_statuses([{1, 2}, {2, 3}]))) != 2:
        raise ArithmeticError("Conflict control")
    supports = tuple(all_supports())
    if len(supports) != 15**3:
        raise ArithmeticError("Support count")
    print("Nonempty supports in all three families:", len(supports))
    print("relation  features  surviving supports  covers found")
    for relation, features in [(">", "T"), ("=", "TW"), ("=", "TU"), ("+", "U"),
                               ("=", "UW"), ("=", "UV"), ("=", "TR")]:
        counts = [prove(active, relation, features) for active in supports]
        print(f"{relation:>8}  {features:>8}  {sum(bool(v) for v in counts):18}  {sum(counts):12}")
    print("All seven sufficient conditions certified with cost <= 8.")

if __name__ == "__main__":
    run()
