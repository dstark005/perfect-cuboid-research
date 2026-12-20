// Exact leg-product join. The included file supplies the residue tables.
// g++ -O3 -march=native -std=c++17 -fopenmp cuboid_exact_join.cpp -o exact_join
#define main direct_bitset_main
#include "cuboid_direct_pair.cpp"
#undef main
#include <map>
#include <utility>
using I=int64_t;
using small=uint32_t;
using G=pair<I,I>;
using List=vector<small>;

// Each entry in accepted[m] is u/24, with t = u/m^2 in lowest terms.
static vector<List> accepted;
static vector<vector<G>> circles;
static vector<vector<int>> powers;
static vector<int> active;
static vector<map<int,vector<U>>> index_m;
static I inverse(I a,I mod){
    if(mod==1)return 0;
    I b=mod,x=1,y=0;
    while(b){
        I q=a/b;
        a-=q*b;swap(a,b);
        x-=q*y;swap(x,y);
    }
    check(a==1);return (x%mod+mod)%mod;
}
static void init(int N){
    accepted.resize(N+1);circles.resize(N+1);
    powers.resize(N+1);index_m.resize(N+1);
    for(int m=1;m<=N;m++)circles[m].emplace_back(m,0);
    for(I r=2;r*r<N;r++)for(I s=1;s<r&&r*r+s*s<=N;s++)
        if((r-s)%2 && gcd(r,s)==1){
            I c=r*r+s*s;
            for(I j=1;j*c<=N;j++){
                circles[j*c].emplace_back(j*(r*r-s*s),2*r*s*j);
                circles[j*c].emplace_back(j*(r*r-s*s),-2*r*s*j);
            }
        }
    for(int m=1;m<=N;m+=4){
        int z=m,expected=1;bool valid=true;
        for(int p=2;p<=z;p++)if(z%p==0){
            if(p%4!=1){valid=false;break;}
            int power=1,e=0;
            do{power*=p;++e;z/=p;}while(z%p==0);
            powers[m].push_back(power);
            expected*=2*e+1;
        }
        if(valid){
            check(int(circles[m].size())==expected);
            active.push_back(m);
        }
    }
}
static void filter(int N){
    constexpr int wheel=7*11*19;
    U raw=0,visits=0,local=0,kept=0;
    #pragma omp parallel for schedule(dynamic,1) reduction(+:raw,visits,local,kept)
    for(int idx=0;idx<int(active.size());idx++){
        int m=active[idx];
        I mm=I(m)*m;
        U hi=U(sqrtl(2.L*mm*mm));
        check(W(hi)*hi<2*W(mm)*mm && W(hi+1)*(hi+1)>2*W(mm)*mm);
        raw+=coprime_count(m,hi);
        array<int,K> mul;
        for(int j=0;j<K;j++)mul[j]=24*tables[j].inv[mm%primes[j]]%primes[j];
        auto& list=accepted[m];
        int classes=0;
        for(int h=1;h<=wheel;h++){
            bool match=true;
            for(int j=0;j<3;j++)if(!tables[j].single[h*mul[j]%primes[j]]){match=false;break;}
            if(!match)continue;
            ++classes;
            for(I b=h;b<=I(hi/24);b+=wheel){
                ++visits;bool ok=true;
                array<int, K> test;
                int count=0;
                for(int j=3;j<K;j++){
                    int p=primes[j],t=int(b*mul[j]%p);
                    if(!tables[j].single[t]){ok=false;break;}
                    if(t*t%p==2)test[count++]=p;
                }
                if(!ok || gcd(b,I(m))!=1)continue;
                ++local;
                for(int j=0;j<count;j++){
                    U p=test[j];check(p%24==23);
                    W n=2*W(mm)*mm-W(24*b)*(24*b);
                    bool odd=false;while(n%p==0){n/=p;odd=!odd;}
                    if(odd){ok=false;break;}
                }
                if(ok){list.push_back(small(b));++kept;}
            }
        }
        check(classes==45);
        if(list.empty())continue;
        sort(list.begin(),list.end());
        for(int d=1;d<=m;d++)if(m%d==0){
            U M=m/d;
            auto& v=index_m[m][d];
            v.reserve(list.size());
            for(U b:list)v.push_back(((b%(M*M))<<32)|b);
            if(d>1)sort(v.begin(),v.end());
        }
    }
    cout<<"m <= "<<N<<" threads "<<omp_get_max_threads()<<" groups "<<active.size()
        <<"\nraw fractions "<<raw<<" pairs "<<decimal(choose2(raw))
        <<"\nwheel visits "<<visits<<" local "<<local<<" kept "<<kept
        <<" naive remaining pairs "<<decimal(choose2(kept))<<endl;
}

