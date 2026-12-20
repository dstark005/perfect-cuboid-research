// Independent check using two primitive pairs of integers and eight linear forms.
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

vector<I> divisorsM(I n){
    vector<I> r{1};
    for(I p:primes){
        if(p*p>n)break;
        if(n%p==0){
            for(int j=int(r.size())-1;j>=0;j--)r.push_back(p*r[j]);
            do n/=p;while(n%p==0);
        }
    }
    if(n>1)for(int j=int(r.size())-1;j>=0;j--)r.push_back(n*r[j]);
    return r;
}

struct PrimeRow {const Test* f; int r,flip;};
struct Row {
    I A,B,M;
    vector<int> fa,fb;
    vector<I> es;
    vector<PrimeRow> pr;
    I flat;
    Row(I a,I b):A(a),B(b),M(a*a+b*b){
        I ra,rb;
        fa=factors(A,&ra);fb=factors(B,&rb);flat=ra*rb;
        for(auto& f:tests){
            int p=f.p;
            if(B%p==0)continue;
            int r=A%p*power(B,p-2,p)%p;
            pr.push_back({&f,r,f.symbol[B%p]*240});
        }
    }
    bool preliminary(I m) const {
        I d=gcd(m,B)*(1+A%2);
        for(int p:fa)if(p!=2 && signbitp(d,p))return false;
        for(int p:fb)if(signbitp(gcd(m,A)*(1+A%2),p))return false;
        for(auto& [f,r,flip]:pr){
            int p=f->p;
            if(p>101)break;
            if(!r)continue;
            if(!(f->product[r*r%p]&(1<<(2*f->symbol[m%p]+f->symbol[d%p]))))return false;
        }
        return true;
    }
    bool match(I m,Four l,Four w,I e) const {
        // Target signs are ++++ and -++-. The factor B has been divided out
        // of the second set in the universal precomputed projective table.
        for(auto& [f,r,flip]:pr){
            int p=f->p;
            if(m%p==0 || M%p==0)continue;
            int mask=flip ^ 144 ^ (f->symbol[e%p]*240);
            for(int j=0;j<4;j++){
                mask^=f->symbol[l[j]%p]<<j;
                mask^=f->symbol[w[j]%p]<<(4+j);
            }
            if(!f->eight[r].test(mask)){if(A==104 && e==137 && l[1]==17 && l[2]==2 && w[3]==2)cerr<<"test "<<p<<" "<<r<<" "<<mask<<" "<<flip<<" "<<f->eight[r].count()<<endl;return false;}
        }
        return true;
    }
    bool allocate(I m,const vector<int>& q,int i,Four l,Four w) const {
        if(i<int(q.size())){
            int p=q[i];
            for(int j=0;j<4;j++){
                int k=A%p==0?(j^1):j;
                l[j]*=p;
                w[k]*=p;
                if(allocate(m,q,i+1,l,w))return true;
                l[j]/=p;
                w[k]/=p;
            }
            return false;
        }
        for(I e:es){
            for(int L:{0,1,2,4,8,12}){
                if((__builtin_popcount(unsigned(L))%2)!=(m%2==0))continue;
                for(int W:{0,1,2,4,8,12}){
                    if((__builtin_popcount(unsigned(W))%2)!=(m%2==0))continue;
                    // Exact dyadic placement for the rotation at an odd numerator.
                    if(A%2 && ((L==12)!=(e%2==0) || (W==12)==(L==12)))continue;
                    Four u=l,v=w;
                    for(int j=0;j<4;j++){
                        if((L>>j)&1)u[j]*=2;
                        if((W>>j)&1)v[j]*=2;
                    }
                    if(match(m,u,v,e))return true;
                }
            }
        }
        return false;
    }
    bool apply(I m){if(A==104)cerr<<"manual "<<match(m,{1,17,2,1},{1,17,1,2},137)<<endl;
        vector<int> q;
        for(int p:fa)if(p!=2 && m%p==0)q.push_back(p);
        for(int p:fb)if(m%p==0)q.push_back(p);
        if(es.empty())es=divisorsM(M);
        return allocate(m,q,0,{1,1,1,1},{1,1,1,1});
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
        if(!r.preliminary(m) || !r.apply(m)){
            cerr<<"failed "<<x<<" "<<y<<" "<<z<<" "<<D<<" m "<<m<<" prelim "<<r.preliminary(m)<<"\n";
            abort();
        }
        n++;
    }
    assert(n==98);
    cerr<<"direct positive controls "<<n<<"\n";
}

int main(int argc,char** argv){
    assert(argc==3);
    int limit=stoi(argv[1]),workers=stoi(argv[2]);
    assert(limit>=100000 && limit<=100000000);
    double t=omp_get_wtime();
    init(max(1000000,2*limit));
    controls();
    I total=0,classes=0,pass=0,kept=0;
    #pragma omp parallel for num_threads(workers) schedule(dynamic) reduction(+:total,classes,pass,kept)
    for(int u=2;u<=isq(limit);u++)for(int v=1+(u&1);v<u;v+=2){
        I B=u*u+v*v;
        if(B>limit)break;
        if(gcd(u,v)>1)continue;
        for(I A:{I(u*u-v*v),I(2*u*v)}){
            Row r(A,B);
            total++;
            vector<I> ds={1};
            for(auto& fs:{r.fa,r.fb})for(I p:fs)
                for(int i=int(ds.size())-1;i>=0;i--)ds.push_back(p*ds[i]);
            for(I m:ds){
                if(m<=2 || m==r.flat)continue;
                classes++;
                if(!r.preliminary(m))continue;
                pass++;
                if(!r.apply(m))continue;
                kept++;
                #pragma omp critical
                cout<<A<<" "<<B<<" "<<m<<"\n"<<flush;
            }
        }
    }
    cerr<<"B <= "<<limit<<" workers "<<workers<<" labels "<<total
        <<" alternatives "<<classes<<" after elementary tests "<<pass
        <<" eight-form survivors "<<kept<<" wall "<<omp_get_wtime()-t<<"\n";
}
