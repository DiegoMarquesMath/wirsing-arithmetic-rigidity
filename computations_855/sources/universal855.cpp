// Finite degree comparison for 855/1000.
// The sign tests in Test are adapted from pivot_check.cpp.
#include <algorithm>
#include <vector>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include "shiftcap855_17.h"
#include "shiftcap855_50.h"
using namespace std;
using I=__int128;
// S is the denominator for the independent variables. All divisions are integral.
constexpr int S=240000; int VMAX=0,VMIN=0; constexpr int BB0=8550;
// A polynomial value and its derivative in y. The scales differ by a factor S.
struct J {
 I x,d;
 J(I x=0,I d=0):x(x),d(d){}
 J operator+(J b)const{return {x+b.x,d+b.d};}
 J operator-(J b)const{return {x-b.x,d-b.d};}
 J operator*(J b)const{return {x*b.x,d*b.x+x*b.d};}
 friend J operator*(I a,J b){return {a*b.x,a*b.d};}
 friend J operator+(I a,J b){return {a+b.x,b.d};}
 friend J operator-(I a,J b){return {a-b.x,-b.d};}
 // Endpoint value and adjacent cubic Bernstein coefficient.
 bool positive(I diff)const{return x>0 && 3*x+diff*d>0;}
};
#include <cmath>
#include <cassert>
// Fixed-point estimates for the prefix comparison.
using L=long long;
constexpr L A=4000000;
inline L up(I a,I b){return a<=0 ? L(a/b) : L((a+b-1)/b);}
inline L down(I a,I b){return -up(-a,b);}
inline L M(L a,L b){return up(I(a)*b,A);}
inline L F(L a,L b){return down(I(a)*b,A);}
inline L V(L a,L b){return up(I(a)*A,b);}
inline L U(L a,L b){return down(I(a)*A,b);}
inline L power(L x){return M(x,x);}
inline L root(L x){
    assert(x>=0); L h=sqrt(double(x)*A);
    while(I(h)*h>I(x)*A)--h;
    while(I(h+1)*(h+1)<=I(x)*A)++h;
    return h;
}

