"""Reproduce the two C.3 partitions and their common refinement.

Run after both computations. Neither verifier calls this reporting script.
"""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from math import ceil
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
TOTAL = F(2501, 10000)
PAIRS = {(20, q) for q in range(30, 39, 2)} | {(22, 28), (22, 30)}
LOW = {16: 48, 20: 30, 22: 27, 26: 27}
OLD = {16: 101, 20: 64, 22: 64, 26: 64}
NEW = {16: 80, 20: 40, 22: 32, 26: 32}


def amount(p):
    return TOTAL - sum((F(1, x) for x in p), F())


def word(p):
    return ",".join(map(str, p)) or "-"


def original():
    """Observe the original calls, forcing only the optional printing."""
    src = runpy.run_path(str(ROOT / "checks/small_large.py"))
    test = src["test"]
    results = {}

    def record(P=(), a=3, budget=TOTAL, D=1, rates=(), limit=340, show=True):
        out = StringIO()
        with redirect_stdout(out):
            ratio = test(P, a, budget, D, rates, limit, True)
        rate = int(out.getvalue().split("lambda ")[1].split()[0])
        b = budget - TOTAL + amount(P)
        low = max(a, ceil(1 / b))
        key = (D, P, a)
        assert rate in rates and ratio < 1 and key not in results
        results[key] = (len(results)+1, word(P), low, b, max(low, limit),
                        rate, ceil(10**6 * ratio))

    # Change only this private namespace. The source files are never edited.
    ns = src["main"].__globals__
    ns["test"] = record
    try:
        with redirect_stdout(StringIO()):
            src["main"]()
    finally:
        ns["test"] = test
    assert len(results) == 174
    return results


def second():
    src = runpy.run_path(str(ROOT / "second/outer.py"))
    results = {}
    for p, start in src["cases"]():
        b = amount(p)
        low = max(start, ceil(1/b))
        with redirect_stdout(StringIO()) as out:
            margin = src["run_case"](p, start)
        fields = dict(x.split("=") for x in out.getvalue().strip().split())
        assert (p, start) not in results
        assert int(fields["margin"]) == margin > 0
        assert word(p) == fields["P"] and int(fields["a"]) == low
        results[p, start] = (len(results)+1, word(p), low, b, int(fields["D"]),
                             int(fields["drop"]), fields["L"], fields["rate"], margin)
    assert len(results) == 71
    return results


def regions(cuts):
    """Use actual pre-deletion letters, plus a lower cutoff for the rest."""
    yield (4,), 5
    yield (5,), 6
    yield (), 68
    assert ceil(1 / amount((6,))) == 12
    for l in range(12, 27):
        p = (6, l)
        if l not in cuts:
            yield p, l+1
        else:
            assert max(l+1, ceil(1 / amount(p))) == LOW[l]
            for q in range(LOW[l], cuts[l]):
                yield p+(q,), q+1
            yield p, cuts[l]
    yield (6,), 27


def first_key(p, start):
    if p == (4,):
        return 4, (), 10000
    if p == (5,):
        return 1, p, 20
    if p == (6, 12):
        return 9, (), 10000
    if p == (6, 14):
        return 7, (), 84
    if p[:2] == (6, 16):
        return 6, p[2:], start
    if p[:1] == (6,) and p[1:] in PAIRS:
        return 15, (), 141
    return 1, p, start


def second_key(p, start):
    # Each old q-tail and each exact q above the new cut lie in that new tail.
    if len(p) >= 2 and p[1] in NEW:
        high = NEW[p[1]]
        assert high < OLD[p[1]]
        if len(p) == 2 or p[2] >= high:
            return p[:2], high
    return p, start


def main():
    if not __debug__:
        raise SystemExit("Run without -O.")
    left, right = original(), second()
    fine = list(regions(OLD))
    assert len(set(fine)) == len(fine) == 180
    assert set(regions(NEW)) == set(right)
    seen, visited, pairs, rows = set(), set(), set(), []
    for p, start in fine:
        k, h = first_key(p, start), second_key(p, start)
        D, retained, _ = k
        u, v = left[k], right[h]
        actual = amount(p)
        a = max(start, ceil(1 / actual))
        # The entire cell is covered by the first call. For D=15 the
        # surviving spectrum is allowed the largest of the seven budgets.
        assert actual > 0 and u[2] <= a and actual <= u[3]
        if D == 15:
            pairs.add(p[1:])
            assert not retained and u[2] == 141 and u[3] == F(2,285)+F(1,10000)
        else:
            assert actual == u[3] and u[2] == a
        # The second call charges just its own prefix. A grouped cell
        # leaves q in the tail and has enough budget to pay for it.
        q, lower = h
        assert p[:len(q)] == q and v[3] == amount(q) and v[4] == D
        assert q[v[5]:] == retained[:len(q)-v[5]] and p[v[5]:] == retained
        if p == q:
            assert v[2] <= a and lower <= start
        else:
            assert len(p) == len(q)+1 and p[-1] >= v[2] >= lower
            assert v[3] == actual + F(1, p[-1])
        seen.add(k)
        visited.add(h)
        rows.append([word(p), start, D, *u, *v[:4], *v[5:]])
    assert seen == set(left) and visited == set(right) and pairs == PAIRS
    print("paid\tstart\tD\told_id\told_keep\told_a\told_b\told_L0\told_rate_100"
          "\told_ratio_up_1e6\tnew_id\tnew_paid\tnew_a\tnew_b\tnew_drop"
          "\tnew_L\tnew_rate\tnew_margin_down_1e24")
    for row in rows:
        print(*row, sep="\t")


if __name__ == "__main__":
    main()
