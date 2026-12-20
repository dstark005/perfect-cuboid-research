#ifndef CUBOID_GPU_PAIR_KERNEL_H
#define CUBOID_GPU_PAIR_KERNEL_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

typedef void *GpHandle;
typedef struct GpTriple { uint32_t i, j, k; } GpTriple;
typedef struct GpStats {
    uint64_t pair_slots;
    uint64_t compatible_pairs;
    uint64_t interval_targets;
    uint64_t output_count;       /* True total, even if capacity overflows. */
    uint32_t overflow;
    uint32_t reserved;
    double host_validation_ms;
    double h2d_ms;               /* Inputs and device counter reset. */
    double kernel_ms;
    double d2h_ms;               /* Counter copy plus successful tuple copy. */
    double host_sort_ms;
    double total_ms;             /* Complete gp_run call, including sorting. */
} GpStats;

enum { GP_OK=0, GP_INVALID=1, GP_CUDA_ERROR=2, GP_OVERFLOW=3,
       GP_HOST_ERROR=4 };

/* One handle is not reentrant. No process-global device reset is performed.
 * Cold milliseconds includes runtime initialization and persistent allocation.
 * max_n in[1,10000]; max_output in[0,2^24]. Zero capacity is a supported
 * fail-closed overflow control. out_handle is NULL on creation failure. */
int gp_create(uint32_t max_n, uint64_t max_output, int device,
              GpHandle *out_handle, double *cold_ms,
              char *error, size_t error_size);

/* squares4 is n consecutive unsigned256 values, four LITTLE-ENDIAN uint64
 * limbs each. Values must be strictly increasing and each less than2^254.
 * Arithmetic controls need not be actual squares; production supplies squares.
 * amin/amax must each lie in[-256,256]; amin>amax means an empty interval.
 * Output is sorted lexicographically by(i,j,k) on success.
 * On ANY nonzero return, no tuple buffer is a complete result. On overflow
 * stats has exact counters but tuple output is not copied. Never credit such
 * a call as complete or as an empty candidate set. n=0 is accepted.
 * Caller output_capacity may be smaller than max_output; either limit can
 * produce GP_OVERFLOW. A non-NULL output is required iff capacity>0. */
int gp_run(GpHandle handle, const uint64_t *squares4, const uint64_t *masks,
           uint32_t n, int64_t amin, int64_t amax,
           GpTriple *output, uint64_t output_capacity, GpStats *stats);

const char *gp_last_error(GpHandle handle);
int gp_destroy(GpHandle handle);
uint32_t gp_abi_version(void);
size_t gp_sizeof_triple(void);
size_t gp_sizeof_stats(void);

#ifdef __cplusplus
}
#endif
#endif
