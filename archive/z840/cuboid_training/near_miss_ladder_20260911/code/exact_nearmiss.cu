// Exact nearest-target near-miss summaries. No floating arithmetic in search.
// File interface documented by --help; --cpu-reference makes no CUDA calls.
#include <cuda_runtime.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

#define HD __host__ __device__ __forceinline__
constexpr unsigned THREADS = 128;
constexpr uint32_t MAX_INPUT_BLOCKS = 4096;
constexpr unsigned LIMBS = 17;
constexpr unsigned PRODUCT_LIMBS = 2*LIMBS;
constexpr unsigned INPUT_BITS = 538;
constexpr uint32_t INVALID = 0xffffffffu;

struct U544 { uint32_t v[LIMBS]; };
static_assert(sizeof(U544)==68,"NM544V1 requires exactly seventeen little-endian words");
static_assert(INPUT_BITS>32*(LIMBS-1)&&INPUT_BITS<32*LIMBS,"input bound must fit the final partial limb");
struct Rec { uint32_t i,j,k; };
struct Eval { U544 delta,target; uint32_t matched,width; };
struct State {
    Rec best[3];                 // absolute, target-relative, leading-bit fraction
    Rec top[3];                  // strict >60%, sorted as pinned Python kernel
    Rec zero;
    uint64_t pairs,targets,threshold,zeros;
};
struct Input { uint64_t offset,pairs,block_offset; uint32_t n,blocks; };
struct Work { uint64_t pair_start; uint32_t input,reserved; };
static_assert(sizeof(State)==120 && sizeof(Input)==32 && sizeof(Work)==16,
              "Python capacity preflight must match native storage layout");

