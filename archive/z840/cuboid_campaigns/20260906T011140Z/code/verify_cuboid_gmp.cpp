// Independent exact cuboid verifier from the definition; shares no search code.
// g++ -O2 -std=c++17 verify_cuboid_gmp.cpp -lgmpxx -lgmp -o verify_cuboid_gmp
// Exit0 is reserved for a verified perfect cuboid. The explicit arithmetic
// selftest exits10 on success, so it cannot be mistaken for a witness.
#include <gmpxx.h>
#include <array>
#include <iostream>
#include <string>

static bool decimal(const char* s,mpz_class& value){
 if(!s||!*s)return false;
 for(const unsigned char* p=(const unsigned char*)s;*p;p++)if(*p<'0'||*p>'9')return false;
 return mpz_set_str(value.get_mpz_t(),s,10)==0;
}
static bool exact_square(const mpz_class& n,mpz_class& root){
 if(n<0)return false;
 mpz_class remainder;mpz_sqrtrem(root.get_mpz_t(),remainder.get_mpz_t(),n.get_mpz_t());
 return remainder==0;
}
static void strings(const std::array<mpz_class,3>& values){
 std::cout<<'[';for(unsigned i=0;i<values.size();i++)std::cout<<(i?",":"")<<'"'<<values[i].get_str()<<'"';std::cout<<']';
}
static void strings(const std::array<mpz_class,4>& values){
 std::cout<<'[';for(unsigned i=0;i<values.size();i++)std::cout<<(i?",":"")<<'"'<<values[i].get_str()<<'"';std::cout<<']';
}
static int selftest(){
 unsigned checked=0;
 for(unsigned bits:{0u,62u,93u,128u,256u,521u,1024u}){
  mpz_class scale=(mpz_class(1)<<bits)+17,a=3*scale,b=4*scale,c=5*scale,root;
  mpz_class norm=a*a+b*b;
  if(!exact_square(norm,root)||root!=c)return 3;
  if(exact_square(norm+1,root)||exact_square(norm-1,root))return 3;
  mpz_class square=c*c;
  if(!exact_square(square,root)||root!=c)return 3;
  checked+=4;
 }
 std::cout<<"{\"status\":\"SELFTEST_PASSED\",\"perfect_cuboid\":false,\"arithmetic_checks\":"<<checked<<"}"<<std::endl;
 return std::cout?10:3;
}
int main(int argc,char** argv){
 if(argc==2&&std::string(argv[1])=="--selftest")return selftest();
 if(argc!=4){std::cout<<"{\"status\":\"MALFORMED\",\"perfect_cuboid\":false,\"reason\":\"expected_exactly_three_decimal_edges\"}"<<std::endl;return 2;}
 std::array<mpz_class,3> e;
 for(unsigned i=0;i<3;i++)if(!decimal(argv[i+1],e[i])){
  std::cout<<"{\"status\":\"MALFORMED\",\"perfect_cuboid\":false,\"reason\":\"strict_unsigned_decimal_required\"}"<<std::endl;return 2;
 }
 if(e[0]<=0||e[1]<=0||e[2]<=0||e[0]==e[1]||e[0]==e[2]||e[1]==e[2]){
  std::cout<<"{\"status\":\"REJECTED\",\"perfect_cuboid\":false,\"reason\":\"nonpositive_or_equal_edges\",\"edges\":";strings(e);std::cout<<"}"<<std::endl;return 1;
 }
 std::array<mpz_class,4> radicands={e[0]*e[0]+e[1]*e[1],e[0]*e[0]+e[2]*e[2],e[1]*e[1]+e[2]*e[2],e[0]*e[0]+e[1]*e[1]+e[2]*e[2]};
 std::array<mpz_class,4> roots;std::array<bool,4> flags;bool all=true;
 for(unsigned i=0;i<4;i++){flags[i]=exact_square(radicands[i],roots[i]);all=all&&flags[i];}
 std::cout<<"{\"status\":\""<<(all?"VERIFIED":"REJECTED")<<"\",\"perfect_cuboid\":"<<(all?"true":"false")<<",\"edges\":";strings(e);
 std::cout<<",\"square_flags\":[";
 for(unsigned i=0;i<4;i++)std::cout<<(i?",":"")<<(flags[i]?"true":"false");
 std::cout<<"],\""<<(all?"diagonals":"floor_roots")<<"\":";strings(roots);
 mpz_class common;mpz_gcd(common.get_mpz_t(),e[0].get_mpz_t(),e[1].get_mpz_t());mpz_gcd(common.get_mpz_t(),common.get_mpz_t(),e[2].get_mpz_t());
 std::cout<<",\"gcd\":\""<<common.get_str()<<"\",\"primitive\":"<<(common==1?"true":"false")<<"}"<<std::endl;
 if(!std::cout)return 3;
 return all?0:1;
}
