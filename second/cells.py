"""Finite case analysis for the three occupied branches in BOUND §§4,6.

A cell is a bit at index 4*f+2*x+y. Family f goes from junction f
to junction f+1 modulo three, using symbol x on the left and y on
the right. All bounds below use eighths. The proof search covers
the occupied cells by subsets whose individual bounds are justified.
"""
from functools import lru_cache
from itertools import product


def bits(x):
    while x:
        yield x & -x
        x &= x-1


def find_cover(P, rule):
    families = [15 << (4*i) for i in range(3)]
    groups = [f & P for f in families]
    far = rule in ("wide", "next")
    miss_zero = rule in ("wide", "third", "zero-one", "recursive")
    miss_one = rule in ("zero-one", "next", "one-third", "one-two")
    small_third = rule in ("third", "one-third")
    # Ends of the families at a junction, separated by symbol.
    constraints = {g: 4 for g in groups}

    def impose(mask, value):
        if mask:
            constraints[mask] = min(constraints.get(mask, 4), value)

    protected = {b: 0 for b in bits(P)}
    for j in range(3):
        outgoing, incoming = 4*j, 4*((j-1) % 3)
        if far and any(P >> outgoing & d == d for d in (6, 9)):
            return True
        for sym in (0, 1):
            a = (3 << (outgoing+2*sym)) & P
            b = (5 << (incoming+sym)) & P
            if not (a or b):  # missing symbol at a junction
                return True
            if a and b:
                impose(a, 2)
                impose(b, 2)
                for c in bits(a | b):
                    protected[c] += 1
    for bit, count in protected.items():
        if rule != "wide":
            impose(bit, 2)
        if count == 2 and small_third:
            impose(bit, 1)

    forced = {}
    alternatives = set()
    for cells in product(*(bits(g) for g in groups)):
        # Junction j compares the right digit at j-1 and the left digit at j.
        d = [(c.bit_length()-1) % 4 for c in cells]
        same = [j for j in range(3) if d[j-1] % 2 == d[j] // 2]
        if not same and miss_zero:
            return True
        if len(same) == 1 and miss_one:
            j = same[0]
            a, b = cells[j-1], cells[j]
            # One fixed witness in a works for the union on the other side.
            for x, y in ((a, b), (b, a)):
                tag = (j, x)
                forced[tag] = forced.get(tag, 0) | y
        if len(same) == 2 and rule == 'one-two':
            other = 3-sum(same)
            alternatives.add(cells[other-1] | cells[other])
        if len(same) == 3 and rule == 'recursive':
            impose(sum(cells), 4)
    for mask in forced.values():
        impose(mask, 1)

    @lru_cache(None)
    def cost(remaining, singles):
        if not remaining:
            return 0
        # A constraint covers even a subset of its original occupied cells.
        b = remaining & -remaining
        if b & singles:
            return min(1+cost(remaining ^ b, singles),
                       min(v+cost(remaining & ~m, singles)
                           for m, v in constraints.items() if m & b))
        return min(v+cost(remaining & ~m, singles)
                   for m, v in constraints.items() if m & b)

    @lru_cache(None)
    def check(singles):
        if cost(P, singles) <= 8:
            return True
        for pair in sorted(alternatives):
            if not pair & singles:
                return all(check(singles | c) for c in bits(pair))
        return False

    return check(0)


if __name__ == '__main__':
    for rule in ("wide", "third", "zero-one", "next", "one-third", "one-two", "recursive"):
        count = 0
        for a,b,c in product(range(1,16), repeat=3):
            if not find_cover(a+16*b+256*c, rule):
                raise ValueError(f"No covering bound for {rule} {(a,b,c)}")
            count += 1
        print(f"cells {rule}: {count} supports checked")