HD Rec invalid_rec() { return Rec{INVALID,INVALID,INVALID}; }
HD bool valid(Rec r) { return r.i != INVALID; }
HD bool same(Rec a,Rec b) { return a.i==b.i && a.j==b.j && a.k==b.k; }
HD int index_cmp(Rec a,Rec b) {
    if(a.i!=b.i) return a.i<b.i?-1:1;
    if(a.j!=b.j) return a.j<b.j?-1:1;
    if(a.k!=b.k) return a.k<b.k?-1:1;
    return 0;
}
HD int cmp544(const U544&a,const U544&b) {
    for(int i=int(LIMBS)-1;i>=0;--i) if(a.v[i]!=b.v[i]) return a.v[i]<b.v[i]?-1:1;
    return 0;
}
HD U544 add544(const U544&a,const U544&b) {
    U544 out{};uint64_t carry=0;
    for(int i=0;i<int(LIMBS);++i){uint64_t z=uint64_t(a.v[i])+b.v[i]+carry;out.v[i]=uint32_t(z);carry=z>>32;}
    return out; // Inputs <2^538 imply sum <2^539, so final carry is zero.
}
HD U544 sub544(const U544&a,const U544&b) {
    U544 out{};uint64_t borrow=0;
    for(int i=0;i<int(LIMBS);++i){uint64_t bv=uint64_t(b.v[i])+borrow;out.v[i]=uint32_t(uint64_t(a.v[i])-bv);borrow=uint64_t(a.v[i])<bv;}
    return out; // Caller supplies a >= b.
}
HD unsigned bit_length(const U544&a) {
    for(int i=int(LIMBS)-1;i>=0;--i) if(a.v[i]) {
#ifdef __CUDA_ARCH__
        return unsigned(i*32+32-__clz(a.v[i]));
#else
        return unsigned(i*32+32-__builtin_clz(a.v[i]));
#endif
    }
    return 0;
}
HD void mul1088(const U544&a,const U544&b,uint32_t*out) {
    for(int i=0;i<int(PRODUCT_LIMBS);++i)out[i]=0;
    for(int i=0;i<int(LIMBS);++i){
        uint64_t carry=0;
        for(int j=0;j<int(LIMBS);++j){
            // (2^32-1)^2 + (2^32-1) + (2^32-1) <= 2^64-1.
            uint64_t z=uint64_t(a.v[i])*b.v[j]+out[i+j]+carry;
            out[i+j]=uint32_t(z);carry=z>>32;
        }
        out[i+LIMBS]=uint32_t(carry); // This limb was untouched by prior rows.
    }
}
HD int relative_cmp(const Eval&a,const Eval&b) {
    uint32_t left[PRODUCT_LIMBS],right[PRODUCT_LIMBS];
    mul1088(a.delta,b.target,left);mul1088(b.delta,a.target,right);
    for(int i=int(PRODUCT_LIMBS)-1;i>=0;--i)if(left[i]!=right[i])return left[i]<right[i]?-1:1;
    return 0;
}
HD Eval evaluate(const U544*sq,Rec r) {
    U544 norm=add544(sq[r.i],sq[r.j]);Eval out{};out.target=sq[r.k];
    out.delta=cmp544(norm,out.target)>=0?sub544(norm,out.target):sub544(out.target,norm);
    U544 diff{};for(int i=0;i<int(LIMBS);++i)diff.v[i]=norm.v[i]^out.target.v[i];
    unsigned nl=bit_length(norm),tl=bit_length(out.target);
    out.width=nl>tl?nl:tl;out.matched=out.width-bit_length(diff);return out;
}
HD int prefix_cmp(const Eval&a,const Eval&b) {
    unsigned left=a.matched*b.width,right=b.matched*a.width;
    return left>right?-1:(left<right?1:0); // Better prefix sorts first.
}
HD bool better(const U544*sq,Rec a,Rec b,int metric) {
    if(!valid(a))return false;if(!valid(b))return true;
    Eval A=evaluate(sq,a),B=evaluate(sq,b);int c;
    if(metric==0){
        c=cmp544(A.delta,B.delta);if(c)return c<0;
        c=relative_cmp(A,B);if(c)return c<0;
        c=prefix_cmp(A,B);if(c)return c<0;
    }else if(metric==1){
        c=relative_cmp(A,B);if(c)return c<0;
        c=cmp544(A.delta,B.delta);if(c)return c<0;
        c=prefix_cmp(A,B);if(c)return c<0;
    }else{
        c=prefix_cmp(A,B);if(c)return c<0;
        c=relative_cmp(A,B);if(c)return c<0;
        c=cmp544(A.delta,B.delta);if(c)return c<0;
    }
    return index_cmp(a,b)<0;
}
HD State empty_state() {
    State out{};for(int i=0;i<3;++i){out.best[i]=invalid_rec();out.top[i]=invalid_rec();}
    out.zero=invalid_rec();return out;
}
HD void insert_top(const U544*sq,State&state,Rec r) {
    if(!valid(r))return;
    for(int i=0;i<3;++i)if(same(state.top[i],r))return;
    for(int i=0;i<3;++i)if(better(sq,r,state.top[i],2)){
        for(int j=2;j>i;--j)state.top[j]=state.top[j-1];state.top[i]=r;break;
    }
}
HD void consider(const U544*sq,State&state,Rec r) {
    ++state.targets;Eval e=evaluate(sq,r);
    if(bit_length(e.delta)==0){
        ++state.zeros;if(!valid(state.zero)||index_cmp(r,state.zero)<0)state.zero=r;
    }
    for(int m=0;m<3;++m)if(better(sq,r,state.best[m],m))state.best[m]=r;
    if(100u*e.matched>60u*e.width){++state.threshold;insert_top(sq,state,r);}
}
HD void merge(const U544*sq,State&left,const State&right) {
    left.pairs+=right.pairs;left.targets+=right.targets;left.threshold+=right.threshold;left.zeros+=right.zeros;
    for(int m=0;m<3;++m)if(better(sq,right.best[m],left.best[m],m))left.best[m]=right.best[m];
    for(int i=0;i<3;++i)insert_top(sq,left,right.top[i]);
    if(valid(right.zero)&&(!valid(left.zero)||index_cmp(right.zero,left.zero)<0))left.zero=right.zero;
}
HD uint64_t prefix_pairs(uint32_t n,uint32_t i) {return uint64_t(i)*(2ull*n-i-1)/2;}
HD State analyze_pair_id(const U544*sq,uint32_t n,uint64_t pair_id) {
    State out=empty_state();uint32_t low=0,high=n-1;
    while(low+1<high){uint32_t mid=low+(high-low)/2;if(prefix_pairs(n,mid)<=pair_id)low=mid;else high=mid;}
    uint32_t i=low,j=i+1+uint32_t(pair_id-prefix_pairs(n,i));out.pairs=1;
    U544 norm=add544(sq[i],sq[j]);low=0;high=n;
    while(low<high){uint32_t mid=low+(high-low)/2;if(cmp544(sq[mid],norm)<0)low=mid+1;else high=mid;}
    int64_t down=int64_t(low)-1;uint32_t up=low;
    while(down>=0&&(uint32_t(down)==i||uint32_t(down)==j))--down;
    while(up<n&&(up==i||up==j))++up;
    if(down>=0)consider(sq,out,Rec{i,j,uint32_t(down)});
    if(up<n)consider(sq,out,Rec{i,j,up});
    return out;
}

