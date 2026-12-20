// Bulk exclusion for primitive perfect cuboids with a removable rotation.
// Build with g++ -std=c++17 -O3 -fopenmp cuboid_rotation_scan.cpp -o rot
// A bound on the cofactor is the only search parameter. See the companion note.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
#include <omp.h>
using namespace std;
using I = int64_t;
using W = __int128_t;
using U = uint64_t;
struct G { I a=0,b=0; };
static G operator*(G x,G y){return {x.a*y.a-x.b*y.b,x.a*y.b+x.b*y.a};}
static G operator+(G x,G y){return {x.a+y.a,x.b+y.b};}
static G bar(G x){return {x.a,-x.b};}
static G turn(G x){return {-x.b,x.a};}
static I norm(G x){return x.a*x.a+x.b*x.b;}
static G twice(G x){return x*x;}
static void check(bool ok){if(!ok) throw runtime_error("failed audit");}
static vector<int> spf,sqrpart;
static vector<G> prime;
static constexpr int MOD=3*5*7*11*13;
static bool residues[MOD], lowbits[256];

static void setup(int N) {
    spf.assign(2*N+1,0); sqrpart.assign(2*N+1,1); prime.resize(2*N+1);
    for(int k=2;k<=2*N;k++){
        if(!spf[k]) for(int j=k;j<=2*N;j+=k) if(!spf[j]) spf[j]=k;
        int p=spf[k], t=k/p;
        if(t%p==0 && p%4==1) sqrpart[k]=p*sqrpart[t/p];
        else sqrpart[k]=sqrpart[t];
    }
    for(int x=1;x*x<=2*N;x+=2) for(int y=2;x*x+y*y<=2*N;y+=2) {
        int p=x*x+y*y;
        if(spf[p]==p) prime[p]={x,y};
    }
    for(int k=0;k<MOD;k++) residues[k*k%MOD]=true;
    for(int k=0;k<256;k++) lowbits[k*k%256]=true;
}
static bool admissible(int m){
    while(m>1){if(spf[m]%4!=1) return false; m/=spf[m];}
    return true;
}
// For m a product of split primes, choose the exponent of pi in
// [0,2e] for each p^e || m. Units fix odd real part, up to sign.
static vector<G> labels(int m,bool extreme=false){
    vector<G> a={{1,0}};
    while(m>1){
        int p=spf[m], e=0;
        do{m/=p;++e;}while(m%p==0);
        G pi=prime[p]; check(norm(pi)==p);
        vector<G> power(2*e+1);power[0]={1,0};
        for(int i=1;i<=2*e;i++)power[i]=power[i-1]*pi;
        vector<G> b;
        for(int j=0;j<=2*e;j+=extreme?2*e:1){
            auto v=power[j]*bar(power[2*e-j]);
            for(G w:a)b.push_back(v*w);
        }
        a.swap(b);
    }
    return a;
}
static bool square(W t,I& k){
    if(t<0 || !lowbits[int(t&255)] || !residues[int(t%MOD)])return false;
    k=I(sqrtl((long double)t));
    while(W(k)*k>t)--k;
    while(W(k+1)*(k+1)<=t)++k;
    return W(k)*k==t;
}
static string decimal(W n){
    if(n<0) return "-"+decimal(-n);
    string s;
    do{s.push_back('0'+int(n%10));n/=10;}while(n);
    reverse(s.begin(),s.end());return s;
}
struct Counts {
    U m=0, pairs=0, common=0, mixed=0, squares=0, actual=0, proper=0, perfect=0, composite=0, qmax=0;
    bool control=false;
    void add(const Counts& b){
        m+=b.m;pairs+=b.pairs;common+=b.common;mixed+=b.mixed;squares+=b.squares;
        actual+=b.actual;proper+=b.proper;perfect+=b.perfect;composite+=b.composite;
        qmax=max(qmax,b.qmax);control=control||b.control;
    }
};
// All three labels have been oriented so their imaginary parts are edges.
// L is the sum of their squares divided by q^2. Their common radius is qm.
static inline void test(G L,I m,int q,G X,G Y,G Z,G Q,Counts& c){
    const I mm=m*m;
    const I a=(mm-L.a)/2,b=L.b/2,d=mm-a;
    const W delta=W(b)*b-W(a)*d;
    I k;
    if(!square(delta,k))return;
    ++c.squares;
    check(L.a%2!=0 && L.b%2==0);
    X=Q*X;Y=Q*Y;Z={Z.a*q,Z.b*q};
    for(int sign=-1;sign<=1;sign+=2){
        if(sign==1 && !k)continue;
        I u=d?d:-b+sign*k,v=d?-b+sign*k:a;
        I g=gcd(u,v);check(g>0);u/=g;v/=g;
        // Check the two linear identities to avoid cubic-sized intermediates.
        I hsign=d?sign:-sign;
        check(W(b)*u+W(d)*v==W(hsign)*k*u);
        check(W(a)*u+W(b)*v==-W(hsign)*k*v);
        array<W,3> edges;
        int j=0;
        for(G t:{X,Y,Z}){
            W e=W(u)*t.b+W(v)*t.a;
            edges[j++]=e<0?-e:e;
        }
        if(!edges[0] || !edges[1] || !edges[2])continue;
        ++c.proper;
        if(m==5){
            auto sorted=edges; sort(sorted.begin(),sorted.end());
            if(sorted==array<W,3>{44,117,240})c.control=true;
        }
        I h;
        if(!square(W(u)*u+W(v)*v,h)) continue;
        ++c.perfect;
        #pragma omp critical(report)
        cout<<"candidate m "<<m<<" q "<<q<<" D "<<decimal(W(m)*q*h)<<" edges "
            <<decimal(edges[0])<<" "<<decimal(edges[1])<<" "<<decimal(edges[2])<<endl;
    }
}
static vector<int> divisors(int x){
    vector<int> a={1};
    while(x>1){
        int p=spf[x],n=int(a.size()),t=1;
        do{
            x/=p;t*=p;
            for(int i=0;i<n;i++)a.push_back(a[i]*t);
        }while(x%p==0);
    }
    return a;
}

