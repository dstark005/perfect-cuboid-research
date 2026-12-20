// Two exact right triangles, no local compatibility tables.
// g++ -std=c++17 -O3 -march=native -fopenmp cuboid_divisor_pair.cpp -o divisor_pair
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
#include <omp.h>
using namespace std;
using U=uint64_t;
using I=int64_t;
using W=__uint128_t;
using G=pair<I,I>;
static void check(bool b){if(!b)throw runtime_error("pair audit failed");}
static vector<vector<G>> circles;
static vector<vector<int>> powers;
static vector<int> active,spf;
static array<uint8_t,64*63*65> qr;
static U inv(I a,I b){
    if(b==1)return 0;
    I m=b,x=1,y=0;
    while(b){
        I q=a/b;
        a-=q*b;swap(a,b);x-=q*y;swap(x,y);
    }
    check(a==1);
    return U((x%m+m)%m);
}
static void setup(int H,int cutoff){
    for(U x=0;x<qr.size();++x)qr[x*x%qr.size()]=1;
    powers.resize(H+1);circles.resize(H+1);
    for(int i=1;i<=H;i++)circles[i].emplace_back(i,0);
    for(I a=2;a*a<H;a++)for(I b=1;b<a&&a*a+b*b<=H;b++)
        if((a-b)%2 && gcd(a,b)==1){
            I h=a*a+b*b;
            for(I r=1;r*h<=H;r++){
                circles[r*h].emplace_back(r*(a*a-b*b),2*r*a*b);
                circles[r*h].emplace_back(r*(a*a-b*b),-2*r*a*b);
            }
        }
    for(int m=5;m<=H;m+=4){
        int z=m,expected=1;bool valid=true;
        for(int p=2;p<=z;p++)if(z%p==0){
            if(p%4!=1){valid=false;break;}
            int e=0,v=1;
            do{z/=p;v*=p;e++;}while(z%p==0);
            powers[m].push_back(v);expected*=2*e+1;
        }
        if(valid){
            check(int(circles[m].size())==expected);
            active.push_back(m);
        }
    }
    // Needed only on the branch d>cutoff, where l <= H^2/(cutoff+1).
    I top=I(H)*H/(cutoff+1);
    check(top<=250000000);
    spf.resize(top+1);
    for(I i=2;i*i<=top;i++)if(!spf[i])
        for(I j=i*i;j<=top;j+=i)if(!spf[j])spf[j]=int(i);
}
static bool perfect(W z,U &r){
    if(!qr[z%qr.size()])return false;
    r=U(sqrtl((long double)z));
    while(W(r)*r>z)--r;
    while(W(r+1)*(r+1)<=z)++r;
    return W(r)*r==z;
}
struct Counts {
    U reps=0,crt=0,factors=0,divisors=0,squares=0,denoms=0,complement=0;
    void add(const Counts& c){
        reps+=c.reps;crt+=c.crt;factors+=c.factors;divisors+=c.divisors;
        squares+=c.squares;denoms+=c.denoms;complement+=c.complement;
    }
};
struct Pair {
    U m,n,R,S,l2,A;
    Counts& count;
    // m belongs to the larger absolute signed sum, n to the other.
    inline void test(U X2,U K,U C){
        if(C>=l2 || K==A)return;
        ++count.squares;
        U t=U((W(K)+A)/(24*S)),s=(K>A?K-A:A-K)/(24*R);
        check(W(t)*24*S==W(K)+A && s*24*R==(K>A?K-A:A-K));
        if(gcd(t,m)!=1||gcd(s,n)!=1)return;
        ++count.denoms;
        U h;
        if(!perfect(W(l2)*l2-W(C)*C,h))return;
        ++count.complement;
        #pragma omp critical(found)
        cout<<"candidate m n l^2 X^2 A K C "<<m<<" "<<n<<" "<<l2<<" "<<X2<<" "<<A<<" "<<K<<" "<<C<<endl;
    }
    inline void direct(U X2,U K){
        W z=W(X2)*X2+W(K)*K;
        if(z>=W(l2)*l2)return;
        U C;
        if(perfect(z,C))test(X2,K,C);
    }
    inline void small_gcd(U x2,U f2,U inverse){
        U z=A/12;
        U i=(z%R)*inverse%R;
        U upper=((l2-1)/12+z)/(2*S);
        for(;i<=upper;i+=R){
            if(2*i*S<=z)continue;
            ++count.crt;
            U K=12*(2*i*S-z);
            direct(x2,K);direct(f2,K);
        }
    }
    void large_gcd(U x,vector<U>& divisors){
        ++count.factors;
        U x2=x*x;
        divisors.clear();divisors.push_back(1);
        check(x<spf.size());
        while(x>1){
            U p=spf[x]?U(spf[x]):x;
            int e=0;
            do{x/=p;++e;}while(x%p==0);
            const size_t n0=divisors.size();
            U pe=1;
            for(int j=1;j<=4*e && pe<=(x2-1)/p;j++){
                pe*=p;
                for(size_t k=0;k<n0;k++)
                    if(divisors[k]<=(x2-1)/pe)divisors.push_back(pe*divisors[k]);
            }
        }
        const W norm=W(x2)*x2;
        for(U a:divisors){
            if(a>=x2||W(a)*(2*l2-a)<=norm)continue;
            ++count.divisors;
            U b=U(norm/a);
            if((a^b)&1)continue;
            U K=(b-a)/2;
            if((K+A)%(24*S)!=0 || (K>A?K-A:A-K)%(24*R)!=0)continue;
            test(x2,K,(a+b)/2);
        }
    }
};
int main(int argc,char**argv){
    check(argc==3);
    int H=stoi(argv[1]),cutoff=stoi(argv[2]);
    check(H>0&&H<=60000&&cutoff>=0&&cutoff<=60000);
    auto start=omp_get_wtime();
    setup(H,cutoff);
    Counts total;
    #pragma omp parallel
    {
        Counts c;
        vector<U> divisors;
        #pragma omp for schedule(dynamic,4)
        for(int i=0;i<int(active.size());i++){
            int m=active[i];
            for(int n:active){
                U d=gcd(m,n),M=m/d,N=n/d,R=M*M,S=N*N,l=M*n;
                U inverse=inv(S,R);
                int left=1;
                for(int power:powers[m])if(n%power)left*=power;
                int right=int(l/left);
                check(right<=n&&gcd(left,right)==1&&U(left)*right==l);
                for(auto [a,b]:circles[left])for(auto [f,g]:circles[right]){
                    I X=a*f-b*g,F=a*g+b*f;
                    if(X*F<=0)continue;
                    U x=abs(X),y=abs(F),A=x*y;
                    check(A%12==0);
                    ++c.reps;
                    Pair pair{U(m),U(n),R,S,l*l,A,c};
                    if(d<=U(cutoff))pair.small_gcd(x*x,y*y,inverse);
                    else {pair.large_gcd(x,divisors);pair.large_gcd(y,divisors);}
                }
            }
        }
        #pragma omp critical(merge)
        total.add(c);
    }
    cout<<"root limit "<<H<<" cutoff "<<cutoff<<" groups "<<active.size()<<" threads "<<omp_get_max_threads()
        <<"\nleg products "<<total.reps<<" CRT visits "<<total.crt<<" factorizations "<<total.factors
        <<" eligible divisors "<<total.divisors<<"\ncosine squares "<<total.squares
        <<" reduced "<<total.denoms<<" with square complement "<<total.complement
        <<"\nseconds "<<omp_get_wtime()-start<<endl;
    return 0;
}