__global__ void pair_kernel(const U544*all,const Input*inputs,const Work*work,State*blocks) {
    const Work task=work[blockIdx.x];const Input input=inputs[task.input];const U544*sq=all+input.offset;
    State local=empty_state();
    const uint64_t stride=uint64_t(input.blocks)*THREADS;
    for(uint64_t p=task.pair_start+threadIdx.x;p<input.pairs;p+=stride){
        State leaf=analyze_pair_id(sq,input.n,p);merge(sq,local,leaf);
    }
    __shared__ State shared[THREADS];shared[threadIdx.x]=local;__syncthreads();
    for(unsigned step=THREADS/2;step;step/=2){
        if(threadIdx.x<step)merge(sq,shared[threadIdx.x],shared[threadIdx.x+step]);__syncthreads();
    }
    if(threadIdx.x==0)blocks[blockIdx.x]=shared[0];
}
__global__ void input_kernel(const U544*all,const Input*inputs,const State*blocks,State*out) {
    const Input input=inputs[blockIdx.x];const U544*sq=all+input.offset;State local=empty_state();
    for(uint32_t b=threadIdx.x;b<input.blocks;b+=THREADS)merge(sq,local,blocks[input.block_offset+b]);
    __shared__ State shared[THREADS];shared[threadIdx.x]=local;__syncthreads();
    for(unsigned step=THREADS/2;step;step/=2){
        if(threadIdx.x<step)merge(sq,shared[threadIdx.x],shared[threadIdx.x+step]);__syncthreads();
    }
    if(threadIdx.x==0)out[blockIdx.x]=shared[0];
}

static void cuda_check(cudaError_t e,const char*what){if(e!=cudaSuccess)throw std::runtime_error(std::string(what)+": "+cudaGetErrorString(e));}
#define CUDA(call) cuda_check((call),#call)
template<typename T>static void device_alloc(T**p,size_t count){CUDA(cudaMalloc(reinterpret_cast<void**>(p),std::max(size_t(1),count)*sizeof(T)));}
template<typename T>static void read_exact(std::ifstream&in,T*where,size_t n){
    if(n>size_t(std::numeric_limits<std::streamsize>::max())/sizeof(T))throw std::runtime_error("input too large");
    if(!in.read(reinterpret_cast<char*>(where),std::streamsize(n*sizeof(T))))throw std::runtime_error("truncated binary input");
}
static void print_rec(std::ostream&out,Rec r){if(!valid(r))out<<"null";else out<<'['<<r.i<<','<<r.j<<','<<r.k<<']';}
static void warn_zero(uint32_t input,Rec r){
    std::fprintf(stderr,"UNVERIFIED_ZERO_INPUT input=%u i=%u j=%u k=%u\n",input,r.i,r.j,r.k);std::fflush(stderr);
}

