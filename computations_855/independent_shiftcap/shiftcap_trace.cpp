// c++ -O3 -std=c++17 shiftcap.cpp -o shiftcap
// Generates tables of certified upper bounds for ordinary exponents in smaller degrees.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
using I=__int128_t;
using namespace std;
constexpr int S=1000, T=1000, E=8;
int B,VM;
constexpr int depths[]={2,1,3,4,5,6,8,10,12,16,20,24,32,48};
constexpr int lifts[]={0,E,E/2,E/4,3*E/4,1,3,5,7};
I up(I a,I b){ assert(a>=0&&b>0); return (a+b-1)/b; }
long long calls=0,nboxes=0;
// Coordinates B, v, H, m, r are in units 1/S.
bool point(int H,int v,int m,int r,int J,int L,int p,I pn,I pd) {
    ++calls;
    I D=E*(H-B), rho=r+v, G=E*rho+(J*E-L)*(B-r);
    I Q=J*rho*D+(H+v)*G;
    I A=J*(S-r)*D-(H-S)*G-up(I(L)*(B-r)*(S+v)*D,E*(B+v));
    I a=(S+VM)*(2*p*T*rho*D-I(p)*p*Q)+I(v)*r*D*T*T;
    I g=I(2)*(B+VM)*T*T;
    I Y=0;
    for(int j=0;j<J;++j){
        I c=(S+v-2*rho)*D + m*((J-2*j)*D+G);
        if(c<=0)continue;
        Y+=c>=2*m*D?c-m*D:up(c*c,4*m*D);
    }
    return (A*g+a)*pd > Y*g*(pd-pn);
}
bool box(int h,int k,int m,int r,int z) {
    assert(r<z&&z<=B&&1060<=h&&h<=k&&k<=1190&&0<m&&m<=140);
    for(int J:depths)for(int L:lifts){
        int i=(h+k)/2,v=VM/2,t=(r+z)/2;
        I D=E*(i-B),rho=t+v,G=E*rho+(J*E-L)*(B-t),Q=J*rho*D+(i+v)*G;
        int p=int((2*T*rho*D+Q)/(2*Q));
        I pn=I(L)*(B-z)*(k+VM),pd=I(E)*(B+VM)*J*(k-z);
        assert(0<=p&&p<=T&&0<=pn&&pn<pd);
        bool ok=true;
        for(int x:{r,z})for(int y:{k,h})for(int u:{0,VM})for(int d:{m,0})
            if(ok)ok=point(y,u,d,x,J,L,p,pn,pd);
        if(ok){ ++nboxes; fprintf(stderr,"CERT %d %d %d %d %d %d %d %d %lld %lld\n",h,k,m,r,z,J,L,p,(long long)pn,(long long)pd); return true; }
    }
    return false;
}
int certify(int h,int k,int m,int r,int z) {
    if(box(h,k,m,r,z))return r;
    if(z-r<=1)return z;
    int p=(r+z)/2;
    int x=certify(h,k,m,p,z);
    return x>p?x:certify(h,k,m,r,p);
}
int small(int h,int k,int m) {
    int x=B;
    while(x>0){
        int y=max(0,x-50),z=certify(h,k,m,y,x);
        if(z>y)return z;
        x=y;
    }
    return 0;
}
I root(I n){
    I l=0,h=100000000;
    while(h-l>1){ I t=(l+h)/2;if(t*t<=n)l=t;else h=t; }
    assert(l*l<=n&&(l+1)*(l+1)>n);
    return l;
}
int large(int m){
    assert(140<m&&m<=350);
    constexpr I P=1000000;
    for(int x=B+1;x<S;++x){
        if(S-x>=m)return x;
        I a=P-root((S-x)*P*P/m),c=max(I(0),P-root((S+x-2*B)*P*P/m));
        if(2*(x-B)*P*P>m*(a*a+c*c))return x;
    }
    return 2*S;
}
int main(int argc,char**argv){
    if(argc!=3)return 2;
    B=atoi(argv[1]);VM=atoi(argv[2]);
    if((B!=855&&B!=860)||(VM!=17&&VM!=50))return 2;
    printf("// B=%d/1000, 1/n<=%d/1000. Rows H=1.06..1.19, columns ceil(1000 l/n)=0..350.\n",B,VM);
    printf("constexpr int omega%d_%d[13][351]={\n",B,VM);
    for(int h=1060;h<1190;h+=10){
        int prev=0;printf(" {0");
        for(int m=1;m<=350;++m){
            int w=m<=140?small(h,h+10,m):large(m);
            assert(w<S);
            prev=max(prev,w);
            if(m%20==1)printf("\n ");
            printf(",%3d",prev);
        }
        printf("},\n");
    }
    printf("};\n");
    fprintf(stderr,"B=%d VM=%d, %lld boxes, %lld endpoint evaluations\n",B,VM,nboxes,calls);
}
