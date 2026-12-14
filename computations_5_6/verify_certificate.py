"""Independent exact verifier. No search and no third-party dependencies."""
from fractions import Fraction as Q
from pathlib import Path
import json

B, S = Q(5, 6), 10000

def require(condition):
    if not condition:
        raise ValueError('Certificate rejected')

def positive(F, a, b, depth=0):
    # Four exact values determine the cubic on [a,b].
    f0, f3 = F(a), F(b)
    if min(f0, f3) <= 0:
        return False
    x = 27*F((2*a+b)/3) - 8*f0 - f3
    y = 27*F((a+2*b)/3) - f0 - 8*f3
    if min(2*x-y, 2*y-x) > 0:
        return True
    if depth >= 12:
        return False
    m = (a+b)/2
    return positive(F, a, m, depth+1) and positive(F, m, b, depth+1)

def test(s, N, i, P, W, V, individual):
    t = Q(i, N)
    z = 1 - (t if individual else Q(i-1, N))
    A = 2*(2*s+1-B-z-P-B*W) + z*(1-W)
    require(A > 0)
    H0, D, c = 1+s, 1+s-B, 1-W
    H = H0+V
    a = H*c-2*D
    if a*z < H*A:
        return
    require(a > 0 and H0 > z)
    l = H*A/a
    h = t-P/W
    require(0 <= h <= t)
    R = B*W/(B+V)
    L = lambda y: a*y-H*A
    J = lambda y, h: (2*y*(z+y-2*s+(2-z-y-2*h)*R)
                      -(z+y)*(c*y-A))
    require(positive(lambda y: (H0-y)*J(y,h)-2*y*L(y), l,z))
    require(positive(lambda y: B*J(y,h)-(2-z-y-2*h)*L(y), l,z))
    require(positive(lambda y: B*J(y,0)-(2-z-y+2*V)*L(y), l,z))

def verify(path):
    data = json.loads(Path(path).read_text())
    require(set(data) == {str(n) for n in range(3,20)} | {'common'})
    for key in [str(n) for n in range(3,20)] + ['common']:
        individual = key != 'common'
        N = int(key) if individual else 100
        V = Q(1,N) if individual else Q(1,20)
        target = (2*B-1-(V if individual else 0))/3
        last, count = Q(0), 0
        for s0, row in data[key]:
            s = Q(s0)
            require(0 <= s <= last and len(row) == N)
            P, prev = Q(0), 0
            for i, wi in enumerate(row,1):
                require(type(wi) is int and prev <= wi <= 4500)
                W = Q(wi,S)
                P += W/N
                if W:
                    test(s,N,i,P,W,V,individual)
                    count += 1
                prev = wi
            last = P
        require(last > target)
        print(key, 'PASS', 'trials=',len(data[key]),
              'positive strips=',count,'terminal=',last)
    print('All degrees covered; certificate accepted.')

if __name__ == '__main__':
    import sys
    default = Path(__file__).with_name('certificate.json')
    verify(sys.argv[1] if len(sys.argv)>1 else default)
