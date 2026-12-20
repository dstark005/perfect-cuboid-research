// verify_cuboid.cpp -- INDEPENDENT exact verifier for a perfect-cuboid candidate.
// Written from the definition only; shares no code with the sieve.
// usage: verify_cuboid x y z     -> prints VERIFIED / REJECTED plus the four diagonals.
// Uses unsigned __int128 and an exact integer square root (Newton with exact integer correction).
#include <cstdio>
#include <cstdlib>
#include <cstring>
typedef unsigned __int128 u128;
static void p128(char* buf, u128 v){ char t[64]; int n=0; if(!v){ buf[0]='0'; buf[1]=0; return; }
  while(v){ t[n++]='0'+(int)(v%10); v/=10; } for(int i=0;i<n;i++) buf[i]=t[n-1-i]; buf[n]=0; }
static u128 isqrt128(u128 n){                      // exact floor(sqrt(n))
  if(n<2) return n;
  u128 x=1; { u128 t=n; int b=0; while(t){ t>>=1; b++; } x = (u128)1 << ((b+1)/2); }   // 2^ceil(b/2) >= sqrt(n)
  for(;;){ u128 y=(x + n/x)>>1; if(y>=x) break; x=y; }
  while(x*x>n) x--;                                 // exact correction
  while((x+1)*(x+1)<=n) x++;
  return x;
}
static bool issq(u128 n, u128& r){ r=isqrt128(n); return r*r==n; }
static u128 parse(const char* s){ u128 v=0; for(; *s; s++){ if(*s<'0'||*s>'9') return 0; v=v*10+(u128)(*s-'0'); } return v; }
int main(int argc,char**argv){
  int brick=0; if(argc>4 && !strcmp(argv[4],"--brick")) brick=1;
  if(argc<4){ fprintf(stderr,"usage: verify_cuboid x y z [--brick]\n"); return 2; }
  u128 x=parse(argv[1]), y=parse(argv[2]), z=parse(argv[3]);
  if(!x||!y||!z){ printf("REJECTED nonpositive-or-unparsable\n"); return 1; }
  // overflow guard: x,y,z < 2^63 keeps x^2+y^2+z^2 < 2^127
  const u128 LIM=((u128)1)<<62;
  if(x>=LIM||y>=LIM||z>=LIM){ printf("REJECTED too-large-for-128-bit-verifier\n"); return 1; }
  u128 a,b,c,d; bool ok=true;
  ok &= issq(x*x+y*y,a);
  ok &= issq(x*x+z*z,b);
  ok &= issq(y*y+z*z,c);
  if(brick) d=0; else ok &= issq(x*x+y*y+z*z,d);
  char bx[64],by[64],bz[64],ba[64],bb[64],bc[64],bd[64];
  p128(bx,x);p128(by,y);p128(bz,z);p128(ba,a);p128(bb,b);p128(bc,c);p128(bd,d);
  if(!ok){ printf("REJECTED x=%s y=%s z=%s\n",bx,by,bz); return 1; }
  if(x==y||y==z||x==z){ printf("REJECTED degenerate-equal-edges\n"); return 1; }
  printf("%s x=%s y=%s z=%s d_xy=%s d_xz=%s d_yz=%s D=%s\n",brick?"VERIFIED_BRICK":"VERIFIED",bx,by,bz,ba,bb,bc,bd);
  return 0;
}
