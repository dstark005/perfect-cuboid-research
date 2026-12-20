/*
 * lsum2_moments.c -- certificate-side moment assembler for L'(E,1).
 *
 * This reads exactly the same prime/a_p tables as lsum2.c and reconstructs
 * every a_n for 1 <= n <= K.  It does not evaluate E_1 in floating point.
 * Instead it partitions the positive integers into 64 equal subintervals of
 * each dyadic octave and records, for k=0,...,9,
 *
 *   M_k = sum (a_n/n) u_n^k,   A_k = sum |a_n/n| |u_n|^k,
 *   u_n = n/n_c - 1,
 *
 * where n_c is the exact rational centre of that dyadic subinterval.  A Sage
 * verifier evaluates the degree-eight Taylor polynomial of
 * E_1(2*pi*n/sqrt(N)) with real-ball arithmetic and uses A_9 for the exact
 * Taylor remainder.  Thus no expint implementation is part of this C stage.
 *
 * We use long-double Kahan sums for M_k.  The verifier inflates every printed
 * M_k and A_k by 1e-9*A_k, far exceeding a direct worst-case roundoff bound:
 * at K < 2^34 a bin contains < 2^27 terms, so even naive accumulation has
 * gamma_n < 8e-12 when LDBL_MANT_DIG >= 64; term formation and the final
 * <=40-way merge remain below 1e-15 relative to the corresponding absolute
 * sum.  The program refuses a narrower long-double format.
 *
 * Build: gcc -O3 -fopenmp -o lsum2_moments lsum2_moments.c -lm
 */

#include <float.h>
#include <math.h>
#include <omp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { uint64_t p; int32_t ap; int32_t flag; } Rec;
typedef struct { uint64_t p; int32_t a; } PA;

#define NBIN 4096
#define NMOM 10

static int cmp_pa(const void *x, const void *y) {
    uint64_t a = ((const PA *)x)->p, b = ((const PA *)y)->p;
    return a < b ? -1 : a > b;
}

static int dyadic_bin(uint64_t n, int *exponent, int *subindex,
                      long double *centre) {
    int e = 63 - __builtin_clzll(n);
    uint64_t base = 1ULL << e;
    int s = (int)(((__uint128_t)(n - base) * 64) / base);
    if (s > 63) s = 63;
    *exponent = e;
    *subindex = s;
    *centre = (long double)base * (128.0L + 2.0L*s + 1.0L) / 128.0L;
    return 64*e + s;
}