inline L mullo(L x,L y){L z=x*y;return z>=0?z/A:-((-z+A-1)/A);}
inline L mulhi(L x,L y){return -mullo(-x,y);}
constexpr L CAP=3*A/10, B=BB0*A/10000;
constexpr L D0=24*A/100;
// Lower bounds for a real m from inequalities a*D+b+c*x <= e*m*D.
// D>0, D<=D0, x>=0. Scale A. No conclusions rely on floating-point comparisons.
struct Poly {
    struct Plane{L a,b,c,e;};
    Plane plus[36],neg[36],flat[36];
    int np=0,nn=0,nf=0;
    void add(L a,L b,L c,L e) {
       assert(abs(a)<=4*A && abs(b)<=4*A && abs(c)<=4*A && e>=0 && e<=4*A);
       assert(np+nn+nf<35); if(b>0)plus[np++]={a,b,c,e};else if(b<0)neg[nn++]={a,b,c,e};else flat[nf++]={a,b,c,e};
    }
    struct Line {L a,c,e;}; // a+c*x/D <= e*m
    Line P[350],Q[350];
    int n=1,r=0;
    L cap=2*A;
    L finish(I a,I e){
        if(e<=0)return a>0?cap:-100*A;
        if(a>=2*e)return cap;
        if(a<=-3*e)return -100*A;
        return down(a*A,e);
    }
    L cost(){
      P[0]={0,-1,0};
      auto give=[&](L a,L c,L e){
          assert(n<350&&r<350); if(c<0)P[n++]={a,c,e};else Q[r++]={a,c,e};
      };
      for(int j=0;j<nf;j++)give(flat[j].a,flat[j].c,flat[j].e);
      for(int j=0;j<np;j++){
         auto [a,b,c,e]=plus[j];
         give(a*D0+b*A,c*D0,e*D0);
         for(int h=0;h<nn;h++){
             auto v=neg[h];
             give(v.a*b-a*v.b,v.c*b-c*v.b,v.e*b-e*v.b);
         }
      }
      assert(n<350 && r<350);
      L best=-4*A; double z=-4; int at=-1;
      for(int i=0;i<r;i++){
        auto f=Q[i]; if(!f.e){if(f.a>0)return cap;continue;}
        double test=double(f.a)/f.e;
        if(test>z){z=test;at=i;}
      }
      if(at<0){at=0; if(!r)return best;}
      best=finish(Q[at].a,Q[at].e);
      for(int it=0;it<5 && best<cap;it++){
        double xx=0,yy=1e20; int l=0,h=at;
        double m=double(best)/A;
        for(int j=1;j<n;j++){
           auto f=P[j];
           if(f.a-m*f.e>xx*(-f.c)){l=j;xx=(f.a-m*f.e)/(-f.c);}
        }
        if(l==0)break;
        for(int j=0;j<r;j++){
           auto f=Q[j];
           if(f.c>0&&m*f.e-f.a<yy*f.c){h=j;yy=(m*f.e-f.a)/f.c;}
        }
        if(xx<=yy)break;
        auto i=P[l],j=Q[h];
        L step=finish(I(i.a)*j.c-I(j.a)*i.c,I(i.e)*j.c-I(j.e)*i.c);
        if(step<=best)break;best=step;
      }
      return best;
    }
};
// A nonempty interval of D satisfying one-variable tests cannot go undetected.
struct Band{
  L a=0,b=1,c=1,d=2;
  bool ok=true;
  void test(L x,L y){ // xD+y<=0
      if(!x)ok&=y<=0;
      if(x<0&&-x*a<y*b){a=y;b=-x;}
      if(x>0&&x*c>-y*d){c=-y;d=x;}
      ok&=a*d<=c*b;
  }
};
struct Moving {
 L v=0; L K=32*A/100, G=12*A/100,f=80*A/100;
 L X=111*A/100,dh=0,dl=0,horizon=75*A/100;
 L s,mu,m0,rstar,nu,dv,step,H,Hmin,sig,alpha;
 L t,z,zu,tl,T,Tm,E0,E1,Cmin,Cdiff,P,W,Y,bonus;
 int N,grid,a,b;
 bool activeG;
 // G coefficients stored at resolution A*N.
 vector<L> before,after,score,uv,paths;
 struct Rect {L ul,ur,j,lp,lw,c,glo,rhi;}; vector<Rect> boxes;
 L env(L d)const{
   int a=(Hmin-106*A/100)/(A/100),b=(H-v-106*A/100)/(A/100);
   int col=(d+A/1000-1)/(A/1000);
   if(col>350)return A+v;
   assert(0<=a&&a<=b&&b<=12);
   int p=0;
   for(int j=a;j<=b;++j)p=max(p,(v<=17*A/1000?omega855_17:omega855_50)[j][col]);
   return v+p*(A/1000);
 }
 L floorG(int j,L t){
    L u=max(0LL,j*dv-t),r=env(u+dv+step);
    if(3*(u+dv+step)>=A-t)r=X;
    // positivity near the artificial boundary is thereby excluded
    return up(I(K)*(horizon-t)*r*N,I(A)*A);
 }
 void init(L _s,L _mu,L _m0,L _rstar,L _dl,L _dh,int nt,int nv){
    s=_s;mu=_mu;m0=_m0;rstar=_rstar;dh=_dh;dl=_dl; H=X+dh;Hmin=A+s+dl;
    N=nt;grid=nv;step=A/N;dv=A/grid;assert(A%N==0&&A%grid==0);
    alpha=V(dh,A+s+dh);
    sig=3*s+2*(A-B);
    assert(mu<=14*A/100&&s>=60*A/1000&&X<=120*A/100 && H<=125*A/100);
    before.resize(grid+2);after.resize(grid+2);score.resize(grid+2);boxes.resize(grid+2);
    for(int j=0;j<=grid;j++)before[j]=floorG(j,0);
 }
 L price(L w){return mullo(f,max(0LL,w-mu));}
 L Ja(L u,L alpha){
    // W>0 or d>0 at the evaluation point
    L shift=mulhi(t+u+v,alpha)+P+mulhi(W,u);
    L low=mullo(Hmin-t-u,W+alpha);
    if(!shift)return 0;
    L den=root(low)+root(low+shift);
    if(!den)return A;
    return mulhi(V(H,B),power(V(shift,den)));
 }
 L Jup(L u){
    L j=Ja(u,alpha);if(P>mullo(t,W))j=max(j,Ja(u,0));return j;
 }
 void row(int i){
    t=(i+1)*step;tl=t-step;z=A-t;zu=z+step;
    a=tl/dv;b=((2*t+A)/3)/dv;
    T=mulhi(K,horizon-tl);Tm=mullo(K,horizon-t);
    activeG=tl>=A-sig;
    L o=A-sig;o=(o+step-1)/step*step;
    E0=mullo(G,max(0LL,tl-o));E1=mulhi(G,max(0LL,t-o));
    Cmin=mullo(Tm,E0);
    Cdiff=activeG?mullo(G,Tm)-mulhi(K,E1):0;
    L lim=zu/3+1;
    for(int j=a;j<=b;j++){
       Rect &r=boxes[j];
       r.ul=max(0LL,j*dv-t);
       r.ur=min(lim,(j+1)*dv-tl);
       if(r.ur<r.ul)r.ur=r.ul;
       L tmp=A-root(A-V(t+r.ur+v,Hmin+v));r.lp=mulhi(V(H,B),tmp);r.lw=mulhi(B,power(r.lp));
       r.glo=max(0LL,before[j]/N-(t<=A-sig?step:3*step/4+1));
       r.rhi=min(X,T?up(I(before[j+1])*A,I(N)*max(1LL,mullo(K,horizon-tl))):X);
    }
 }
 bool inactive(L w,L p){
    if(!w)return true;
    if(w>CAP||p>mulhi(w,t))return false;
    W=w;P=p;
    L f0=price(w);
    L gap=w<m0?max(0LL,w-rstar):0;
    L bonus=mullo(mullo(B,60*A/100),gap);
    L margin=2*(2*s+A-B-P-mulhi(B,W)+bonus)-mulhi(zu,A+W-f0);
    if(margin<=0)return false;
    L z2=(zu+1)/2;
    L Jl=Jup(z2);
    L ang=Hmin-t-z2;
    if(ang<=0||mulhi(V(power(H),B),power(A-root(U(ang,Hmin+v))))+z2>=80*B/100)return false;
    L pen=mulhi(max(0LL,A-z/2-80*B/100),gap)+mulhi(V(max(0LL,A-z/2-B),B),B+v-Hmin/2)+mulhi(V(v,B),W);
    if(z/4+margin-s+P+mullo(z/3,W)+max(0LL,2*root(mullo(z,margin))-3*margin)/4<=Jl+pen)return false;
    L val=sig-zu-P;
    L v0=val-mulhi(B,W)+mullo(B,gap);
    L zer=val-mulhi(2*B+v,W)+bonus;
    L mid=val-mulhi((3*B+v+1)/2,W)+bonus;
    for(int j=a;j<=b;j++){
      auto &r=boxes[j]; L u=r.ul,h=r.ur,R=r.rhi;
      L y=z-2*u;
      L w0=mullo(u,A-W+f0);
      L g=mullo(u,A-W+2*f0),g1=mullo(u,A-W+3*f0/2);
      L J=Jup(h);
      L aa=z-3*h,bb=zer+g-J;
      // if D>=D0 the same zeroth cut is positive, even with the full range of u.
      if(aa<0||mullo(aa,D0)+bb<=0){
         Band m;m.a=D0;m.b=A;
         m.test(aa,bb);
         m.test(z-2*h-X,v0+w0);
         m.test(z-(5*h+1)/2-(X+1)/2,mid+g1);
         if(m.ok)return false;
      }
      // Only D<=D0 remains. Keep the same endpoint in each product in u.
      Band v;v.c=D0;v.d=A;
      v.test(z-3*u,bb); if(!v.ok)continue;
      v.test(y-R,v0+w0-E1); if(!v.ok)continue;
      v.test(y-H,v0+w0+dl); if(!v.ok)continue;
      v.test(y-2*R,val+w0-2*E1); if(!v.ok)continue;
      v.test(z-(5*u+1)/2-(R+1)/2,mid+g1-(E1+1)/2);if(!v.ok)continue;
      v.test(z-(5*u+1)/2-(H+1)/2,mid+g1+dl/2);if(!v.ok)continue;
      return false;
    }
    return true;
 }
 // slope control in one rectangle. x=h-delta, w<=W-K*x+M D-Cdiff
 L local(Rect &r){
    L u=r.ul,h=r.ur,y=z-2*u,F=r.glo;
    L J=Jup(h);
    L result=2*A;
    L prior=-4*A;
    if(t<=A-sig){
       L x=U(F,T);
       L safety=U(tl+2*s-mulhi(D0,H-z)-2,mulhi(B,D0)); 
       if(safety<0)return -4*A;
       prior=min(A, mullo(K,x)+min(U(max(0LL,x-t-2*h),B+h),safety));
       if(tl+u<=A-sig || prior>=A)return prior;
    }
    if(F>=mulhi(T,X)&&T)return max(prior,3*A/4);
    const L gap=m0?min(CAP,m0):0;
    for(int low=0;low<=int(gap>0);low++){
      L wa=low?0:gap,wb=low?gap:CAP;
      for(int n=0;n<=int(W>0);n++){
        L lo=n?wa:max(wa,W),hi=n?min(wb,W):wb;
        if(lo>hi)continue;
        Poly pol;
        pol.add(0,lo-W+Cdiff,K,1*A);
        pol.add(F,Cmin,-T,0);pol.add(-H,dl,A,0);
        auto cut=[&](L a1,L b1,L c1,L m){
           assert(m>=0);
           if(m>0){
             pol.add(a1,b1+mullo(Cdiff,m),c1+mullo(K,m),m);
             if(hi<CAP)pol.add(a1,b1-mulhi(m,hi-W),c1,0);
           }else pol.add(a1,b1,c1,0);
        };
        L drop=hi-price(hi);
        L q=Y+mullo(u,A-drop);
        cut(y+F,q,-(2*A+T),0);
        cut(y+F,q-mulhi(B,W),-A-T,B);
        L z0=-t-2*h+F,b0=Cmin-P-mulhi(h,drop);
        cut(z0,b0-mulhi(B,W),A-T,B);
        cut(z0,Cmin-P-mulhi(B+h,W),A-T,B+(n?u:h));
        if(low){
           cut(y+F,q-mulhi(B,rstar),-A-T,0);
           cut(z0,b0-mulhi(B,rstar),A-T,0);
           cut(z0,Cmin-P-mulhi(B,rstar)-mulhi(h,W),A-T,n?u:h);
        }
        for(int j=0;j<3;j++){
           L beta=j==2?3*A/10:j?A/2:0,l=j?0:r.lp,lw=(!n||j)?0:r.lw;
           if(j==2){
              L sh=3*B/7;
              if(P+mulhi(h,W)>mullo(sh,W)||P+mulhi(t+h+v,alpha)+mulhi(h,W)>mullo(sh,W+alpha))continue;
              L tmp=A-root(A-V(max(0LL,t+h+v-sh),Hmin+v));
              l=mulhi(V(H,B),tmp);lw=n?mulhi(A-beta,V(power(t+v),4*B)):0;l=mulhi(l,A-beta);
           }
           if(!j&&!n){
              L gap=root(Hmin-t)+root(Hmin-t-h);
              lw=-mulhi(V(H,B),power(V(h,gap)));
           }
           L price0=mullo(2*A-beta,B)+mulhi(A-beta,v);
           L deg=z-3*u+mullo(beta,u);
           L slope=deg+mullo(A+l,F),cc=-beta-mulhi(A+l,T);
           L pivot=min(hi,max(lo,mu));
           L col=min(A-pivot+mullo(2*A-beta,price(pivot)),
                     A-hi+mullo(2*A-beta,price(hi)));
           L val=Y+mullo(u,col)-mulhi(price0,W)-(j?0:J);
           cut(slope,val,cc,price0-lw);
           if(low) {
              L lambda=min(price0-lw,mullo(2*A-beta,B)-mulhi(A-beta,t+h));assert(lambda>=0);
              cut(slope,val+mullo(lambda,W-rstar),cc,price0-lw-lambda);
           }
        }
        result=min(result,pol.cost());
      }
    }
    L sup=U(F,T);
    L safe=min(U(CAP-W+Cdiff,D0), U(tl+2*s-P-mulhi(B,W-Cdiff)+Cmin-mulhi(D0,H-z)-2,mulhi(B,D0)));
    if(safe<0)return -4*A;
    return max(prior,min(t<=A-sig?A:3*A/4,min(result,mullo(K,sup)+safe)));
 }
 L walk(int i,L p,L prev){
    row(i);
    // The correction is zero at the horizon.
    auto choose=[&](L h,L lower){
      L l=lower;if(l&&!inactive(l,p+mulhi(step,l))) l=0;
      while(h-l>20){L m=(h+l)/2;if(inactive(m,p+mulhi(step,m)))l=m;else h=m;}
      return l;
    };
    L w=(t<=A-sig)?0:choose(CAP,prev);
    for(;;){bool again=false;
    W=w;P=p+mulhi(step,W);Y=sig-zu-P+Cmin;
    for(int j=a;j<=b;j++){
       L m=local(boxes[j]);if(m<=-A/10){if(!w&&m<=-2*A)return -1;if(w>0){w=(w*95)/100;again=true;break;}}
       score[j]=m;
    }
    if(!again)break;}
    L last=0;
    for(int j=a;j<=b+1;j++){
       L m=j==b+1?score[b]:(j==a?score[a]:min(score[j-1],score[j]));
       after[j]=last=max({last,floorG(j,t),before[j]-m});
    }
    after[b+2]=max(last,floorG(b+2,t));
    for(int j=a;j<=b;j++){
       auto &r=boxes[j];
       r.rhi=Tm?min(X,max(r.rhi,up(I(after[j+1])*A,I(N)*Tm))):X;
    }
    swap(before,after);
    if(w&& !inactive(w,P))w=choose(w,0);
    return w;
 }
};
struct Test {

