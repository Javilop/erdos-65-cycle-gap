"""The finite three-branch argument. See the accompanying proof."""
from itertools import product

CELLS = range(4)
SUPPORTS = [frozenset(c for c in CELLS if mask >> c & 1)
            for mask in range(1, 16)]


def check_case(use_opposite, separation, small_third, exclude_one, matching=False, exclude_two=False):
    # Modes 0 and 1 use y = 2x and y = 2x+1. Mode 2 only assumes y > 2x.
    for arms in product(SUPPORTS, repeat=3):
        if separation and any(any((c ^ 3) in arm for c in arm) for arm in arms):
            continue
        left = [{c // 2 for c in arm} for arm in arms]
        right = [{c % 2 for c in arm} for arm in arms]
        # At minimum separation x, both labels must occur across the two families.
        if any(len(left[i] | right[i-1]) == 1 for i in range(3)):
            continue
        triples = []
        joined = [{} for _ in arms]
        conflicts = set()
        forbidden = False
        for triple in product(*arms):
            same = [i for i in range(3) if triple[i] // 2 == triple[i-1] % 2]
            if len(same) == 3:
                triples.append(triple)
            if use_opposite and not same:
                forbidden = True
                break
            if exclude_one and len(same) == 1:
                i = same[0]
                j = (i-1) % 3
                joined[i].setdefault((j, triple[j]), set()).add(triple[i])
                joined[j].setdefault((i, triple[i]), set()).add(triple[j])
            if exclude_two and len(same) == 2:
                mid = next(i for i in same if (i+1) % 3 in same)
                outer = [(i, triple[i]) for i in range(3) if i != mid]
                conflicts.add(tuple(outer))
        if forbidden:
            continue
        bounds = []
        for i, family in enumerate(arms):
            # Dynamic programming over subsets. We work in eighths of 2**k.
            limit = {frozenset(): 0}
            for cells in SUPPORTS:
                if not cells <= family:
                    continue
                a = {c // 2 for c in cells}
                b = {c % 2 for c in cells}
                exposed_left = len(a) == 1 and a <= right[i-1]
                exposed_right = len(b) == 1 and b <= left[(i+1) % 3]
                value = 4
                if exposed_left or exposed_right or (separation <= 1 and len(cells) == 1):
                    value = 2
                if (exposed_left and exposed_right and small_third) or (
                        any(cells <= group for group in joined[i].values())):
                    value = 1
                for part in limit:
                    if part and part < cells:
                        value = min(value, limit[part] + limit[cells - part])
                limit[cells] = value
            bounds.append(limit)

        def cover(rest, start):
            value = sum(d[part] for d, part in zip(bounds, rest))
            if matching:
                for j in range(start, len(triples)):
                    triple = triples[j]
                    if all(c in arm for c, arm in zip(triple, rest)):
                        reduced = [arm - {c} for arm, c in zip(rest, triple)]
                        value = min(value, 4 + cover(reduced, j+1))
            return value

        def worst(chosen):
            for x, y in conflicts:
                if x not in chosen and y not in chosen:
                    return max(worst(chosen | {x}), worst(chosen | {y}))
            # Cells of a chosen outer family have bound 1 when singled out.
            # Try all subsets, as a group bound might be better.
            def remove(rest, cells):
                if not cells:
                    return cover(rest, 0)
                (i, c), *others = cells
                fewer = list(rest)
                fewer[i] = rest[i] - {c}
                return min(remove(rest, others), 1 + remove(fewer, others))

            return remove(arms, sorted(chosen))

        conflicts = [edge for edge in sorted(conflicts)
                     if all(bounds[i][frozenset([c])] > 1 for i, c in edge)]
        count = worst(set())
        if count > 8:
            raise ArithmeticError((arms, count, use_opposite, separation,
                                   small_third, exclude_one))


if __name__ == '__main__':
    check_case(True, 0, True, False)
    check_case(True, 0, False, True)
    check_case(True, 2, False, False)
    check_case(False, 1, False, True)
    check_case(True, 0, False, False, matching=True)
    check_case(False, 0, True, True)
    check_case(False, 0, False, True, exclude_two=True)
    print('Three-branch patterns checked.')
