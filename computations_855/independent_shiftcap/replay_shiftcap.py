#!/usr/bin/env python3
"""Exact, independent replay of the amplified ordinary-exponent certificates.

Input CERT lines contain accepted boxes emitted by shiftcap_trace.cpp.
This replay evaluates the real formula using fractions.Fraction, checks
all sixteen corners, proves interval coverage at each small-degree cell,
and verifies the elementary square-root criterion at larger degrees.
It does not call the original C++ point routine or use floating point.
"""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
from collections import defaultdict
import argparse, ast, hashlib, json, time

S=1000
E=8
T=1000
ALLOWED_J={2,1,3,4,5,6,8,10,12,16,20,24,32,48}
ALLOWED_L={0,8,4,2,6,1,3,5,7}

def read_table(path):
    text=Path(path).read_text()
    body=text[text.index('{'):text.rindex('}')+1]
    matrix=ast.literal_eval(body.replace('{','[').replace('}',']'))
    assert len(matrix)==13 and all(len(row)==351 for row in matrix)
    assert all(row[0]==0 and all(0<=x<S for x in row) for row in matrix)
    assert all(all(a<=b for a,b in zip(row,row[1:])) for row in matrix)
    return matrix

def psi(mu,c):
    if c<=0:return F(0)
    if c>=2*mu:return c-mu
    assert mu>0
    return c*c/(4*mu)

def check_box(data, Bint, Vint):
    h,k,m,r,z,J,L,p,pn,pd=data
    assert 1060<=h<k<=1190 and k-h==10 and h%10==0
    assert 1<=m<=140 and 0<=r<z<=Bint
    assert J in ALLOWED_J and L in ALLOWED_L and 0<=p<=T
    B,V=F(Bint,S),F(Vint,S)
    alpha,tau=F(L,E),F(p,T)
    phi=alpha*(B-F(z,S))*(F(k,S)+V)/((B+V)*J*(F(k-z,S)))
    assert phi==F(pn,pd) and 0<=phi<1
    cmin=(1+V)/(2*(B+V))
    minimum=None
    for HH in (h,k):
      H=F(HH,S)
      for vv in (0,Vint):
        v=F(vv,S)
        for rr in (r,z):
          rv=F(rr,S)
          rho=rv+v
          eta=alpha*(B-rv)
          gg=(rho+J*(B-rv)-eta)/(H-B)
          qq=(H+v)*gg+J*rho
          ee=eta/(B+v)
          assert gg>=0 and qq>=0
          left=J*(1-rv)-(H-1)*gg-(1+v)*ee+cmin*(2*tau*rho-tau*tau*qq)+v*rv/(2*(B+V))
          # At mu=0, Psi_0 is independent of the shift index.
          zero_right=(1-phi)*J*max(F(0),1+v-2*rho)
          margin=left-zero_right
          assert margin>0,(data,HH,vv,rr,0,margin)
          minimum=margin if minimum is None else min(minimum,margin)
          mu=F(m,S)
          total=sum((psi(mu,1+v-2*rho+mu*(J+gg-2*j)) for j in range(J)),F(0))
          margin=left-(1-phi)*total
          assert margin>0,(data,HH,vv,rr,m,margin)
          minimum=min(minimum,margin)
    return minimum

def large_bound(m,B):
    P=10**6
    for x in range(B+1,S):
        if S-x>=m:return x
        rad1=(S-x)*P*P
        rad2=(S+x-2*B)*P*P
        s1=isqrt(rad1//m);s2=isqrt(rad2//m)
        assert s1*s1*m<=rad1<(s1+1)*(s1+1)*m
        assert s2*s2*m<=rad2<(s2+1)*(s2+1)*m
        aa=P-s1;cc=max(0,P-s2)
        if 2*(x-B)*P*P>m*(aa*aa+cc*cc):return x
    raise AssertionError(('no large-degree certificate',m,B))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--b',type=int,default=855)
    ap.add_argument('--vm',type=int,required=True)
    ap.add_argument('--trace',required=True)
    ap.add_argument('--table',required=True)
    ap.add_argument('--reference')
    ap.add_argument('--output',required=True)
    args=ap.parse_args()
    assert args.b in (855,860) and args.vm in (17,50)
    table=read_table(args.table)
    if args.reference: assert table==read_table(args.reference)
    cover=defaultdict(list)
    count=0; minimum=None
    for line in Path(args.trace).read_text().splitlines():
        if not line.startswith('CERT '):continue
        data=tuple(map(int,line.split()[1:]))
        assert len(data)==10
        mm=check_box(data,args.b,args.vm)
        minimum=mm if minimum is None else min(minimum,mm)
        h,k,m,r,z,*_=data
        cover[(h,m)].append((r,z))
        count+=1
        if count%2000==0:print(f'validated {count} boxes',flush=True)
    for row,h in enumerate(range(1060,1190,10)):
      for m in range(1,141):
        bound=table[row][m]
        assert bound<=args.b
        edge=bound
        for a,b in sorted(cover[(h,m)]):
            if b<edge:continue
            assert a<=edge,(row,m,bound,'gap',edge,a,b)
            edge=max(edge,b)
        assert edge>=args.b,(row,m,bound,'uncovered',edge)
    large={m:large_bound(m,args.b) for m in range(141,351)}
    assert all(table[row][m]>=large[m] for row in range(13) for m in range(141,351))
    hashes={key:hashlib.sha256(Path(path).read_bytes()).hexdigest() for key,path in
            [('table',args.table),('trace',args.trace)]}
    result={'B':str(F(args.b,1000)),'v_max':str(F(args.vm,1000)),
            'accepted_boxes':count,'corners_checked':16*count,
            'small_cells_with_complete_coverage':13*140,
            'larger_degree_criteria':len(large),
            'table_shape':[13,351],
            'exact_minimum_corner_margin':str(minimum),
            'matches_supplied_table':bool(args.reference),
            'all_checks_passed':True,'sha256':hashes}
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