int main(int argc, char **argv) {
    if (argc < 5) {
        fprintf(stderr, "usage: lsum2_moments N K fixups table1 [table2 ...]\n");
        return 1;
    }
    if (LDBL_MANT_DIG < 64) {
        fprintf(stderr, "ERROR: LDBL_MANT_DIG=%d < 64\n", LDBL_MANT_DIG);
        return 2;
    }
    const char *Nstr = argv[1];
    uint64_t K = strtoull(argv[2], 0, 10);

    size_t cap = 1 << 20, cnt = 0;
    uint64_t *pr = (uint64_t *)malloc(cap * sizeof(uint64_t));
    int32_t *ap = (int32_t *)malloc(cap * sizeof(int32_t));
    for (int fno = 4; fno < argc; fno++) {
        FILE *f = fopen(argv[fno], "rb");
        if (!f) { fprintf(stderr, "cannot open %s\n", argv[fno]); return 3; }
        Rec buf[65536]; size_t got;
        while ((got = fread(buf, sizeof(Rec), 65536, f)) > 0) {
            if (cnt + got > cap) {
                cap = (cnt + got) * 2;
                pr = (uint64_t *)realloc(pr, cap*sizeof(uint64_t));
                ap = (int32_t *)realloc(ap, cap*sizeof(int32_t));
            }
            for (size_t j=0; j<got; j++) {
                pr[cnt] = buf[j].p;
                ap[cnt] = buf[j].flag ? INT32_MIN : buf[j].ap;
                cnt++;
            }
        }
        fclose(f);
    }

    size_t fcap=1024, nfix=0;
    uint64_t *fp=(uint64_t *)malloc(fcap*sizeof(uint64_t));
    int32_t *fa=(int32_t *)malloc(fcap*sizeof(int32_t));
    FILE *fixf=fopen(argv[3],"r");
    if (!fixf) { fprintf(stderr,"cannot open fixups\n"); return 4; }
    unsigned long long pp; long long aa;
    while (fscanf(fixf,"%llu %lld",&pp,&aa)==2) {
        if (nfix==fcap) {
            fcap*=2;
            fp=(uint64_t *)realloc(fp,fcap*sizeof(uint64_t));
            fa=(int32_t *)realloc(fa,fcap*sizeof(int32_t));
        }
        fp[nfix]=pp; fa[nfix]=(int32_t)aa; nfix++;
    }
    fclose(fixf);

    size_t added=0;
    for (size_t i=0; i<nfix; i++) {
        size_t lo=0,hi=cnt;
        while (lo<hi) { size_t m=(lo+hi)/2; if (pr[m]<fp[i]) lo=m+1; else hi=m; }
        if (lo<cnt && pr[lo]==fp[i]) ap[lo]=fa[i];
        else {
            if (cnt==cap) {
                cap*=2;
                pr=(uint64_t *)realloc(pr,cap*sizeof(uint64_t));
                ap=(int32_t *)realloc(ap,cap*sizeof(int32_t));
            }
            pr[cnt]=fp[i]; ap[cnt]=fa[i]; cnt++; added++;
        }
    }
    if (added) {
        size_t base=cnt-added;
        PA *tail=(PA *)malloc(added*sizeof(PA));
        for (size_t i=0;i<added;i++) { tail[i].p=pr[base+i]; tail[i].a=ap[base+i]; }
        qsort(tail,added,sizeof(PA),cmp_pa);
        long long i=(long long)base-1,j=(long long)added-1,k=(long long)cnt-1;
        while (j>=0) {
            if (i>=0 && pr[i]>tail[j].p) { pr[k]=pr[i]; ap[k]=ap[i]; i--; }
            else { pr[k]=tail[j].p; ap[k]=tail[j].a; j--; }
            k--;
        }
        free(tail);
    }
    size_t w=0;
    for (size_t i=0;i<cnt;i++) {
        if (ap[i]==INT32_MIN) { fprintf(stderr,"unresolved flag at %llu\n",(unsigned long long)pr[i]); return 5; }
        if (w && pr[i]==pr[w-1]) {
            if (ap[i]!=ap[w-1]) { fprintf(stderr,"conflicting duplicate\n"); return 6; }
            continue;
        }
        pr[w]=pr[i]; ap[w]=ap[i]; w++;
    }
    cnt=w;

    size_t Nlen=strlen(Nstr);
    uint8_t *bad=(uint8_t *)calloc(cnt,1);
#pragma omp parallel for schedule(static)
    for (size_t i=0;i<cnt;i++) {
        uint64_t r=0,p=pr[i];
        for (size_t j=0;j<Nlen;j++) r=(r*10+(Nstr[j]-'0'))%p;
        bad[i]=(r==0);
    }

    /* The Z840 has ample RAM; 2^26 halves repeated scans of the 4.3e8-prime
       table while keeping the 40-thread working set below 40 GiB. */
    const uint64_t BS=1ULL<<26;
    uint64_t nblocks=(K+BS-1)/BS;
    int nth=omp_get_max_threads();
    size_t stride=NBIN*NMOM;
    long double *mom=(long double *)calloc((size_t)nth*stride,sizeof(long double));
    long double *cmp=(long double *)calloc((size_t)nth*stride,sizeof(long double));
    long double *abm=(long double *)calloc((size_t)nth*stride,sizeof(long double));
    uint64_t *counts=(uint64_t *)calloc((size_t)nth*NBIN,sizeof(uint64_t));
    uint64_t *mins=(uint64_t *)malloc((size_t)nth*NBIN*sizeof(uint64_t));
    uint64_t *maxs=(uint64_t *)calloc((size_t)nth*NBIN,sizeof(uint64_t));
    for (size_t i=0;i<(size_t)nth*NBIN;i++) mins[i]=UINT64_MAX;

    fprintf(stderr,"primes=%zu K=%llu blocks=%llu threads=%d LDBL_MANT_DIG=%d\n",
            cnt,(unsigned long long)K,(unsigned long long)nblocks,nth,LDBL_MANT_DIG);

#pragma omp parallel
    {
        int tid=omp_get_thread_num();
        int32_t *an=(int32_t *)malloc(BS*sizeof(int32_t));
        uint64_t *rem=(uint64_t *)malloc(BS*sizeof(uint64_t));
#pragma omp for schedule(dynamic,1)
        for (uint64_t bl=0;bl<nblocks;bl++) {
            uint64_t L=bl*BS+1,R=L+BS-1; if (R>K) R=K;
            uint64_t len=R-L+1;
            for (uint64_t i=0;i<len;i++) { an[i]=1; rem[i]=L+i; }
            for (size_t i=0;i<cnt;i++) {
                uint64_t p=pr[i]; if (p>R) break;
                uint64_t st=(L+p-1)/p*p; if (st>R) continue;
                int64_t ape[64]; int emax=1; uint64_t pe=p;
                ape[0]=1; ape[1]=ap[i];
                while (pe<=R/p) {
                    pe*=p; emax++;
                    ape[emax]=bad[i] ? ape[emax-1]*ap[i]
                        : ape[emax-1]*ap[i]-(int64_t)p*ape[emax-2];
                }
                for (uint64_t n=st;n<=R;n+=p) {
                    uint64_t q=n-L,rr=rem[q]; int e=0;
                    while (rr%p==0) { rr/=p; e++; }
                    rem[q]=rr;
                    int64_t next=(int64_t)an[q]*ape[e];
                    if (next<INT32_MIN || next>INT32_MAX) {
                        fprintf(stderr,"a_n int32 overflow at %llu\n",(unsigned long long)n);
                        exit(9);
                    }
                    an[q]=(int32_t)next;
                }
            }
            for (uint64_t i=0;i<len;i++) {
                uint64_t n=L+i;
                if (rem[i]!=1) { fprintf(stderr,"missing prime at %llu\n",(unsigned long long)n); exit(7); }
                if (!an[i]) continue;
                int e,s; long double nc;
                int bin=dyadic_bin(n,&e,&s,&nc);
                if (bin>=NBIN) { fprintf(stderr,"bin overflow\n"); exit(8); }
                size_t bi=(size_t)tid*NBIN+bin;
                counts[bi]++;
                if (n<mins[bi]) mins[bi]=n;
                if (n>maxs[bi]) maxs[bi]=n;
                long double coeff=(long double)an[i]/(long double)n;
                long double u=(long double)n/nc-1.0L;
                long double up=1.0L;
                for (int k=0;k<NMOM;k++) {
                    size_t pos=(size_t)tid*stride+(size_t)bin*NMOM+k;
                    long double term=coeff*up;
                    long double y=term-cmp[pos], t=mom[pos]+y;
                    cmp[pos]=(t-mom[pos])-y; mom[pos]=t;
                    abm[pos]+=fabsl(term);
                    up*=u;
                }
            }
        }
        free(an); free(rem);
    }

    printf("MOMENT_CERT_V1 N %s K %llu NBIN %d NMOM %d THREADS %d LDBL_MANT_DIG %d\n",
           Nstr,(unsigned long long)K,NBIN,NMOM,nth,LDBL_MANT_DIG);
    for (int bin=0;bin<NBIN;bin++) {
        uint64_t count=0,mn=UINT64_MAX,mx=0;
        long double M[NMOM]={0},A[NMOM]={0};
        for (int t=0;t<nth;t++) {
            size_t bi=(size_t)t*NBIN+bin;
            count+=counts[bi];
            if (mins[bi]<mn) mn=mins[bi];
            if (maxs[bi]>mx) mx=maxs[bi];
            for (int k=0;k<NMOM;k++) {
                size_t pos=(size_t)t*stride+(size_t)bin*NMOM+k;
                M[k]+=mom[pos]; A[k]+=abm[pos];
            }
        }
        if (!count) continue;
        int e=bin/64,s=bin%64;
        uint64_t base=1ULL<<e;
        printf("BIN %d E %d S %d BASE %llu MIN %llu MAX %llu COUNT %llu",
               bin,e,s,(unsigned long long)base,(unsigned long long)mn,
               (unsigned long long)mx,(unsigned long long)count);
        for (int k=0;k<NMOM;k++) printf(" M%d %.21Le A%d %.21Le",k,M[k],k,A[k]);
        printf("\n");
    }
    printf("MOMENT_CERT_COMPLETE\n");
    return 0;
}
