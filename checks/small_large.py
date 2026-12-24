"""Finite rational checks for the binary-tree capacity bounds. Python 3.10+."""
from bisect import bisect_right
import sys
from fractions import Fraction as F
from functools import lru_cache

SCALE = 10**12
EPS = F(1,10000)
Q = F(1,4) + EPS


def ceiling(x):
    return -(-x.numerator // x.denominator)


def cost(prefix):
    return sum((F(1,l) for l in prefix), F())


def room(B):
    return (B.numerator * SCALE) // B.denominator


def first(B):
    return ceiling(1/B)


def max_known_k(P, a, B, l):
    k = sum(x%2 == 0 and x<2*l for x in P)
    for x in reversed(range(a+(a%2), 2*l, 2)):
        if B < F(1,x):
            break
        k += 1
        B -= F(1,x)
    return k


@lru_cache(maxsize=256)
def ranks(B, a, limit):
    """Return pairs of length l and upper bounds on k by increasing tail rank.
    The fixed prefix is excluded from k here. All costs round down.
    """
    budget=room(B)
    w=[0]+[SCALE//i for i in range(1,2*limit+1)]
    ev=[0]*(2*limit+1)
    od=ev.copy()
    for i in range(a, 2*limit+1):
        ev[i]=ev[i-1]+(w[i] if i%2==0 else 0)
        od[i]=od[i-1]+(w[i] if i%2==1 else 0)
    out=[]
    for l in range(a,limit):
        # The i-1 earlier tail lengths must fit in [a,l).
        m=min(l-a, budget//w[l]-1)
        if m<0:
            continue
        even_count=l//2 - (a+1)//2 if l%2==0 else (l-1)//2 - (a+1)//2 + 1
        # Count even integers strictly below l.
        assert even_count==(l-1)//2-(a-1)//2
        odd_count=l-a-even_count
        e0=ev[l-1]
        o0=od[l-1]
        ec=[0]+[e0-ev[l-1-(l-1)%2-2*(u-1)-1] for u in range(1,min(m,even_count)+1)]
        oc=[0]+[o0-od[l-1-l%2-2*(u-1)-1] for u in range(1,min(m,odd_count)+1)]
        tail=[0]
        for j in range(2*l-2,l,-2):
            c=tail[-1]+w[j]
            if c>budget:
                break
            tail.append(c)
        best=[-1]*(m+1)
        for u,cu in enumerate(ec):
            for v,cv in enumerate(oc[:m-u+1]):
                r=budget-w[l]-cu-cv
                if r<0:
                    break
                t=bisect_right(tail,r)-1
                best[u+v]=max(best[u+v],(1-l%2)+u+t)
        out.append((l,best))
    return out


def leakage(lam, B, K, L):
    # For B<=0.2501 one has 1-exp(-2B) < 2/5, and always <=2B.
    c=min(F(2,5),2*B)
    # First round the slope up to limit the cost of the exact power check.
    c=F(ceiling(c*1000),1000)
    p,q=c.numerator,c.denominator
    # Rational b with b^(2q) >= 2^(2p)/lam^q. No floating roots.
    lo,hi=0,10000
    while lo+1<hi:
        mid=(lo+hi)//2
        if (F(mid,10000)**2*lam)**q >= 2**(2*p):
            hi=mid
        else:
            lo=mid
    b=F(hi,10000)
    if b>=1:
        return None
    return 2**K*lam**2*b**L/(1-b)


def test(P=(), a=3, budget=Q, D=1, rates=(), limit=340, show=True):
    assert P==tuple(sorted(set(P))) and a>max(P,default=0)
    B=budget-cost(P)
    assert B>0
    a=max(a, first(B))
    even=sum(x%2==0 for x in P)
    known=[(l,max_known_k(P,a,B,l)) for l in P]
    bounds=ranks(B,a,limit)
    best=F(10**99)
    for rate in rates:
        lam=F(rate,100)
        gap=1+F(1)/(1+2*sum(lam**(-i) for i in range(1,D)))-lam
        if gap<=0:
            continue
        err=leakage(lam,B,even,max(a,limit))
        if err is None:
            continue
        def term(l,k):
            m=(l-1)//2
            if l==6 and P[0]==6 and a>12:
                # The six-cycle refinement assumes no 8 or 10.
                assert 8 not in P and 10 not in P
                m=3
            return SCALE*2**k*(lam-1)/(lam**m-1)
        value=sum(ceiling(term(l,k)) for l,k in known)
        rank_max=[]
        for l, upper in bounds:
            base=term(l,even)
            if len(rank_max)<len(upper):
                rank_max.extend([0]*(len(upper)-len(rank_max)))
            for j,k in enumerate(upper):
                if k>=0:
                    rank_max[j]=max(rank_max[j],-(-(base.numerator<<k)//base.denominator))
        value+=sum(rank_max)
        result=(F(value,SCALE)+err)/gap
        if result<best:
            best=result
            opt=rate
            extra=err/gap
    if show or best>=1:
        print(P,'tail >=',a,'D',D,'lambda',opt,'/100', 'ratio <=',ceiling(best*10**6),'/10^6', 'leakage <=',ceiling(extra*10**6),'/10^6',flush=True)
    if best>=1:
        raise ArithmeticError((P,a,D,ceiling(best*10**6)))
    return best


def main():
    # The first graph has either no 4-cycle or a 4-cycle class deletion.
    test(a=68,rates=(194,),limit=280)
    test((5,),20,rates=(125,))
    # After the four-cycle deletion and after removing cycles of lengths 6 and 12.
    test(a=10000,budget=EPS,D=4,rates=(109,),limit=10000)
    test(a=10000,budget=EPS,D=9,rates=(104,),limit=10000)
    test((6,),27,rates=(147,))
    for l in range(13,27):
        if l in (14,16):
            continue
        if l not in (20,22,26):
            test((6,l),l+1,rates=(124,130,138,145))
            continue
        test((6,l),64,rates=(135,))
        for q in range(max(l+1,first(Q-cost((6,l)))),64):
            # Seven cases use the D=15 test after deleting short cycles.
            if l==20 and q in (30,32,34,36,38) or l==22 and q in (28,30):
                continue
            test((6,l,q),q+1,rates=(135,143,145),show=False)
    test(a=84,budget=F(1,84)+EPS,D=7,rates=(107,),limit=750)
    test(a=101,budget=F(1,48)+EPS,D=6,rates=(110,),limit=900)
    for q in range(48,101):
        test((q,),q+1,budget=F(1,48)+EPS,D=6,rates=((104,) if q==48 else (108,110)),limit=850,show=False)
    test(a=141,budget=F(2,285)+EPS,D=15,rates=(103,),limit=3200)
    print("All stated bounds passed.")


if __name__=="__main__":
    if not __debug__ or sys.version_info < (3,10):
        raise SystemExit("Use Python 3.10+ without -O.")
    main()
