// Finite check for 855/1000 in degrees 3 to 19. See the companion note on the third pivot.
#include <algorithm>
#include <vector>
#include <cstdio>
#include <cstdlib>
using namespace std;
using I=__int128;
// S is the denominator for the independent variables. All divisions are integral.
int S=240000;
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
struct Test {
 I B,H,D,s,e,t,z,A,r,w,f,coef,v=0,H0,rr,base; bool zero; int finite=0;
 int N,ds,i,lo=1,hi=1;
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
    I P=p[k],L=k*ds,R=l*ds;
    bool tangent=(base-(t-L)*w>=P || (l==i+1 && k+1==l));
    I p1=tangent?base-(t-L)*w:P,p2=tangent?base-(t-R)*w:P;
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
    f=B*max(I(0),min(w,I(3*S/10))-m1)/(S+s+v);
    rr=B*r/(B+v);
    base=p[max(0,i+1-lo)]+lo*ds*w;
    for(int h=lo+1;h<=hi;h++) base=min(base,p[max(0,i+1-h)]+h*ds*w);
    base=min(base,t*(45*S/100));
    coef=S-w+f;
    A=2*((2*s+S-B-z)*S-base-B*r)+z*coef;
    if(A<=0)return false;
    zero=true;
    if(!box({0,0},{0,0},0,z,7))return false;
    zero=false;
    if(!future(t,S,6))return false;
    return past(0,i+1,6);
 }
 I run(I sig,int n,int b,int m0,int m1,int rho,int d0,int d1) {
   s=sig;
   B=b;
   H0=S+s+d0; D=H0-B; H=H0+v;
   use=d1>=0;
   e=use?(I(d1)*S+S+s+d1+v-1)/(S+s+d1+v):0;
   N=n; ds=S/N;
   p.resize(N+1);p[0]=0;
   I prev=0;
   for(i=0;i<N;i++){
      t=(i+1)*ds;z=S-t+(finite?0:ds);
      I l=0,h=S*45/100;
      if(!prev && !exclude(1,m0,m1,rho)) {p[i+1]=p[i];continue;}
      if(exclude(prev,m0,m1,rho)) {
       l=prev;
       while(h-l>10){
          I mid=(l+h)/2;
          if(exclude(mid,m0,m1,rho))l=mid;else h=mid;
       }
      }
      if(l<prev) return -1;
      if(l==0){if(prev)return -1; p[i+1]=p[i];}
      else { if(!exclude(l,m0,m1,rho))return -1;p[i+1]=base;}
      prev=finite?0:l;
   }
   return p[N]/S;
 }
};

int degree,grid,scale,vl,vs,beta=855,least;
long long tests,leaf;
struct Bins{int a,b,c,d,f,g;};
bool cover(Bins rect,int s,int level=0){
   auto [a,b,c,d,f,g]=rect;
   if(c<a)c=a;
   if(b>d)b=d;
   if(d<c || a>b) return true;
   Test T; T.v=vs;T.finite=!!degree;
   if(!degree){ T.lo=max(1,grid*vl/S); T.hi=max(1,(grid*vs+S-1)/S); }
   bool failed=false;
   int cnt=0;
   while(3*s<=(2*beta-1000)*scale){
      int y=int(T.run(s,grid,beta*scale,c*scale,b*scale,(d-a)*scale,f*scale,g<0?-1:g*scale));
      if(y<=s || (cnt>=10 && y-s<6)){failed=true;break;}
      tests++;cnt++;
      least=min(least,y-s);
      s=y;
   }
   if(!failed){leaf++;return true;}
   if(level>24){printf("TRAP n=%d\n",degree);return false;}
   if(g<0&&f<80){
     int h=f==0?15:2*f;
     return cover({a,b,c,d,f,h},s,level+1)&&cover({a,b,c,d,h,g},s,level+1);
   }
   if(g>f+7 && b-a<90){
     int h=(f+g)/2;
     return cover({a,b,c,d,f,h},s,level+1)&&cover({a,b,c,d,h,g},s,level+1);
   }
   if((a==0&&b>18) || (b-a>max(5,(d-c)/2)) || (b-a>=80)){
     int h=(a==0?min(55,b/2):min((a+b)/2,a+80));
     return cover({a,h,c,d,f,g},s,level+1)&&cover({h,b,c,d,f,g},s,level+1);
   }
   if(d>c+4){
      int h=(c+d)/2;
      return cover({a,b,c,h,f,g},s,level+1)&&cover({a,b,h,d,f,g},s,level+1);
   }
   if(g>f+1){
     int h=(f+g)/2;
     return cover({a,b,c,d,f,h},s,level+1)&&cover({a,b,c,d,h,g},s,level+1);
   }
   printf("TRAP n=%d s=%d/%d (%d..%d,%d..%d,%d..%d)\n",degree,s,S,a,b,c,d,f,g);return false;
}

bool check(int n, int mesh, int dem){
    degree=n;
    S=degree?1000*degree*(240/degree):240000;
    scale=S/1000;
    grid=mesh;
    vs=S/dem;
    vl=degree||dem>=320?0:S/(2*dem);
    if(S%grid||S%dem||S%1000||(!degree && S%(2*dem)))return false;
    least=S;tests=leaf=0;
    if(!cover({0,300,0,300,0,-1},0))return false;
    printf("n=%d range=%d..%d grid=%d tests=%lld leaf=%lld least=%d\n",
           degree,vl,vs,grid,tests,leaf,least);fflush(stdout);
    return true;
}
int main(){
    for(int n=3;n<=19;n++) if(!check(n,n,n))return 1;
    puts("All comparisons passed.");
}


