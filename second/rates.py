"""Generate integer upper bounds from the manuscript's tree inequality.
Only Python's exact integer and Fraction arithmetic are used.
"""
from fractions import Fraction as R
from pathlib import Path
C=416
J=180
S=1<<60
Dgrid={
 1:[125,132,138,143,147,150,153,156,159,162,165,168,170,172,174,176,178,180,182,184,186,188,190,192,194,196,198],
 2:[114,117,120,122,124,126,128,130,132,134,136,138,139,140],
 3:[108,110,112,114,116,118,120,121,122,123,124],
 5:[104,105,106,107,108,109,110,111,112,113,114,115,116],
}

def ceil(x):
    return -(-x.numerator // x.denominator)

def encode(x):
    assert x>0
    j=x.denominator.bit_length()-x.numerator.bit_length()+59
    assert j>0
    m=ceil(x*(1<<j))
    assert m<1<<62 and 0<j<1024
    return (m,j)

def factors(lam,D):
    gap=1+1/(1+2*sum((lam**-i for i in range(1,D)),R(0)))-lam
    if gap<=0:return
    yield f'{D} {int(100*lam)}'
    for length in range(5,C+J+1):
        m=length//2
        base=(lam-1)/(gap*(lam**m-1))
        general=base if length%2 else min(3*base/2,(lam-1)/(gap*(lam**(m-1)-1)))
        yield ' '.join(map(str,encode(base)+encode(general)))
    power=lam**(J//2)
    for w in range(J//2+1):
        if power>1<<w:
            factor=ceil((1<<24)*power/(power-(1<<w)))
        else:factor=0
        yield str(factor if factor<(1<<40) else 0)

if __name__=='__main__':
    with Path('bounds.dat').open('w',encoding='ascii') as f:
        print(C,J,S,file=f)
        for D,G in Dgrid.items():
            for n in G:
                for line in factors(R(n,100),D):
                    print(line,file=f)
