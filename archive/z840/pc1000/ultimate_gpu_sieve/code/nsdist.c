/* nsdist.c -- exact distribution of |S_x| (= (tau(x^2)-1)/2) and of the pair-work
   sum |S_x|^2/2 over odd x in [X0,X1), by segmented sieve.  Tells us how the GPU work
   is really distributed across x, which decides the kernel tiering. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned long long u64;
int main(int argc,char**argv){
  u64 X0=strtoull(argv[1],0,10), X1=strtoull(argv[2],0,10); if(!(X0&1)) X0++;
  u64 L=1; while(L*L<X1) L++;
  unsigned char*comp=calloc(L+1,1); unsigned*pr=malloc(sizeof(unsigned)*3500000); unsigned np=0;
  for(u64 q=3;q<=L;q+=2){ if(comp[q])continue; pr[np++]=(unsigned)q; for(u64 m=q*q;m<=L;m+=2*q) comp[m]=1; }
  fprintf(stderr,"primes to %llu: %u\n",L,np);
  const u64 SEG=1u<<22;               /* odds per segment */
  u64 *rem=malloc(SEG*8); unsigned *tau=malloc(SEG*4);
  static double bucket_cnt[24], bucket_pairs[24]; double totx=0, totpairs=0, totlegs=0;
  for(u64 s=X0;s<X1;s+=2*SEG){
    u64 n=(X1-s+1)/2; if(n>SEG) n=SEG;
    for(u64 i=0;i<n;i++){ rem[i]=s+2*i; tau[i]=1; }
    for(unsigned k=0;k<np;k++){ u64 p=pr[k]; u64 m=((s+p-1)/p)*p; if(!(m&1)) m+=p; if(m<s) m+=2*p;
      for(u64 v=m; v<s+2*n; v+=2*p){ u64 i=(v-s)>>1; unsigned e=0; while(rem[i]%p==0){ rem[i]/=p; e++; } tau[i]*= (2*e+1); } }
    for(u64 i=0;i<n;i++){ if(rem[i]>1) tau[i]*=3;            /* leftover prime, exponent 1 */
      double ns=(tau[i]-1)/2.0; int b=0; while((1u<<b)<tau[i] && b<23) b++;
      bucket_cnt[b]+=1; bucket_pairs[b]+=ns*ns/2; totx+=1; totlegs+=ns; totpairs+=ns*ns/2; }
  }
  printf("odd x = %.0f   mean|S_x| = %.2f   total pairs = %.6g   mean pairs/x = %.1f\n",totx,totlegs/totx,totpairs,totpairs/totx);
  printf("%-14s %14s %9s %14s %9s   %s\n","|S_x| range","count","%x","pairs","%work","cum%work");
  double cw=0;
  for(int b=0;b<24;b++){ if(bucket_cnt[b]==0) continue; cw+=bucket_pairs[b];
    printf("2^%-2d..2^%-2d %14.0f %8.4f%% %14.6g %8.4f%% %8.3f%%\n",b-2<0?0:b-2,b-1,bucket_cnt[b],100*bucket_cnt[b]/totx,bucket_pairs[b],100*bucket_pairs[b]/totpairs,100*cw/totpairs); }
  /* explicit tier cuts */
  double c1=0,c2=0,c3=0,c4=0,p1=0,p2=0,p3=0,p4=0;
  (void)c1;(void)p1;
  printf("\n(tier cuts use tau(x^2); |S_x| = (tau-1)/2)\n");
  return 0; }
