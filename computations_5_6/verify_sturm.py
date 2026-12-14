"""Independent verification with exact Sturm sequences. Python standard library.
No imports from the search or Bernstein verifier; no interval subdivision.
"""
from fractions import Fraction as Q
from pathlib import Path
import json
import sys

B = Q(5, 6)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


# Polynomials in ascending coefficient order, over Q.
def trim(p):
    p = list(map(Q, p))
    while p and p[-1] == 0:
        p.pop()
    return tuple(p)


class Poly:
    def __init__(self, p):
        self.p = trim(p if isinstance(p, (tuple, list)) else (p,))

    def __add__(self, other):
        if not isinstance(other, Poly):
            other = Poly(other)
        a, b = self.p, other.p
        return Poly(tuple((a[i] if i < len(a) else 0) +
                          (b[i] if i < len(b) else 0)
                          for i in range(max(len(a), len(b)))))

    __radd__ = __add__

    def __neg__(self):
        return Poly(tuple(-x for x in self.p))

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        if not isinstance(other, Poly):
            other = Poly(other)
        if not self.p or not other.p:
            return Poly(0)
        out = [Q(0)] * (len(self.p) + len(other.p) - 1)
        for i, x in enumerate(self.p):
            for j, y in enumerate(other.p):
                out[i+j] += x*y
        return Poly(out)

    __rmul__ = __mul__

    def __call__(self, x):
        result = Q(0)
        for c in reversed(self.p):
            result = result*x + c
        return result

    def derivative(self):
        return Poly(tuple(i*c for i, c in enumerate(self.p) if i))

    def remainder(self, divisor):
        a, b = list(self.p), divisor.p
        require(bool(b), 'division by zero polynomial')
        while len(a) >= len(b):
            d = len(a)-len(b)
            c = a[-1]/b[-1]
            for i in range(len(b)):
                a[d+i] -= c*b[i]
            a = list(trim(a))
        return Poly(a)


def variations(seq, x):
    signs = [(f(x) > 0) - (f(x) < 0) for f in seq if f(x) != 0]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def strictly_positive(f, left, right):
    require(left <= right, 'inverted interval')
    if f(left) <= 0 or f(right) <= 0:
        return False
    if left == right or len(f.p) == 1:
        return True
    seq = [f, f.derivative()]
    while seq[-1].p:
        r = -seq[-2].remainder(seq[-1])
        if not r.p:
            break
        seq.append(r)
    # Sturm counts distinct roots, including roots of even multiplicity.
    return variations(seq, left) == variations(seq, right)


def check(data):
    expected = {str(n) for n in range(3, 20)} | {'common'}
    require(set(data) == expected, 'degree coverage')
    checks = 0
    nonempty = 0
    for key in [str(n) for n in range(3, 20)] + ['common']:
        common = key == 'common'
        N = 100 if common else int(key)
        V = Q(1, 20) if common else Q(1, N)
        goal = (2*B-1-(0 if common else V))/3
        require(bool(data[key]), 'empty certificate')
        previous = Q(0)
        for s_text, slopes in data[key]:
            s = Q(s_text)
            require(0 <= s <= previous, 'unjustified trial lower bound')
            require(len(slopes) == N, 'incomplete partition')
            require(all(type(u) is int and 0 <= u <= 4500 for u in slopes),
                    'invalid slope')
            require(slopes == sorted(slopes), 'nonconvex trial')
            P = Q(0)
            for i, slope in enumerate(slopes, 1):
                W = Q(slope, 10000)
                P += W/N
                if W == 0:
                    continue
                t = Q(i, N)
                z = 1-Q(i-1 if common else i, N)
                H0, H1 = 1+s, 1+s+V
                D, c = H0-B, 1-W
                A = 2*(2*s+1-B-z-P-B*W)+z*c
                require(A > 0, 'nonpositive A')
                y = Poly((0, 1))
                L = (H1*c-2*D)*y-H1*A
                if L(z) < 0:
                    continue
                a = H1*c-2*D
                require(a > 0 and H0 > z, 'denominator sign')
                left = H1*A/a
                require(0 < left <= z, 'invalid interval')
                h = t-P/W
                require(0 <= h <= t, 'invalid supporting line')
                R = B*W/(B+V)

                def J(hh):
                    return 2*y*(z+y-2*s+(2-z-y-2*hh)*R)-(z+y)*(c*y-A)

                f = (H0-y)*J(h)-2*y*L
                g = B*J(h)-(2-z-y-2*h)*L
                g0 = B*J(0)-(2-z-y+2*V)*L
                require(len(f.p) <= 4 and len(g.p) <= 3 and len(g0.p) <= 3,
                        'unexpected degree')
                for name, poly in [('F', f), ('G', g), ('G0', g0)]:
                    require(strictly_positive(poly, left, z),
                            f'{key}: failed {name} at step {i}, s={s}')
                    checks += 1
                nonempty += 1
            previous = P
        require(previous > goal, 'terminal bound insufficient')
        print(key, 'PASS', 'terminal=', previous)
    print(f'Sturm verification: {checks} polynomial tests on {nonempty} nonempty intervals.')
    print('All degrees covered; certificate accepted.')


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('certificate.json')
    check(json.loads(path.read_text()))
