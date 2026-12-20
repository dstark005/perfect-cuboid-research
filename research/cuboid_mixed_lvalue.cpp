// Certify a nonzero central L-value by an interval around a finite sum.
// Input positive roots r < s on y^2=x(x-r)(x-s), K terms, thread count.
// Build against PARI TLS and MPFR. Do not disable assertions.
#include <cassert>
#include <cstdint>
#include <vector>
#include <iostream>
#include <cmath>
#include <string>
#include <limits>
#include <omp.h>
#include <pari/pari.h>
#include <mpfr.h>
using namespace std;
using i128=__int128_t;
using ui=unsigned long;

const ui Q=1UL<<60;
const ui H=1UL<<53;
const int precBits=192;
long qbound(const char* N,bool upper){
    mpfr_t n,x;
    mpfr_inits2(precBits,n,x,(mpfr_ptr)0);
    auto up=upper?MPFR_RNDU:MPFR_RNDD;
    auto down=upper?MPFR_RNDD:MPFR_RNDU;
    assert(mpfr_set_str(n,N,10,up)==0);
    mpfr_sqrt(n,n,up);
    mpfr_const_pi(x,down);
    mpfr_mul_ui(x,x,2,down);
    mpfr_div(x,x,n,down);
    mpfr_neg(x,x,up);
    mpfr_exp(x,x,up);
    mpfr_mul_ui(x,x,Q,up);
    long r=mpfr_get_si(x,up);
    mpfr_clears(n,x,(mpfr_ptr)0);
    return r;
}

// For K<n<=2K split the divisor function at sqrt(2K). The contribution
// for d<=sqrt(2K) is a geometric series with ratio q^d. Farther away
// the elementary d(n)<=2 sqrt(n) gives the plain geometric bound.
double tail(ui hi,ui K){
    const auto u=MPFR_RNDU, d=MPFR_RNDD;
    mpfr_t q,x,w,h,y,z,sum;
    mpfr_inits2(precBits,q,x,w,h,y,z,sum,(mpfr_ptr)0);
    mpfr_set_ui(q,hi,u);mpfr_div_ui(q,q,Q,u);
    mpfr_set_ui(sum,0,u);mpfr_set_ui(z,1,u);
    for(ui j=1;j*j<=2*K;j++){
        mpfr_mul(z,z,q,u);
        mpfr_ui_sub(w,1,z,d);
        mpfr_ui_div(w,1,w,u);
        mpfr_add(sum,sum,w,u);
    }
    mpfr_pow_ui(x,q,K+1,u);mpfr_mul(x,x,sum,u);
    mpfr_sqrt_ui(h,K,d);mpfr_div(x,x,h,u);
    mpfr_pow_ui(y,q,2*K+1,u);mpfr_ui_sub(w,1,q,d);
    mpfr_div(y,y,w,u);mpfr_add(x,x,y,u);mpfr_mul_ui(x,x,4,u);
    double res=mpfr_get_d(x,u);
    mpfr_clears(q,x,w,h,y,z,sum,(mpfr_ptr)0);
    return res;
}

