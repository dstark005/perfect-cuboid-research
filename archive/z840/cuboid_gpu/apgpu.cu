// apgpu.cu -- batch trace-of-Frobenius a_p on the GPU for the perfect-cuboid curves.
//
// PROBLEM.  PARI's ellL1 (Molin 2014, Buhler-Gross recursion) needs a_p = p + 1 - #E(F_p)
// for EVERY prime p <= K, K ~ 4.9*sqrt(N) at rp10.  Measured: ellap costs 30-100 us/prime
// and dominates the wall time at large conductor (F17, this investigation).  Each a_p is an
// independent task: one thread per prime, exact 64-bit integer arithmetic, no FP at all.
//
// CURVE.  y^2 = x^3 + A2 x^2 + A4 x  (mod p),  the project's E0/E_uV-type models (a1=a3=a6=0).
// Converted per prime to short Weierstrass y^2 = x^3 + a x + b via x -> x - A2/3.
//
// ALGORITHM (Shanks-Mestre baby-step giant-step with a torsion step).  E(Q) has a rational
// torsion subgroup of order s (16 for E0, 8 for J(C_P)) that injects into E(F_p) for every good
// odd p, so s | #E(F_p).  We therefore search only k = #E in
//        { k = k0 + s*i : |k - (p+1)| <= 2 sqrt p }
// which shrinks the Hasse interval by a factor s.  With a random point P, Q = sP, B = k0 P:
// kP = O  <=>  iQ = -B.  BSGS on i with m = ceil(sqrt(I+1)) baby steps jQ (x-coordinates,
// batch-normalised with Montgomery's trick) and giant points G_t = -B - t(mQ):
//        x(G_t) = x(jQ)  =>  candidates i = tm + j  and  i = tm - j,
// each VERIFIED by a full scalar multiplication (n0 + s i)P == O.  Exactly one verified k in
// the interval => #E = k.  Zero or several => flag = 1 and the host recomputes that prime
// with PARI (rare: needs ord(P) <= 4 sqrt p, i.e. E(F_p) ~ Z/n x Z/n with n ~ sqrt p).
//
// ARITHMETIC.  64-bit Montgomery multiplication (p < 2^63) using __umul64hi; Jacobian
// coordinates (dbl-2007-bl / add-2007-bl); Tonelli-Shanks square roots; Fermat inversion.
// Everything is exact modular integer arithmetic, so a correct answer is a PROOF of a_p.
//
// I/O.  Reads lines "p A2modp A4modp" from stdin (host reduces the big curve coefficients),
// writes "p a_p flag" per line.  Validate against PARI ellap before trusting anything.
//
// Build:  nvcc -O3 -arch=sm_70 -o apgpu apgpu.cu
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <cmath>
#include <cuda_runtime.h>

typedef unsigned long long u64;
typedef long long i64;

#define MMAX 512      // max baby steps per thread (covers p < 2^36 with s >= 8)
#define GCHUNK 256    // giant steps normalised per chunk

struct Mont { u64 p, pinv, r2, one; };

__device__ __forceinline__ u64 mmul(u64 a, u64 b, const Mont& M) {
    u64 lo = a * b, hi = __umul64hi(a, b);
    u64 m = lo * M.pinv;
    u64 mph = __umul64hi(m, M.p);
    u64 t = hi + mph + (lo != 0ULL);
    return (t >= M.p) ? t - M.p : t;
}
__device__ __forceinline__ u64 madd(u64 a, u64 b, const Mont& M) { u64 t = a + b; return (t >= M.p) ? t - M.p : t; }
__device__ __forceinline__ u64 msub(u64 a, u64 b, const Mont& M) { return (a >= b) ? a - b : a + M.p - b; }
__device__ __forceinline__ u64 mneg(u64 a, const Mont& M) { return a ? M.p - a : 0; }
__device__ __forceinline__ u64 mdbl(u64 a, const Mont& M) { return madd(a, a, M); }

__device__ u64 mpow(u64 a, u64 e, const Mont& M) {
    u64 r = M.one;
    while (e) { if (e & 1ULL) r = mmul(r, a, M); a = mmul(a, a, M); e >>= 1; }
    return r;
}
__device__ __forceinline__ u64 minv(u64 a, const Mont& M) { return mpow(a, M.p - 2, M); }
__device__ __forceinline__ u64 to_mont(u64 a, const Mont& M) { return mmul(a % M.p, M.r2, M); }
__device__ __forceinline__ u64 from_mont(u64 a, const Mont& M) { return mmul(a, 1ULL, M); }

