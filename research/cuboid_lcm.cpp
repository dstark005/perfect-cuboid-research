// Enumerate each possible lcm radius once, with no bound on either numerator.
// g++ -O3 -march=native -std=c++17 -fopenmp cuboid_lcm.cpp -o cuboid_lcm
#include <algorithm>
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
using S=__int128_t;
struct G {I x,y;};
static G mul(G a,G b){return {I(S(a.x)*b.x-S(a.y)*b.y),I(S(a.x)*b.y+S(a.y)*b.x)};}
static void ensure(bool x){if(!x)throw runtime_error("lcm consistency failure");}
static constexpr int A=64*63*65, B=11*17*19*23;
static bool qr[A*2],other[B];
static vector<uint32_t> tab;
static constexpr uint32_t marker=0x80000000U;
// Only indices 4k+1 are needed. Mark the smallest odd prime divisor,
// then store one odd-real Gaussian prime in every remaining prime entry.
static void init(U limit){
    for(U k=0;k<A;k++)qr[k*k%A]=qr[A+k*k%A]=true;
    for(U k=0;k<B;k++)other[k*k%B]=true;
    tab.resize(limit/4+1);
    for(U p=3;p*p<=limit;p+=2)
        for(U k=p*p/4;k<tab.size();k+=p)if(!tab[k])tab[k]=marker|p;
    for(U x=1;x*x<limit;x+=2)for(U y=2;x*x+y*y<=limit;y+=2){
        U k=(x*x+y*y)/4;
        if(!(tab[k]&marker))tab[k]=(x/2<<16)|y;
    }
}
struct Factor {G pi; int e;};
struct Leg {U len; unsigned rem;};
struct Counts {
    U groups=0,rows=0,cosines=0,pairs=0,trials=0,squares=0,integral=0,bodies=0;
    void merge(Counts a){groups+=a.groups;rows+=a.rows;cosines+=a.cosines;
        pairs+=a.pairs;trials+=a.trials;squares+=a.squares;
        integral+=a.integral;bodies+=a.bodies;}
};
struct Worker {
    Factor fact[16];int nf;
    vector<G> tmp,points;
    vector<Leg> xs,cs;
    Counts c;
    bool factor(U l){
        nf=0;
        while(l>1){
            auto a=tab[l/4];U p=a&marker?a^marker:l;
            if(p%4!=1)return false;
            auto r=tab[p/4]; G pi={I(2*(r>>16)+1),I(r&65535)};
            ensure(U(pi.x*pi.x+pi.y*pi.y)==p);
            int e=0;do{l/=p;e++;}while(l%p==0);
            fact[nf++]={pi,e};
        }
        return true;
    }
    // At a new prime retain conjugate pairs once, up to units.
    // The first point is always the axis. Only that point is self-conjugate.
    void circle(int scale,U radius,vector<Leg>& out){
        points.clear();points.push_back({1,0});
        for(int j=0;j<nf;j++){
            auto [pi,e]=fact[j];
            U p=pi.x*pi.x+pi.y*pi.y,pe=1;
            e*=scale;
            for(int i=0;i<e;i++)pe*=p;
            tmp.clear();
            for(auto a:points)tmp.push_back(mul(a,{I(pe),0}));
            G step=mul(pi,pi),v={1,0};
            for(int i=1;i<=e;i++){
                pe/=p;v=mul(v,step);
                G w=mul(v,{I(pe),0});
                for(size_t k=0;k<points.size();k++){
                    tmp.push_back(mul(points[k],w));
                    if(k)tmp.push_back(mul(points[k],{w.x,-w.y}));
                }
            }
            points.swap(tmp);
        }
        out.clear();
        for(size_t i=1;i<points.size();i++){
            auto [x,y]=points[i];
            ensure(x && y && U(abs(x))<radius && U(abs(y))<radius);
            for(U a:{U(abs(x)),U(abs(y))}){
                U r=scale==1?a*a:a;
                U b=r%A;out.push_back({a,unsigned(b*b%A)});
            }
        }
    }
    void run(U l){
        if(!factor(l))return;
        c.groups++;
        circle(1,l,xs);circle(2,l*l,cs);
        c.rows+=xs.size();c.cosines+=cs.size();c.pairs+=xs.size()*cs.size();
        for(auto [x,r]:xs){
            U x2=x*x,bad=x*l;
            W x4=W(x2)*x2;
            for(auto [C,s]:cs){
                if(C<=x2 || C==bad || !qr[A+s-r])continue;
                W t=W(C)*C-x4;
                if(!other[t%B])continue;
                ++c.trials;
                U k=U(sqrtl((long double)t));
                while(W(k)*k>t)--k;
                while(W(k+1)*(k+1)<=t)++k;
                if(W(k)*k!=t)continue;
                c.squares++;
                U a=gcd(l*l,C),b=gcd(x2,C);
                if((C/a)%b)continue;
                ++c.integral;
                U ratio=(C/a)/b,g=U(sqrtl((long double)ratio));
                while(g*g>ratio)--g;
                while((g+1)*(g+1)<=ratio)++g;
                if(g*g==ratio)++c.bodies;
                #pragma omp critical(print_lcm)
                cout<<"integral l X C K ratio "<<l<<" "<<x<<" "<<C<<" "<<k<<" "<<ratio<<endl;
            }
        }
    }
};
int main(int argc,char**argv){
    ensure(argc==3);U lo=stoull(argv[1]),hi=stoull(argv[2]);
    ensure(5<=lo && lo<=hi && hi<=3000000000ULL);
    double t=omp_get_wtime();init(hi);double setup=omp_get_wtime()-t;
    Counts total;
    I start=I(lo+(5-lo%4)%4);
    #pragma omp parallel
    {
        Worker w;
        #pragma omp for schedule(dynamic,4096)
        for(I l=start;l<=I(hi);l+=4)w.run(l);
        #pragma omp critical(totals)
        total.merge(w.c);
    }
    cout<<"inclusive "<<lo<<" "<<hi<<" threads "<<omp_get_max_threads()
        <<"\ngroups "<<total.groups<<" row legs "<<total.rows<<" cosine legs "<<total.cosines
        <<"\ncartesian pairs "<<total.pairs<<" root trials "<<total.trials<<" inner squares "<<total.squares
        <<" integral ratios "<<total.integral<<" square ratios "<<total.bodies
        <<"\nsetup seconds "<<setup<<" total seconds "<<omp_get_wtime()-t<<endl;
}
