// Streaming version of cuboid_cosine_direct.cpp. Outputs a superset for
// cuboid_cosine_exception.py. For each prime allow either sign of e independently.
// Separate the A,B divisor filters, compute rotations lazily, do not factor M.
// Joint binary elimination for each odd prime of the proposed assignment.
// No elliptic rank calls, no Kummer reduction tables, no assumption on u=gcd(x,D).
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;
using I = int64_t;
using Masks = bitset<256>;
using Four = array<I,4>;
vector<int> primes;
struct Test {int p; vector<int> symbol, product; vector<Masks> eight;};
vector<Test> tests;

I mod(I x,I p){return (x%p+p)%p;}
I power(I x,I n,I p){
    I y=1;
    for(x=mod(x,p);n;n>>=1,x=x*x%p)if(n&1)y=y*x%p;
    return y;
}
int signbitp(I x,I p){assert(x%p);return power(x,(p-1)/2,p)!=1;}

void init(int limit){
    vector<bool> isp(limit+1,true);
    for(int p=2;p<=limit;p++)if(isp[p]){
        primes.push_back(p);
        for(I k=I(p)*p;k<=limit;k+=p)isp[k]=false;
        if(p==2 || p>997)continue;
        Test f{p,vector<int>(p,1),vector<int>(p),vector<Masks>(p)};
        for(int j=1;j<p;j++)f.symbol[j*j%p]=0;
        f.symbol[0]=-1;
        if(p<=101)for(int c=1;c<p;c++)for(int v=1;v<p;v++){
            if(f.symbol[c]!=f.symbol[v])continue;
            for(int d=0;d<2;d++){
                bool ok=true;
                for(int i:{1+c,1-c,1+v,1-v})if(i%p && f.symbol[mod(i,p)]!=d)ok=false;
                if(ok) f.product[c*v%p]|=1<<(f.symbol[c]*2+d);
            }
        }
        if(p%4==1)for(auto& z:f.product)z|=1; // possible pole in c or v
        for(int r=0;r<p;r++){
            if((r*r+1)%p==0)continue;
            Masks& allowed=f.eight[r];
            for(int u=0;u<=p;u++){
                int s=u==p?1:u,t=u==p?0:1,S=r*s-t,T=s+r*t;
                array<int,8> w={s,t,s+t,s-t,S,T,S+T,S-T};
                int flip=0,zero=0;
                for(int j=0;j<8;j++){
                    int z=f.symbol[mod(w[j],p)];
                    if(z<0)zero|=1<<j;
                    else flip|=z<<j;
                }
                for(int mask=zero;;mask=(mask-1)&zero){
                    allowed.set(flip^mask);
                    allowed.set(255^flip^mask);
                    if(mask==0)break;
                }
            }
        }
        tests.emplace_back(move(f));
    }
}

vector<int> factors(I n,I* sf=nullptr){
    vector<int> result;
    I s=1;
    for(int p:primes){
        if(I(p)*p>n)break;
        if(n%p==0){
            result.push_back(p);
            bool odd=false;
            do{n/=p;odd=!odd;}while(n%p==0);
            if(odd)s*=p;
        }
    }
    if(n>1){assert(n<=INT32_MAX || sf==nullptr);s*=n;}
    if(n>1 && n<=INT32_MAX)result.push_back(n);
    if(sf)*sf=s;
    return result;
}

struct PrimeRow {const Test* f; int r,flip;};
struct Row {
    I A,B,M;
    vector<int> fa,fb;
    
