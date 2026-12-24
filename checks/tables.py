"""Generate conservative integer upper bounds, checked by exact arithmetic."""
from fractions import Fraction as F
from functools import lru_cache

L = 380
UNIT = 1 << 50
D_RANGE = {
    1: (121,130,140,150,155,160,165,170,173,176,179,182,184,186,188,190,192,194,196,198),
    2: (121,125,128,131,134,137,139),
    3: (113,117,120,122),
    5: (107,109,111,113),
}


def ceil(x):
    return -(-x.numerator // x.denominator)


@lru_cache(maxsize=10000)
def power(m):
    return m**2000


def upper_tail(rate, gap, z):
    b = F(z, 1000)
    slope = 2*b - 2*b**2 + F(4,3)*b**3
    p = ceil(1000*slope)
    # Find the first m with (rate * (m/10000)^2)^1000 >= 2^(2p).
    dividend = ((rate.denominator * 10**8)**1000) << (2*p)
    divisor = rate.numerator**1000
    target = (dividend + divisor - 1) // divisor
    lo, hi = 0, 10000
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if power(mid) >= target:
            hi = mid
        else:
            lo = mid
    m = hi
    if m >= 10000:
        return UNIT
    r = F(m, 10000)
    bound = F(3,2) * rate**2 * r**(L+1) / ((1-r)*gap)
    return min(UNIT, ceil(UNIT*bound))


def output():
    print(L, UNIT, sum(map(len, D_RANGE.values())))
    for d, rates in D_RANGE.items():
        for number in rates:
            r = F(number, 100)
            gap = 1 + 1/(1 + 2*sum((r**(-i) for i in range(1,d)), F())) - r
            if gap <= 0:
                raise ArithmeticError((d, r))
            print(d, number)
            print(*(upper_tail(r, gap, z) for z in range(1,251)))
            for l in range(5,L+2):
                count = F(3,2) if l%2==0 else F(1)
                exact = UNIT*count*(r-1)/((r**(l//2)-1)*gap)
                # Round up once, with enough extra bits to preserve tiny coefficients.
                exp = max(0, 60 + exact.denominator.bit_length() - exact.numerator.bit_length())
                mantissa = ceil(exact*(1<<exp))
                if not 0 < mantissa < (1<<62):
                    raise ArithmeticError('mantissa overflow')
                print(mantissa, exp)


if __name__ == '__main__':
    output()
