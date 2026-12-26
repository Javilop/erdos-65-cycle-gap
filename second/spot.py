"""Cross-check every coefficient and recompute sample tail rows differently.

This uses integer recurrences for geometric sums, actual rank loops, fresh
purchase counts from a sorted list, and direct rational division at full
precision. There is no dependency on rates.py or the original checker.
"""
from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate
from math import ceil
import sys

U = 2 ** 60
Q = 10 ** 13
C, J = 416, 180
z_scale = 1024


def check_tables(filename):
    grids = {}
    rows = 0
    with open(filename) as f:
        assert tuple(map(int, next(f).split())) == (C, J, U)
        for header in f:
            d, n = map(int, header.split())
            geom = [0]
            pw = [1]
            for _ in range((C+J)//2):
                geom.append(100*geom[-1]+pw[-1])
                pw.append(n*pw[-1])
            # sum_{i=1}^{d-1} lambda^-i = 100*geom[d-1]/n^(d-1).
            gap = 1-Fraction(n, 100)+Fraction(pw[d-1],pw[d-1]+200*geom[d-1])
            assert gap > 0
            rows += 1
            heavy = {}
            factor = {}
            for length in range(5, C+J+1):
                m = length//2
                a = gap.denominator*100**(m-1)
                b = gap.numerator*geom[m]
                u, j, v, k = map(int, next(f).split())
                assert (u-1)*b < a << j <= u*b
                # Choose the better of the two allowed calculations.
                if length % 2 == 0:
                    if 3*100*geom[m-1] < 2*geom[m]:
                        a, b = 3*a, 2*b
                    else:
                        a //= 100
                        b = gap.numerator*geom[m-1]
                assert (v-1)*b < a << k <= v*b
                heavy[length] = (v, k)
            for w in range(J//2+1):
                expected = pw[J//2]-100**(J//2)*(1 << w)
                val = int(next(f))
                ref = ceil(Fraction(pw[J//2] << 24, expected)) if expected > 0 else 0
                assert val == (ref if ref < 2**40 else 0)
                factor[w] = val
            grids[d,n] = (heavy, factor)
    assert rows == len(grids) and rows > 0
    print(f"all {rows} rate tables checked")
    return grids


def charge(x):
    return Q//x


following = {l: list(accumulate(charge(j) for j in range(2*l-2,l,-2)))
             for l in range(7,C+1)}


def tail(grid, z, lower):
    heavy, factor = grid
    b = Fraction(z,z_scale)
    w = ceil(J*(2*b-2*b*b+4*b**3/3))
    if not factor[w]:
        return U

    def term(l, k):
        a, j = heavy[l]
        return -(-(a << (60+k)) // 2**j)

    block = sum(term(l,w*l//J) for l in range(C+1,C+J+1))
    score = ceil(Fraction(block * factor[w], 2**24))
    # Recalculate predecessor sums without using the C++ prefix arrays.
    room = int(b*Q)
    for i in range(1, C-lower+2):
        if score >= U or sum(map(charge,range(C-i+1,C+1))) > room:
            break
        best = 0
        for l in range(lower+i-1,C+1):
            paid = sum(map(charge,range(l-i+1,l+1)))
            if paid <= room:
                q = bisect_right(following[l], room-paid)
                best = max(best, term(l,i-l%2+q))
        score += best
    return min(score, U)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    tables = check_tables("bounds.dat")
    nchecks = 0
    for line in sys.stdin:
        d,n,z,a,value = map(int,line.split())
        ref = tail(tables[d,n],z,a)
        assert ref == value, (line, ref)
        nchecks += 1
    assert nchecks == 315
    print(f"{nchecks} complete tail entries agree")