    mutable vector<PrimeRow> pr;
    mutable size_t next=0;
    void extend(int through) const {
        for(;next<tests.size() && tests[next].p<=through;++next){
            const auto& f=tests[next];
            int p=f.p;
            if(B%p==0)continue;
            int r=A%p*power(B,p-2,p)%p;
            pr.push_back({&f,r,f.symbol[B%p]*240});
        }
    }
    vector<I> divisors(const vector<int>& fs, const vector<int>& other) const {
        // A prime of one side sees only the local character of the other.
        vector<I> ds{1};
        for(I p:fs)for(int j=int(ds.size())-1;j>=0;j--)ds.push_back(p*ds[j]);
        for(int p:other)if(p!=2){
            auto rejected=[&](I d){return signbitp(d*(1+A%2),p);};
            ds.erase(remove_if(ds.begin(),ds.end(),rejected),ds.end());
        }
        return ds;
    }
    I flat;
    Row(I a,I b):A(a),B(b),M(a*a+b*b){
        I ra,rb;
        fa=factors(A,&ra);fb=factors(B,&rb);flat=ra*rb;
    }
    bool preliminary(I m) const {
        I d=gcd(m,B)*(1+A%2);
        extend(101);
        for(auto& [f,r,flip]:pr){
            int p=f->p;
            if(p>101)break;
            if(!r)continue;
            if(!(f->product[r*r%p]&(1<<(2*f->symbol[m%p]+f->symbol[d%p]))))return false;
        }
        return true;
    }
    bool match(I m,Four l,Four w) const {
        // Target signs are ++++ and -++-. The factor B has been divided out
        // of the second set in the universal precomputed projective table.
        for(size_t h=0;;h++){
            if(h==pr.size()){
                if(next==tests.size())break;
                extend(997);
                if(h==pr.size())break;
            }
            auto [f,r,flip]=pr[h];
            int p=f->p;
            if(m%p==0 || M%p==0)continue;
            int mask=flip ^ (f->symbol[p-1]*144);
            for(int j=0;j<4;j++){
                mask^=f->symbol[l[j]%p]<<j;
                mask^=f->symbol[w[j]%p]<<(4+j);
            }
            if(!f->eight[r].test(mask) && !f->eight[r].test(mask^240))return false;
        }
        return true;
    }
    // For p dividing m, let j name the single vanishing line. The three
    // other signs are fixed up to complement. The sign of the p-free part
    // at j is obtained by imposing the total sign of m/p. Compare modulo
    // simultaneous complement, using two bits since both parities agree.
    static int project(int bits){return ((bits^(bits>>1))&1)|(((bits^(bits>>2))&1)<<1);}
    static int expected(int minus,int two,int total,int j){
        const int patterns[4]={8*minus,0,minus+8*(minus^two),4*two};
        int v=patterns[j];
        return project(v^((__builtin_parity(unsigned(v))^total)<<j));
    }
    bool apply(I m){
        vector<int> q;
        for(int p:fa)if(p!=2 && m%p==0)q.push_back(p);
        for(int p:fb)if(m%p==0)q.push_back(p);
        const int n=q.size();
        assert(n>=1 && n<=15);
        using U=uint64_t;
        // Signature, four bits per prime. Each odd factor has a choice
        // of four lines, i.e. two bits. The second placement is forced.
        U base=0,col[30]={},dyad[2][16]={};
        for(int i=0;i<n;i++){
            int p=q[i],minus=signbitp(-1,p),two=signbitp(2,p),total=signbitp(m/p,p);
            int shift=4*i;
            for(int h=0;h<16;h++){
                dyad[0][h]|=U(two*project(h))<<shift;
                dyad[1][h]|=U(two*project(h))<<(shift+2);
            }
            base^=U(minus*project(9))<<(shift+2);
            for(int k=0;k<n;k++){
                int sw=A%q[k]==0;
                int bit=i==k?0:signbitp(q[k],p);
                int a[4];
                for(int j=0;j<4;j++){
                    auto code=[&](int t){return i==k?expected(minus,two,total,t):bit*project(1<<t);};
                    a[j]=code(j)|(code(j^sw)<<2);
                }
                assert((a[0]^a[1]^a[2]^a[3])==0);
                base^=U(a[0])<<shift;
                for(int b=0;b<2;b++)col[2*k+b]^=U(a[0]^a[1<<b])<<shift;
            }
        }
        U pivot[64]={},coeff[64]={},kernel[30]={};
        int dim=0;
        for(int i=0;i<2*n;i++){
            U x=col[i],y=U(1)<<i;
            while(x){
                int j=__builtin_ctzll(x);
                if(!pivot[j]){pivot[j]=x;coeff[j]=y;break;}
                x^=pivot[j];y^=coeff[j];
            }
            if(!x)kernel[dim++]=y;
        }
        for(int L:{0,1,2,4,8,12})for(int W:{0,1,2,4,8,12}){
            if(__builtin_parity(unsigned(L))!=(m%2==0) ||
               __builtin_parity(unsigned(W))!=(m%2==0))continue;
            if(A%2 && (W==12)==(L==12))continue;
            U x=base^dyad[0][L]^dyad[1][W],y=0;
            while(x){
                int j=__builtin_ctzll(x);
                if(!pivot[j])break;
                x^=pivot[j];y^=coeff[j];
            }
            if(x)continue;
            // Walk an affine solution set in Gray code order.
            for(U h=0;h<(U(1)<<dim);h++){
                if(h)y^=kernel[__builtin_ctzll(h)];
                Four l,w;
                for(int j=0;j<4;j++){
                    l[j]=1+((L>>j)&1);w[j]=1+((W>>j)&1);
                }
                for(int i=0;i<n;i++){
                    int j=(y>>(2*i))&3;
                    l[j]*=q[i];w[j^(A%q[i]==0)]*=q[i];
                }
                if(match(m,l,w))return true;
            }
        }
        return false;
    }
};

