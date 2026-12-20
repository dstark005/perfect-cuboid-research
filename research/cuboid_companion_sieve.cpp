// An all-heights sieve for a PAIR of successful signed rotations.
// Build: g++ -std=c++17 -O3 -march=native -fopenmp cuboid_companion_sieve.cpp -o companions
#include <algorithm>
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
    131,139,151,163,167,179,191,199,211,223,227,239,251,263,271,283,307,311,331,347,359,367,379,383,419};
constexpr int K=int(size(primes));
struct Table{
    int p;
    vector<int> ratio;
    vector<uint8_t> single,project,ok;
    explicit Table(int p):p(p),ratio(p*p,-1),single(p),project(p),ok(p*p){
        check(p%4==3);
        for(int i=2;i*i<=p;i++)check(p%i);
        vector<int> root(p,-1),inv(p),leg;
        for(int i=0;i<p;i++){
            root[i*i%p]=i;
            for(int j=1;j<p;j++)if(i*j%p==1)inv[i]=j;
        }
        for(int a=1;a<p;a++)for(int b=1;b<p;b++){
            int x=a*inv[b]%p;
            x=x*x%p;
            ratio[a*p+b]=(p+x-inv[x])*inv[4]%p;
        }
        vector<int> t(p);
        for(int x=0;x<p;x++)if(root[x]>=0 && root[(1+p-x)%p]>=0){
            leg.push_back(x);
            t[x]=root[x]*root[(1+p-x)%p]%p;
        }
        // For p=3 mod 4 every successful residue is represented by
        // (r^2-r^-2)/4. The construction below only needs the inclusion.
        vector<int> image(p);
        for(int a=1;a<p;a++)image[ratio[a*p+1]]=1;
        for(int x:leg)for(int y:leg){
            int z=(1+2*p-x-y)%p;
            if(root[z]<0 || root[(1+p-z)%p]<0)continue;
            for(int i:{-1,1})for(int j:{-1,1})for(int k:{-1,1}){
                int m=(3*p+i*t[x]+j*t[y]+k*t[z])%p;
                int n=(3*p-i*t[x]+j*t[y]+k*t[z])%p;
                if(!image[m])continue;
                single[m]=1;
                if(!image[n])continue;
                project[m]=1;
                ok[m*p+n]=ok[m*p+(p-n)%p]=1;
            }
        }
        for(int a=0;a<p;a++)for(int b=0;b<p;b++){
            check(ok[a*p+b]==ok[b*p+a] && ok[a*p+b]==ok[((p-a)%p)*p+b]);
            if(ok[a*p+b])check(project[a] && project[b]);
        }
        check(ok[0] && single[0]);
        if(p==7 || p==19)check(count(single.begin(),single.end(),1)==1);
    }
    int value(int a,int b)const{return ratio[(a%p)*p+b%p];}
};
struct Label{int a,b;array<uint16_t,K> r;};
static vector<Table> tables;
static vector<uint8_t> split;
static U count_ratios(int N){
    // Exact size before modular sieving, via Mobius inversion.
    vector<int> mu(N+1,1);
    split.assign(N+1,1);split[0]=0;
    vector<uint8_t> prime(N+1,1);
    for(int i=2;i<=N;i++)if(prime[i]){
        for(int j=i;j<=N;j+=i){
            prime[j]=0;mu[j]*=-1;
            if(i%4!=1)split[j]=0;
        }
        if(i<=N/i)for(int j=i*i;j<=N;j+=i*i)mu[j]=0;
    }
    vector<U> raw(N+1);
    int lo=1,active=0;
    for(int a=1;a<=N;a++){
        raw[a]=raw[a-1];
        while(U(a-lo)*(a-lo)>=2*U(lo)*lo){active-=split[lo];++lo;}
        if(split[a]){raw[a]+=active;++active;}
    }
    int64_t sum=0;
    for(int g=1;g<=N;g++)if(split[g])sum+=int64_t(raw[N/g])*mu[g];
    check(sum>=0);return U(sum);
}
struct Counts{U crt=0,one=0;};
static vector<Label> generate(int N,Counts& counts){
    constexpr int step=4*7*19;
    array<vector<int>,step> classes;
    for(int a=1;a<step;a+=4)if(a%7 && a%19){
        for(int b=1;b<step;b+=4)if((a+b)%7==0 || (a-b)%7==0)
            if((a+b)%19==0 || (a-b)%19==0)classes[a].push_back(b);
        check(classes[a].size()==4);
    }
    vector<Label> out;
    #pragma omp parallel
    {
        vector<Label> found;
        Counts c;
        #pragma omp for schedule(dynamic,1024)
        for(int a=5;a<=N;a+=4)if(split[a]){
            for(int t:classes[a%step]){
                for(int b=a-1-((a-1-t+step)%step);b>0 && U(a-b)*(a-b)<2*U(b)*b;b-=step){
                    if(!split[b] || gcd(a,b)!=1)continue;
                    ++c.crt;
                    Label x{a,b,{}};
                    bool one=true,two=true;
                    for(int i=0;i<K;i++){
                        auto& T=tables[i];
                        int r=T.value(a,b);check(r>=0);
                        if(!T.single[r]){one=false;break;}
                        if(!T.project[r])two=false;
                        x.r[i]=uint16_t(r);
                    }
                    if(one)++c.one;
                    if(one && two)found.push_back(x);
                }
            }
        }
        #pragma omp critical(collect)
        {
            counts.crt+=c.crt;counts.one+=c.one;
            out.insert(out.end(),found.begin(),found.end());
        }
    }
    sort(out.begin(),out.end(),[](auto& x,auto& y){return pair{x.a,x.b}<pair{y.a,y.b};});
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
                for(int a=0;a<T.p;a++)if(T.project[a]){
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
                        bool ok=true;
                        for(int k=K-1;k>=0;k--){
                            auto& T=tables[k];
                            if(!T.ok[v[i].r[k]*T.p+v[j].r[k]]){ok=false;break;}
                            if(k==K-4)++hits.twelve;
                        }
                        if(ok){
                            ++hits.full;
                            #pragma omp critical(survivor)
                            cout<<"survivor "<<v[i].a<<"/"<<v[i].b<<" "<<v[j].a<<"/"<<v[j].b<<endl;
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
int main(int argc,char** argv){
    check(argc==2);int N=stoi(argv[1]);check(1<=N && N<=20000000);
    for(int p:primes)tables.emplace_back(p);
    U nr=count_ratios(N);Counts stats;
    cout<<"inclusive numerator "<<N<<"\ninput ratios "<<nr<<"\ninput pairs "<<decimal(choose2(nr))<<endl;
    auto v=generate(N,stats);
    cout<<"after 7 and 19 "<<stats.crt<<"\nsingle projection "<<stats.one
        <<"\npair projection "<<v.size()<<"\nprojected pairs "<<decimal(choose2(v.size()))<<endl;
    check(v.size()<=stats.one && stats.one<=stats.crt && stats.crt<=nr);
    auto c=join(v);
    cout<<"after 4 joins "<<c.four<<"\nafter 8 joins "<<c.eight
        <<"\nafter 12 joins "<<c.twelve<<"\nafter all "<<K<<" primes "<<c.full<<endl;
    return c.full?1:0;
}
