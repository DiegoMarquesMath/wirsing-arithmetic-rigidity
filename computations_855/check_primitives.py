#!/usr/bin/env python3
"""Audit elementary certificate primitives. Does not verify the 0.855 theorem."""
from fractions import Fraction as F
from math import comb
from bernstein import bernstein_coefficients,cubic_unnormalized,verify_tree

def multiply(a,b):
    result=[F()]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            result[i+j]+=x*y
    return result

def power(a,n):
    result=[F(1)]
    for _ in range(n):
        result=multiply(result,a)
    return result

def check_cubic_identity():
    # Basis polynomials suffice by linearity. Compare polynomial coefficients,
    # rather than relying on a numerical grid of sample points.
    for a,b in [(F(-2,3),F(7,5)),(F(0),F(1)),(F(3,7),F(3,7))]:
        for degree in range(4):
            coefficients=[F(int(i==degree)) for i in range(4)]
            expected=power([a,b-a],degree)+[F()]*(3-degree)
            c=cubic_unnormalized(coefficients,a,b)
            actual=[F()]*4
            for k,coef in enumerate(c):
                basis=multiply(power([0,1],k),power([1,-1],3-k))
                for i,v in enumerate(basis):
                    actual[i]+=coef*v
            assert actual==expected

def check_tensor_and_cover():
    p={(0,0):F(9,16),(1,0):-1,(2,0):1,(0,1):-1,(0,2):1}
    box=[(0,1),(0,1)]
    leaf={'positive':True}
    assert not verify_tree(p,box,leaf)
    half={'axis':1,'split':'1/2','left':leaf,'right':leaf}
    tree={'axis':0,'split':'1/2','left':half,'right':half}
    assert verify_tree(p,box,tree)
    assert not verify_tree({(0,):F(-1)},[(0,1)],leaf)
    for bad in [dict(tree,split='0'),dict(tree,split='2')]:
        try:
            verify_tree(p,box,bad)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid subdivision was accepted.')

def check_integer_bounds_and_counts():
    S,A=240000,4000000
    assert 10**5*S**6 < 2**127-1
    assert 2*(32*A*A)**2*A < 2**127-1
    assert 32*A*A < 2**63-1
    assert (100*A)**2 < 2**63-1
    assert 16314+16246==32560
    assert 2016085+2028610==4044695

if __name__=='__main__':
    check_cubic_identity()
    check_tensor_and_cover()
    check_integer_bounds_and_counts()
    print('PASS: exact Bernstein identities, subdivision checks, and stated magnitude/count arithmetic.')
    print('Scope: these auxiliary checks do not replace the complete 0.855 comparison replay.')