__device__ void mont_init(u64 p, Mont& M) {
    M.p = p;
    u64 x = p;                       // p*p == 1 mod 8 for odd p: 3 correct bits
    for (int i = 0; i < 6; i++) x *= 2ULL - p * x;   // Newton: 3,6,12,24,48,96 bits
    M.pinv = 0ULL - x;               // -p^{-1} mod 2^64
    u64 r1 = (0ULL - p) % p;         // 2^64 mod p
    M.one = r1;
    u64 r2 = r1;
    for (int i = 0; i < 64; i++) r2 = madd(r2, r2, M);   // 2^128 mod p
    M.r2 = r2;
}

// Legendre symbol of Montgomery-form a: +1, 0, -1
__device__ int mlegendre(u64 a, const Mont& M) {
    if (a == 0) return 0;
    u64 t = mpow(a, (M.p - 1) >> 1, M);
    if (t == M.one) return 1;
    return -1;
}

// Tonelli-Shanks: sqrt of a QR in Montgomery form. Assumes mlegendre(a)==1.
__device__ u64 msqrt(u64 a, const Mont& M) {
    u64 p = M.p, q = p - 1; int S = 0;
    while ((q & 1ULL) == 0) { q >>= 1; S++; }
    if (S == 1) return mpow(a, (p + 1) >> 2, M);      // p = 3 mod 4
    // find non-residue z
    u64 z = to_mont(2, M);
    for (u64 zz = 2; ; zz++) { z = to_mont(zz, M); if (mlegendre(z, M) == -1) break; }
    u64 c = mpow(z, q, M), t = mpow(a, q, M), r = mpow(a, (q + 1) >> 1, M);
    int Mm = S;
    while (t != M.one) {
        int i = 0; u64 tt = t;
        while (tt != M.one) { tt = mmul(tt, tt, M); i++; if (i == Mm) return 0; }
        u64 b = c;
        for (int k = 0; k < Mm - i - 1; k++) b = mmul(b, b, M);
        Mm = i; c = mmul(b, b, M); t = mmul(t, c, M); r = mmul(r, b, M);
    }
    return r;
}

struct Pt { u64 X, Y, Z; };   // Jacobian, Montgomery form; Z==0 is infinity

__device__ __forceinline__ bool is_inf(const Pt& P) { return P.Z == 0; }

// dbl-2007-bl (general a)
__device__ Pt pdbl(const Pt& P, u64 a, const Mont& M) {
    Pt R;
    if (P.Z == 0 || P.Y == 0) { R.X = M.one; R.Y = M.one; R.Z = 0; return R; }
    u64 XX = mmul(P.X, P.X, M), YY = mmul(P.Y, P.Y, M), YYYY = mmul(YY, YY, M), ZZ = mmul(P.Z, P.Z, M);
    u64 t = madd(P.X, YY, M); t = mmul(t, t, M); t = msub(t, XX, M); t = msub(t, YYYY, M);
    u64 S = mdbl(t, M);
    u64 Mv = madd(madd(XX, mdbl(XX, M), M), mmul(a, mmul(ZZ, ZZ, M), M), M);   // 3XX + a ZZ^2
    u64 T = msub(mmul(Mv, Mv, M), mdbl(S, M), M);
    R.X = T;
    u64 y8 = mdbl(mdbl(mdbl(YYYY, M), M), M);
    R.Y = msub(mmul(Mv, msub(S, T, M), M), y8, M);
    u64 z = madd(P.Y, P.Z, M); z = mmul(z, z, M); z = msub(z, YY, M); z = msub(z, ZZ, M);
    R.Z = z;
    return R;
}

// add-2007-bl (general)
__device__ Pt padd(const Pt& P, const Pt& Q, u64 a, const Mont& M) {
    if (P.Z == 0) return Q;
    if (Q.Z == 0) return P;
    u64 Z1Z1 = mmul(P.Z, P.Z, M), Z2Z2 = mmul(Q.Z, Q.Z, M);
    u64 U1 = mmul(P.X, Z2Z2, M), U2 = mmul(Q.X, Z1Z1, M);
    u64 S1 = mmul(P.Y, mmul(Q.Z, Z2Z2, M), M), S2 = mmul(Q.Y, mmul(P.Z, Z1Z1, M), M);
    u64 H = msub(U2, U1, M);
    u64 rr = mdbl(msub(S2, S1, M), M);
    if (H == 0) {
        Pt R;
        if (rr == 0) return pdbl(P, a, M);
        R.X = M.one; R.Y = M.one; R.Z = 0; return R;
    }
    u64 I = mdbl(H, M); I = mmul(I, I, M);
    u64 J = mmul(H, I, M);
    u64 V = mmul(U1, I, M);
    Pt R;
    R.X = msub(msub(mmul(rr, rr, M), J, M), mdbl(V, M), M);
    R.Y = msub(mmul(rr, msub(V, R.X, M), M), mdbl(mmul(S1, J, M), M), M);
    u64 z = madd(P.Z, Q.Z, M); z = mmul(z, z, M); z = msub(z, Z1Z1, M); z = msub(z, Z2Z2, M);
    R.Z = mmul(z, H, M);
    return R;
}
__device__ __forceinline__ Pt pneg(const Pt& P, const Mont& M) { Pt R = P; R.Y = mneg(P.Y, M); return R; }

