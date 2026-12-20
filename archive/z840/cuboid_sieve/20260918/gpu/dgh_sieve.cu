// GPU residue sieve for de Grey-Gibbs-Helm's second family, both-odd branch.
//
//   E(p,q) = -(p^4-4p^2q^2-q^4)(p^4+4p^2q^2-q^4)(3p^4+q^4)(p^4+3q^4)
//
// and the family contains a perfect cuboid exactly when E(p,q) is a perfect square. E is a square only if it is a
// square modulo every m, so for each modulus we precompute the table of (p mod m, q mod m) that survive, and the GPU
// rejects everything else. Survivors come back to the host for the exact big-integer test - there are so few that
// doing them on the CPU costs nothing. The rejection is what the GPU is for.
//
// The tables are computed once on the host and are the SAME tables the CPU sieve uses, so the two must agree
// survivor-for-survivor; validate_gpu.py checks exactly that.
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <ctime>

#define MAXMOD 48
__constant__ unsigned c_mods[MAXMOD];
__constant__ unsigned c_off[MAXMOD];      // offset of each modulus table in the packed bit array
__constant__ int c_nmods;

__device__ __forceinline__ unsigned gcd_u(unsigned a, unsigned b) {
    while (b) { unsigned t = a % b; a = b; b = t; }
    return a;
}

// one block per q; threads stride over the odd p in (q, PMAX*q)
__global__ void sieve_kernel(const uint32_t* __restrict__ tables, unsigned long long q0, unsigned qstep,
                             unsigned long long* __restrict__ out, unsigned* __restrict__ count, unsigned cap,
                             double pmax, unsigned long long* __restrict__ tested) {
    unsigned long long q = q0 + (unsigned long long)blockIdx.x * qstep;
    if (!(q & 1ULL)) return;
    unsigned long long p_lo = q + 2;
    unsigned long long p_hi = (unsigned long long)(pmax * (double)q);
    if (p_hi < p_lo) return;
    unsigned long long n = (p_hi - p_lo) / 2 + 1;
    unsigned long long local = 0;
    for (unsigned long long i = threadIdx.x; i < n; i += blockDim.x) {
        unsigned long long p = p_lo + 2ULL * i;
        local++;
        bool ok = true;
        for (int k = 0; k < c_nmods && ok; k++) {
            unsigned m = c_mods[k];
            unsigned pr = (unsigned)(p % m), qr = (unsigned)(q % m);
            unsigned idx = c_off[k] + qr * m + pr;
            if (!((tables[idx >> 5] >> (idx & 31)) & 1u)) ok = false;
        }
        if (ok && gcd_u((unsigned)(p % q), (unsigned)q) == 1u) {   // gcd(p,q)=gcd(p mod q,q)
            unsigned slot = atomicAdd(count, 1u);
            if (slot < cap) { out[2 * slot] = p; out[2 * slot + 1] = q; }
        }
    }
    atomicAdd(tested, local);
}

// ---- host ----
static long long ipow_mod(long long b, int e, long long m) {
    long long r = 1 % m; b %= m; if (b < 0) b += m;
    while (e) { if (e & 1) r = r * b % m; b = b * b % m; e >>= 1; }
    return r;
}
static long long E_mod(long long p, long long q, long long m) {
    long long p2 = ipow_mod(p,2,m), q2 = ipow_mod(q,2,m), p4 = p2*p2%m, q4 = q2*q2%m;
    long long f1 = ((p4 - 4*p2%m*q2 - q4) % m + m) % m;
    long long f2 = ((p4 + 4*p2%m*q2 - q4) % m + m) % m;
    long long f3 = ((3*p4 + q4) % m + m) % m;
    long long f4 = ((p4 + 3*q4) % m + m) % m;
    return ((-(f1*f2%m)*(f3*f4%m)) % m + m) % m;
}

