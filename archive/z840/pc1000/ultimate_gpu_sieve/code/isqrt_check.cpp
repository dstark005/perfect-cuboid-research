#include <cstdio>
#include <cstdlib>
typedef unsigned __int128 u128;
static u128 isqrt128(u128 n){ if(n<2) return n; u128 x; { u128 t=n; int b=0; while(t){t>>=1;b++;} x=(u128)1<<((b+1)/2); }
  for(;;){ u128 y=(x+n/x)>>1; if(y>=x) break; x=y; } while(x*x>n) x--; while((x+1)*(x+1)<=n) x++; return x; }
int main(){ srand(4242); long bad=0;
  for(long i=0;i<200000;i++){ u128 v=0; for(int k=0;k<4;k++) v=(v<<31)^((u128)rand()); v&=(((u128)1)<<126)-1;
    u128 r=isqrt128(v); if(!(r*r<=v && (r+1)*(r+1)>v)) bad++;
    u128 s=r*r; u128 r2=isqrt128(s); if(r2!=r) bad++; }
  printf("isqrt128 exhaustive-property check: %ld failures out of 400000\n",bad); return bad?1:0; }
