#pragma once
#include "campaign_hypotenuse_library.hpp"
#ifndef BATCH_LOG2_DEFAULT
#define BATCH_LOG2_DEFAULT 20u
#endif
static_assert(BATCH_LOG2_DEFAULT>=20u && BATCH_LOG2_DEFAULT<=22u,"internal batch size must be 1, 2 or 4 million odd inputs");
#include <atomic>
#include <condition_variable>
#include <memory>
#include <thread>

namespace campaign_cpu {
struct TaskResult {Summary summary;std::string error;uint64_t protocol_attempts=0;};
static bool quiet_retry_allowed(const TaskResult&r){return !r.error.empty()&&r.protocol_attempts==0;}
// Threads persist across batches; each mathematical call resets its own caches.
// A batch cannot be replaced until all writers have finished.
class Pool {
 const U body_min;
 const bool measure;
 double finished_at=0;
 std::vector<std::thread> threads;
 std::mutex mutex;
 std::condition_variable ready,finished;
 std::vector<U> jobs;
 std::vector<TaskResult> results;
 std::atomic<size_t> next{0};
 uint64_t generation=0;
 unsigned active=0;
 bool stopping=false;
 void worker(){
  uint64_t seen=0;
  for(;;){
   {std::unique_lock<std::mutex> lock(mutex);ready.wait(lock,[&]{return stopping||generation!=seen;});if(stopping)return;seen=generation;}
   for(;;){size_t index=next.fetch_add(1);if(index>=jobs.size())break;
    protocol_attempts=0;
    try{results[index].summary=run(jobs[index],false,body_min);}
    catch(const std::exception&e){results[index].error=e.what();}
    catch(...){results[index].error="unknown CPU exception";}
    results[index].protocol_attempts=protocol_attempts;
   }
   {std::lock_guard<std::mutex> lock(mutex);if(--active==0){if(measure)finished_at=now();finished.notify_all();}}
  }
 }
public:
 explicit Pool(unsigned n,U threshold=0,bool measurements=false):body_min(threshold),measure(measurements){
  require(body_min==0||body_min==(1ULL<<53),"unsupported pool body minimum");
  require(n>=1&&n<=64,"CPU thread count");threads.reserve(n);
  try{for(unsigned i=0;i<n;i++)threads.emplace_back([this]{worker();});}
  catch(...){ {std::lock_guard<std::mutex> lock(mutex);stopping=true;}ready.notify_all();for(auto&t:threads)t.join();throw; }
 }
 ~Pool(){
  {std::unique_lock<std::mutex> lock(mutex);finished.wait(lock,[&]{return active==0;});stopping=true;}
  ready.notify_all();for(auto&t:threads)t.join();
 }
 void start(const std::vector<U>& batch){
  std::lock_guard<std::mutex> lock(mutex);require(active==0,"CPU batch still active");
  require(batch.size()<=(size_t(1)<<BATCH_LOG2_DEFAULT),"CPU batch capacity");
  finished_at=0;jobs=batch;results.clear();results.resize(jobs.size());next=0;active=threads.size();++generation;ready.notify_all();
 }
 double completion_time(){std::lock_guard<std::mutex> lock(mutex);require(measure&&active==0,"CPU completion timing unavailable");return finished_at;}
 const std::vector<TaskResult>&wait(){
  std::unique_lock<std::mutex> lock(mutex);finished.wait(lock,[&]{return active==0;});return results;
 }
};
}
