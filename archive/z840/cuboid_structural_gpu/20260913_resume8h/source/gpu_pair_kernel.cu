// Exact sparse A-pair pilot only. No quadratic roots, B/D search, or cuboid
// verification is moved to this file. No GPU work occurs until gp_create/run.
#include "gpu_pair_kernel.h"
#include <cuda_runtime.h>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <exception>
#include <new>
#include <stdexcept>
#include <string>

namespace {
constexpr uint32_t BLOCK_THREADS=256;
constexpr uint32_t MAX_BLOCKS=4096;
constexpr uint64_t MAX_OUTPUT=uint64_t(1)<<24;
struct U256 { uint64_t limb[4]; };
struct DeviceCounters {
    unsigned long long compatible;
    unsigned long long interval;
    unsigned long long produced;
    unsigned int overflow;
};
static_assert(sizeof(U256)==32, "four packed uint64 limbs required");
static_assert(sizeof(GpTriple)==12, "three packed uint32 indices required");
static_assert(sizeof(GpStats)==88, "stable C ABI stats layout required");

__host__ __device__ int compare256(const U256 &a,const U256 &b) {
    for(int t=3;t>=0;--t) {
        if(a.limb[t]<b.limb[t]) return -1;
        if(a.limb[t]>b.limb[t]) return 1;
    }
    return 0;
}

// Host validation gives a,b<2^254, so their exact sum is below2^255.
__device__ U256 add256(const U256 &a,const U256 &b) {
    U256 out;
    uint64_t carry=0;
    #pragma unroll
    for(int t=0;t<4;++t) {
        uint64_t partial=a.limb[t]+b.limb[t];
        uint64_t first_carry=partial<a.limb[t];
        uint64_t value=partial+carry;
        uint64_t second_carry=value<partial;
        out.limb[t]=value;
        carry=first_carry|second_carry;
    }
    return out;
}

// Return value-delta. If mathematical result is negative, retain that sign
// separately rather than confusing the wrapped limbs with a large positive.
// delta in[-256,256]; positive additions cannot overflow under the sum bound.
__device__ U256 shifted256(U256 value,int delta,bool &negative) {
    negative=false;
    if(delta>=0) {
        uint64_t borrow=uint64_t(delta);
        #pragma unroll
        for(int t=0;t<4;++t) {
            uint64_t before=value.limb[t];
            value.limb[t]=before-borrow;
            borrow=before<borrow;
        }
        negative=borrow!=0;
    } else {
        uint64_t carry=uint64_t(-delta);
        #pragma unroll
        for(int t=0;t<4;++t) {
            uint64_t before=value.limb[t];
            value.limb[t]=before+carry;
            carry=value.limb[t]<before;
        }
    }
    return value;
}

__device__ uint32_t lower_index(const U256 *values,uint32_t n,const U256 &target) {
    uint32_t lo=0,hi=n;
    while(lo<hi) {
        uint32_t mid=lo+(hi-lo)/2;
        if(compare256(values[mid],target)<0) lo=mid+1;
        else hi=mid;
    }
    return lo;
}

__device__ uint32_t upper_index(const U256 *values,uint32_t n,const U256 &target) {
    uint32_t lo=0,hi=n;
    while(lo<hi) {
        uint32_t mid=lo+(hi-lo)/2;
        if(compare256(values[mid],target)<=0) lo=mid+1;
        else hi=mid;
    }
    return lo;
}

__global__ void pair_kernel(const U256 *squares,const uint64_t *masks,uint32_t n,
                            int amin,int amax,GpTriple *output,uint64_t capacity,
                            DeviceCounters *counts) {
    unsigned long long local_compatible=0,local_interval=0;
    const uint64_t extent=uint64_t(n)*n;
    const uint64_t stride=uint64_t(blockDim.x)*gridDim.x;
    for(uint64_t flat=uint64_t(blockIdx.x)*blockDim.x+threadIdx.x;
        flat<extent;flat+=stride) {
        uint32_t i=uint32_t(flat/n),j=uint32_t(flat% n);
        if(j<=i) continue;
        uint64_t used=masks[i]|masks[j];
        if(masks[i]&masks[j]) continue;
        ++local_compatible;
        if(amin>amax) continue;
        U256 total=add256(squares[i],squares[j]);
        bool lower_negative,upper_negative;
        U256 lower=shifted256(total,amax,lower_negative);
        U256 upper=shifted256(total,amin,upper_negative);
        if(upper_negative) continue;
        uint32_t left=lower_negative?0:lower_index(squares,n,lower);
        uint32_t right=upper_index(squares,n,upper);
        // For amin<=amax and nonnegative upper, left<=right mathematically.
        local_interval+=right-left;
        for(uint32_t k=left;k<right;++k) {
            if(k==i||k==j||(masks[k]&used)) continue;
            unsigned long long slot=atomicAdd(&counts->produced,1ULL);
            if(slot<capacity) output[slot]=GpTriple{i,j,k};
            else atomicExch(&counts->overflow,1U);
        }
    }
    // Only one compatible/interval atomic per block, never one per pair.
    __shared__ unsigned long long compatible_block[BLOCK_THREADS];
    __shared__ unsigned long long interval_block[BLOCK_THREADS];
    compatible_block[threadIdx.x]=local_compatible;
    interval_block[threadIdx.x]=local_interval;
    __syncthreads();
    for(uint32_t offset=BLOCK_THREADS/2;offset;offset>>=1) {
        if(threadIdx.x<offset) {
            compatible_block[threadIdx.x]+=compatible_block[threadIdx.x+offset];
            interval_block[threadIdx.x]+=interval_block[threadIdx.x+offset];
        }
        __syncthreads();
    }
    if(threadIdx.x==0) {
        if(compatible_block[0]) atomicAdd(&counts->compatible,compatible_block[0]);
        if(interval_block[0]) atomicAdd(&counts->interval,interval_block[0]);
    }
}

using Clock=std::chrono::steady_clock;
double milliseconds(Clock::time_point begin) {
    return std::chrono::duration<double,std::milli>(Clock::now()-begin).count();
}

struct CudaFailure:std::runtime_error { using std::runtime_error::runtime_error; };
void check(cudaError_t code,const char *where) {
    if(code!=cudaSuccess) throw CudaFailure(std::string(where)+": "+cudaGetErrorString(code));
}

struct Context {
    uint32_t max_n=0;
    uint64_t output_capacity=0;
    int device=0;
    bool poisoned=false;
    cudaStream_t stream=nullptr;
    cudaEvent_t events[6]{};
    U256 *squares=nullptr;
    uint64_t *masks=nullptr;
    GpTriple *output=nullptr;
    DeviceCounters *counts=nullptr;
    std::string error;
};

void message(char *buffer,size_t size,const char *value) {
    if(buffer&&size) std::snprintf(buffer,size,"%s",value);
}

cudaError_t release(Context *c) {
    cudaError_t first=cudaSuccess;
    auto remember=[&](cudaError_t status) { if(first==cudaSuccess&&status!=cudaSuccess) first=status; };
    remember(cudaSetDevice(c->device));
    if(c->stream) remember(cudaStreamSynchronize(c->stream));
    if(c->squares) remember(cudaFree(c->squares));
    if(c->masks) remember(cudaFree(c->masks));
    if(c->output) remember(cudaFree(c->output));
    if(c->counts) remember(cudaFree(c->counts));
    for(auto event:c->events) if(event) remember(cudaEventDestroy(event));
    if(c->stream) remember(cudaStreamDestroy(c->stream));
    return first;
}

double event_ms(cudaEvent_t first,cudaEvent_t last) {
    float value=0;
    check(cudaEventElapsedTime(&value,first,last),"cudaEventElapsedTime");
    return double(value);
}

int fail(Context *c,GpStats *stats,Clock::time_point begin,int code,const char *error) {
    if(c) c->error=error;
    if(stats) stats->total_ms=milliseconds(begin);
    return code;
}
} // namespace