 I B,H,D,s,e,t,z,A,r,w,f,coef,v=0,H0,rr,base; bool zero; int finite=0;
 int N,ds,i,lo=1,hi=1,start=0;
 vector<I> p;
 bool use;
 struct End {
    I T,P;
 };
 struct U {
    J F,Z; I V,HH;
 };
 // Bits 1 and 2 are certificates by G and by the mixed inequality.
 // An early negative return discards the trial on this rectangle.
 int point(End a,End b,I l,I diff) {
    J y(l,1),q=z+y,L=coef*y-A,W=H*L-2*D*S*y;
    // L = 2 y Z. W = 2 y Lambda.
    if(W.x<0 && W.x+diff*W.d<0) return 1;
    J h=H0-y;
    bool second=true,third=true,ended=true,small=true;
    U c[2];
    for(int k=0;k<2;k++) {
       I T=k?b.T:a.T, P=k?b.P:a.P;
       J M=2*S-2*T-q,Y=2*y*((q-2*s)*S+2*P+rr*M)-q*L;
       if(zero)M=M+2*v; else T+=v;
       J F=h*Y-2*y*W;
       if(!F.positive(diff)) {
           return (F.x<=0 && W.x>=0) ? -1:0;
       }
       J G=B*Y-M*W;
       if(!G.positive(diff))second=false;
       if(use) {
          I V=P+T*e;
          J Dd=H*G-4*B*H*V*y+2*B*(H-T)*W;
          J Z=2*H*y*(2*B*y-M*h);
          J C=B*(H-T)*F+V*Z;
          if(!C.positive(diff))third=false;
          if(!Dd.positive(diff))ended=false;
          if(max(M.x,M.x+M.d*diff)*H>2*B*(H-T))small=false;
          c[k]={F,Z,V,H-T};
          if(G.x<=0 && W.x>=0 && (C.x<=0 || (Dd.x<=0 && M.x*H>2*B*(H-T))))return -1;
       } else if(G.x<=0 && W.x>=0) return -1;
    }
    if(!use||!(ended||small)||!third)return int(second);
    J cross=B*(c[1].HH*c[0].F+c[0].HH*c[1].F)+c[0].V*c[1].Z+c[1].V*c[0].Z;
    return int(second)+(cross.positive(diff)?2:0);
 }
 // Require the same certificate at the two ends including the inward derivatives.
 bool box(End a,End b,I l,I u,int depth) {
    int x=point(a,b,l,u-l);
    if(x<0)return false;
    int y=point(a,b,u,l-u);
    if(y<0)return false;
    if(x&y)return true;
    if(depth<=0||u-l<2)return false;
    I m=(l+u)/2;
    return box(a,b,l,m,depth-1) && box(a,b,m,u,depth-1);
 }
 // Cover mesh intervals to the left of the trial point.
 bool past(int k,int l,int d) {
    long long P=p[k],L=k*ds,R=l*ds;
    long long p1=P,p2=P;
    if(base-(t-L)*w>=P || (l==i+1 && k+1==l)){p1=base-(t-L)*w;p2=base-(t-R)*w;}
    else if(k+1<l){
      long long slope=((l==i+1?base:p[l])-p[k])/(l-k);
      for(int j=k+1;j<l;j++)p1=min(p1,(long long)p[j]-(j-k)*slope);
      p2=p1+(l-k)*slope;
    }
    if(box({L,p1},{R,p2},0,z,d))return true;
    if(k+1>=l)return false;
    int j=(k+l)/2;
    return past(k,j,d) && past(j,l,d);
 }
 // Cover the tail by an affine lower bound.
 bool future(I L,I R,int dep) {
    if(box({L,base+(L-t)*r},{R,base+(R-t)*r},0,z,6))return true;
    if(dep==0)return false;
    I m=(L+R)/2;
    return future(L,m,dep-1) && future(m,R,dep-1);
 }
 // Inputs are integer multiples of 1/S. Prefix sums use 1/S^2.
 bool exclude(I a,I m0,I m1,I rho) {
    w=a;
    r=w<m0?min(w,rho):w;
    f=80*max(I(0),min(w,I(3*S/10))-m1)/100;
    rr=B*r/(B+v);
    base=p[max(0,i+1-lo)]+lo*ds*w;
    for(int h=lo+1;h<=hi;h++) base=min(base,p[max(0,i+1-h)]+h*ds*w);
    base=min(base,t*(45*S/100));
    if(i==start&&base<p[i])return false;
    coef=S-w+f;
    A=2*((2*s+S-B-z)*S-base-B*r)+z*coef;
    if(A<=0)return false;
    zero=true;
    if(!box({0,0},{0,0},0,z,7))return false;
    zero=false;
    if(!future(t,S,6))return false;
    if(w>0){
       I mid=t-(base+w-1)/w;
       if(mid>=0&&box({0,0},{mid,0},0,z,6)&&box({mid,base-(t-mid)*w},{t,base},0,z,6))return true;
    }
    return past(0,i+1,6);
 }

