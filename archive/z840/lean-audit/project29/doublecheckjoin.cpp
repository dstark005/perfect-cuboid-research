// All primitive perfect bodies D | M, with M a product of split primes.
// g++ -std=c++17 -O3 -march=native -fopenmp cuboid_divisor_join.cpp -o djoin
// ./djoin 5 13 17 29 37 41 53 61 73 89 97 101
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
using U=uint64_t;
using I=__int128_t;
using W=__uint128_t;
static void check(bool ok){if(!ok)throw runtime_error("input or audit failure");}
static string dec(W x){
    string s;do{s.push_back(char('0'+x%10));x/=10;}while(x);
    reverse(s.begin(),s.end());return s;
}
static U mag(I a){return U(a<0?-a:a);}
static bool square(W x,U& r){
    // In this run all radicands are at most M^2, M <= 1.1e19.
    r=U(sqrtl((long double)x));
    while(W(r)*r>x)--r;
    while(W(r+1)*(r+1)<=x)++r;
    return W(r)*r==x;
}
struct Gaussian{I a,b;};
static Gaussian operator*(Gaussian x,Gaussian y){
    return {x.a*y.a-x.b*y.b,x.a*y.b+x.b*y.a};
}
struct Power{Gaussian z;U root;};
struct Factor{int p,e;array<vector<Power>,2> choices;};
static vector<Factor> factors;
static U M=1;
static void init(vector<int> ps){
    sort(ps.begin(),ps.end());
    for(int p:ps){
        check(5<=p && p<=1000000 && p%4==1);
        for(int x=2;x*x<=p;x++)check(p%x);
        check(W(M)*p<=11000000000000000000ULL);M*=p;
        if(factors.empty() || factors.back().p!=p)factors.push_back({p,0,{}});
        ++factors.back().e;
    }
    check(!factors.empty() && factors.size()<=20);
    for(auto& f:factors){
        Gaussian pi{0,0};
        for(int a=1;a*a<f.p;a+=2)for(int b=2;a*a+b*b<=f.p;b+=2)
            if(a*a+b*b==f.p)pi={a,b};
        check(pi.a!=0);
        Gaussian z{1,0};U t=1;
        for(int k=0;k<=2*f.e;k++){
            if(k && !(k&1))t*=f.p;
            f.choices[k&1].push_back({z,t});
            if(k!=2*f.e)z=z*pi;
        }
    }
}
// Homomorphisms Q*/Q*^2 -> F2. Use the p-free unit even when p divides x.
// Equal fingerprints only give permission for an exact integer test.
template<int P> static unsigned local(U x){
    static const auto qr=[](){
        array<unsigned,P> t{};
        for(int i=1;i<P;i++)t[i*i%P]=1;
        return t;
    }();
    unsigned parity=0;
    while(x%P==0){x/=P;parity^=1;}
    return parity+2*(1-qr[x%P]);
}
static unsigned code(U x){
    check(x!=0);
    int v=__builtin_ctzll(x);
    unsigned k=((v&1)<<2)|unsigned(((x>>v)&7)>>1);
    return k|(local<31>(x)<<3)|(local<37>(x)<<5)|(local<41>(x)<<7)|
        (local<43>(x)<<9)|(local<47>(x)<<11)|(local<53>(x)<<13)|
        (local<59>(x)<<15)|(local<61>(x)<<17)|(local<67>(x)<<19);
}
struct Row{U a,b,t;unsigned key;};
static void enumerate(int i,unsigned mask,Gaussian z,U t,vector<Row>& out){
    if(i==int(factors.size())){
        if(!z.b)return; // q=1, no positive Euclidean pair
        U a=mag(z.a),b=mag(z.b);
        if(a<b)swap(a,b);
        check(a>b && b);
        out.push_back({a,b,t,code(a)^code(b)});
        return;
    }
    for(auto& w:factors[i].choices[(mask>>i)&1]){
        enumerate(i+1,mask,z*w.z,t*w.root,out);
        // The first nonzero exponent fixes conjugation. Only subsequent
        // factors give an independent choice of Gaussian prime.
        if(z.b && w.z.b)enumerate(i+1,mask,z*Gaussian{w.z.a,-w.z.b},t*w.root,out);
    }
}
struct Stats{
    U labels=0,buckets=0,hash=0,div=0,prod=0,faces=0;
    W raw=0;
    void add(const Stats& v){
        labels+=v.labels;buckets+=v.buckets;hash+=v.hash;div+=v.div;
        prod+=v.prod;faces+=v.faces;raw+=v.raw;
    }
};
static void scan(unsigned mask,Stats& s){
    U base=1;
    for(unsigned i=0;i<factors.size();i++)if((mask>>i)&1)base*=factors[i].p;
    vector<Row> v;enumerate(0,mask,{1,0},1,v);
    ++s.buckets;s.labels+=v.size();s.raw+=W(v.size())*(v.size()-1)/2;
    sort(v.begin(),v.end(),[](auto& x,auto& y){return x.key<y.key;});
    for(size_t i=0;i<v.size();i++){
        const Row& x=v[i];
        check(W(x.a)*x.a+W(x.b)*x.b==W(base)*x.t*x.t);
        for(size_t j=i+1;j<v.size() && v[j].key==x.key;j++){
            const Row& y=v[j];++s.hash;
            W d=W(base)*x.t*y.t;
            if(d>M || M%U(d))continue;
            ++s.div;
            W zz=4*W(x.a)*x.b*y.a*y.b;
            check(zz<d*d);
            U z,c;
            if(!square(zz,z))continue;
            ++s.prod;
            if(!square(d*d-zz,c))continue;
            ++s.faces;
            U X=mag(I(x.a)*y.a-I(x.b)*y.b),Y=mag(I(x.a)*y.b-I(x.b)*y.a);
            U A=U(W(x.a)*y.a+W(x.b)*y.b),B=U(W(x.a)*y.b+W(x.b)*y.a);
            check(X && Y && z && W(X)*X+W(Y)*Y==W(c)*c);
            check(W(X)*X+zz==W(A)*A && W(Y)*Y+zz==W(B)*B);
            #pragma omp critical(witness)
            cout<<"cuboid "<<X<<" "<<Y<<" "<<z<<" "<<A<<" "<<B<<" "<<c<<" "<<U(d)<<endl;
        }
    }
}
int main(int argc,char** argv){
    vector<int> ps;
    for(int i=1;i<argc;i++)ps.push_back(stoi(argv[i]));
    init(ps);
    U divisors=1;W predicted=1;
    for(auto& f:factors){divisors*=f.e+1;predicted*=4*f.e+1;}
    for(U x=1;x<=400;x++)for(U y=1;y<=100;y++)check(code(x)==code(x*y*y));
    Stats total;
    #pragma omp parallel
    {
        Stats localStats;
        #pragma omp for schedule(dynamic,1)
        for(int mask=0;mask<(1<<int(factors.size()));mask++)scan(mask,localStats);
        #pragma omp critical(merge)
        total.add(localStats);
    }
    check(2*W(total.labels)+1==predicted);
    cout<<"M "<<M<<"\ndivisors "<<divisors<<"\nlabels "<<total.labels
        <<"\nall distinct pairs "<<dec(W(total.labels)*(total.labels-1)/2)
        <<"\nparity buckets "<<total.buckets<<"\nwithin buckets "<<dec(total.raw)
        <<"\nmatching codes "<<total.hash<<"\nbody divides M "<<total.div
        <<"\nsquare products "<<total.prod<<"\nperfect witnesses "<<total.faces<<endl;
    return total.faces?1:0;
}
