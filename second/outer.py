"""Exact rank bounds for the girths outside 7..67. Standard library only."""
from fractions import Fraction as F
from functools import lru_cache
from bisect import bisect_right
from itertools import accumulate, combinations
from math import ceil, lcm

TOTAL = F(2501, 10000)
UNIT = 10**24
BLOCK = 256


def require(ok, *data):
    if not ok:
        raise ValueError(data)


def cost(word):
    return sum((F(1, x) for x in word), F(0))


@lru_cache(None)
def charges(last):
    # All finite letter costs including the full input budget are integral.
    Q = lcm(10000, *range(1, 2 * last + 1))
    return Q, [0] + [Q // j for j in range(1, 2 * last + 1)]


def extra(w, start, upper, room):
    """Largest number of unknown even letters in [start,upper)."""
    k = 0
    for j in range(upper - 1 - (upper - 1) % 2, start - 1, -2):
        if room < w[j]:
            break
        room -= w[j]
        k += 1
    return k


def prefix_choices(w, a, end, room):
    """Maximal even exponent for each unknown rank ending at end."""
    even_count = 0
    for s in range(end, a - 1, -1):
        # The cheapest base is the interval [s,end].
        room -= w[s]
        if room < 0:
            return
        even_count += (s % 2 == 0)
        left = room
        score = even_count
        odd = s + (1 - s % 2)
        swap = s - 1 - (s - 1) % 2
        later = 2 * end - 2
        # Merge two nondecreasing sequences of upgrade costs. The last
        # letter stays fixed. Earlier odds alone may be exchanged.
        while True:
            change = w[swap] - w[odd] if odd < end and swap >= a else left + 1
            buy = w[later] if later > end else left + 1
            price = min(change, buy)
            if price > left:
                break
            if price == change:
                swap -= 2
                odd += 2
            else:
                later -= 2
            left -= price
            score += 1
        yield end - s + 1, score


@lru_cache(None)
def prices(lam, m):
    """1/(1+lam+...+lam^(m-1)), as numerator and denominator."""
    p, q = lam.numerator, lam.denominator
    return (p - q) * q**(m - 1), p**m - q**m


def ceil_div(x, y):
    return (x + y - 1) // y


def term(lam, length, k):
    """Rounded up, in units of 10^-24. Choose a depth for each letter."""
    def value(m, numerator=1, denominator=1):
        u, v = prices(lam, m)
        return ceil_div(u * UNIT * numerator << k, v * denominator)
    m = length // 2
    if length % 2 or k == 1:
        return value(m)
    return min(value(m, 3, 2), value(m - 1))


def infinite(lam, first, room, known_even):
    # One period, extended by comparison with a whole geometric series.
    c = 2*room - 2*room**2 + F(4, 3)*room**3
    advance = ceil(BLOCK*c)
    ratio = (1 << advance) / lam**(BLOCK // 2)
    if ratio >= 1:
        return UNIT
    y, z = c.numerator, c.denominator
    block = 0
    for length in range(first, first + BLOCK):
        k = known_even + y * length // z
        # Use the ordinary inequality throughout this part, even if k=1.
        u, v = prices(lam, (length - 1) // 2)
        block += ceil_div(u * UNIT << k, v)
    return ceil(block / (1 - ratio))


def candidates(a, room, last):
    Q, w = charges(last)
    require(Q % room.denominator == 0)
    bal = int(room * Q)
    # At a given rank a larger length and no more evens never helps
    # within each parity. Discard these dominated pairs.
    rows = {}
    seen = {}
    for length in range(a, last + 1):
        options = list(prefix_choices(w, a, length, bal))
        require(options == by_parity(w, a, length, bal), "rank", a, length)
        for rank, k in options:
            key = (rank, length % 2)
            if k > seen.get(key, -1):
                rows.setdefault(rank, []).append((length, k))
                seen[key] = k
    return rows


def gap(lam, d):
    r = sum((lam**-i for i in range(1, d)), F(0))
    return 1 + 1/(1+2*r) - lam


def by_parity(w, a, end, room):
    """Second optimizer. Enumerate the number of earlier even letters."""
    def sums(seq):
        return list(accumulate((w[x] for x in seq), initial=0))
    even = sums(range(end-1-(end-1)%2, a-1, -2))
    odd = sums(range(end-1-end%2, a-1, -2))
    future = sums(range(2*end-2, end, -2))
    result = {}
    room -= w[end]
    for e, first in enumerate(even):
        if first > room:
            break
        for o, second in enumerate(odd):
            rest = room-first-second
            if rest < 0:
                break
            after = bisect_right(future, rest)-1
            r = e+o+1
            k = e + int(end%2 == 0) + after
            result[r] = max(result.get(r, 0), k)
    return sorted(result.items())


CUTS = {1:384, 6:896, 7:896, 15:2048}
RATES = {1:(1500,1450,1940), 4:(1090,), 6:(1040,1080),
         7:(1090,), 9:(1040,), 15:(1030,)}
THREE = {(20,30),(20,32),(20,34),(20,36),(20,38),(22,28),(22,30)}


def deletion(paid, start):
    """Validate the gaps, parameter choices, edge and order bounds in C.3."""
    if paid == (4,):
        # The four-cycle class argument gives 5/4 times (n-2).
        require(start >= 10000 and start > 3*4+2)
        return 1,4
    if paid[:2] in ((6,12),(6,14),(6,16)):
        tail = paid[1:2]
        t = (paid[1]//2)-1
    elif paid[0:1] == (6,) and paid[1:] in THREE:
        tail = paid[1:]
        t = 4
    else:
        return 0,1
    j = 1+len(tail)
    after = paid[j] if j < len(paid) else start
    require(paid[0] == 6 and 6 > 2*2 and tail[0] > 2*6-2)
    require(tail[0] > 2*t*len(tail) and after > 2*tail[-1]-2)
    density = 2 * F(2,3) * F(t,t+1)
    d = ceil(1/(density-1))
    require(density >= 1+F(1,d) and after > 3*d+2)
    # At least four original letters, hence an actual letter after
    # these at most three deletions and order at least 'after'.
    require(j <= 3 and after > 2*(d+1))
    return j,d


def run_case(paid, start):
    room = TOTAL - cost(paid)
    require(0 < room <= TOTAL and tuple(sorted(set(paid))) == paid)
    require(start > (paid[-1] if paid else 0))
    a = max(start, ceil(1/room))
    drop,d = deletion(paid, a)
    keep = paid[drop:]
    E = sum(q%2 == 0 for q in keep)
    if d in (4,9):
        require(not keep and a == 10000 and room == F(1,10000))
        base,rows,first = [],{},a
    else:
        last = CUTS[d]
        first = last+1
        Q, w = charges(last)
        require(Q % room.denominator == 0 and (not paid or paid[-1] <= last))
        base = [(n, sum(q%2 == 0 and q < 2*n for q in keep) +
                 extra(w, a, 2*n, int(room*Q))) for n in keep]
        rows = candidates(a, room, last)
    for n in RATES[d]:
        lam = F(n, 1000)
        b = gap(lam, d)
        require(b > 0 and lam > 1)
        front = sum(term(lam, length, k) for length, k in base)
        finite = sum(max(term(lam, length, k+E) for length, k in row)
                     for row in rows.values())
        if front + finite >= b*UNIT:
            continue
        tail = infinite(lam, first, room, E)
        delta = (b*UNIT - (front + finite + tail)) // 1
        if delta > 0:
            s = ",".join(map(str,paid)) or "-"
            print(f"P={s} a={a} drop={drop} D={d} L={first} rate={n}/1000 "
                  f"ranks={len(rows)} margin={delta}")
            return delta
    raise ValueError(f"No certificate for {paid}, lower bound {start}")


def split(prefix, first, cutoff):
    possible = max(prefix[-1]+1, ceil(1/(TOTAL-cost(prefix))))
    require(first == possible and first <= cutoff, "bad split", prefix, first, possible)
    for q in range(first, cutoff):
        yield prefix+(q,), q+1
    yield prefix, cutoff


def cases():
    yield (4,), 5
    yield (5,), 6
    yield (), 68
    # The second letter after 6 exists and is at least 12.
    for p,s in split((6,), 12, 27):
        if len(p)==2 and p[1] in (16,20,22,26):
            lo,hi = {16:(48,80),20:(30,40),22:(27,32),26:(27,32)}[p[1]]
            yield from split(p,lo,hi)
        else:
            yield p,s


def rate_controls():
    # Direct summation of the exact geometric polynomials at sample lengths.
    for d, rates in RATES.items():
        for n in rates:
            lam = F(n, 1000)
            require(lam > 1 and gap(lam,d) > 0)
            for length in (5,6,13,44,68,93,222):
                for k in (1,2,5,19):
                    m = length // 2
                    ordinary = (1 << k) / sum(lam**i for i in range((length-1)//2))
                    bound = ordinary
                    if length % 2 == 0:
                        scale = F(3,2) if k>1 else F(1)
                        deep = scale * (1 << k) / sum(lam**i for i in range(m))
                        bound = min(ordinary, deep)
                    require(term(lam,length,k) == ceil(bound*UNIT), "depth", n,length,k)
    print("Geometric sums agree")


def controls():
    # Complete subset search includes each budget breakpoint and one unit below.
    _, w = charges(16)
    checks = 0
    for end in range(5,12):
        a = max(3, end-5)
        possible = list(range(a,end)) + list(range(end+1+(end+1)%2, 2*end, 2))
        tests = {}
        for n in range(len(possible)+1):
            for subset in combinations(possible,n):
                xs = (end,)+subset
                key = sum(w[x] for x in xs)
                r = 1+sum(x<end for x in xs)
                k = sum(x%2 == 0 for x in xs)
                tests.setdefault(key,[]).append((r,k))
        best = {}
        for cap in sorted(tests):
            for change in (-1,0):
                if change == 0:
                    for r,k in tests[cap]:
                        best[r] = max(best.get(r,0), k)
                target = sorted(best.items())
                require(list(prefix_choices(w,a,end,cap+change)) == target)
                require(by_parity(w,a,end,cap+change) == target)
                checks += 1
    print(f"Small exhaustive controls passed at {checks} budgets")


if __name__ == "__main__":
    rate_controls()
    controls()
    tests = list(cases())
    require(len(tests) == len(set(tests)) == 71)
    require(THREE <= {p[1:] for p,_ in tests if p[:1]==(6,)})
    margins = [run_case(p,s) for p,s in tests]
    print(f"PASS outer cases={len(tests)} min_margin={min(margins)} / {UNIT}")
