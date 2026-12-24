"""Small exact divisor lemma for the equality boundary of Erdős 65(ii)."""
from itertools import combinations
from fractions import Fraction

R = 1_200_000_000_000
divisors = {2**i * 3**j * 5**k for i in range(14)
            for j in range(2) for k in range(12)}
if R != 2**13 * 3 * 5**11 or len(divisors) != 336:
    raise ArithmeticError('factorisation check')
D = {x for x in divisors if x >= 5}
candidates = []
for a in sorted(D):
    later = sorted(b for b in D if b > a and b-a+2 in D)
    for b, c in combinations(later, 2):
        lengths = {a, b, c, b-a+2, c-a+2, c-b+4, a+c-b}
        if lengths <= D:
            mass = sum(Fraction(1,q) for q in lengths)
            candidates.append((mass, a, b, c))
            print((a, b, c), sorted(lengths), mass)
            if mass <= Fraction(1,4):
                raise ArithmeticError('insufficient lower bound')
if len(candidates) != 16 or min(candidates)[0] != Fraction(201,800):
    raise ArithmeticError('unexpected audit totals')
print('Passed. 332 divisors at least five, 16 triples, minimum 201/800.')
