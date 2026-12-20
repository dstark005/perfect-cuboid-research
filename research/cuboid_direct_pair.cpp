// Direct signed-sum pair sieve, with no assumption of successful rotations.
// g++ -std=c++17 -march=native -O3 -fopenmp cuboid_direct_pair.cpp -o direct_pair
#include <algorithm>
#include <cmath>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;
using U=uint64_t;
using W=__uint128_t;
static void check(bool b){if(!b)throw runtime_error("audit failed");}
static string decimal(W x){
    string s;
    do{s+=char('0'+x%10);x/=10;}while(x);
    reverse(s.begin(),s.end());return s;
}
static W choose2(U n){return n?W(n)*(n-1)/2:0;}
static constexpr int primes[]={7,19,11,31,23,43,47,59,67,71,79,83,103,107,127,
    131,139,151,163,167,179,191,199,211,223,227,239,251,263,271,283,307,311,331,347,359,367,379,383,419,431,439,443,463,467,479,487,491,499,503,523,547,563,571,587,599,607,619,631,643,647,659,683,691,719,727,739,743,751,787,811,823,827,839,859,863,883,887,907,911,919,947,967,971,983,991};
constexpr int K=int(size(primes));

struct Table {
    int p;
    vector<int> inv;
    vector<uint8_t> single,ok;
    explicit Table(int p):p(p),inv(p),single(p),ok(p*p){
        check(p%4==3);
        for(int i=2;i*i<=p;i++)check(p%i);
        vector<int> root(p,-1), leg,t(p);
        for(int i=0;i<p;i++){
            root[i*i%p]=i;
            for(int j=1;j<p;j++)if(i*j%p==1)inv[i]=j;
        }
        for(int x=0;x<p;x++)if(root[x]>=0 && root[(1+p-x)%p]>=0){
            leg.push_back(x); t[x]=root[x]*root[(1+p-x)%p]%p;
        }
        for(int x:leg)for(int y:leg){
            int z=(1+2*p-x-y)%p;
            if(root[z]<0||root[(1+p-z)%p]<0)continue;
            for(int i:{-1,1})for(int j:{-1,1})for(int k:{-1,1}){
                int a=(3*p+i*t[x]+j*t[y]+k*t[z])%p;
                int b=(3*p-i*t[x]+j*t[y]+k*t[z])%p;
                single[a]=1;
                ok[a*p+b]|=1;
                ok[a*p+(p-b)%p]|=2;
            }
        }
        for(int a=0;a<p;a++)for(int b=0;b<p;b++)check(ok[a*p+b]==ok[b*p+a]);
        check(ok[0]==3);
    }
};
static vector<Table> tables;
struct Label {int m;U u; array<uint16_t,K> r;};
struct Counts {U raw=0,crt=0,local=0,extra=0;};
static U coprime_count(int m,U hi){
    vector<int> terms{1};
    for(int i=2;i<=m;i++)if(m%i==0){
        int n=int(terms.size());
        for(int j=0;j<n;j++)terms.push_back(-i*terms[j]);
        while(m%i==0)m/=i;
    }
    int64_t ans=0;
    for(int d:terms)ans+=int64_t(hi)/d;
    return U(ans);
}
static vector<Label> generate(int N,Counts& cnt){
    vector<uint8_t> split(N+1,1),prime(N+1,1);
    for(int i=2;i<=N;i++)if(prime[i]){
        for(int j=i;j<=N;j+=i){
            if(j!=i)prime[j]=0;
            if(i%4!=1)split[j]=0;
        }
    }
    // Precompute the 45 classes of u/24 mod 1463, one wheel per m mod 1463.
    constexpr int wheel=7*11*19;
    vector<vector<int>> crt(wheel);
    for(int m=0;m<wheel;m++)if(gcd(m,wheel)==1){
        for(int u=0;u<wheel;u++){
            bool good=true;
            for(int h=0;h<3;h++){
                auto& tab=tables[h]; int p=tab.p;
                if(!tab.single[(24*u%p)*tab.inv[m*m%p]%p]){good=false;break;}
            }
            if(good)crt[m].push_back(u);
        }
        check(crt[m].size()==45);
    }
    vector<Label> out;
    #pragma omp parallel
    {
        vector<Label> found; Counts c;
        #pragma omp for schedule(dynamic,4)
        for(int m=1;m<=N;m++)if(split[m]){
            U mm=U(m)*m;
            U hi=U(sqrtl(2.L*mm*mm));
            check(W(hi)*hi<2*W(mm)*mm && W(hi+1)*(hi+1)>2*W(mm)*mm);
            c.raw+=coprime_count(m,hi);
            array<int,K> inv;
            for(int k=0;k<K;k++)inv[k]=tables[k].inv[mm%tables[k].p];
            for(int j:crt[m%wheel])for(U l=j?j:wheel;l<=hi/24;l+=wheel){
                U u=24*l; ++c.crt;
                Label x; x.m=m;x.u=u;bool good=true;
                for(int k=3;k<K;k++){
                    auto& tab=tables[k];int p=tab.p;
                    int y=int(u%p)*inv[k]%p;
                    if(!tab.single[y]){good=false;break;}
                    x.r[k]=uint16_t(y);
                }
                if(!good||gcd(u,mm)!=1)continue;
                for(int k=0;k<3;k++)x.r[k]=uint16_t((u%tables[k].p)*inv[k]%tables[k].p);
                ++c.local;
                // Inert primes dividing the slack occur to even order.
                // At primes 7 mod 24 even divisibility is impossible.
                for(int k=0;k<K;k++){
                    U p=tables[k].p;
                    if(U(x.r[k])*x.r[k]%p!=2)continue;
                    check(p%24==23);
                    W n=2*W(mm)*mm-W(u)*u;
                    bool odd=false;
                    while(n%p==0){odd=!odd;n/=p;}
                    if(odd){good=false;break;}
                }
                if(good){++c.extra;found.push_back(x);}
            }
        }
        #pragma omp critical(collect)
        {
            cnt.raw+=c.raw;cnt.crt+=c.crt;cnt.local+=c.local;cnt.extra+=c.extra;
            out.insert(out.end(),found.begin(),found.end());
        }
    }
    sort(out.begin(),out.end(),[](auto& x,auto& y){return pair{x.m,x.u}<pair{y.m,y.u};});
    return out;
}
static constexpr int blocks[]={23,15,13,18,17,12,20,14}; // prime indices
constexpr int B=int(size(blocks));
struct Tally{U four=0,eight=0,twelve=0,full=0;};
static Tally join(const vector<Label>& v){
    // Each bit denotes one possible second ratio. Work in small cache blocks.
    constexpr int words=32,S=64*words;
    const int n=int(v.size());Tally result;
    #pragma omp parallel
    {
        Tally hits;
        array<vector<array<U,words>>,B> masks;
        #pragma omp for schedule(dynamic,1)
        for(int lo=0;lo<n;lo+=S){
            int end=min(n,lo+S);
            for(int k=0;k<B;k++){
                int idx=blocks[k];auto& T=tables[idx];
                masks[k].assign(T.p,{});
                for(int a=0;a<T.p;a++)if(T.single[a]){
                    for(int j=lo;j<end;j++)if(T.ok[a*T.p+v[j].r[idx]])
                        masks[k][a][(j-lo)/64]|=U(1)<<((j-lo)%64);
                }
            }
            for(int i=0;i<end-1;i++){
                array<const U*,B> mask;
                for(int k=0;k<B;k++)mask[k]=masks[k][v[i].r[blocks[k]]].data();
                for(int w=max(0,i+1-lo)/64;lo+w*64<end;w++){
                    int base=lo+w*64;
                    U bits=mask[0][w]&mask[1][w]&mask[2][w]&mask[3][w];
                    if(base<=i)bits&=~U(0)<<(i+1-base);
                    if(!bits)continue;
                    hits.four+=__builtin_popcountll(bits);
                    bits&=mask[4][w]&mask[5][w]&mask[6][w]&mask[7][w];
                    hits.eight+=__builtin_popcountll(bits);
                    while(bits){
                        int j=base+__builtin_ctzll(bits);bits&=bits-1;
                        check(i<j && j<n);
                        int ok=3;
                        for(int k=K-1;k>=0;k--){
                            auto& T=tables[k];
                            ok &= T.ok[v[i].r[k]*T.p+v[j].r[k]]; if(!ok)break;
                            if(k==K-4)++hits.twelve;
                        }
                        if(ok){
                            ++hits.full;
                            #pragma omp critical(survivor)
                            cout<<"survivor "<<v[i].u<<"/"<<v[i] .m<<" "<<v[j].u<<"/"<<v[j] .m<<endl;
                        }
                    }
                }
            }
        }
        #pragma omp critical(merge)
        {
            result.four+=hits.four;result.eight+=hits.eight;
            result.twelve+=hits.twelve;result.full+=hits.full;
        }
    }
    return result;
}

int main(int argc,char**argv){
    check(argc==2);
    int N=stoi(argv[1]);check(1<=N&&N<=30000);
    double start=omp_get_wtime();
    for(int p:primes)tables.emplace_back(p);
    Counts stats;
    auto v=generate(N,stats);check(v.size()==stats.extra);
    cout<<"inclusive denominator root "<<N<<" primes "<<K<<" threads "<<omp_get_max_threads()
        <<"\nreduced ratios "<<stats.raw<<"\nraw pairs "<<decimal(choose2(stats.raw))
        <<"\nwheel visits before gcd "<<stats.crt<<"\nlocal "<<stats.local<<"\nslack "<<stats.extra
        <<"\nprojected pairs "<<decimal(choose2(stats.extra))
        <<"\ngeneration seconds "<<omp_get_wtime()-start<<endl;
    auto c=join(v);
    cout<<"after 4 joins "<<c.four<<"\nafter 8 joins "<<c.eight
        <<"\nafter 12 joins "<<c.twelve<<"\nafter all "<<K<<" primes "<<c.full
        <<"\ntotal seconds "<<omp_get_wtime()-start<<endl;
    return c.full?1:0;
}