int main(int argc,char**argv){
    try{
        std::string input_path,output_path;int device=0,cpu_threads=1;bool cpu=false;uint64_t max_work_bytes=1ull<<30;
        for(int i=1;i<argc;++i){std::string a=argv[i];
            if(a=="--input"&&i+1<argc)input_path=argv[++i];
            else if(a=="--output"&&i+1<argc)output_path=argv[++i];
            else if(a=="--device"&&i+1<argc)device=std::stoi(argv[++i]);
            else if(a=="--cpu-reference")cpu=true;
            else if(a=="--cpu-threads"&&i+1<argc)cpu_threads=std::stoi(argv[++i]);
            else if(a=="--max-work-bytes"&&i+1<argc)max_work_bytes=std::stoull(argv[++i]);
            else if(a=="--help"){
                std::cout<<"--input FILE --output FILE [--device N] [--cpu-reference] [--cpu-threads 1..44] [--max-work-bytes N]\n"
                         <<"Input: magic NM544V1\\0; little-endian u32 input_count; per input u32 n then n ascending positive 544-bit values (17*u32, each <2^538).\n";
                return 0;
            }else throw std::runtime_error("unknown/incomplete option: "+a);
        }
        if(input_path.empty()||output_path.empty())throw std::runtime_error("--input and --output are required");
        if(cpu_threads<1||cpu_threads>44)throw std::runtime_error("CPU thread count must be 1..44");
        if(max_work_bytes==0)throw std::runtime_error("positive work memory limit required");
        auto wall0=std::chrono::steady_clock::now();
        std::ifstream in(input_path,std::ios::binary);if(!in)throw std::runtime_error("cannot open input");
        char magic[8];read_exact(in,magic,8);const char expected[8]={'N','M','5','4','4','V','1',0};
        if(std::memcmp(magic,expected,8))throw std::runtime_error("binary magic mismatch");
        uint32_t ninputs;read_exact(in,&ninputs,1);
        if(ninputs==0||ninputs>1000000)throw std::runtime_error("input batch count out of range");
        std::vector<Input> inputs;std::vector<Work> work;std::vector<U544> squares;
        for(uint32_t index=0;index<ninputs;++index){
            uint32_t n;read_exact(in,&n,1);if(n>1000000)throw std::runtime_error("partner count out of range");
            uint64_t pairs=uint64_t(n)*(n?uint64_t(n-1):0)/2,nb=std::min(uint64_t(MAX_INPUT_BLOCKS),(pairs+THREADS-1)/THREADS);
            if(nb>0xffffffffull||work.size()+nb>0x7fffffffull)throw std::runtime_error("batch launch size too large; use smaller input batches");
            uint64_t estimate=(uint64_t(squares.size())+n)*sizeof(U544)+uint64_t(ninputs)*(sizeof(Input)+sizeof(State))+
                              (uint64_t(work.size())+nb)*(sizeof(Work)+sizeof(State));
            if(estimate>max_work_bytes)throw std::runtime_error("batch work storage exceeds --max-work-bytes; split input batch");
            inputs.push_back(Input{uint64_t(squares.size()),pairs,uint64_t(work.size()),n,uint32_t(nb)});
            size_t start=squares.size();squares.resize(start+n);if(n)read_exact(in,squares.data()+start,n);
            U544 zero{};
            for(uint32_t j=0;j<n;++j){const U544&v=squares[start+j];
                if(v.v[LIMBS-1]>=(1u<<(INPUT_BITS-32*(LIMBS-1)))||cmp544(v,zero)<=0||(j&&cmp544(squares[start+j-1],v)>=0))
                    throw std::runtime_error("scaled squares must be positive, strictly ascending and <2^538");
            }
            for(uint64_t b=0;b<nb;++b)work.push_back(Work{b*THREADS,index,0});
        }
        if(in.peek()!=std::char_traits<char>::eof())throw std::runtime_error("trailing binary data");
        std::vector<State> outputs(ninputs);float h2d=0,pair_ms=0,reduce_ms=0,d2h=0,total_cuda=0;
        double cpu_ms=0;std::string device_name="CPU exact reference";size_t device_bytes=0;
        if(cpu){
            auto c0=std::chrono::steady_clock::now();
            std::vector<State> blocks(work.size());std::atomic<size_t> next{0};std::mutex warning_mutex;
            std::vector<uint8_t> zero_seen(ninputs,0);
            auto task_loop=[&](){
                for(;;){size_t at=next.fetch_add(1,std::memory_order_relaxed);if(at>=work.size())break;
                    const Work&task=work[at];const Input&input=inputs[task.input];const U544*sq=squares.data()+input.offset;
                    State out=empty_state();
                    const uint64_t stride=uint64_t(input.blocks)*THREADS;
                    for(uint64_t start=task.pair_start;start<input.pairs;start+=stride){
                      uint64_t end=std::min(input.pairs,start+THREADS);
                      for(uint64_t p=start;p<end;++p){State leaf=analyze_pair_id(sq,input.n,p);
                        if(valid(leaf.zero)){std::lock_guard<std::mutex> guard(warning_mutex);if(!zero_seen[task.input]){warn_zero(task.input,leaf.zero);zero_seen[task.input]=1;}}
                        merge(sq,out,leaf);
                      }
                    }blocks[at]=out;
                }
            };
            if(cpu_threads==1)task_loop();
            else{std::vector<std::thread> pool;for(int t=0;t<cpu_threads;++t)pool.emplace_back(task_loop);for(auto&t:pool)t.join();}
            for(uint32_t k=0;k<ninputs;++k){State out=empty_state();const U544*sq=squares.empty()?nullptr:squares.data()+inputs[k].offset;
                for(uint32_t j=0;j<inputs[k].blocks;++j)merge(sq,out,blocks[inputs[k].block_offset+j]);outputs[k]=out;
            }
            cpu_ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-c0).count();
        }else{
            CUDA(cudaSetDevice(device));cudaDeviceProp prop{};CUDA(cudaGetDeviceProperties(&prop,device));device_name=prop.name;
            U544*d_sq=nullptr;Input*d_inputs=nullptr;Work*d_work=nullptr;State*d_blocks=nullptr,*d_out=nullptr;
            device_alloc(&d_sq,squares.size());device_alloc(&d_inputs,inputs.size());device_alloc(&d_work,work.size());
            device_alloc(&d_blocks,work.size());device_alloc(&d_out,outputs.size());
            device_bytes=squares.size()*sizeof(U544)+inputs.size()*sizeof(Input)+work.size()*(sizeof(Work)+sizeof(State))+outputs.size()*sizeof(State);
            cudaEvent_t ev[5];for(auto&e:ev)CUDA(cudaEventCreate(&e));CUDA(cudaEventRecord(ev[0]));
            if(!squares.empty())CUDA(cudaMemcpy(d_sq,squares.data(),squares.size()*sizeof(U544),cudaMemcpyHostToDevice));
            CUDA(cudaMemcpy(d_inputs,inputs.data(),inputs.size()*sizeof(Input),cudaMemcpyHostToDevice));
            if(!work.empty())CUDA(cudaMemcpy(d_work,work.data(),work.size()*sizeof(Work),cudaMemcpyHostToDevice));
            CUDA(cudaEventRecord(ev[1]));
            if(!work.empty()){pair_kernel<<<unsigned(work.size()),THREADS>>>(d_sq,d_inputs,d_work,d_blocks);CUDA(cudaGetLastError());}
            CUDA(cudaEventRecord(ev[2]));
            input_kernel<<<ninputs,THREADS>>>(d_sq,d_inputs,d_blocks,d_out);CUDA(cudaGetLastError());
            CUDA(cudaEventRecord(ev[3]));
            CUDA(cudaMemcpy(outputs.data(),d_out,outputs.size()*sizeof(State),cudaMemcpyDeviceToHost));
            // Preserve a recoverable, explicitly unverified index witness before
            // event/cleanup/output-file operations can fail. Adapter persists mapping.
            for(uint32_t k=0;k<ninputs;++k)if(valid(outputs[k].zero))warn_zero(k,outputs[k].zero);
            CUDA(cudaEventRecord(ev[4]));CUDA(cudaEventSynchronize(ev[4]));
            CUDA(cudaEventElapsedTime(&h2d,ev[0],ev[1]));CUDA(cudaEventElapsedTime(&pair_ms,ev[1],ev[2]));
            CUDA(cudaEventElapsedTime(&reduce_ms,ev[2],ev[3]));CUDA(cudaEventElapsedTime(&d2h,ev[3],ev[4]));
            CUDA(cudaEventElapsedTime(&total_cuda,ev[0],ev[4]));
            for(auto&e:ev)CUDA(cudaEventDestroy(e));
            CUDA(cudaFree(d_sq));CUDA(cudaFree(d_inputs));CUDA(cudaFree(d_work));CUDA(cudaFree(d_blocks));CUDA(cudaFree(d_out));
        }
        std::ofstream out(output_path);if(!out)throw std::runtime_error("cannot open output");
        out<<std::setprecision(12)<<"{\"schema_version\":1,\"mode\":\""<<(cpu?"cpu_reference":"cuda")<<"\",\"inputs\":[";
        for(uint32_t k=0;k<ninputs;++k){const State&s=outputs[k];if(k)out<<',';
            if(s.pairs!=inputs[k].pairs)throw std::runtime_error("pair accounting invariant failed");
            out<<"{\"n\":"<<inputs[k].n<<",\"pairs_processed\":"<<s.pairs<<",\"target_comparisons\":"<<s.targets
               <<",\"threshold_comparisons\":"<<s.threshold<<",\"zero_comparisons\":"<<s.zeros<<",\"best_absolute\":";
            print_rec(out,s.best[0]);out<<",\"best_relative\":";print_rec(out,s.best[1]);out<<",\"best_msb\":";print_rec(out,s.best[2]);
            out<<",\"top\":[";bool comma=false;for(int j=0;j<3;++j)if(valid(s.top[j])){if(comma)out<<',';print_rec(out,s.top[j]);comma=true;}
            out<<"],\"zero\":";print_rec(out,s.zero);out<<'}';
        }
        double wall_ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-wall0).count();
        out<<"],\"timings_ms\":{\"h2d\":"<<h2d<<",\"pair_kernel\":"<<pair_ms<<",\"reduce_kernel\":"<<reduce_ms
           <<",\"d2h\":"<<d2h<<",\"total_cuda\":"<<total_cuda<<",\"cpu_reference\":"<<cpu_ms<<",\"wall_to_output\":"<<wall_ms
           <<"},\"device\":\""<<device_name<<"\",\"cpu_threads\":"<<(cpu?cpu_threads:0)<<",\"device_memory_bytes\":"<<device_bytes<<"}\n";
        out.flush();if(!out)throw std::runtime_error("output write failure");
        return 0;
    }catch(const std::exception&e){std::cerr<<"EXACT_NEARMISS_ERROR: "<<e.what()<<'\n';return 2;}
}