__device__ Pt pmul(const Pt& P, u64 k, u64 a, const Mont& M) {
    Pt R; R.X = M.one; R.Y = M.one; R.Z = 0;
    if (k == 0) return R;
    int top = 63 - __clzll(k);
    R = P;
    for (int i = top - 1; i >= 0; i--) {
        R = pdbl(R, a, M);
        if ((k >> i) & 1ULL) R = padd(R, P, a, M);
    }
    return R;
}

// batch-normalise n Jacobian points (X,Z arrays) into affine x = X/Z^2, using pref[] scratch.
// points with Z==0 (infinity) get x = INF_MARK.
#define INF_MARK 0xFFFFFFFFFFFFFFFFULL
__device__ void batch_x(const u64* X, const u64* Z, u64* out, u64* pref, int n, const Mont& M) {
    u64 acc = M.one;
    for (int i = 0; i < n; i++) {
        pref[i] = acc;
        u64 zz = (Z[i] == 0) ? M.one : mmul(Z[i], Z[i], M);
        acc = mmul(acc, zz, M);
    }
    u64 inv = minv(acc, M);
    for (int i = n - 1; i >= 0; i--) {
        u64 zz = (Z[i] == 0) ? M.one : mmul(Z[i], Z[i], M);
        u64 zinv = mmul(inv, pref[i], M);        // 1/zz_i
        inv = mmul(inv, zz, M);
        out[i] = (Z[i] == 0) ? INF_MARK : mmul(X[i], zinv, M);
    }
}

__device__ u64 isqrt64(u64 n) {
    u64 r = (u64)sqrt((double)n);
    while (r * r > n) r--;
    while ((r + 1) * (r + 1) <= n) r++;
    return r;
}

