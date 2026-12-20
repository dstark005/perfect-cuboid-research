// Witnesses for the finite range below the curve bound.  No primality heuristics.
// g++ -O3 -std=c++17 -fopenmp cuboid_prime_patterns.cpp -o prime_patterns
// ./prime_patterns > patterns.txt
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using i64 = std::int64_t;
constexpr int limit = 600000;
struct Witness { int x,y,z,f,g,h,d; };
struct Table { int mask=0; std::array<Witness,5> row{}; };

static int sq(int x, int p) { return i64(x)*x%p; }
static int character(int a, int p) {
    int r=1;
    for(int n=(p-1)/2;n;n>>=1) {
        if(n&1) r=i64(r)*a%p;
        a=sq(a,p);
    }
    return r==p-1 ? -1:r;
}
static std::array<int,4> tests(const Witness &w, int p) {
    const int a=i64(w.x)*w.f%p, b=i64(w.y)*w.g%p, c=i64(w.z)*w.h%p;
    const int n=sq(w.d,p);
    std::array<int,4> r{a+b+c, a-b-c, b-a-c, c-a-b};
    for(int &s:r) s=(sq(n,p)+4*sq(s,p))%p;
    return r;
}
static void verify(Witness w,int p,int k) {
    for(int r:{w.x,w.y,w.z,w.f,w.g,w.h,w.d}) assert(0<r && r<p);
    const int n=sq(w.d,p);
    assert(n==(sq(w.x,p)+sq(w.y,p)+sq(w.z,p))%p);
    assert(n==(sq(w.x,p)+sq(w.f,p))%p);
    assert(n==(sq(w.y,p)+sq(w.g,p))%p);
    assert(n==(sq(w.z,p)+sq(w.h,p))%p);
    int neg=0;
    for(int r:tests(w,p)) {int c=character(r,p); assert(c!=0); neg+=c<0;}
    assert(neg==k);
}
static Table solve(int p) {
    std::vector<int> root(p);
    for(int x=1,s=1;x<=p/2;x++) {
        root[s]=x;
        s+=2*x+1;
        if(s>=p) s-=p;
    }
    Table t;
    auto add = [&](Witness w) {
        int k=0;
        for(int r:tests(w,p)) {if(!r) return; k+=!root[r];}
        if(!(t.mask&(1<<k))) { verify(w,p,k); t.row[k]=w; t.mask|=1<<k; }
    };
    if(p>7) {
        for(int x=1;x<=p/2 && t.mask!=31;x++) {
            int s=sq(x,p), g=root[(s+16)%p], h=root[(s+9)%p], d=root[(s+25)%p];
            if(g && h && d) add({x,3,4,5,g,h,d});
        }
    }
    // Scale the body to 1. Changing signs and permuting axes preserve
    // the number of nonsquare tests. This loop is exhaustive when needed.
    if(t.mask!=31) {
        std::vector<int> r;
        for(int x=1;x<p;x++) if(root[x] && root[(1-x+p)%p]) r.push_back(x);
        for(int a:r) {
            if(t.mask==31) break;
            for(int b:r) {
                if(b<a) continue;
                int c=(1-a-b+2*p)%p;
                if(c<b || !root[c] || !root[(1-c+p)%p]) continue;
                add({root[a],root[b],root[c],root[(1-a+p)%p],root[(1-b+p)%p],root[(1-c+p)%p],1});
                if(t.mask==31) break;
            }
        }
    }
    return t;
}
int main() {
    std::vector<bool> composite(limit+1);
    std::vector<int> primes;
    for(int p=2;p<=limit;p++) if(!composite[p]) {
        if(p>2) primes.push_back(p);
        if(p<=limit/p) for(int n=p*p;n<=limit;n+=p) composite[n]=true;
    }
    std::vector<Table> all(primes.size());
    #pragma omp parallel for schedule(dynamic,32) num_threads(6)
    for(int j=0;j<int(primes.size());j++) all[j]=solve(primes[j]);
    std::cout<<"p mask then x y z f g h d for each represented weight in ascending order\n";
    for(int j=0;j<int(primes.size());j++) {
        int p=primes[j]; auto &t=all[j];
        std::cout<<p<<' '<<t.mask;
        if(t.mask!=31) std::cerr<<p<<" mask "<<t.mask<<'\n';
        for(int k=0;k<=4;k++) if(t.mask&(1<<k)) {
            auto w=t.row[k];
            for(int v:{w.x,w.y,w.z,w.f,w.g,w.h,w.d}) std::cout<<' '<<v;
        }
        std::cout<<'\n';
    }
    std::cerr<<"Odd primes through "<<limit<<": "<<primes.size()<<'\n';
}