 int apply(int sig,int n,int m0,int m1,int rho,int d0,int d1, int st){
   s=sig;B=BB0*S/10000;
   H0=S+s+d0; D=H0-B; H=H0+v;
   use=d1>=0; e=use?(I(d1)*S+S+s+d1+v-1)/(S+s+d1+v):0;
   N=n;ds=S/N;p.resize(N+1);p[0]=0;
   start=st;
   I prev=0,prevstep=0;
   if(st){
       for(int j=lo;j<=hi;j++) prev=max(prev,(p[st]-p[max(0,st-j)]+j*ds-1)/(j*ds));
   }
   for(i=st;i<N;i++){
      t=(i+1)*ds;z=S-t+ds;
      I h=45*S/100,l=0;
      I predicted=max(I(0),min(h,prev+prevstep-8));
      if(i>st && prev && i>=4 && i%12!=0 && predicted>=prev && exclude(predicted,m0,m1,rho)){
         p[i+1]=base; prevstep=predicted-prev+8;prev=predicted;continue;
      }
      if(!prev && !exclude(1,m0,m1,rho)) {p[i+1]=p[i];continue;}
      if(exclude(prev,m0,m1,rho)) {
       l=prev;
       I u=min(h,prev+max(I(400),2*prevstep));
       if(u<h){
         if(exclude(u,m0,m1,rho))l=u;
         else h=u;
       }
       while(h-l>7){
          I mid=(l+h)/2;
          if(exclude(mid,m0,m1,rho))l=mid;else h=mid;
       }
      }
      if(l<prev) return -1;
      if(l==0){if(prev)return -1; p[i+1]=p[i];}
      else { if(!exclude(l,m0,m1,rho))return -1;p[i+1]=base;}
      prevstep=l-prev;prev=l;
   }
   return int(p[N]/S);
 }
};
int go(Moving &u,Test &t,int n,int v,int s,int m,int mu,int rho,int d,int e,int mode,int quiet){
  t.p.resize(n+1);t.p[0]=0;t.v=VMAX;t.lo=max(1,n*VMIN/S);t.hi=max(1,(n*VMAX+S-1)/S);
  int end=0;
  if(mode){
     u.init(down(I(s)*A,S),up(I(mu)*A,S),down(I(m)*A,S),up(I(rho)*A,S),down(I(d)*A,S),up(I(e)*A,S),n,v);
     end=u.horizon/u.step;assert(end*u.step==u.horizon);
     L prev=0;
     for(int i=0;i<end;i++){
        L w=u.walk(i,up(t.p[i]*A,I(S)*S),prev);
        if(w<0){if(!quiet)printf("FAIL %d\n",i);return -1;}
        prev=w;
        t.p[i+1]=t.p[i]+down(I(w)*S,A)*(S/n);
        if(!quiet && i%(n/40)==0)printf("%.4f %.6f %.4f %.4f [%.4f, %.4f] M%.5f\n",i*1./n,double(t.p[i+1])/S/S,w*1./A,u.before[u.a]*1./n/u.T, u.E0*1./A,u.E1*1./A,u.score[u.a]*1./A);
     }
  }
  int r=t.apply(s,n,m,mu,rho,d,e,end);
  if(r<0&&end){
     if(!quiet)printf("retry at %d - initial %.6f\n",t.i,double(t.p[end])/S/S);
     for(int dc=1;dc<=5 && r<0;dc++){
       I lower=max(I(0),(t.p[end]-t.p[end-1])*n/S-S/250);
       if(dc==5)lower=14*S/100;
       for(int i=0;i<end;i++) t.p[i+1]=min(t.p[i+1],t.p[i]+lower*S/n);
       r=t.apply(s,n,m,mu,rho,d,e,end);
     }
  }
  return r;
}
constexpr int unit=S/1000;
struct Box {int lo,hi,a,b,d,e;};
struct Case {int s,t;Box box;int mode;};