// One thread = one prime.
__global__ void ap_kernel(const u64* __restrict__ primes, const u64* __restrict__ A2, const u64* __restrict__ A4,
                          int n, u64 step, i64* __restrict__ ap_out, int* __restrict__ flag_out, u64* __restrict__ scratch)
{
    int tid = blockIdx.x * blockDim.x + threadIdx.x;
    if (tid >= n) return;
    u64 p = primes[tid];
    Mont M; mont_init(p, M);
    u64* bx   = scratch + (size_t)tid * (5 * MMAX + 2 * GCHUNK);   // F26: pref must hold MMAX entries (baby batch inversion), not GCHUNK
    u64* bz   = bx + MMAX;
    u64* bjx  = bz + MMAX;        // sorted x of baby steps
    u64* bji  = bjx + MMAX;       // their j indices
    u64* gX   = bji + MMAX;
    u64* gZ   = gX + GCHUNK;
    u64* pref = gZ + GCHUNK;      // batch-inversion scratch, size MMAX (>= GCHUNK): used for both baby (m <= MMAX) and giant (<= GCHUNK) batches

    // short Weierstrass: x = X - A2/3 :  a = A4 - A2^2/3,  b = 2A2^3/27 - A2 A4/3
    u64 a2 = to_mont(A2[tid], M), a4 = to_mont(A4[tid], M);
    u64 inv3 = minv(to_mont(3, M), M);
    u64 a2sq = mmul(a2, a2, M);
    u64 a = msub(a4, mmul(a2sq, inv3, M), M);
    u64 b = msub(mmul(mdbl(mmul(a2sq, a2, M), M), mmul(inv3, mmul(inv3, inv3, M), M), M), mmul(mmul(a2, a4, M), inv3, M), M);

    u64 w = 2 * isqrt64(p) + 2;                 // > 2 sqrt p
    u64 lo = p + 1 - w;                          // interval [lo, hi]
    u64 hi = p + 1 + w;
    u64 k0 = ((lo + step - 1) / step) * step;    // first multiple of step >= lo
    u64 I = (hi - k0) / step;                    // i in [0, I]
    u64 m = isqrt64(I + 1) + 1;
    if (m > MMAX) { ap_out[tid] = 0; flag_out[tid] = 2; return; }

    int found = 0; u64 kfound = 0;
    // try up to 4 base points
    for (u64 xtry = 1; xtry < 60 && found < 2; xtry++) {
        u64 x = to_mont(xtry, M);
        u64 rhs = madd(mmul(mmul(x, x, M), x, M), madd(mmul(a, x, M), b, M), M);
        if (rhs == 0) continue;
        if (mlegendre(rhs, M) != 1) continue;
        u64 y = msqrt(rhs, M);
        if (mmul(y, y, M) != rhs) continue;
        Pt P; P.X = x; P.Y = y; P.Z = M.one;
        Pt Q = pmul(P, step, a, M);              // Q = s P
        if (is_inf(Q)) continue;                 // P has order | s: useless
        Pt B = pmul(P, k0, a, M);                // B = k0 P
        // baby steps: j Q for j = 0..m-1
        Pt R; R.X = M.one; R.Y = M.one; R.Z = 0;
        for (u64 j = 0; j < m; j++) { bx[j] = R.X; bz[j] = R.Z; R = padd(R, Q, a, M); }
        batch_x(bx, bz, bjx, pref, (int)m, M);
        for (u64 j = 0; j < m; j++) bji[j] = j;
        // insertion sort (bjx, bji) by x
        for (int i2 = 1; i2 < (int)m; i2++) {
            u64 kx = bjx[i2], ki = bji[i2]; int j2 = i2 - 1;
            while (j2 >= 0 && bjx[j2] > kx) { bjx[j2 + 1] = bjx[j2]; bji[j2 + 1] = bji[j2]; j2--; }
            bjx[j2 + 1] = kx; bji[j2 + 1] = ki;
        }
        // giant steps: G_t = -B - t (m Q), t = 0..T where T = ceil(I/m)
        Pt mQ = pmul(Q, m, a, M);
        Pt negmQ = pneg(mQ, M);
        Pt G = pneg(B, M);
        u64 T = I / m + 1;
        found = 0; kfound = 0;
        for (u64 t0 = 0; t0 <= T && found < 2; t0 += GCHUNK) {
            int cnt = 0;
            for (u64 t = t0; t <= T && cnt < GCHUNK; t++, cnt++) { gX[cnt] = G.X; gZ[cnt] = G.Z; G = padd(G, negmQ, a, M); }
            // normalise chunk into gX (reuse) via pref
            batch_x(gX, gZ, gX, pref, cnt, M);
            for (int c = 0; c < cnt && found < 2; c++) {
                u64 t = t0 + c;
                u64 gx = gX[c];
                if (gx == INF_MARK) {           // G_t = O  =>  jQ = O for j=0  =>  i = t m
                    u64 i = t * m;
                    if (i <= I) { u64 k = k0 + step * i; Pt chk = pmul(P, k, a, M); if (is_inf(chk) && k != kfound) { found++; kfound = k; } }
                    continue;
                }
                // binary search gx in bjx
                int L = 0, Rr = (int)m - 1, hit = -1;
                while (L <= Rr) { int mid = (L + Rr) >> 1; if (bjx[mid] == gx) { hit = mid; break; } if (bjx[mid] < gx) L = mid + 1; else Rr = mid - 1; }
                if (hit < 0) continue;
                // all equal entries around hit (x-collisions possible only for j and -j... but distinct j give distinct x unless j==-j mod ord)
                int h0 = hit; while (h0 > 0 && bjx[h0 - 1] == gx) h0--;
                for (int h = h0; h < (int)m && bjx[h] == gx; h++) {
                    u64 j = bji[h];
                    u64 cand[2]; int nc = 0;
                    cand[nc++] = t * m + j;
                    if (t * m >= j) cand[nc++] = t * m - j;
                    for (int q = 0; q < nc; q++) {
                        u64 i = cand[q];
                        if (i > I) continue;
                        u64 k = k0 + step * i;
                        if (k == kfound) continue;
                        Pt chk = pmul(P, k, a, M);
                        if (is_inf(chk)) { found++; kfound = k; if (found >= 2) break; }
                    }
                    if (found >= 2) break;
                }
            }
        }
        if (found == 1) break;   // unique: done
        // found==0 shouldn't happen; found>=2: ambiguous with this P -> try another base point
    }
    if (found == 1) { ap_out[tid] = (i64)(p + 1) - (i64)kfound; flag_out[tid] = 0; }
    else { ap_out[tid] = 0; flag_out[tid] = 1; }
}

