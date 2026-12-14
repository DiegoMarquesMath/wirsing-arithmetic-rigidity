from fractions import Fraction as Q
from functools import reduce
from math import lcm
B=Q(5,6)
S=10000

def pos(coeff,l,u,depth=0):
    # coeff ascending. Homogeneous integer evaluation of P and P' at rationals; pad degree 3.
    den=lcm(*(x.denominator for x in coeff)); a,b,c,d=[int(x*den) for x in coeff]
    def eval_at(x):
        p,q=x.numerator,x.denominator
        return ((d*p+c*q)*p+b*q*q)*p+a*q*q*q, (3*d*p+2*c*q)*p+b*q*q
    def test(l,u,depth):
        fl,dl=eval_at(l);fu,du=eval_at(u)
        if min(fl,fu)<=0:return False
        e=u-l
        if 3*fl*e.denominator+dl*l.denominator*e.numerator>0 and 3*fu*e.denominator-du*u.denominator*e.numerator>0:return True
        if depth==10:return False
        m=(l+u)/2
        return test(l,m,depth+1) and test(m,u,depth+1)
    return test(l,u,depth)

def accept(s,N,i,psum,Wint,V,individual):
    w=Q(Wint,S); P=Q(psum+Wint,S*N); t=Q(i,N);z=1-(t if individual else Q(i-1,N));
    A=2*(2*s+1-B-z-P-B*w)+z*(1-w)
    if A<=0:return False
    H0=1+s; H=H0+V; D=H0-B; c=1-w
    a=H*c-2*D; b=-H*A
    if a*z+b<0:return True
    if a<=0:return False
    l=-b/a
    if H0<=z:return False
    h=t-P/w
    if h<0:return False # not needed for monotone trials
    r=B*w/(B+V)
    # 4y times core, using h or zero.
    def j(h):return (z*A,2*(z-2*s+(2-z-2*h)*r)-z*c+A,2*(1-r)-c)
    j0,j1,j2=j(h)
    F=(H0*j0,H0*j1-j0-2*b,H0*j2-j1-2*a,-j2)
    if not pos(F,l,z):return False
    def K(h,V):
        j0,j1,j2=j(h); k=2-z-2*h+2*V
        return (B*j0-k*b,B*j1-k*a+b,B*j2+a,Q(0))
    return pos(K(h,0),l,z) and pos(K(0,V),l,z)

def trial(s,N,V,individual):
    psum=0; slopes=[]
    for i in range(1,N+1):
        lo,hi=0,4500+1
        while hi-lo>1:
            m=(lo+hi)//2
            if accept(s,N,i,psum,m,V,individual):lo=m
            else:hi=m
        if slopes and lo<slopes[-1]:
            # want nondecreasing; in fixed degrees not necessary for first failure but h>=0 needed.
            if not accept(s,N,i,psum,slopes[-1],V,individual):raise ValueError(('slope decrease',s,N,i,lo,slopes[-1]))
            lo=slopes[-1]
        psum+=lo;slopes.append(lo)
    return Q(psum,S*N),slopes

def run(N,V,individual):
    s=Q(0); target=(2*B-1-(V if individual else 0))/3
    trace=[]
    for step in range(100):
        p,slopes=trial(s,N,V,individual)
        trace.append((str(s),slopes))
        if p>target:return step+1,s,p,trace
        sn=Q((p*S).__floor__(),S)
        if sn<=s:raise ValueError(('stuck',N,s,p))
        s=sn
    raise ValueError('no certificate')
if __name__=='__main__':
 import json,time
 cert={};st=time.monotonic()
 for n in range(3,20):
    k,s,p,tr=run(n,Q(1,n),True); print(n,k,s,p,float(p),flush=True);cert[str(n)]=tr
 N=100;k,s,p,tr=run(N,Q(1,20),False);print('common',N,k,s,p,float(p),flush=True);cert['common']=tr
 with open('certificate.json','w') as f:json.dump(cert,f,separators=(',',':'))
 print('seconds',time.monotonic()-st)