int main(int argc, char** argv) {
    // usage: dgh_sieve <qfrom> <qto> <seconds> [moduli] [nshards] [shard]
    //   with nshards > 1 each shard takes a disjoint arithmetic progression of odd q, so several devices - on
    //   different machines - can sweep the same range without ever testing the same parameter twice.
    unsigned long long qfrom = argc > 1 ? strtoull(argv[1], 0, 10) : 2001;
    unsigned long long qto   = argc > 2 ? strtoull(argv[2], 0, 10) : 0;
    double seconds           = argc > 3 ? atof(argv[3]) : 20.0;
    std::vector<unsigned> mods;
    if (argc > 4) { char* s = strdup(argv[4]); for (char* t = strtok(s, ","); t; t = strtok(0, ",")) mods.push_back(atoi(t)); }
    else { unsigned d[] = {31,37,41,43,47,53,59,61,64,67,73}; mods.assign(d, d + 11); }
    if (mods.size() > MAXMOD) mods.resize(MAXMOD);
    unsigned nshards = argc > 5 ? (unsigned)atoi(argv[5]) : 1;
    unsigned shard   = argc > 6 ? (unsigned)atoi(argv[6]) : 0;
    if (nshards < 1) nshards = 1;
    if (shard >= nshards) shard = 0;

    // pack the (q mod m, p mod m) survivor tables
    std::vector<unsigned> off(mods.size());
    unsigned total = 0;
    for (size_t k = 0; k < mods.size(); k++) { off[k] = total; total += mods[k] * mods[k]; }
    std::vector<uint32_t> tab((total + 31) / 32, 0);
    for (size_t k = 0; k < mods.size(); k++) {
        unsigned m = mods[k];
        std::vector<char> sq(m, 0);
        for (unsigned t = 0; t < m; t++) sq[(unsigned long long)t * t % m] = 1;
        for (unsigned qr = 0; qr < m; qr++)
            for (unsigned pr = 0; pr < m; pr++)
                if (sq[E_mod(pr, qr, m)]) { unsigned idx = off[k] + qr * m + pr; tab[idx >> 5] |= 1u << (idx & 31); }
    }
    int nm = (int)mods.size();
    cudaMemcpyToSymbol(c_mods, mods.data(), nm * sizeof(unsigned));
    cudaMemcpyToSymbol(c_off, off.data(), nm * sizeof(unsigned));
    cudaMemcpyToSymbol(c_nmods, &nm, sizeof(int));
    uint32_t* d_tab; cudaMalloc(&d_tab, tab.size() * 4); cudaMemcpy(d_tab, tab.data(), tab.size() * 4, cudaMemcpyHostToDevice);

    const unsigned CAP = 1u << 22;
    unsigned long long* d_out; cudaMalloc(&d_out, (size_t)CAP * 2 * sizeof(unsigned long long));
    unsigned* d_cnt; cudaMalloc(&d_cnt, 4);
    unsigned long long* d_tested; cudaMalloc(&d_tested, 8);

    const unsigned BLOCKS = 2048, THREADS = 256;
    unsigned long long q = (qfrom | 1ULL) + 2ULL * shard;      // this shard's first odd q
    const unsigned qstep = 2u * nshards;                        // and its stride, disjoint from every other shard
    unsigned long long grand_tested = 0, grand_surv = 0;
    timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
    double elapsed = 0;
    fprintf(stderr, "moduli:"); for (unsigned m : mods) fprintf(stderr, " %u", m);
    fprintf(stderr, " | shard %u of %u (odd q = %llu mod %u)\n", shard, nshards, q % qstep, qstep);
    while (elapsed < seconds && (qto == 0 || q < qto)) {
        cudaMemset(d_cnt, 0, 4); cudaMemset(d_tested, 0, 8);
        sieve_kernel<<<BLOCKS, THREADS>>>(d_tab, q, qstep, d_out, d_cnt, CAP, 2.058171027, d_tested);
        cudaError_t e1 = cudaGetLastError();
        cudaError_t e2 = cudaDeviceSynchronize();
        if (e1 != cudaSuccess || e2 != cudaSuccess) {
            fprintf(stderr, "CUDA error: launch=%s sync=%s\n", cudaGetErrorString(e1), cudaGetErrorString(e2));
            return 2;
        }
        unsigned cnt; unsigned long long tested;
        cudaMemcpy(&cnt, d_cnt, 4, cudaMemcpyDeviceToHost);
        cudaMemcpy(&tested, d_tested, 8, cudaMemcpyDeviceToHost);
        std::vector<unsigned long long> host(2 * (cnt < CAP ? cnt : CAP));
        if (!host.empty()) cudaMemcpy(host.data(), d_out, host.size() * sizeof(unsigned long long), cudaMemcpyDeviceToHost);
        for (size_t i = 0; i + 1 < host.size(); i += 2) printf("S %llu %llu\n", host[i], host[i + 1]);
        grand_tested += tested; grand_surv += cnt;
        q += (unsigned long long)qstep * BLOCKS;
        clock_gettime(CLOCK_MONOTONIC, &t1);
        elapsed = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
    }
    printf("DONE tested=%llu survivors=%llu seconds=%.3f rate=%.6e q_reached=%llu\n",
           grand_tested, grand_surv, elapsed, grand_tested / (elapsed > 0 ? elapsed : 1), q);
    fflush(stdout);
    return 0;
}
