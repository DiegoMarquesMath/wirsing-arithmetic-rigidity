#!/usr/bin/env python3
"""Exact polynomial positivity on rational boxes.

Independent audit primitive, not a replacement for the missing 0.855 certificate.
Uses only the Python standard library and arbitrary-precision integers.
"""
from fractions import Fraction
from itertools import product
from math import comb


def rational(value):
    if isinstance(value, float):
        raise TypeError('Use integer or rational-string inputs, never binary floats.')
    return Fraction(value)


def bernstein_coefficients(terms, bounds):
    """Tensor Bernstein coefficients on a box.

    terms maps a tuple of nonnegative exponents to an exact coefficient.
    bounds is a nonempty sequence of ordered rational endpoint pairs.
    """
    box=[(rational(a),rational(b)) for a,b in bounds]
    if not box or any(a>b for a,b in box):
        raise ValueError('Invalid rational box.')
    dimension=len(box)
    cleaned={}
    for powers,coef in terms.items():
        if len(powers)!=dimension or any(not isinstance(e,int) or e<0 for e in powers):
            raise ValueError('Invalid monomial exponent.')
        c=rational(coef)
        if c:
            cleaned[tuple(powers)]=cleaned.get(tuple(powers),Fraction())+c
    if not cleaned:
        return {(0,)*dimension:Fraction()}
    degrees=tuple(max(p[i] for p in cleaned) for i in range(dimension))
    transformed={}
    for powers,coefficient in cleaned.items():
        for indices in product(*(range(e+1) for e in powers)):
            c=coefficient
            for e,k,(a,b) in zip(powers,indices,box):
                c*=comb(e,k)*a**(e-k)*(b-a)**k
            transformed[indices]=transformed.get(indices,Fraction())+c
    result={}
    for beta in product(*(range(d+1) for d in degrees)):
        c=Fraction()
        for alpha,coefficient in transformed.items():
            if all(a<=b for a,b in zip(alpha,beta)):
                term=coefficient
                for a,b,d in zip(alpha,beta,degrees):
                    term*=Fraction(comb(b,a),comb(d,a))
                c+=term
        result[beta]=c
    return result


def verify_tree(terms,bounds,tree):
    """Verify all leaves of an exact subdivision tree.

    A leaf is {"positive": true}. An internal node is
    {"axis": i, "split": rational, "left": node, "right": node}.
    Children always cover the parent, because their boxes are reconstructed here.
    A nonpositive Bernstein coefficient rejects a leaf (inconclusive, not false).
    """
    box=[(rational(a),rational(b)) for a,b in bounds]
    if tree=={'positive':True}:
        return all(c>0 for c in bernstein_coefficients(terms,box).values())
    if not isinstance(tree,dict) or set(tree)!={'axis','split','left','right'}:
        raise ValueError('Malformed subdivision node.')
    axis=tree['axis']
    if not isinstance(axis,int) or not 0<=axis<len(box):
        raise ValueError('Invalid split axis.')
    split=rational(tree['split'])
    a,b=box[axis]
    if not a<split<b:
        raise ValueError('A subdivision must use a strict interior point.')
    left=box.copy();right=box.copy()
    left[axis]=(a,split);right[axis]=(split,b)
    return verify_tree(terms,left,tree['left']) and verify_tree(terms,right,tree['right'])


def cubic_unnormalized(coefficients,a,b):
    """The dossier's four unnormalized cubic Bernstein coefficients."""
    if len(coefficients)>4:
        raise ValueError('Degree exceeds three.')
    p=[rational(x) for x in coefficients]+[Fraction()]*(4-len(coefficients))
    a,b=rational(a),rational(b)
    if a>b:
        raise ValueError('Reversed interval.')
    def value(x):
        return sum(c*x**i for i,c in enumerate(p))
    def derivative(x):
        return sum(i*p[i]*x**(i-1) for i in range(1,4))
    return (value(a),3*value(a)+(b-a)*derivative(a),
            3*value(b)-(b-a)*derivative(b),value(b))