static void join_exact(){
    U reps=0,div24=0,lookups=0,hits=0,first=0,second=0,all=0;
    #pragma omp parallel for schedule(dynamic,1) reduction(+:reps,div24,lookups,hits,first,second,all)
    for(int ni=int(active.size())-1;ni>=0;--ni){
        int n=active[ni];
        const auto& right=accepted[n];
        if(right.empty())continue;
        vector<U> present((right.back()>>6)+1);
        for(small b:right)present[b>>6]|=U(1)<<(b&63);
        for(int mi=0;mi<=ni;mi++){
            int m=active[mi];
            if(accepted[m].empty())continue;
            int d=gcd(m,n);
            I M=m/d,N=n/d,R=M*M,S=N*N;
            I inv=inverse(S,R);
            const auto& v=as_const(index_m)[m].at(d);
            // Allocate each maximal prime power in lcm(m,n) to just one side.
            int left=1;
            for(int power:powers[m])if(n%power!=0)left*=power;
            int other=int(M*n/left);
            check(other<=n && gcd(left,other)==1 && I(left)*other==M*n);
            for(auto [a,b]:circles[left])for(auto [c,e]:circles[other]){
                I x=a*c-b*e,y=a*e+b*c;
                if(y==0)continue;
                ++reps;
                I xy=x*y; // For N<=60000, |xy| <= N^4/2 < 2^63.
                if(xy%12!=0)continue;
                ++div24;
                I z=xy/12;
                U key=(U((z%R+R)%R)*U(inv)%U(R))<<32;
                auto it=lower_bound(v.begin(),v.end(),key);
                for(;it!=v.end()&&(*it>>32)==(key>>32);++it){
                    ++lookups;
                    I i=small(*it);
                    I w=i*S-z;
                    check(w%R==0);
                    I j=abs(w/R);
                    if(!j||j>right.back()||(m==n&&j<=i))continue;
                    if(!(present[j>>6]>>(j&63)&1))continue;
                    ++hits;
                    // The sign of w is fixed by the exact shared row.
                    int sign=w>0?1:2;
                    bool ok=true;
                    for(int h=0;h<K;h++){
                        int k=K-1-h;
                        const auto& tab=tables[k];int p=tab.p;
                        int t=int((24*i%p)*tab.inv[I(m)*m%p]%p);
                        int s=int((24*j%p)*tab.inv[I(n)*n%p]%p);
                        if(!(tab.ok[t*p+s]&sign)){ok=false;break;}
                        if(h==3)++first;
                        if(h==7)++second;
                    }
                    if(ok){
                        ++all;
                        #pragma omp critical(found)
                        cout<<"survivor "<<24*i<<" / "<<m<<"^2 and "<<24*j<<" / "<<n<<"^2 sign "<<sign<<endl;
                    }
                }
            }
        }
    }
    cout<<"signed leg products "<<reps<<"\ndivisible by 24 "<<div24<<"\nresidue matches "<<lookups
        <<"\nexact hits "<<hits<<"\nafter 4 "<<first<<"\nafter 8 "<<second<<"\nafter all "<<all<<endl;
}
int main(int argc,char** argv){
    check(argc==2);int N=stoi(argv[1]);check(1<=N&&N<=60000);
    auto start=omp_get_wtime();
    for(int p:primes)tables.emplace_back(p);
    init(N);filter(N);
    auto t=omp_get_wtime();
    cout<<"generation seconds "<<t-start<<endl;
    join_exact();
    cout<<"join seconds "<<omp_get_wtime()-t<<"\ntotal seconds "<<omp_get_wtime()-start<<endl;
}