int main(int argc,char**argv){
    assert(argc==5);
    double t0=omp_get_wtime();
    pari_init(256UL<<20,1000000);
    const ui K=stoul(argv[3]);int jobs=stoi(argv[4]);
    assert(K>100 && K<=2000000000 && jobs>=1 && jobs<=48);
    GEN r=strtoi(argv[1]),s=strtoi(argv[2]);
    assert(signe(r)>0 && cmpii(s,r)>0);
    GEN a=addii(r,s),b=mulii(r,s);
    GEN E0=ellinit(mkvec5(gen_0,negi(a),gen_0,b,gen_0),nullptr,DEFAULTPREC);
    GEN E=ellminimalmodel(E0,nullptr);
    GEN N=gel(ellglobalred(E),1);
    assert(ellrootno_global(E)==1);
    char *ns=GENtostr(N);
    ui lo=qbound(ns,false),hi=qbound(ns,true);
    assert(hi>lo && hi-lo<=2 && hi<Q);
    // The integral model y^2=x^3+A4*x+A6 obtained by x'=9x-3(r+s), y'=27y.
    GEN A4=mulsi(27,subii(mulsi(3,b),sqri(a)));
    GEN A6=mulsi(27,mulii(a,subii(mulsi(9,b),mulsi(2,sqri(a)))));
    GEN oldbad=mulsi(6,mulii(b,subii(s,r)));
    vector<int> ap(K+1,0);
    vector<uint32_t> least(K+1,0),ps;
    for(ui i=2;i<=K;i++){
        if(!least[i]){least[i]=i;ps.push_back(i);}
        for(ui p:ps){
            if(p>least[i] || i*p>K)break;
            least[i*p]=p;
        }
    }
    vector<pari_thread> threads(jobs);
    GEN args=mkvec3(A4,A6,oldbad);
    for(int j=1;j<jobs;j++)pari_thread_alloc(&threads[j],8UL<<20,args);
    #pragma omp parallel num_threads(jobs)
    {
        int id=omp_get_thread_num();
        GEN z=id==0?args:pari_thread_start(&threads[id]);
        GEN aa=gel(z,1),bb=gel(z,2),bad=gel(z,3);
        pari_sp initial=avma;
        #pragma omp for schedule(dynamic,512)
        for(size_t i=0;i<ps.size();i++){
            ui p=ps[i];
            if(umodiu(bad,p)!=0){
                long tr=Fl_elltrace(umodiu(aa,p),umodiu(bb,p),p);
                assert(tr*tr<=long(4*p) && ((p+1-tr)%4)==0);
                ap[p]=int(tr);
            }
            avma=initial;
        }
        if(id)pari_thread_close();
    }
    for(int j=1;j<jobs;j++)pari_thread_free(&threads[j]);
    for(ui p:ps)if(umodiu(oldbad,p)==0)ap[p]=itos(ellap(E,utoi(p)));
    ap[1]=1;
    for(ui n=4;n<=K;n++){
        ui p=least[n],m=n/p;
        if(m==1)continue;
        long v=long(ap[p])*ap[m];
        if(least[m]==p && umodiu(N,p))v-=long(p)*ap[m/p];
        assert(v<=INT32_MAX && v>=INT32_MIN);
        ap[n]=v;
    }
    GEN check=ellanQ_zv(E,min(200000UL,K));
    for(long i=1;i<lg(check);i++)assert(check[i]==ap[i]);
    // H-scaled Horner recurrence. The two divisions each lose <1 ulp.
    // Approximation of q adds at most max(|acc|)*(hi-lo)/Q per step.
    long acc=0;ui mx=0;
    for(ui n=K;n>0;n--){
        i128 a0=i128(ap[n])*H/n+i128(acc)*lo/Q;
        assert(a0<INT64_MAX && a0>INT64_MIN);
        acc=long(a0);mx=max(mx,ui(labs(acc)));
    }
    long value=long(i128(acc)*lo/Q);
    // Round the error upward in H-units, once per step.
    ui loss=(K+1)*(2+ui((i128(mx)*(hi-lo)+Q-1)/Q));
    assert(loss<(1UL<<52));
    double radius=tail(hi,K);
    // Use a power-of-two denominator and a ceiling on the tail for a
    // strictly integer comparison of lower and upper endpoints.
    assert(radius>=0 && radius<1e6);
    ui upperTail=ui(ceil(ldexp(radius,36)));
    i128 left=i128(labs(value))*2, right=i128(loss)*2+(i128(upperTail)<<17);
    cout<<argv[1]<<" "<<argv[2]<<" "<<ns<<" "<<K<<" "<<lo<<" "<<hi<<" "<<mx<<" "<<value
        <<" "<<loss<<" "<<upperTail<<" "<<int(left>right)<<" "<<omp_get_wtime()-t0<<endl;
    pari_free(ns);pari_close();
}
