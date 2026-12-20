#include <iostream>
#include <cmath>
#include <cstdint>
#include <numeric>
using namespace std;
using I=__int128_t;
bool sq(I n){if(n<0)n=-n; if((0x02030213ULL & (1ULL<<(n%32)))==0)return false; I r=sqrtl(n);return r*r==n||(r+1)*(r+1)==n||(r-1)*(r-1)==n;}
int main(){
 for(int a=2;a<=14000;a++)for(int b=1+(a%2);b<a;b+=2){
 I u=1LL*a*a-1LL*b*b,v=2LL*a*b;
 for(int k=0;k<2;k++){
 if(sq(2*u*v*(85*u*u-84*v*v))&&gcd(a,b)==1) cout<<a<<' '<<b<<' '<<int64_t(u)<<' '<<int64_t(v)<<endl;
 swap(u,v);
 }
 }
}
