#include "six_length.hpp"
#include <cstring>
#include <memory>
#include <mutex>
#include <map>
#include <tuple>
using namespace six_length;
extern "C" {
// PASS is only a necessary-screen result. The caller retains its exact verifier.
int cuboid_aux_screen(int kind,const char*const values[6],unsigned strip,unsigned bound,size_t max_bits){
 try{
  valid(values&&strip<=1&&kind>=0&&kind<=2,"C ABI argument mismatch");Options o{strip!=0,bound,max_bits};check_limits(o);
  Known input;input.kind=Kind(kind);
  for(size_t i=0;i<6;++i){
   valid(values[i],"missing decimal length");size_t length=0;const size_t limit=max_bits/3+4;
   while(values[i][length]){if(length>=limit)throw Error(Status::incomplete,"decimal length exceeds capability");
    valid(values[i][length]>='0'&&values[i][length]<='9',"strict unsigned decimal length required");++length;}
   valid(length>0&&mpz_set_str(input.values[i].get_mpz_t(),values[i],10)==0,"invalid decimal length");
  }
  // Tables are immutable; avoid repeated setup for scalar reconstruction calls.
  using Key=std::tuple<unsigned,unsigned,size_t>;
  static std::mutex mutex;static std::map<Key,std::shared_ptr<const Checker>> cache;
  std::shared_ptr<const Checker> checker;
  {std::lock_guard<std::mutex> lock(mutex);auto key=Key(strip,bound,max_bits);auto it=cache.find(key);
   if(it==cache.end()){if(cache.size()>=64)throw Error(Status::incomplete,"checker cache capacity");it=cache.emplace(key,std::make_shared<const Checker>(o)).first;}checker=it->second;}
  return int(checker->screen(input).status);
 }catch(const Error&e){return int(e.status);}catch(...){return int(Status::incomplete);}
}
const char*cuboid_aux_capabilities(){return "six-length-v1;exact-GMP;status0=necessary-pass,1=proved-reject,2=invalid,3=incomplete;no-coverage";}
}
