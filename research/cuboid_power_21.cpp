// Sieve the rational pair 1-c_n*c_j = square, c_n=21/X(2nG).
// Input N threads firstPrime. All 1<=j<n<=N, no parity assumption.
// Blocks are precomputed periods of 64 consecutive *columns* of j values.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <omp.h>
using namespace std;
using word=uint64_t;
int mod(long long a,int p){int x=a%p;return x<0?x+p:x;}
int inv(int x,int p){
    int a=1; x=mod(x,p);assert(x);
    for(int n=p-2;n;n>>=1,x=x*x%p) if(n&1)a=a*x%p;
    return a;
}
bool prime(int p){
    for(int q=2;q*q<=p;q++)if(p%q==0)return false;
    return p>1;
}
struct Point{int x,y;};
Point add(Point a,Point b,int p){
    if(a.x<0)return b;
    if(b.x<0)return a;
    if(a.x==b.x && (a.y+b.y)%p==0)return {-1,0};
    int s=a.x==b.x?mod(3LL*a.x*a.x-441,p)*inv(2*a.y,p)%p:
      mod(b.y-a.y,p)*inv(b.x-a.x,p)%p;
    int x=mod(s*s-a.x-b.x,p);
    int y=mod(s*(a.x-x)-a.y,p);
    assert(mod(1LL*y*y-1LL*x*x*x+441*x,p)==0);
    return {x,y};
}
struct Test {
    int p,q;
    vector<int> c;
    vector<char> squares;
    vector<word> masks;
    bool ok(int a,int b) const{
        // Infinite c is left untested. Only finite nonzero nonsquares reject.
        return a<0||b<0||squares[mod(1-a*b,p)];
    }
    Test(int p,bool pre):p(p),squares(p,0){
        Point G{p-3,36%p},T=add(G,G,p),a{-1,0};
        for(int j=0;j<p;j++)squares[j*j%p]=1;
        do{
            c.push_back(a.x<0?0:a.x==0?-1:21*inv(a.x,p)%p);
            a=add(a,T,p);assert((int)c.size()<=2*p+1);
        }while(a.x>=0);
        q=c.size();
        if(!pre)return;
        masks.resize(q*q);
        // First compute a 64-cell window starting at every residue by a
        // sliding recurrence, then permute to starting columns 1+64*b.
        vector<word> v(q);
        for(int i=0;i<q;i++){
            word m=0;
            for(int j=q+62;j>=0;--j){
                m=(m<<1)|word(ok(c[i],c[j%q]));
                if(j<q)v[j]=m;
            }
            for(int b=0;b<q;b++)masks[i*q+b]=v[(1+64*b)%q];
        }
    }
};
int main(int argc,char**argv){
    assert(argc==4);
    const int N=atoi(argv[1]),nt=atoi(argv[2]),start=atoi(argv[3]);
    assert(1<N && N<=2000000 && nt>=1 && nt<=64 && start>=11 && start<3000);
    const int pre=16,all=128;
    vector<Test> a;
    for(int p=start;int(a.size())<all;p++){
        if(!prime(p))continue;
        assert(p<10000);
        Test t(p,int(a.size())<pre);
        if(t.q>=40)a.push_back(move(t));
    }
    long long tested=0,first=0,live=0;
    printf("N=%d workers=%d tables=%d first=%d last=%d\n",N,nt,all,a.front().p,a.back().p);
    printf("block primes and periods");
    for(int i=0;i<pre;i++)printf(" %d/%d",a[i].p,a[i].q);
    puts("");
    #pragma omp parallel num_threads(nt) reduction(+:tested,first,live)
    {
        vector<word> buf((N+63)/64);
        #pragma omp for schedule(dynamic,64)
        for(int n=2;n<=N;n++){
            int w=(n-1+63)/64;
            fill_n(buf.data(),w,~word(0));
            if((n-1)%64)buf[w-1]>>=64-(n-1)%64;
            tested+=n-1;
            for(int i=0;i<pre;i++){
                auto& t=a[i];
                auto src=&t.masks[(n%t.q)*t.q];
                for(int b=0;b<w;b+=t.q){
                    int lim=min(w-b,t.q);
                    for(int j=0;j<lim;j++)buf[b+j]&=src[j];
                }
            }
            for(int b=0;b<w;b++){
                for(word m=buf[b];m;m&=m-1){
                    int j=1+64*b+__builtin_ctzll(m);
                    assert(1<=j && j<n); first++;
                    int i=pre;
                    while(i<all && a[i].ok(a[i].c[n%a[i].q],a[i].c[j%a[i].q]))i++;
                    if(i==all){
                        live++;
                        #pragma omp critical
                        printf("survivor %d %d\n",j,n);
                    }
                }
            }
        }
    }
    assert(tested==1LL*N*(N-1)/2);
    printf("pairs=%lld after_block=%lld survivors=%lld\n",tested,first,live);
    return live?2:0;
}