// I/O:  argv[1]=step  argv[2]=cuda device  argv[3]=output path (binary) [argv[4]="text" for text mode]
// binary stdin records {u64 p, u64 a2modp, u64 a4modp} (from psieve); binary output records
// {u64 p, i32 ap, i32 flag}.  Text mode (legacy/validation): "p a2 a4" in, "p ap flag" out.
int main(int argc, char** argv) {
    u64 step = (argc > 1) ? strtoull(argv[1], 0, 10) : 1;
    int dev = (argc > 2) ? atoi(argv[2]) : 0;
    const char* outpath = (argc > 3) ? argv[3] : NULL;
    int text = (argc > 4 && strcmp(argv[4], "text") == 0) || outpath == NULL;
    cudaSetDevice(dev);
    FILE* fo = outpath ? fopen(outpath, "wb") : stdout;
    if (!fo) { fprintf(stderr, "cannot open %s\n", outpath); return 1; }
    const int BATCH = 32768;
    u64 *dP, *dA2, *dA4, *dS; i64* dAp; int* dF;
    cudaMalloc(&dP, BATCH * 8); cudaMalloc(&dA2, BATCH * 8); cudaMalloc(&dA4, BATCH * 8);
    cudaMalloc(&dAp, BATCH * 8); cudaMalloc(&dF, BATCH * 4);
    size_t per = (5 * MMAX + 2 * GCHUNK) * 8ULL;
    if (cudaMalloc(&dS, per * BATCH) != cudaSuccess) { fprintf(stderr, "scratch alloc failed\n"); return 1; }
    std::vector<u64> P(BATCH), A2(BATCH), A4(BATCH);
    std::vector<i64> ap(BATCH); std::vector<int> fl(BATCH);
    std::vector<u64> rec(3 * BATCH);
    struct OutRec { u64 p; int ap; int flag; };
    std::vector<OutRec> orec(BATCH);
    cudaEvent_t e0, e1; cudaEventCreate(&e0); cudaEventCreate(&e1);
    float total_ms = 0; long nflag = 0; long ntot = 0;
    for (;;) {
        int cnt = 0;
        if (text) {
            u64 p, a2, a4;
            while (cnt < BATCH && scanf("%llu %llu %llu", &p, &a2, &a4) == 3) { P[cnt] = p; A2[cnt] = a2; A4[cnt] = a4; cnt++; }
        } else {
            size_t got = fread(rec.data(), 8, 3 * BATCH, stdin);
            cnt = (int)(got / 3);
            for (int i = 0; i < cnt; i++) { P[i] = rec[3*i]; A2[i] = rec[3*i+1]; A4[i] = rec[3*i+2]; }
        }
        if (cnt == 0) break;
        cudaMemcpy(dP, P.data(), cnt * 8, cudaMemcpyHostToDevice);
        cudaMemcpy(dA2, A2.data(), cnt * 8, cudaMemcpyHostToDevice);
        cudaMemcpy(dA4, A4.data(), cnt * 8, cudaMemcpyHostToDevice);
        cudaEventRecord(e0);
        ap_kernel<<<(cnt + 127) / 128, 128>>>(dP, dA2, dA4, cnt, step, dAp, dF, dS);
        cudaEventRecord(e1); cudaEventSynchronize(e1);
        cudaError_t err = cudaGetLastError();
        if (err != cudaSuccess) { fprintf(stderr, "CUDA error: %s\n", cudaGetErrorString(err)); return 1; }
        float ms; cudaEventElapsedTime(&ms, e0, e1); total_ms += ms;
        cudaMemcpy(ap.data(), dAp, cnt * 8, cudaMemcpyDeviceToHost);
        cudaMemcpy(fl.data(), dF, cnt * 4, cudaMemcpyDeviceToHost);
        if (text) {
            for (int i = 0; i < cnt; i++) { fprintf(fo, "%llu %lld %d\n", P[i], ap[i], fl[i]); if (fl[i]) nflag++; }
        } else {
            for (int i = 0; i < cnt; i++) { orec[i].p = P[i]; orec[i].ap = (int)ap[i]; orec[i].flag = fl[i]; if (fl[i]) nflag++; }
            fwrite(orec.data(), sizeof(OutRec), cnt, fo);
        }
        ntot += cnt;
    }
    if (outpath) fclose(fo);
    fprintf(stderr, "primes=%ld kernel_ms=%.1f us_per_prime=%.3f flagged=%ld\n", ntot, total_ms, ntot ? 1000.0 * total_ms / ntot : 0.0, nflag);
    return 0;
}