extern "C" uint32_t gp_abi_version(void) { return 1; }
extern "C" size_t gp_sizeof_triple(void) { return sizeof(GpTriple); }
extern "C" size_t gp_sizeof_stats(void) { return sizeof(GpStats); }
extern "C" const char *gp_last_error(GpHandle handle) {
    return handle?static_cast<Context*>(handle)->error.c_str():"null GPU pair handle";
}

extern "C" int gp_create(uint32_t max_n,uint64_t max_output,int device,
                          GpHandle *out_handle,double *cold_ms,
                          char *error,size_t error_size) {
    auto begin=Clock::now();
    if(out_handle) *out_handle=nullptr;
    if(cold_ms) *cold_ms=0;
    message(error,error_size,"");
    if(!out_handle||max_n<1||max_n>10000||max_output>MAX_OUTPUT||device<0) {
        message(error,error_size,"invalid max_n, max_output, device, or output handle");
        return GP_INVALID;
    }
    Context *c=nullptr;
    try {
        c=new Context;
        c->max_n=max_n;c->output_capacity=max_output;c->device=device;
        check(cudaSetDevice(device),"cudaSetDevice");
        check(cudaFree(nullptr),"CUDA primary-context initialization");
        check(cudaStreamCreateWithFlags(&c->stream,cudaStreamNonBlocking),"cudaStreamCreateWithFlags");
        for(auto &event:c->events) check(cudaEventCreate(&event),"cudaEventCreate");
        check(cudaMalloc(reinterpret_cast<void**>(&c->squares),size_t(max_n)*sizeof(U256)),"cudaMalloc squares");
        check(cudaMalloc(reinterpret_cast<void**>(&c->masks),size_t(max_n)*sizeof(uint64_t)),"cudaMalloc masks");
        if(max_output) check(cudaMalloc(reinterpret_cast<void**>(&c->output),size_t(max_output)*sizeof(GpTriple)),"cudaMalloc output");
        check(cudaMalloc(reinterpret_cast<void**>(&c->counts),sizeof(DeviceCounters)),"cudaMalloc counters");
        *out_handle=c;
        if(cold_ms) *cold_ms=milliseconds(begin);
        return GP_OK;
    } catch(const CudaFailure &e) {
        message(error,error_size,e.what());
        if(c) { release(c);delete c; }
        if(cold_ms) *cold_ms=milliseconds(begin);
        return GP_CUDA_ERROR;
    } catch(const std::exception &e) {
        message(error,error_size,e.what());
        if(c) { release(c);delete c; }
        if(cold_ms) *cold_ms=milliseconds(begin);
        return GP_HOST_ERROR;
    }
}