// Every p^d in the gap q forces p^(2d) into both coordinates of
// one of X+iY or X-iY. The signs may differ from prime to prime.
static void mixed(G X,G Y,bool special_negative,const vector<G>& a,int m,Counts& c){
    auto D=turn(Y);
    I s=gcd(X.a+D.a,X.b+D.b),t=gcd(X.a-D.a,X.b-D.b);
    if(!s || !t) return; // orthogonal pair, third physical edge would vanish
    int f=sqrpart[s]*sqrpart[t];
    if(f==1)return;
    G L=twice(X)+twice(Y);
    for(int q:divisors(f)){
        if(q==1 || gcd(m,q)!=1)continue;
        I qq=I(q)*q;
        check(L.a%qq==0 && L.b%qq==0);
        auto phases=labels(q,true);
        for(G Q:phases){
            ++c.actual;
            if(phases.size()>2)++c.composite;
            c.qmax=max(c.qmax,U(q));
            G rot=twice(Q)*G{L.a/qq,L.b/qq};
            for(auto Z:a){
                if(special_negative)Z=turn(Z);
                ++c.mixed;
                test(rot+twice(Z),m,q,X,Y,Z,Q,c);
            }
        }
    }
}
static void scan(int m,Counts& c){
    if(!admissible(m))return;
    ++c.m;
    vector<G> v=labels(m), u;
    for(G x:v){
        check(norm(x)==I(m)*m && x.b%2==0);
        u.push_back(twice(x));
    }
    if(m<=10000){
        // Independent count and distinctness, including the axial label.
        auto w=v;
        for(G& x:w)if(x.a<0)x={-x.a,-x.b};
        sort(w.begin(),w.end(),[](G x,G y){return pair{x.a,x.b}<pair{y.a,y.b};});
        for(size_t i=1;i<w.size();i++)check(w[i].a!=w[i-1].a || w[i].b!=w[i-1].b);
        int count=0; I b=m-1;
        for(I a=1;a<=m;a+=2){
            while(b>0 && a*a+b*b>I(m)*m)b-=2;
            if(a*a+b*b==I(m)*m)count+=b?2:1;
        }
        check(size_t(count)==v.size());
    }
    for(size_t i=0;i<v.size();++i)for(size_t j=0;j<i;++j){
        ++c.pairs;
        G p=u[i]+u[j];
        for(size_t k=0;k<v.size();++k){
            if(k==i || k==j)continue; // orthogonal pair
            ++c.common;
            test({p.a-u[k].a,p.b-u[k].b},m,1,v[i],v[j],turn(v[k]),{1,0},c);
        }
        mixed(v[i],v[j],true,v,m,c);
        mixed(v[i],turn(v[j]),false,v,m,c);
        mixed(v[j],turn(v[i]),false,v,m,c);
    }
}
int main(int argc,char** argv){
    check(argc==2);int N=stoi(argv[1]);check(N>=5 && N<=100000000);
    setup(N);
    Counts total;
    #pragma omp parallel
    {
        Counts local;
        #pragma omp for schedule(dynamic,128)
        for(int m=1;m<=N;m+=4)scan(m,local);
        #pragma omp critical(merge)
        total.add(local);
    }
    cout<<"inclusive cofactor "<<N<<"\nadmissible cofactors "<<total.m
        <<"\nlabel pairs "<<total.pairs<<"\nzero-gap triples "<<total.common
        <<"\npositive-gap pair rotations "<<total.actual<<"\nmultisplit pair rotations "<<total.composite
        <<"\nlargest gap tested "<<total.qmax<<"\npositive-gap triples "<<total.mixed
        <<"\nsquare discriminants "<<total.squares<<"\nnonzero-edge roots "<<total.proper
        <<"\ncontrol brick 44 117 240 recovered "<<total.control<<"\nperfect witnesses "<<total.perfect<<endl;
    check(total.control);
    return total.perfect?1:0;
}