I isq(I n){
    I t=0;
    for(I j=1LL<<30;j;j>>=1)if((t+j)*(t+j)<=n)t+=j;
    return t;
}
void controls(){
    ifstream inp("cuboid_joint_controls_500000.txt");
    string line;getline(inp,line);
    int n=0;
    while(getline(inp,line)){
        istringstream s(line);I x,y,z,D;
        s>>x>>y>>z>>D;
        I g=isq(D*D-y*y),k=isq(D*D-z*z),u=gcd(x,D);
        I C=g*k+y*z,m=1;
        for(I p:primes){
            if(p*p>C)break;
            bool odd=false;
            while(C%p==0){C/=p;odd=!odd;}
            if(odd)m*=p;
        }
        m*=C;
        Row r(x/u,D/u);
        auto da=r.divisors(r.fa,r.fb),db=r.divisors(r.fb,r.fa);
        if(find(da.begin(),da.end(),gcd(m,r.A))==da.end() ||
           find(db.begin(),db.end(),gcd(m,r.B))==db.end() ||
           !r.preliminary(m) || !r.apply(m)){
            cerr<<"failed "<<x<<" "<<y<<" "<<z<<" "<<D<<" m "<<m<<" prelim "<<r.preliminary(m)<<"\n";
            abort();
        }
        n++;
    }
    assert(n==98);
    cerr<<"direct positive controls "<<n<<"\n";
}

int main(int argc,char** argv){
    assert(argc==3 || argc==4);
    int limit=stoi(argv[1]),workers=stoi(argv[2]);
    int low=argc==4?stoi(argv[3]):0;
    assert(limit>=100000 && limit<=1000000000 && 0<=low && low<limit && workers>0);
    double t=omp_get_wtime();
    init(1000000);
    controls();
    I total=0,classes=0,pass=0,kept=0;
    #pragma omp parallel for num_threads(workers) schedule(dynamic) reduction(+:total,classes,pass,kept)
    for(int u=2;u<=isq(limit);u++)for(int v=1+(u&1);v<u;v+=2){
        I B=u*u+v*v;
        if(B>limit)break;
        if(B<=low || gcd(u,v)>1)continue;
        for(I A:{I(u*u-v*v),I(2*u*v)}){
            Row r(A,B);
            total++;
            classes+=(I(1)<<(r.fa.size()+r.fb.size()))-1-(A%2==0)-(r.flat>2);
            auto da=r.divisors(r.fa,r.fb),db=r.divisors(r.fb,r.fa);
            for(I ma:da)for(I mb:db){
                I m=ma*mb;
                if(m<=2 || m==r.flat)continue;
                if(!r.preliminary(m))continue;
                pass++;
                if(!r.apply(m))continue;
                kept++;
                #pragma omp critical
                cout<<A<<" "<<B<<" "<<m<<"\n"<<flush;
            }
        }
    }
    cerr<<low<<" < B <= "<<limit<<" workers "<<workers<<" labels "<<total
        <<" alternatives "<<classes<<" after elementary tests "<<pass
        <<" linear survivors "<<kept<<" wall "<<omp_get_wtime()-t<<"\n";
}