extern "C" int gp_run(GpHandle handle,const uint64_t *squares4,const uint64_t *masks,
                       uint32_t n,int64_t amin,int64_t amax,
                       GpTriple *output,uint64_t output_capacity,GpStats *stats) {
    auto begin=Clock::now();
    if(stats) std::memset(stats,0,sizeof(*stats));
    Context *c=static_cast<Context*>(handle);
    if(!c||!stats) return GP_INVALID;
    c->error.clear();
    if(c->poisoned) return fail(c,stats,begin,GP_CUDA_ERROR,"handle poisoned by prior CUDA error; destroy and recreate");
    if(n>c->max_n||amin< -256||amin>256||amax< -256||amax>256||
       (n&&(!squares4||!masks))||(output_capacity&&!output))
        return fail(c,stats,begin,GP_INVALID,"invalid input extent, interval, or host buffer");
    try {
        auto validation=Clock::now();
        U256 previous{};
        for(uint32_t i=0;i<n;++i) {
            U256 value;
            // Avoid imposing an unadvertised U256 aliasing/alignment contract
            // on the caller's uint64_t array.
            for(int limb=0;limb<4;++limb) value.limb[limb]=squares4[size_t(i)*4+limb];
            if(value.limb[3]>=(uint64_t(1)<<62))
                return fail(c,stats,begin,GP_INVALID,"square value must be strictly less than2^254");
            if(i&&compare256(previous,value)>=0)
                return fail(c,stats,begin,GP_INVALID,"square values must be strictly increasing");
            previous=value;
        }
        stats->host_validation_ms=milliseconds(validation);
        stats->pair_slots=uint64_t(n)*(n? n-1:0)/2;
        if(n<2) { stats->total_ms=milliseconds(begin);return GP_OK; }
        check(cudaSetDevice(c->device),"cudaSetDevice");
        check(cudaEventRecord(c->events[0],c->stream),"record H2D start");
        check(cudaMemcpyAsync(c->squares,squares4,size_t(n)*sizeof(U256),cudaMemcpyHostToDevice,c->stream),"copy squares H2D");
        check(cudaMemcpyAsync(c->masks,masks,size_t(n)*sizeof(uint64_t),cudaMemcpyHostToDevice,c->stream),"copy masks H2D");
        check(cudaMemsetAsync(c->counts,0,sizeof(DeviceCounters),c->stream),"clear device counters");
        check(cudaEventRecord(c->events[1],c->stream),"record H2D end");
        uint64_t extent=uint64_t(n)*n;
        uint32_t blocks=uint32_t(std::min<uint64_t>((extent+BLOCK_THREADS-1)/BLOCK_THREADS,MAX_BLOCKS));
        pair_kernel<<<blocks,BLOCK_THREADS,0,c->stream>>>(c->squares,c->masks,n,
            int(amin),int(amax),c->output,c->output_capacity,c->counts);
        check(cudaGetLastError(),"launch exact pair kernel");
        check(cudaEventRecord(c->events[2],c->stream),"record kernel end");
        DeviceCounters counters{};
        check(cudaMemcpyAsync(&counters,c->counts,sizeof(counters),cudaMemcpyDeviceToHost,c->stream),"copy counters D2H");
        check(cudaEventRecord(c->events[3],c->stream),"record counter copy end");
        check(cudaEventSynchronize(c->events[3]),"synchronize pair result");
        stats->h2d_ms=event_ms(c->events[0],c->events[1]);
        stats->kernel_ms=event_ms(c->events[1],c->events[2]);
        stats->d2h_ms=event_ms(c->events[2],c->events[3]);
        stats->compatible_pairs=counters.compatible;
        stats->interval_targets=counters.interval;
        stats->output_count=counters.produced;
        if(counters.overflow||counters.produced>c->output_capacity||counters.produced>output_capacity) {
            stats->overflow=1;
            return fail(c,stats,begin,GP_OVERFLOW,"sparse output capacity exceeded; no complete tuple result copied");
        }
        if(counters.produced) {
            check(cudaEventRecord(c->events[4],c->stream),"record tuple copy start");
            check(cudaMemcpyAsync(output,c->output,size_t(counters.produced)*sizeof(GpTriple),cudaMemcpyDeviceToHost,c->stream),"copy tuples D2H");
            check(cudaEventRecord(c->events[5],c->stream),"record tuple copy end");
            check(cudaEventSynchronize(c->events[5]),"synchronize tuple copy");
            stats->d2h_ms+=event_ms(c->events[4],c->events[5]);
            auto sorting=Clock::now();
            std::sort(output,output+size_t(counters.produced),[](const GpTriple &a,const GpTriple &b) {
                if(a.i!=b.i) return a.i<b.i;
                if(a.j!=b.j) return a.j<b.j;
                return a.k<b.k;
            });
            stats->host_sort_ms=milliseconds(sorting);
        }
        stats->total_ms=milliseconds(begin);
        return GP_OK;
    } catch(const CudaFailure &e) {
        c->poisoned=true;
        return fail(c,stats,begin,GP_CUDA_ERROR,e.what());
    } catch(const std::exception &e) {
        return fail(c,stats,begin,GP_HOST_ERROR,e.what());
    }
}

extern "C" int gp_destroy(GpHandle handle) {
    if(!handle) return GP_INVALID;
    Context *c=static_cast<Context*>(handle);
    cudaError_t status=release(c);
    delete c;
    return status==cudaSuccess?GP_OK:GP_CUDA_ERROR;
}