#include <ctime>
constexpr Case cases[]={
 {0,70,{0,300,0,300,0,-1},0},
 {142,238,{0,300,0,300,0,-1},0},
 {70,142,{0,300,0,300,40,-1},0},
 {70,142,{0,55,0,300,0,40},1},
 {70,142,{55,90,0,300,0,40},1},
 {70,142,{90,120,0,300,0,40},1},
 {70,142,{120,300,0,300,0,40},0},
};
int calls=0,nodes=0,leaves=0,tiny=100000,dp=0;

double sec(){return clock()*1./CLOCKS_PER_SEC;}
bool cover(int s,int t,Box h,int mode,int depth=0){
  h.b=min(h.b,300-h.lo);
  h.hi=min(h.hi,300-h.a);
  int lo=h.lo,hi=h.hi,a=h.a,b=h.b,d=h.d,e=h.e;
  if(a>b||lo>hi)return true;
  nodes++;
  if(depth<=2 || nodes%10==0){
    fprintf(stderr,"%.2f %d nodes %d calls (%d moving) %d leaves (%d;%d..%d+%d..%d;%d..%d)\n",sec(),nodes,calls,dp,leaves,s,lo,hi,a,b,d,e);fflush(stderr);
  }
  Moving u;Test T;
  int n=0;
  int w=hi-lo,k=b-a,m=e<0?1000:e-d;
  while(s<=t){

      int lim=min(t,s+4*unit);
      u.v=up(I(VMAX)*A,S);u.X=A+up(I(lim)*A,S)+25+u.v;
      int q=up(I(b)*unit*4*u.X,5*B);
      auto tryit=[&](int x,int v,int K=24,int G=12,int J=75){
          calls++;dp+=v>0;
          u.K=K*A/100;u.G=G*A/100;u.horizon=J*A/100; 
          int trial=go(u,T,x,max(v,100),s,(a+lo)*unit,hi*unit,q,d*unit,e<0?-1:e*unit,v>0,1);
          int ans=min(lim+1,trial);
          if(ans>s){
             int shift=v?2:1;
             int edge=(x*shift*(lim+1-s)+S-1)/S;
             if(T.p[edge]==0){
                I W=down(I(S)*(S+s-BB0*S/10000-(shift-1)*(lim+1-s)),BB0*S/10000);
                I z=T.p[x];
                for(int l=1;l<=T.hi;l++)z=min(z,T.p[x-l]+l*I(S/x)*W);
                if(z>s*I(S)&&shift*W<S)ans=max(ans,min(lim+1,s+int((z-s*I(S))/(S-shift*W))));
             }
          }
          return ans;
      };
      bool coarse=mode?(w>30||((k>=50)&&lo>=40)||m>20):(w>32||k>48||m>75);
      bool strict=mode?(w<=12&&k<=22&&m<=10):(w<=16&&k<=26&&m<=36);
      int y=-1;
      if(mode){
         if(!n || s>=120*unit || d>=25 || s<=80*unit || lo>=85) y=tryit(400,0);
         if(y<=s+56){
            bool small=VMAX>=S/40;
            if(coarse||s<=85*unit||s>=118*unit)
               y=max(y,small?tryit(400,80,36,14,65):tryit(400,80,25,18,72));
            if(y<=s+40&&(!coarse||n<=1||lo<60||y>s-130))
               y=max(y,small?tryit(800,125,32,12,70):tryit(800,125,28,20,72));
            if(y<=s+23&&(strict||y>s-55||lo<60))
               y=max(y,tryit(1000,160,29,23,72));
            if(y<=s+10&&(strict||y>s-60||lo<60))
               y=max(y,tryit(1600,200,29,22,72));
         }
      }else{
         y=tryit(400,0);
         if(y<=s+45&&(!coarse||y>s-85||k>=125||hi-lo>=100)) y=max(y,tryit(800,0));
         if(y<=s+32&&(!coarse||y>s-70))y=max(y,tryit(1600,0));
         if(y<=s+16&&strict)y=max(y,tryit(3200,0));
      }
      if(y<=s|| (n>=(mode?16:13)&&y<=s+35&&max(w,k)>3&&!(mode&&lo==0&&hi<=55&&e-d<=10)))break;
      tiny=min(y-s,tiny);s=y;n++;
  }
  if(s>t){leaves++;return true;}
  auto split=[&](Box h1,Box h2){return cover(s,t,h1,mode,depth+1)&&cover(s,t,h2,mode,depth+1);};
  if(mode&&lo==0&&hi<=55 && e-d>5){int k=(d+e)/2;return split({lo,hi,a,b,d,k},{lo,hi,a,b,k,e});}
  if(e<0&&d<120){int k=d?2*d:35;return split({lo,hi,a,b,d,k},{lo,hi,a,b,k,e});}
  if(hi-lo>65){int k=lo?((lo+hi)/2):min(50,hi/2);return split({lo,k,a,b,d,e},{k,hi,a,b,d,e});}
  if(e-d>20&&(k>100||w<=40)){int k=(d+e)/2;return split({lo,hi,a,b,d,k},{lo,hi,a,b,k,e});}
  if(b-a>35&&lo>=30){int k=(a+b)/2;return split({lo,hi,a,k,d,e},{lo,hi,k,b,d,e});}
  if(e-d>=max(5,(hi-lo)/2)&&e-d>=min(16,b-a)){int k=(d+e)/2;return split({lo,hi,a,b,d,k},{lo,hi,a,b,k,e});}
  if(hi-lo>=2 && ((hi-lo)*2>=b-a||(lo==0&&hi>6))){
    int k=(lo+hi)/2;
    return split({lo,k,a,b,d,e},{k,hi,a,b,d,e});
  }
  if(b-a>=2){int k=(a+b)/2;return split({lo,hi,a,k,d,e},{lo,hi,k,b,d,e});}
  if(e-d>=2){int k=(d+e)/2;return split({lo,hi,a,b,d,k},{lo,hi,a,b,k,e});}
  printf("need %d %d %d %d %d %d %d %d %d\n",s,t,lo,hi,a,b,d,e,calls);
  fflush(stdout);return false;
}

int main(int argc,char**argv){
 if(argc!=3)return 2;
 int j=atoi(argv[1]),period=atoi(argv[2]);
 if(j<1 || j>7 || period<1 || period>3)return 2;
 auto c=cases[j-1];
 VMAX=S/(period==1?80:period==2?40:20);
 VMIN=period==1?0:VMAX/2;
 bool ok=cover(c.s*unit,c.t*unit,c.box,c.mode);
 printf("v%d group%d %s %.2fs %d calls %d moving %d nodes %d leaves least %d\n",period,j,ok?"PASS":"FAIL",sec(),calls,dp,nodes,leaves,tiny);
 return !ok;
}

