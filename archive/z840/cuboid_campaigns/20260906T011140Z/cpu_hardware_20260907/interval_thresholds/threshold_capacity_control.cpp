#define main interval_program_main
#include "interval_reference.cpp"
#undef main
int main(){try{
 initialize_protocol();
 for(unsigned n: {DIRECT_LIMIT, DIRECT_LIMIT+2u}){
  std::vector<Leg> legs;for(unsigned i=0;i<n;i++){W v=100000+i;legs.push_back({v,(U)v*(U)v,1});}
  legs[0]={3,9,2};legs[1]={4,16,4};legs[2]={5,25,1};legs[3]={((W)1<<64)+5,25,1};
  std::vector<PairHit> hits;direct_pairs(117,legs,0,0,[&](PairHit h){hits.push_back(h);});
  require(hits.size()==2,"capacity fixture count");
  std::sort(hits.begin(),hits.end(),[](PairHit a,PairHit b){return a.c<b.c;});
  require(hits[0].i==0&&hits[0].j==1&&hits[0].c==2&&hits[1].i==0&&hits[1].j==1&&hits[1].c==3,"capacity fixture labels");
 }
 bool rejected=false;try{std::vector<Leg> a(DIRECT_LIMIT+3u);direct_pairs(117,a,0,0,[](PairHit){});}catch(const std::exception&){rejected=true;}
 require(rejected,"capacity overflow rejection");
 std::printf("{\"kind\":\"TEST_ONLY_capacity\",\"direct_limit\":%u,\"positive_and_collision_labels\":4,\"overflow_rejected\":true}\n",(unsigned)DIRECT_LIMIT);
 return 0;
}catch(const std::exception&e){std::fprintf(stderr,"FAIL %s\n",e.what());return 3;}}
