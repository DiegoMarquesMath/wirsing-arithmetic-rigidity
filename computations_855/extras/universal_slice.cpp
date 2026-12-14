// New dispatch wrapper. The included comparison source is unchanged.
// Verify a closed mu strip of original group 3 in reciprocal-degree band 1.
#define main original_universal_main
#include "../sources/universal855.cpp"
#undef main
int main(int argc,char** argv){
    if(argc!=3) return 2;
    int low=atoi(argv[1]), high=atoi(argv[2]);
    if(low<0 || low>=high || high>300) return 2;
    auto c=cases[2];
    c.box.lo=low; c.box.hi=high;
    VMAX=S/80; VMIN=0;
    bool ok=cover(c.s*unit,c.t*unit,c.box,c.mode);
    printf("v1 group3 mu%d..%d %s %.2fs %d calls %d moving %d nodes %d leaves least %d\n",
           low,high,ok?"PASS":"FAIL",sec(),calls,dp,nodes,leaves,tiny);
    return !ok;
}
