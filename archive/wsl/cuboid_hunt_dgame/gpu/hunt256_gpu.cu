// hunt256_gpu.cu - CUDA drop-in replacement for ../hunt256.c (exact cuboid-relaxation kernel, edges x < 2^63).
//
// Same stdin/stdout protocol as hunt256 and byte-identical JSON, except: "seconds" differs, the ORDER of the
// entries inside "hits" may differ (the driver treats hits as a set), and an extra field "hit_overflow":true is
// emitted only if the device hit buffer overflowed (counts stay exact; only the printed list is incomplete).
//
// Division of labour
//   CPU (verbatim from hunt256.c): factoring, divisor/partner enumeration, edge_rule, congruence rules, JSON,
//        and the reference pair loop, which is used (a) for small edges (window pairs < HUNT256_GPU_MIN_PAIRS,
//        default 20000) and (b) to finish the single budget-boundary row of a truncated run.
//   GPU: the pair loop.  Row a of the sorted partner array owns b = a+1 .. end[a]-1, where end[a] is the first b
//        with lg[b]-lg[a] > W (host binary search; lg is non-decreasing because y is sorted).  Rows are laid out in
//        a flat index space rowoff[a] .. rowoff[a+1]-1, so flat order == CPU loop order.  One thread per pair,
//        grid-stride, exact 256-bit arithmetic on 64-bit limbs, block/warp-reduced counters, atomically appended hits.
//
// Budget-order equivalence (exact in all cases)
//   The flat space is processed in ordered chunks (HUNT256_GPU_CHUNK pairs, default 2^26).  After each chunk the
//   number of policy pairs it contained is read back.  If running_total + chunk <= budget the chunk is accepted: all
//   its policy pairs lie within the budget in loop order, so its counters/hits are exactly the CPU's.  Otherwise the
//   speculative results of that chunk are discarded and it is redone exactly: a count-only kernel produces per-row
//   policy counts, the host finds the boundary row a* (first row whose cumulative count exceeds the budget), the GPU
//   re-processes the chunk's part before row a*, and the VERBATIM CPU inner loop finishes row a* with the remaining
//   budget, producing truncated=1, examined=budget and policy_pairs_seen=budget+1 exactly as the reference does.
//
// Self-test: `hunt256_gpu --selftest-gpu-isqrt` compares the device isqrt256 with the host one on 20000+ values.
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <cuda_runtime.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <vector>
#include <algorithm>

typedef unsigned __int128 u128;
typedef uint64_t u64;
typedef uint32_t u32;

/* =====================================================================================================
   HOST SECTION - copied verbatim from hunt256.c (only C++-required casts on malloc were added)
   ===================================================================================================== */
/* ---------------- u256 as (hi, lo) u128 pair ---------------- */
typedef struct { u128 hi, lo; } u256;

static inline u256 sq128(u128 a) {
    u64 a0 = (u64)a, a1 = (u64)(a >> 64);
    u128 p00 = (u128)a0 * a0, p01 = (u128)a0 * a1, p11 = (u128)a1 * a1;
    // a^2 = p11*2^128 + 2*p01*2^64 + p00
    u128 mid = p01 << 1;                      // may overflow 2^128 -> carry bit
    u128 carry_mid = (p01 >> 127);            // bit shifted out
    u256 r;
    r.lo = p00;
    u128 add = mid << 64;
    r.lo += add;
    u128 c1 = (r.lo < add);
    r.hi = p11 + (mid >> 64) + (carry_mid << 64) + c1;
    return r;
}
static inline u256 add256(u256 a, u256 b) { u256 r; r.lo = a.lo + b.lo; r.hi = a.hi + b.hi + (r.lo < a.lo); return r; }
static inline u256 sub256(u256 a, u256 b) { u256 r; r.lo = a.lo - b.lo; r.hi = a.hi - b.hi - (a.lo < b.lo); return r; }
static inline int cmp256(u256 a, u256 b) { if (a.hi != b.hi) return a.hi < b.hi ? -1 : 1; if (a.lo != b.lo) return a.lo < b.lo ? -1 : 1; return 0; }
static inline int is_zero256(u256 a) { return a.hi == 0 && a.lo == 0; }
/* Published perfect-cuboid bounds: smallest edge > 5e11 (Matson), the unique odd edge > 64,927,388,743,686
   (Matson 2.5e13, extended by this project's contiguous odd-edge search), body diagonal > 2^53 (YoYo). */
#define B_SMALL 500000000000ULL
#define B_ODD 64927388743686ULL
static int novel_triple_sq(u256 e1, u256 e2, u256 e3, int odd1, int odd2, int odd3) {
    // edges given by their exact squares and parities; body^2 = e1+e2+e3
    if ((odd1 + odd2 + odd3) != 1) return 0;                 // a primitive perfect cuboid has exactly one odd edge
    u256 s2 = sq128((u128)B_SMALL), o2 = sq128((u128)B_ODD);
    if (cmp256(e1, s2) <= 0 || cmp256(e2, s2) <= 0 || cmp256(e3, s2) <= 0) return 0;
    u256 odd = odd1 ? e1 : (odd2 ? e2 : e3);
    if (cmp256(odd, o2) <= 0) return 0;
    u256 body = add256(add256(e1, e2), e3), lim;
    lim.hi = 0; lim.lo = (u128)1 << 106;                     // 2^106 = (2^53)^2
    return cmp256(body, lim) > 0;
}

/* Proven edge rules (see perfect_rules.py for sources). Returns a static reason string or NULL.
   Irrational constants are rounded in the safe direction; comparisons that could overflow use logs with a
   safety margin that only ever under-excludes. */
typedef struct { u64 p; int e; } pfr;
static const char *edge_rule(u64 x, const pfr *f, int n) {
    const double EPS = 1e-9;
    if (x & 1) {
        if (n < 3) return "R2_omega_lt_3";
        for (int i = 0; i < n; i++) {
            u64 p = f[i].p; int e = f[i].e; u128 pe = 1; for (int k = 0; k < e; k++) pe *= p;
            u64 m = (u64)((u128)x / pe);
            if (e == 1 && m <= 3000000ULL) return "C412_exp1_prime_cofactor_le_3e6";
            if (e >= 2 && p > m) return "C411a_prime_power_above_cofactor";
            if (e == 1 && p > m && (u128)p * p >= (u128)2 * m * m) return "C411b_exp1_prime_ge_sqrt2_cofactor";
            double l2pe = e * log2((double)p), l2m = log2((double)m), l2x = log2((double)x);
            if (2 * l2pe >= log2(4.8285) + 6 * l2m + EPS) return "C414_prime_power_too_large";
            if ((e + 1) * log2((double)p) > log2(1.555) + l2x + EPS) return "C414_p_e_plus_1_bound";
        }
        return NULL;
    }
    int a = 0; int odd = 0; for (int i = 0; i < n; i++) { if (f[i].p == 2) a = f[i].e; else odd++; }
    if (odd < 2) return "ThmE_even_edge_lt_2_odd_primes";
    for (int i = 0; i < n; i++) {
        u64 p = f[i].p; int e = f[i].e; if (p == 2) continue;
        u128 pe = 1; for (int k = 0; k < e; k++) pe *= p;
        u128 m = ((u128)x >> a) / pe; u128 M = m << (a - 1);
        if (pe > M) {
            double l2M = log2((double)M), l2p = log2((double)p);
            if (e == 1 && 1.0 + 2 * l2p >= 4 * l2M + EPS) return "E3_dominant_prime";          // 2p^2 >= (M^2+1)^2 (safe: uses M^4)
            if (e >= 2 && 2 * l2p > log2(2.4143) + 2 * l2M + EPS) return "E3_dominant_prime_power";
        }
    }
    return NULL;
}
/* Triple congruence rules on a would-be perfect cuboid, from edge squares reduced mod 256, 81 and 5*7*11*19.
   s256[i] = e_i^2 mod 256, s81[i] = e_i^2 mod 81, sp[i] = e_i^2 mod 7315. */
static int triple_congruences_ok(const u32 s256[3], const u32 s81[3], const u32 sp[3]) {
    int odd = 0, even16 = 0, has256 = 0, d3 = 0, d81 = 0, d5 = 0, d7 = 0, d11 = 0, d19 = 0;
    for (int i = 0; i < 3; i++) {
        if (s256[i] & 1) odd++;
        else { if (s256[i] % 16) even16 = 1; if (s256[i] == 0) has256 = 1; }
        if (s81[i] % 3 == 0) d3++;
        if (s81[i] == 0) d81 = 1;
        if (sp[i] % 5 == 0) d5 = 1;
        if (sp[i] % 7 == 0) d7 = 1;
        if (sp[i] % 11 == 0) d11 = 1;
        if (sp[i] % 19 == 0) d19 = 1;
    }
    return odd == 1 && !even16 && has256 && d3 >= 2 && d81 && d5 && d7 && d11 && d19;
}

static u128 isqrt128(u128 n) {
    if (n == 0) return 0;
    long double s = sqrtl((long double)n);
    // n < 2^128 so the root is < 2^64; sqrtl can round up to exactly 2^64 near the top of the range, and (r+1)^2 would
    // then wrap mod 2^128 and loop forever. Clamp, and never step above 2^64-1. (Same fix as hunt256.c.)
    u128 r = (s >= 18446744073709551616.0L) ? (u128)UINT64_MAX : (u128)s;
    while (r > 0 && r * r > n) r--;                      // r <= 2^64-1 here, r*r cannot overflow
    while (r < (u128)UINT64_MAX && (r + 1) * (r + 1) <= n) r++;
    return r;
}

// floor(sqrt(n)) for n < 2^256; result < 2^128. Division-free: floating estimate, then bounded binary search.
static u128 isqrt256(u256 n) {
    if (n.hi == 0) return isqrt128(n.lo);
    long double v = ldexpl((long double)n.hi, 128) + (long double)n.lo;
    long double s = sqrtl(v);
    const long double two128 = ldexpl(1.0L, 128);
    u128 r0 = s >= two128 ? ~(u128)0 : (u128)s;
    u128 slack = (u128)1 << 70;
    u128 lo = r0 > slack ? r0 - slack : 0;
    u128 hi = (~(u128)0 - r0) > slack ? r0 + slack : ~(u128)0;
    if (cmp256(sq128(lo), n) > 0) lo = 0;
    if (hi != ~(u128)0 && cmp256(sq128(hi), n) <= 0) hi = ~(u128)0;
    // invariant: lo^2 <= n ; answer in [lo, hi]
    while (lo < hi) {
        u128 mid = lo + (hi - lo + 1) / 2;
        if (cmp256(sq128(mid), n) <= 0) lo = mid; else hi = mid - 1;
    }
    return lo;
}
static inline int is_square256(u256 n, u128 *root) { u128 r = isqrt256(n); if (root) *root = r; return cmp256(sq128(r), n) == 0; }

static void print_u128(FILE *f, u128 v) { char b[48]; int i = 47; b[i] = 0; if (!v) { fputc('0', f); return; } while (v) { b[--i] = '0' + (int)(v % 10); v /= 10; } fputs(b + i, f); }

/* ---------------- factoring u64 ---------------- */
static inline u64 mulmod(u64 a, u64 b, u64 m) { return (u64)((u128)a * b % m); }
static u64 powmod(u64 a, u64 e, u64 m) { u64 r = 1; a %= m; while (e) { if (e & 1) r = mulmod(r, a, m); a = mulmod(a, a, m); e >>= 1; } return r; }
static int is_prime64(u64 n) {
    if (n < 2) return 0;
    static const u64 small[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (int i = 0; i < 12; i++) { if (n % small[i] == 0) return n == small[i]; }
    u64 d = n - 1; int s = 0; while (!(d & 1)) { d >>= 1; s++; }
    static const u64 bases[] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
    for (int i = 0; i < 7; i++) {
        u64 a = bases[i] % n; if (!a) continue;
        u64 x = powmod(a, d, n); if (x == 1 || x == n - 1) continue;
        int ok = 0; for (int r = 1; r < s; r++) { x = mulmod(x, x, n); if (x == n - 1) { ok = 1; break; } }
        if (!ok) return 0;
    }
    return 1;
}
static u64 gcd64(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }
static u64 rho(u64 n, u64 c) {
    if (n % 2 == 0) return 2;
    u64 y = 2, x, q = 1, g = 1, ys = 0; u64 m = 128, r = 1;
    do {
        x = y; for (u64 i = 0; i < r; i++) y = (mulmod(y, y, n) + c) % n;
        u64 k = 0;
        while (k < r && g == 1) {
            ys = y;
            for (u64 i = 0; i < m && i < r - k; i++) { y = (mulmod(y, y, n) + c) % n; q = mulmod(q, x > y ? x - y : y - x, n); }
            g = gcd64(q, n); k += m;
        }
        r <<= 1;
    } while (g == 1);
    if (g == n) { do { ys = (mulmod(ys, ys, n) + c) % n; g = gcd64(x > ys ? x - ys : ys - x, n); } while (g == 1); }
    return g;
}
typedef struct { u64 p; int e; } pf;
static int nfac;
static pf facs[64];
static void add_factor(u64 p) { for (int i = 0; i < nfac; i++) if (facs[i].p == p) { facs[i].e++; return; } facs[nfac].p = p; facs[nfac].e = 1; nfac++; }
static void factor_rec(u64 n) {
    if (n == 1) return;
    if (is_prime64(n)) { add_factor(n); return; }
    for (u64 c = 1;; c++) { u64 d = rho(n, c); if (d != n && d != 1) { factor_rec(d); factor_rec(n / d); return; } }
}
static void factor64(u64 n) {
    nfac = 0;
    for (u64 p = 2; p < 1000 && p * p <= n; p += (p == 2 ? 1 : 2)) { while (n % p == 0) { add_factor(p); n /= p; } }
    if (n > 1) factor_rec(n);
    for (int i = 0; i < nfac; i++) for (int j = i + 1; j < nfac; j++) if (facs[j].p < facs[i].p) { pf t = facs[i]; facs[i] = facs[j]; facs[j] = t; }
}

/* ---------------- kernel tables ---------------- */
#define NMOD 10
#define MODS_INIT {64, 63, 65, 11, 17, 19, 23, 29, 31, 37}
#define QRW (3 * 65)
static const u32 MODS[NMOD] = MODS_INIT;
static uint8_t qr[NMOD][QRW];

typedef struct { u128 y; u64 d; u64 mask; double lg; uint8_t r[NMOD]; u32 s256, s81, sp; } partner;
static int cmp_partner(const void *a, const void *b) { u128 x = ((const partner *)a)->y, y = ((const partner *)b)->y; return x < y ? -1 : x > y; }

/* ---------------- reference pair loop, restructured per row (body is verbatim hunt256.c) ---------------- */
typedef struct { u64 examined, window_pairs, f[4], h[4], nn[4], perfect, novel, novel_brick, compatible; int truncated, first_hit; } pstate;
typedef struct { u64 x; int mode; double W; u64 budget; const char *xrule; uint8_t xr[NMOD]; u32 xs256, xs81, xsp; u256 X2; } edgectx;

// Row a of the reference loop, b from b0 to the window end (or truncation).  State is aliased by reference so the
// loop body below is character-for-character the inner loop of hunt256.c run().
static void cpu_row(const edgectx *E, const partner *pa, size_t n, size_t a, size_t b0, pstate *S) {
    const u64 x = E->x; const int mode = E->mode; const double W = E->W; const u64 budget = E->budget; const char *xrule = E->xrule;
    const uint8_t *xr = E->xr; const u32 xs256 = E->xs256, xs81 = E->xs81, xsp = E->xsp; const u256 X2 = E->X2;
    u64 &examined = S->examined, &window_pairs = S->window_pairs, *f = S->f, *h = S->h, *nn = S->nn, &perfect = S->perfect;
    u64 &novel = S->novel, &novel_brick = S->novel_brick, &compatible = S->compatible; int &truncated = S->truncated, &first_hit = S->first_hit;
    const partner *A = &pa[a];
    for (size_t b = b0; b < n; b++) {
        const partner *Bp = &pa[b];
        if (mode != 0 && Bp->lg - A->lg > W) break;
        if ((mode == 1 || mode == 3 || mode == 4) && (A->mask & Bp->mask)) continue;
        // would a perfect cuboid from this pair be beyond all published bounds? (both perfect-cuboid charts)
        // fast exit: both charts need x, y > 5e11, and a body above 2^53 needs max(x, z) >= 2^51
        int is_novel = 0, nb = 0, is_compat = 0;
        if (x > B_SMALL && A->y > B_SMALL && (x >= (1ULL << 51) || Bp->y >= ((u128)1 << 51))) {
            u256 X2n = X2, Y2n = sq128(A->y), Z2n = sq128(Bp->y);
            int ox = (int)(x & 1), oy = (int)(A->y & 1), oz = (int)(Bp->y & 1);
            nb = novel_triple_sq(X2n, Y2n, Z2n, ox, oy, oz);                          // edges (x, y, z)
            int ne = novel_triple_sq(X2n, Y2n, sub256(Z2n, Y2n), ox, oy, (oz ^ oy));   // edges (x, y, sqrt(z^2-y^2))
            is_novel = nb || ne;
            if (is_novel && !xrule) {   // proven congruence conditions on the would-be perfect cuboid, per chart
                u32 b256[3] = {xs256, A->s256, Bp->s256}, b81[3] = {xs81, A->s81, Bp->s81}, bp[3] = {xsp, A->sp, Bp->sp};
                u32 e256[3] = {xs256, A->s256, (Bp->s256 + 256 - A->s256) % 256}, e81[3] = {xs81, A->s81, (Bp->s81 + 81 - A->s81) % 81},
                    ep[3] = {xsp, A->sp, (Bp->sp + 7315 - A->sp) % 7315};
                is_compat = (nb && triple_congruences_ok(b256, b81, bp)) || (ne && triple_congruences_ok(e256, e81, ep));
            }
        }
        if (mode == 3 && !is_compat) continue;
        if (mode == 4 && !is_novel) continue;
        window_pairs++;
        if (examined >= budget) { truncated = 1; break; }
        examined++;
        novel_brick += nb; novel += is_novel; compatible += is_compat;
        int p1 = 1, p2 = 1, p3 = 1, p4 = 1, p4n = 1;
        for (int k = 0; k < NMOD && (p1 | p2 | p3 | p4 | p4n); k++) {
            u32 m = MODS[k]; u32 s12 = (u32)A->r[k] + Bp->r[k];
            if (p1 && !qr[k][s12]) p1 = 0;
            if (p2 && !qr[k][s12 + xr[k]]) p2 = 0;
            if (p3 && !qr[k][(u32)Bp->r[k] + xr[k] + m - A->r[k]]) p3 = 0;
            if (p4 && !qr[k][(u32)A->r[k] + xr[k] + m - Bp->r[k]]) p4 = 0;
            if (p4n && !qr[k][(u32)Bp->r[k] + 2 * m - A->r[k] - xr[k]]) p4n = 0;
        }
        if (!(p1 | p2 | p3 | p4 | p4n)) continue;
        u256 Y2 = sq128(A->y), Z2 = sq128(Bp->y);
        u256 XY = add256(X2, Y2);
        int neg4 = cmp256(XY, Z2) < 0;
        if (neg4) p4 = p4n;
        if (!(p1 | p2 | p3 | p4)) continue;
        f[0] += p1; f[1] += p2; f[2] += p3; f[3] += p4;
        int s[4] = {0, 0, 0, 0};
        if (p1) s[0] = is_square256(add256(Y2, Z2), 0);
        if (p2) s[1] = is_square256(add256(XY, Z2), 0);
        if (p3) s[2] = is_square256(sub256(add256(X2, Z2), Y2), 0);
        if (p4) { u256 V4 = neg4 ? sub256(Z2, XY) : sub256(XY, Z2); s[3] = !is_zero256(V4) && is_square256(V4, 0); }
        if (!(s[0] | s[1] | s[2] | s[3])) continue;
        int prim = (A->mask & Bp->mask) == 0;
        int is_perfect = (s[0] && s[1]) || (s[2] && is_square256(sub256(Z2, Y2), 0));
        const char T[5] = "BFEI";
        for (int k = 0; k < 4; k++) if (s[k]) {
            if (prim) {
                h[k]++;
                printf("%s[\"%c\",\"", first_hit ? "" : ",", T[k]); first_hit = 0;
                print_u128(stdout, A->y); printf("\",\""); print_u128(stdout, Bp->y);
                printf("\",%llu,%llu]", (unsigned long long)A->d, (unsigned long long)Bp->d);
            } else nn[k]++;
        }
        if (is_perfect) {
            perfect++;
            printf("%s[\"P\",\"", first_hit ? "" : ","); first_hit = 0;
            print_u128(stdout, A->y); printf("\",\""); print_u128(stdout, Bp->y);
            printf("\",%llu,%llu]", (unsigned long long)A->d, (unsigned long long)Bp->d);
        }
    }
}
// The complete reference loop == hunt256.c's `for (a) for (b)` (the fallback path for small edges).
static void cpu_loop(const edgectx *E, const partner *pa, size_t n, pstate *S) {
    for (size_t a = 0; a < n && !S->truncated; a++) cpu_row(E, pa, n, a, a + 1, S);
}

/* =====================================================================================================
   DEVICE SECTION - exact multi-limb arithmetic and the pair kernel
   ===================================================================================================== */
typedef unsigned long long ull;
struct du128 { u64 lo, hi; };
struct du256 { u64 w0, w1, w2, w3; };                        // little-endian 64-bit limbs
struct __align__(16) PRes { uint8_t r[NMOD]; uint8_t s256, s81; uint16_t sp; uint16_t pad; };   // 16 bytes/partner
struct EdgeParams { u64 x; du256 X2; u32 xr[NMOD]; u32 xs256, xs81, xsp; int mode, excluded; };
struct DevCounters { ull examined, novel, novel_brick, compatible, f[4], h[4], nn[4], perfect, nhits, overflow; };
struct DevHit { u32 a, b, type; };                          // type 0..3 = B F E I, 4 = P

__device__ uint8_t g_qr[NMOD * QRW];
__constant__ u32 c_MODS[NMOD] = MODS_INIT;

__device__ __forceinline__ du256 d_sq128(du128 a) {
    // a^2 = a1^2*2^128 + 2*a0*a1*2^64 + a0^2
    u64 p00l = a.lo * a.lo, p00h = __umul64hi(a.lo, a.lo);
    u64 p01l = a.lo * a.hi, p01h = __umul64hi(a.lo, a.hi);
    u64 p11l = a.hi * a.hi, p11h = __umul64hi(a.hi, a.hi);
    u64 ml = p01l << 1, mh = (p01h << 1) | (p01l >> 63), mc = p01h >> 63;        // 2*p01 as (mc, mh, ml)
    du256 r; r.w0 = p00l;
    r.w1 = p00h + ml; u64 c1 = r.w1 < p00h;
    u64 t = p11l + mh; u64 c2 = t < p11l; r.w2 = t + c1; c2 += r.w2 < t;
    r.w3 = p11h + mc + c2;
    return r;
}
__device__ __forceinline__ du256 d_sq64(u64 a) { du256 r; r.w0 = a * a; r.w1 = __umul64hi(a, a); r.w2 = 0; r.w3 = 0; return r; }
__device__ __forceinline__ du256 d_add256(du256 a, du256 b) {
    du256 r; u64 c;
    r.w0 = a.w0 + b.w0; c = r.w0 < a.w0;
    u64 t = a.w1 + b.w1; u64 c1 = t < a.w1; r.w1 = t + c; c = c1 | (r.w1 < t);
    t = a.w2 + b.w2; c1 = t < a.w2; r.w2 = t + c; c = c1 | (r.w2 < t);
    r.w3 = a.w3 + b.w3 + c;
    return r;
}
__device__ __forceinline__ du256 d_sub256(du256 a, du256 b) {
    du256 r; u64 c;
    r.w0 = a.w0 - b.w0; c = a.w0 < b.w0;
    u64 t = a.w1 - b.w1; u64 c1 = a.w1 < b.w1; r.w1 = t - c; c = c1 | (t < c);
    t = a.w2 - b.w2; c1 = a.w2 < b.w2; r.w2 = t - c; c = c1 | (t < c);
    r.w3 = a.w3 - b.w3 - c;
    return r;
}
__device__ __forceinline__ int d_cmp256(du256 a, du256 b) {
    if (a.w3 != b.w3) return a.w3 < b.w3 ? -1 : 1;
    if (a.w2 != b.w2) return a.w2 < b.w2 ? -1 : 1;
    if (a.w1 != b.w1) return a.w1 < b.w1 ? -1 : 1;
    if (a.w0 != b.w0) return a.w0 < b.w0 ? -1 : 1;
    return 0;
}
__device__ __forceinline__ bool d_zero256(du256 a) { return (a.w0 | a.w1 | a.w2 | a.w3) == 0; }
__device__ __forceinline__ bool d_lt128(du128 a, du128 b) { return a.hi != b.hi ? a.hi < b.hi : a.lo < b.lo; }
__device__ __forceinline__ du128 d_add128_sat(du128 a, du128 b) {
    du128 r; r.lo = a.lo + b.lo; u64 c = r.lo < a.lo; r.hi = a.hi + b.hi + c;
    if (r.hi < a.hi || (c && r.hi == a.hi)) { r.lo = ~0ULL; r.hi = ~0ULL; }
    return r;
}
__device__ __forceinline__ du128 d_sub128_floor(du128 a, du128 b) {           // max(a-b, 0)
    if (d_lt128(a, b)) { du128 z = {0, 0}; return z; }
    du128 r; r.lo = a.lo - b.lo; r.hi = a.hi - b.hi - (a.lo < b.lo); return r;
}
__device__ __forceinline__ double d_u256_to_double(du256 a) {
    return (double)a.w3 * 6277101735386680763835789423207666416102355444464034512896.0 /* 2^192 */
         + (double)a.w2 * 340282366920938463463374607431768211456.0 /* 2^128 */
         + (double)a.w1 * 18446744073709551616.0 /* 2^64 */ + (double)a.w0;
}
__device__ __forceinline__ double d_u128_to_double(du128 a) { return (double)a.hi * 18446744073709551616.0 + (double)a.lo; }
__device__ __forceinline__ du128 d_double_to_u128(double s) {                 // s >= 0; clamps to [0, 2^128-1]
    du128 r;
    if (!(s < 340282366920938463463374607431768211456.0)) { r.lo = ~0ULL; r.hi = ~0ULL; return r; }   // also NaN
    if (s >= 18446744073709551616.0) { r.hi = (u64)(s * 5.421010862427522e-20 /* 2^-64 */); r.lo = (u64)(s - (double)r.hi * 18446744073709551616.0); }
    else { r.hi = 0; r.lo = (u64)s; }
    return r;
}
// floor(sqrt(n)) for n < 2^256, exact.  Double estimate + two Newton corrections in double (each correction is
// delta = (n - r^2) / (2r) evaluated in floating point from the exact 256-bit residual), then a bounded binary search
// on the exact invariant lo^2 <= n < (hi+1)^2, with the same fallback as the host: if the estimate were ever wrong
// the bracket widens to [0, 2^128-1] and the search still returns the exact root (128 steps).  No division.
__device__ __forceinline__ du128 d_isqrt256(du256 n) {
    du128 zero = {0, 0};
    if (d_zero256(n)) return zero;
    const du128 MAX = {~0ULL, ~0ULL};
    du128 r = d_double_to_u128(sqrt(d_u256_to_double(n)));
    if (r.lo == 0 && r.hi == 0) r.lo = 1;
    for (int it = 0; it < 2; it++) {
        du256 r2 = d_sq128(r);
        bool neg = d_cmp256(r2, n) > 0;
        du256 e = neg ? d_sub256(r2, n) : d_sub256(n, r2);
        double delta = d_u256_to_double(e) / (2.0 * d_u128_to_double(r));
        if (delta != delta) delta = 0.0;
        r = neg ? d_sub128_floor(r, d_double_to_u128(delta)) : d_add128_sat(r, d_double_to_u128(delta));
        if (r.lo == 0 && r.hi == 0) r.lo = 1;
    }
    const du128 slack = {16, 0};
    du128 lo = d_sub128_floor(r, slack), hi = d_add128_sat(r, slack);
    if (d_cmp256(d_sq128(lo), n) > 0) lo = zero;
    if (!(hi.lo == MAX.lo && hi.hi == MAX.hi) && d_cmp256(d_sq128(hi), n) <= 0) hi = MAX;
    // invariant: lo^2 <= n ; answer in [lo, hi]
    while (d_lt128(lo, hi)) {
        // mid = lo + ceil((hi-lo)/2), computed without overflow
        du128 d; d.lo = hi.lo - lo.lo; d.hi = hi.hi - lo.hi - (hi.lo < lo.lo);
        du128 half; half.lo = (d.lo >> 1) | (d.hi << 63); half.hi = d.hi >> 1;
        u64 odd = d.lo & 1; half.lo += odd; half.hi += (half.lo < odd);
        du128 mid; mid.lo = lo.lo + half.lo; mid.hi = lo.hi + half.hi + (mid.lo < lo.lo);
        if (d_cmp256(d_sq128(mid), n) <= 0) lo = mid;
        else { hi.lo = mid.lo - 1; hi.hi = mid.hi - (mid.lo == 0); }
    }
    return lo;
}
__device__ __forceinline__ int d_is_square256(du256 n) { du128 r = d_isqrt256(n); return d_cmp256(d_sq128(r), n) == 0; }

__device__ __forceinline__ int d_novel_triple_sq(du256 e1, du256 e2, du256 e3, int odd1, int odd2, int odd3) {
    if ((odd1 + odd2 + odd3) != 1) return 0;
    du256 s2 = d_sq64(B_SMALL), o2 = d_sq64(B_ODD);
    if (d_cmp256(e1, s2) <= 0 || d_cmp256(e2, s2) <= 0 || d_cmp256(e3, s2) <= 0) return 0;
    du256 odd = odd1 ? e1 : (odd2 ? e2 : e3);
    if (d_cmp256(odd, o2) <= 0) return 0;
    du256 body = d_add256(d_add256(e1, e2), e3);
    du256 lim = {0, 1ULL << 42, 0, 0};                       // 2^106
    return d_cmp256(body, lim) > 0;
}
__device__ __forceinline__ int d_triple_congruences_ok(const u32 s256[3], const u32 s81[3], const u32 sp[3]) {
    int odd = 0, even16 = 0, has256 = 0, d3 = 0, d81 = 0, d5 = 0, d7 = 0, d11 = 0, d19 = 0;
    for (int i = 0; i < 3; i++) {
        if (s256[i] & 1) odd++;
        else { if (s256[i] % 16) even16 = 1; if (s256[i] == 0) has256 = 1; }
        if (s81[i] % 3 == 0) d3++;
        if (s81[i] == 0) d81 = 1;
        if (sp[i] % 5 == 0) d5 = 1;
        if (sp[i] % 7 == 0) d7 = 1;
        if (sp[i] % 11 == 0) d11 = 1;
        if (sp[i] % 19 == 0) d19 = 1;
    }
    return odd == 1 && !even16 && has256 && d3 >= 2 && d81 && d5 && d7 && d11 && d19;
}
__device__ __forceinline__ u32 bytek(const uint4 &v, int k) { u32 w = k < 4 ? v.x : k < 8 ? v.y : k < 12 ? v.z : v.w; return (w >> ((k & 3) * 8)) & 0xffu; }
// largest a in [lo, hi] with rowoff[a] <= i  (rowoff[0] == 0 <= i always)
__device__ __forceinline__ u32 d_find_row(const u64 *__restrict__ rowoff, u32 lo, u32 hi, u64 i) {
    while (lo < hi) { u32 mid = lo + (hi - lo + 1) / 2; if (rowoff[mid] <= i) lo = mid; else hi = mid - 1; }
    return lo;
}
__device__ __forceinline__ u32 warp_sum(u32 v) { for (int o = 16; o > 0; o >>= 1) v += __shfl_down_sync(0xffffffffu, v, o); return v; }

// One thread per flat pair index in [flat_begin, flat_end), grid-stride by whole blocks so the block's 256 indices
// are consecutive (the two row lookups per block bound every thread's binary search to [s_alo, s_ahi]).
// COUNT_ONLY: only per-row policy-pair counts (rowcnt[a] += ...), warp-aggregated.  Otherwise the full reference
// test sequence with per-thread counters (warp-reduced, one atomic per warp per counter) and atomically appended hits.
template <bool COUNT_ONLY>
__global__ void __launch_bounds__(256) pair_kernel(const u64 *__restrict__ ylo, const u64 *__restrict__ yhi, const u64 *__restrict__ mask,
                                                   const uint4 *__restrict__ res, const u64 *__restrict__ rowoff, u32 n, u64 flat_begin, u64 flat_end,
                                                   EdgeParams E, DevCounters *C, DevHit *hits, u32 hitcap, u32 *rowcnt) {
    __shared__ uint8_t s_qr[NMOD * QRW];
    __shared__ u32 s_alo, s_ahi;
    for (int i = threadIdx.x; i < NMOD * QRW; i += blockDim.x) s_qr[i] = g_qr[i];
    u32 c_ex = 0, c_nov = 0, c_nb = 0, c_comp = 0, cf[4] = {0, 0, 0, 0}, ch[4] = {0, 0, 0, 0}, cnn[4] = {0, 0, 0, 0}, c_perf = 0;
    const u64 stride = (u64)gridDim.x * blockDim.x;
    const bool prim_rule = (E.mode == 1 || E.mode == 3 || E.mode == 4);
    for (u64 base = flat_begin + (u64)blockIdx.x * blockDim.x; base < flat_end; base += stride) {
        u64 last = base + blockDim.x - 1; if (last >= flat_end) last = flat_end - 1;
        __syncthreads();
        if (threadIdx.x == 0) s_alo = d_find_row(rowoff, 0, n - 1, base);
        if (threadIdx.x == blockDim.x - 1) s_ahi = d_find_row(rowoff, 0, n - 1, last);
        __syncthreads();
        const u64 i = base + threadIdx.x;
        const bool valid = i < flat_end;
        u32 a = 0, b = 0; bool policy = false; int nb = 0, is_novel = 0, is_compat = 0; u64 ma = 0, mb = 0;
        if (valid) {
            a = d_find_row(rowoff, s_alo, s_ahi, i); b = a + 1 + (u32)(i - rowoff[a]);
            ma = mask[a]; mb = mask[b];
            if (!(prim_rule && (ma & mb))) {
                if (E.x > B_SMALL) {
                    du128 ya = {ylo[a], yhi[a]}, yb = {ylo[b], yhi[b]};
                    if ((ya.hi != 0 || ya.lo > B_SMALL) && (E.x >= (1ULL << 51) || yb.hi != 0 || yb.lo >= (1ULL << 51))) {
                        du256 Y2n = d_sq128(ya), Z2n = d_sq128(yb);
                        int ox = (int)(E.x & 1), oy = (int)(ya.lo & 1), oz = (int)(yb.lo & 1);
                        nb = d_novel_triple_sq(E.X2, Y2n, Z2n, ox, oy, oz);
                        int ne = d_novel_triple_sq(E.X2, Y2n, d_sub256(Z2n, Y2n), ox, oy, oz ^ oy);
                        is_novel = nb || ne;
                        if (is_novel && !E.excluded) {
                            uint4 va = res[a], vb = res[b];
                            u32 A256 = bytek(va, 10), A81 = bytek(va, 11), Asp = va.w & 0xffffu, B256 = bytek(vb, 10), B81 = bytek(vb, 11), Bsp = vb.w & 0xffffu;
                            u32 b256[3] = {E.xs256, A256, B256}, b81[3] = {E.xs81, A81, B81}, bp[3] = {E.xsp, Asp, Bsp};
                            u32 e256[3] = {E.xs256, A256, (B256 + 256 - A256) % 256}, e81[3] = {E.xs81, A81, (B81 + 81 - A81) % 81}, ep[3] = {E.xsp, Asp, (Bsp + 7315 - Asp) % 7315};
                            is_compat = (nb && d_triple_congruences_ok(b256, b81, bp)) || (ne && d_triple_congruences_ok(e256, e81, ep));
                        }
                    }
                }
                policy = !((E.mode == 3 && !is_compat) || (E.mode == 4 && !is_novel));
            }
        }
        if (COUNT_ONLY) {
            unsigned pm = __ballot_sync(0xffffffffu, policy);
            if (policy) { unsigned same = __match_any_sync(pm, a); if ((threadIdx.x & 31) == (u32)(__ffs(same) - 1)) atomicAdd(&rowcnt[a], (u32)__popc(same)); }
            continue;
        }
        if (!policy) continue;
        c_ex++; c_nb += nb; c_nov += is_novel; c_comp += is_compat;
        uint4 va = res[a], vb = res[b];
        int p1 = 1, p2 = 1, p3 = 1, p4 = 1, p4n = 1;
#pragma unroll
        for (int k = 0; k < NMOD; k++) {
            if (!(p1 | p2 | p3 | p4 | p4n)) break;
            const u32 m = c_MODS[k], ra = bytek(va, k), rb = bytek(vb, k), xk = E.xr[k], s12 = ra + rb;
            const uint8_t *q = s_qr + k * QRW;
            if (p1 && !q[s12]) p1 = 0;
            if (p2 && !q[s12 + xk]) p2 = 0;
            if (p3 && !q[rb + xk + m - ra]) p3 = 0;
            if (p4 && !q[ra + xk + m - rb]) p4 = 0;
            if (p4n && !q[rb + 2 * m - ra - xk]) p4n = 0;
        }
        if (!(p1 | p2 | p3 | p4 | p4n)) continue;
        du128 ya = {ylo[a], yhi[a]}, yb = {ylo[b], yhi[b]};
        du256 Y2 = d_sq128(ya), Z2 = d_sq128(yb);
        du256 XY = d_add256(E.X2, Y2);
        int neg4 = d_cmp256(XY, Z2) < 0;
        if (neg4) p4 = p4n;
        if (!(p1 | p2 | p3 | p4)) continue;
        cf[0] += p1; cf[1] += p2; cf[2] += p3; cf[3] += p4;
        int s0 = 0, s1 = 0, s2 = 0, s3 = 0;
        if (p1) s0 = d_is_square256(d_add256(Y2, Z2));
        if (p2) s1 = d_is_square256(d_add256(XY, Z2));
        if (p3) s2 = d_is_square256(d_sub256(d_add256(E.X2, Z2), Y2));
        if (p4) { du256 V4 = neg4 ? d_sub256(Z2, XY) : d_sub256(XY, Z2); s3 = !d_zero256(V4) && d_is_square256(V4); }
        if (!(s0 | s1 | s2 | s3)) continue;
        int prim = (ma & mb) == 0;
        int is_perfect = (s0 && s1) || (s2 && d_is_square256(d_sub256(Z2, Y2)));
        int s[4] = {s0, s1, s2, s3};
        for (int k = 0; k < 4; k++) if (s[k]) {
            if (prim) { ch[k]++; ull idx = atomicAdd(&C->nhits, 1ULL); if (idx < hitcap) { DevHit hh = {a, b, (u32)k}; hits[idx] = hh; } else C->overflow = 1; }
            else cnn[k]++;
        }
        if (is_perfect) { c_perf++; ull idx = atomicAdd(&C->nhits, 1ULL); if (idx < hitcap) { DevHit hh = {a, b, 4u}; hits[idx] = hh; } else C->overflow = 1; }
    }
    if (COUNT_ONLY) return;
    // warp reduction, one atomic per warp per non-zero counter
    c_ex = warp_sum(c_ex); c_nov = warp_sum(c_nov); c_nb = warp_sum(c_nb); c_comp = warp_sum(c_comp); c_perf = warp_sum(c_perf);
    for (int k = 0; k < 4; k++) { cf[k] = warp_sum(cf[k]); ch[k] = warp_sum(ch[k]); cnn[k] = warp_sum(cnn[k]); }
    if ((threadIdx.x & 31) == 0) {
        if (c_ex) atomicAdd(&C->examined, (ull)c_ex);
        if (c_nov) atomicAdd(&C->novel, (ull)c_nov);
        if (c_nb) atomicAdd(&C->novel_brick, (ull)c_nb);
        if (c_comp) atomicAdd(&C->compatible, (ull)c_comp);
        if (c_perf) atomicAdd(&C->perfect, (ull)c_perf);
        for (int k = 0; k < 4; k++) { if (cf[k]) atomicAdd(&C->f[k], (ull)cf[k]); if (ch[k]) atomicAdd(&C->h[k], (ull)ch[k]); if (cnn[k]) atomicAdd(&C->nn[k], (ull)cnn[k]); }
    }
}

__global__ void isqrt_test_kernel(const du256 *in, du128 *out, int cnt) {
    int i = blockIdx.x * blockDim.x + threadIdx.x; if (i < cnt) out[i] = d_isqrt256(in[i]);
}

/* =====================================================================================================
   HOST GPU DRIVER
   ===================================================================================================== */
struct GpuCtx {
    int state = 0;                       // 0 uninitialised, 1 ready, -1 unavailable (CPU path for the process lifetime)
    int blocks = 128;
    u64 chunk = 1ULL << 26;
    size_t cap = 0;
    u64 *d_ylo = 0, *d_yhi = 0, *d_mask = 0, *d_rowoff = 0; uint4 *d_res = 0; u32 *d_rowcnt = 0;
    DevCounters *d_cnt = 0; DevHit *d_hits = 0; u32 hitcap = 1u << 20;
    std::vector<u64> h_ylo, h_yhi, h_mask; std::vector<PRes> h_res; std::vector<u32> h_rowcnt; std::vector<DevHit> h_hits;
};
static GpuCtx G;
#define CU(call) do { cudaError_t _e = (call); if (_e != cudaSuccess) { fprintf(stderr, "hunt256_gpu: %s failed: %s\n", #call, cudaGetErrorString(_e)); return false; } } while (0)

static bool gpu_init() {
    if (G.state) return G.state > 0;
    G.state = -1;
    int dev = 0; cudaDeviceProp p;
    CU(cudaFree(0)); CU(cudaGetDevice(&dev)); CU(cudaGetDeviceProperties(&p, dev));
    G.blocks = p.multiProcessorCount * 8;
    const char *e = getenv("HUNT256_GPU_CHUNK"); if (e) G.chunk = strtoull(e, 0, 10); if (G.chunk < 256) G.chunk = 256;
    e = getenv("HUNT256_GPU_HITCAP"); if (e) G.hitcap = (u32)strtoul(e, 0, 10); if (G.hitcap < 1) G.hitcap = 1;   // tiny caps only for testing the overflow path
    CU(cudaMemcpyToSymbol(g_qr, qr, sizeof qr));
    CU(cudaMalloc(&G.d_cnt, sizeof(DevCounters)));
    CU(cudaMalloc(&G.d_hits, sizeof(DevHit) * G.hitcap));
    G.h_hits.resize(G.hitcap);
    G.state = 1; return true;
}
static bool gpu_ensure(size_t n) {
    if (n + 1 <= G.cap) return true;
    size_t cap = std::max(n + 1, G.cap + G.cap / 2 + 1024);
    cudaFree(G.d_ylo); cudaFree(G.d_yhi); cudaFree(G.d_mask); cudaFree(G.d_res); cudaFree(G.d_rowoff); cudaFree(G.d_rowcnt);
    G.d_ylo = G.d_yhi = G.d_mask = G.d_rowoff = 0; G.d_res = 0; G.d_rowcnt = 0; G.cap = 0;
    CU(cudaMalloc(&G.d_ylo, 8 * cap)); CU(cudaMalloc(&G.d_yhi, 8 * cap)); CU(cudaMalloc(&G.d_mask, 8 * cap));
    CU(cudaMalloc(&G.d_res, sizeof(uint4) * cap)); CU(cudaMalloc(&G.d_rowoff, 8 * cap)); CU(cudaMalloc(&G.d_rowcnt, 4 * cap));
    G.h_ylo.resize(cap); G.h_yhi.resize(cap); G.h_mask.resize(cap); G.h_res.resize(cap); G.h_rowcnt.resize(cap);
    G.cap = cap; return true;
}
// Launch one pass over flat pairs [fb, fe).  count_only: per-row policy counts into d_rowcnt.  Otherwise counters
// (zeroed first) come back in *C and hits are left in d_hits.
static bool gpu_pass(bool count_only, u64 fb, u64 fe, const EdgeParams &E, u32 n, DevCounters *C) {
    if (!count_only) CU(cudaMemsetAsync(G.d_cnt, 0, sizeof(DevCounters)));
    if (count_only) pair_kernel<true><<<G.blocks, 256>>>(G.d_ylo, G.d_yhi, G.d_mask, G.d_res, G.d_rowoff, n, fb, fe, E, G.d_cnt, G.d_hits, G.hitcap, G.d_rowcnt);
    else pair_kernel<false><<<G.blocks, 256>>>(G.d_ylo, G.d_yhi, G.d_mask, G.d_res, G.d_rowoff, n, fb, fe, E, G.d_cnt, G.d_hits, G.hitcap, G.d_rowcnt);
    CU(cudaGetLastError());
    if (count_only) CU(cudaDeviceSynchronize());
    else CU(cudaMemcpy(C, G.d_cnt, sizeof(DevCounters), cudaMemcpyDeviceToHost));
    return true;
}
static bool gpu_accept(const DevCounters &C, pstate *S, std::vector<DevHit> &hits, int *overflow) {
    S->examined += C.examined; S->window_pairs += C.examined; S->novel += C.novel; S->novel_brick += C.novel_brick; S->compatible += C.compatible; S->perfect += C.perfect;
    for (int k = 0; k < 4; k++) { S->f[k] += C.f[k]; S->h[k] += C.h[k]; S->nn[k] += C.nn[k]; }
    u64 nh = C.nhits; if (nh > G.hitcap) { nh = G.hitcap; *overflow = 1; }
    if (nh) { CU(cudaMemcpy(G.h_hits.data(), G.d_hits, sizeof(DevHit) * nh, cudaMemcpyDeviceToHost)); hits.insert(hits.end(), G.h_hits.begin(), G.h_hits.begin() + nh); }
    return true;
}
static size_t row_of(const std::vector<u64> &rowoff, size_t n, u64 i) {   // largest a with rowoff[a] <= i
    size_t lo = 0, hi = n - 1;
    while (lo < hi) { size_t mid = lo + (hi - lo + 1) / 2; if (rowoff[mid] <= i) lo = mid; else hi = mid - 1; }
    return lo;
}
// Runs the pair loop on the GPU.  Returns 0 on any CUDA failure (nothing printed yet; caller runs the CPU loop),
// 1 if every window pair was processed within budget, 2 if the budget boundary was located: rows < *a_star are
// done (S holds their exact counters, hits holds their hits), and the caller must run cpu_row(*a_star, *b_begin).
static int gpu_edge(const partner *pa, size_t n, const std::vector<u64> &rowoff, const EdgeParams &E, u64 budget,
                    pstate *S, std::vector<DevHit> &hits, int *overflow, size_t *a_star, size_t *b_begin) {
    if (!gpu_init() || !gpu_ensure(n)) return 0;
    for (size_t i = 0; i < n; i++) {
        G.h_ylo[i] = (u64)pa[i].y; G.h_yhi[i] = (u64)(pa[i].y >> 64); G.h_mask[i] = pa[i].mask;
        PRes &r = G.h_res[i]; memcpy(r.r, pa[i].r, NMOD); r.s256 = (uint8_t)pa[i].s256; r.s81 = (uint8_t)pa[i].s81; r.sp = (uint16_t)pa[i].sp; r.pad = 0;
    }
    if (cudaMemcpy(G.d_ylo, G.h_ylo.data(), 8 * n, cudaMemcpyHostToDevice) != cudaSuccess || cudaMemcpy(G.d_yhi, G.h_yhi.data(), 8 * n, cudaMemcpyHostToDevice) != cudaSuccess ||
        cudaMemcpy(G.d_mask, G.h_mask.data(), 8 * n, cudaMemcpyHostToDevice) != cudaSuccess || cudaMemcpy(G.d_res, G.h_res.data(), sizeof(PRes) * n, cudaMemcpyHostToDevice) != cudaSuccess ||
        cudaMemcpy(G.d_rowoff, rowoff.data(), 8 * (n + 1), cudaMemcpyHostToDevice) != cudaSuccess) { fprintf(stderr, "hunt256_gpu: upload failed\n"); return 0; }
    const u64 total = rowoff[n]; u64 T = 0; DevCounters C;
    for (u64 fb = 0; fb < total; fb += G.chunk) {
        u64 fe = std::min(fb + G.chunk, total);
        if (!gpu_pass(false, fb, fe, E, (u32)n, &C)) return 0;
        if (T + C.examined <= budget) { if (!gpu_accept(C, S, hits, overflow)) return 0; T += C.examined; continue; }
        // budget boundary lies in this chunk: discard the speculative pass, locate the boundary row exactly
        size_t af = row_of(rowoff, n, fb), al = row_of(rowoff, n, fe - 1);
        if (cudaMemset(G.d_rowcnt + af, 0, 4 * (al - af + 1)) != cudaSuccess) return 0;
        if (!gpu_pass(true, fb, fe, E, (u32)n, &C)) return 0;
        if (cudaMemcpy(G.h_rowcnt.data(), G.d_rowcnt + af, 4 * (al - af + 1), cudaMemcpyDeviceToHost) != cudaSuccess) return 0;
        u64 cum = T; size_t as = al;
        for (size_t a = af; a <= al; a++) { if (cum + G.h_rowcnt[a - af] > budget) { as = a; break; } cum += G.h_rowcnt[a - af]; }
        if (rowoff[as] > fb) {                                    // rows af..as-1 (their part inside the chunk) are fully within budget
            if (!gpu_pass(false, fb, rowoff[as], E, (u32)n, &C)) return 0;
            if (T + C.examined != cum) { fprintf(stderr, "hunt256_gpu: count mismatch at boundary (x=%llu)\n", (unsigned long long)E.x); return 0; }
            if (!gpu_accept(C, S, hits, overflow)) return 0; T = cum;
        }
        *a_star = as; *b_begin = as + 1 + (fb > rowoff[as] ? (size_t)(fb - rowoff[as]) : 0);
        return 2;
    }
    return 1;
}
static void print_hits(const partner *pa, std::vector<DevHit> &hits, int *first_hit) {
    std::sort(hits.begin(), hits.end(), [](const DevHit &p, const DevHit &q) { return p.a != q.a ? p.a < q.a : p.b != q.b ? p.b < q.b : p.type < q.type; });
    const char T[6] = "BFEIP";
    for (const DevHit &h : hits) {
        printf("%s[\"%c\",\"", *first_hit ? "" : ",", T[h.type]); *first_hit = 0;
        print_u128(stdout, pa[h.a].y); printf("\",\""); print_u128(stdout, pa[h.b].y);
        printf("\",%llu,%llu]", (unsigned long long)pa[h.a].d, (unsigned long long)pa[h.b].d);
    }
}

/* ---------------- per-edge driver: header/partners verbatim, pair loop dispatched ---------------- */
static u64 gpu_min_pairs = 20000; static int gpu_disabled = 0, gpu_trace = 0;

static void run(u64 x, int mode, double W, u64 budget) {
    struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
    factor64(x);
    int odd = x & 1;
    int ex[64]; u64 pr[64]; size_t ndiv = 1;
    for (int k = 0; k < nfac; k++) { pr[k] = facs[k].p; ex[k] = 2 * facs[k].e - ((!odd && facs[k].p == 2) ? 2 : 0); ndiv *= (size_t)ex[k] + 1; }
    u128 N = odd ? (u128)x * x : ((u128)x * x) >> 2;
    u64 B = odd ? x : x / 2;
    size_t np_expect = (ndiv - 1) / 2;
    printf("{\"x\":%llu,\"factors\":[", (unsigned long long)x);
    for (int k = 0; k < nfac; k++) printf("%s[%llu,%d]", k ? "," : "", (unsigned long long)facs[k].p, facs[k].e);
    printf("],\"mode\":%d,\"W\":%.3f,\"budget\":%llu", mode, W, (unsigned long long)budget);
    pfr fr[64]; for (int k = 0; k < nfac; k++) { fr[k].p = facs[k].p; fr[k].e = facs[k].e; }
    const char *xrule = edge_rule(x, fr, nfac);
    printf(",\"edge_excluded\":%s%s%s", xrule ? "\"" : "", xrule ? xrule : "null", xrule ? "\"" : "");
    if ((mode == 3 || mode == 4) && xrule) { printf(",\"np\":%zu,\"hits\":[],\"novel_pairs\":0,\"compatible_pairs\":0,\"examined\":0,\"complete\":true,\"prim_hits\":[0,0,0,0],\"seconds\":0}\n", np_expect); fflush(stdout); return; }
    if (np_expect > 4000000) { printf(",\"skipped\":\"too_many_partners\",\"np\":%zu}\n", np_expect); fflush(stdout); return; }
    // divisors d < B of N (d fits u64 because d < B <= x)
    u64 *divs = (u64 *)malloc(sizeof(u64) * (np_expect + 2)); size_t n = 0;
    // iterative enumeration of exponent vectors, pruning products >= B
    int e[64] = {0}; u128 cur = 1;
    for (;;) {
        if (cur < B) divs[n++] = (u64)cur;
        int k = 0;
        while (k < nfac) {
            if (e[k] < ex[k] && cur * pr[k] < B) { e[k]++; cur *= pr[k]; break; }
            while (e[k] > 0) { cur /= pr[k]; e[k]--; }
            k++;
        }
        if (k == nfac) break;
    }
    // cur==1 at start counts d=1; the loop above visits each divisor < B exactly once
    partner *pa = (partner *)malloc(sizeof(partner) * (n + 1));
    for (size_t i = 0; i < n; i++) {
        u64 d = divs[i]; u128 ee = N / d; u128 y = odd ? (ee - d) / 2 : ee - d;
        pa[i].y = y; pa[i].d = d; pa[i].lg = log2((double)y); pa[i].mask = 0;
        for (int k = 0; k < nfac; k++) if (y % pr[k] == 0) pa[i].mask |= 1ULL << k;
        for (int k = 0; k < NMOD; k++) { u64 rr = (u64)(y % MODS[k]); pa[i].r[k] = (uint8_t)((rr * rr) % MODS[k]); }
        { u64 r2 = (u64)(y % 256); pa[i].s256 = (u32)((r2 * r2) % 256); r2 = (u64)(y % 81); pa[i].s81 = (u32)((r2 * r2) % 81); r2 = (u64)(y % 7315); pa[i].sp = (u32)((r2 * r2) % 7315); }
    }
    free(divs);
    qsort(pa, n, sizeof(partner), cmp_partner);
    uint8_t xr[NMOD]; for (int k = 0; k < NMOD; k++) { u64 rr = x % MODS[k]; xr[k] = (uint8_t)((rr * rr) % MODS[k]); }
    u32 xs256 = (u32)(((x % 256) * (x % 256)) % 256), xs81 = (u32)(((x % 81) * (x % 81)) % 81), xsp = (u32)(((x % 7315) * (x % 7315)) % 7315);
    u256 X2 = sq128((u128)x);
    pstate S; memset(&S, 0, sizeof S); S.first_hit = 1;
    printf(",\"np\":%zu,\"np_expected\":%zu,\"pairs_total\":\"", n, np_expect);
    print_u128(stdout, (u128)n * (n ? n - 1 : 0) / 2);
    printf("\",\"hits\":[");
    edgectx E; E.x = x; E.mode = mode; E.W = W; E.budget = budget; E.xrule = xrule; memcpy(E.xr, xr, NMOD); E.xs256 = xs256; E.xs81 = xs81; E.xsp = xsp; E.X2 = X2;
    int overflow = 0;
    // ---- row ends and flat pair space (host).  end[a] = first b > a with lg[b]-lg[a] > W (binary search when lg is
    // monotone, which sorted y guarantees up to libm monotonicity; otherwise the literal linear scan of the reference).
    std::vector<u64> rowoff(n + 1, 0);
    int use_gpu = !gpu_disabled && n >= 2;
    if (use_gpu) {
        int mono = 1; for (size_t i = 1; i < n; i++) if (!(pa[i].lg >= pa[i - 1].lg)) { mono = 0; break; }
        for (size_t a = 0; a < n; a++) {
            size_t end;
            if (mode == 0) end = n;
            else if (mono) { size_t lo = a + 1, hi = n; while (lo < hi) { size_t mid = lo + (hi - lo) / 2; if (pa[mid].lg - pa[a].lg > W) hi = mid; else lo = mid + 1; } end = lo; }
            else { end = a + 1; while (end < n && !(pa[end].lg - pa[a].lg > W)) end++; }
            rowoff[a + 1] = rowoff[a] + (end - a - 1);
        }
        if (rowoff[n] < gpu_min_pairs) use_gpu = 0;
    }
    int rc = -1;   // -1 CPU loop, 1 GPU complete, 2 GPU + CPU boundary row
    struct timespec tl0; clock_gettime(CLOCK_MONOTONIC, &tl0);
    if (use_gpu) {
        std::vector<DevHit> hits; size_t as = 0, bb = 0;
        rc = gpu_edge(pa, n, rowoff, EdgeParams{x, du256{(u64)X2.lo, (u64)(X2.lo >> 64), (u64)X2.hi, (u64)(X2.hi >> 64)}, {xr[0], xr[1], xr[2], xr[3], xr[4], xr[5], xr[6], xr[7], xr[8], xr[9]}, xs256, xs81, xsp, mode, xrule ? 1 : 0},
                      budget, &S, hits, &overflow, &as, &bb);
        if (rc == 0) { fprintf(stderr, "hunt256_gpu: GPU path failed for x=%llu; using the CPU loop from now on\n", (unsigned long long)x); gpu_disabled = 1; memset(&S, 0, sizeof S); S.first_hit = 1; overflow = 0; cpu_loop(&E, pa, n, &S); rc = -1; }
        else {
            print_hits(pa, hits, &S.first_hit);
            if (rc == 2) { cpu_row(&E, pa, n, as, bb, &S); for (size_t a = as + 1; a < n && !S.truncated; a++) cpu_row(&E, pa, n, a, a + 1, &S); }
        }
    } else cpu_loop(&E, pa, n, &S);
    if (gpu_trace) { struct timespec tl1; clock_gettime(CLOCK_MONOTONIC, &tl1);
        fprintf(stderr, "trace x=%llu np=%zu window_pairs=%llu path=%s loop_seconds=%.6f\n", (unsigned long long)x, n, (unsigned long long)rowoff[n],
                rc == -1 ? "cpu" : rc == 1 ? "gpu" : "gpu+boundary", (tl1.tv_sec - tl0.tv_sec) + 1e-9 * (tl1.tv_nsec - tl0.tv_nsec)); }
    u64 examined = S.examined, window_pairs = S.window_pairs, *f = S.f, *h = S.h, *nn = S.nn, perfect = S.perfect, novel = S.novel, novel_brick = S.novel_brick, compatible = S.compatible; int truncated = S.truncated;
    clock_gettime(CLOCK_MONOTONIC, &t1);
    printf("],\"compatible_pairs\":%llu,\"novel_pairs\":%llu,\"novel_pairs_brick_chart\":%llu,\"examined\":%llu,\"policy_pairs_seen\":%llu,\"complete\":%s,\"prefilter\":[%llu,%llu,%llu,%llu],\"prim_hits\":[%llu,%llu,%llu,%llu],\"nonprim_hits\":[%llu,%llu,%llu,%llu],\"perfect\":%llu,%s\"seconds\":%.6f}\n",
           (unsigned long long)compatible, (unsigned long long)novel, (unsigned long long)novel_brick, (unsigned long long)examined, (unsigned long long)window_pairs, truncated ? "false" : "true",
           (unsigned long long)f[0], (unsigned long long)f[1], (unsigned long long)f[2], (unsigned long long)f[3],
           (unsigned long long)h[0], (unsigned long long)h[1], (unsigned long long)h[2], (unsigned long long)h[3],
           (unsigned long long)nn[0], (unsigned long long)nn[1], (unsigned long long)nn[2], (unsigned long long)nn[3],
           (unsigned long long)perfect, overflow ? "\"hit_overflow\":true," : "", (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec));
    fflush(stdout);
    free(pa);
}

/* ---------------- device isqrt self-test ----------------
   Oracle: an independent 128-step bracketing search (no floating point).  The verbatim host isqrt256 is compared
   too, except on n in [(2^64-1)^2, 2^128): there hunt256.c's isqrt128 rounds the root up to 2^64 via sqrtl and its
   (r+1)*(r+1) wraps mod 2^128, so the reference never terminates (a latent bug of the reference, unreachable in the
   hunt in practice: a 256-bit sum of squares would have to land within 2^65 below 2^128). */
static u128 isqrt256_oracle(u256 n) {
    u128 lo = 0, hi = ~(u128)0;                              // root in [lo, hi]
    while (lo < hi) { u128 mid = lo + (hi - lo) / 2; if (cmp256(sq128(mid + 1), n) <= 0) lo = mid + 1; else hi = mid; }
    return lo;
}
static int host_isqrt_hazard(u256 n) { return n.hi == 0 && n.lo >= (u128)(~0ULL) * (u128)(~0ULL); }
static int selftest_gpu_isqrt() {
    std::vector<u256> vals;
    u64 s = 88172645463325252ULL;
    for (int i = 0; i < 20000; i++) {   // same generator as hunt256 --selftest-isqrt
        s ^= s << 13; s ^= s >> 7; s ^= s << 17; u64 a = s; s ^= s << 13; s ^= s >> 7; s ^= s << 17; u64 b = s;
        u128 r = ((u128)a << 64) | b; int kind = i % 4; int shift = (int)(a % 128);
        r >>= shift;
        u256 v;
        if (kind == 0) { v.hi = r; s ^= s << 13; s ^= s >> 7; s ^= s << 17; v.lo = ((u128)s << 64) | (s * 2654435761u); }
        else { v = sq128(r); if (kind == 2) v = add256(v, u256{0, 1}); if (kind == 3 && !is_zero256(v)) v = sub256(v, u256{0, 1}); }
        vals.push_back(v);
    }
    // edge cases: tiny values, squares of 2^k-1 and 2^k for k near 64 and 128, and their neighbours, all-ones
    for (u64 t = 0; t < 70; t++) vals.push_back(u256{0, (u128)t});
    u128 ks[] = {(u128)1 << 63, ((u128)1 << 64) - 1, (u128)1 << 64, ((u128)1 << 64) + 1, (u128)1 << 96, ((u128)1 << 127) - 1, (u128)1 << 127, ~(u128)0, ~(u128)0 - 1, (u128)B_SMALL, (u128)B_ODD};
    for (u128 k : ks) { u256 v = sq128(k); vals.push_back(v); vals.push_back(add256(v, u256{0, 1})); if (!is_zero256(v)) vals.push_back(sub256(v, u256{0, 1})); vals.push_back(add256(v, u256{0, (u128)2 * k})); }
    vals.push_back(u256{~(u128)0, ~(u128)0});
    for (int i = 0; i < 4000; i++) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; u64 a = s; s ^= s << 13; s ^= s >> 7; s ^= s << 17; u64 b = s; s ^= s << 13; s ^= s >> 7; s ^= s << 17; u64 c = s; s ^= s << 13; s ^= s >> 7; s ^= s << 17; vals.push_back(u256{((u128)a << 64) | b, ((u128)c << 64) | s}); }
    int cnt = (int)vals.size();
    std::vector<du256> in(cnt); std::vector<du128> out(cnt);
    for (int i = 0; i < cnt; i++) in[i] = du256{(u64)vals[i].lo, (u64)(vals[i].lo >> 64), (u64)vals[i].hi, (u64)(vals[i].hi >> 64)};
    du256 *d_in; du128 *d_out;
    if (cudaMalloc(&d_in, sizeof(du256) * cnt) != cudaSuccess || cudaMalloc(&d_out, sizeof(du128) * cnt) != cudaSuccess) { printf("gpu_isqrt_selftest cuda_error\n"); return 1; }
    cudaMemcpy(d_in, in.data(), sizeof(du256) * cnt, cudaMemcpyHostToDevice);
    isqrt_test_kernel<<<(cnt + 255) / 256, 256>>>(d_in, d_out, cnt);
    if (cudaDeviceSynchronize() != cudaSuccess) { printf("gpu_isqrt_selftest kernel_error %s\n", cudaGetErrorString(cudaGetLastError())); return 1; }
    cudaMemcpy(out.data(), d_out, sizeof(du128) * cnt, cudaMemcpyDeviceToHost);
    int bad = 0, host_bad = 0, host_checked = 0;
    for (int i = 0; i < cnt; i++) {
        u128 want = isqrt256_oracle(vals[i]), got = ((u128)out[i].hi << 64) | out[i].lo;
        if (want != got) { if (bad < 10) { printf("mismatch: n="); print_u128(stdout, vals[i].hi); putchar(' '); print_u128(stdout, vals[i].lo); printf(" oracle="); print_u128(stdout, want); printf(" gpu="); print_u128(stdout, got); putchar('\n'); } bad++; }
        if (!host_isqrt_hazard(vals[i])) { host_checked++; if (isqrt256(vals[i]) != want) host_bad++; }
    }
    printf("gpu_isqrt_selftest values=%d gpu_mismatches=%d host_verbatim_checked=%d host_verbatim_mismatches=%d\n", cnt, bad, host_checked, host_bad);
    cudaFree(d_in); cudaFree(d_out);
    return (bad || host_bad) ? 1 : 0;
}

int main(int argc, char **argv) {
    for (int k = 0; k < NMOD; k++) { u32 m = MODS[k]; uint8_t is[65] = {0}; for (u32 a = 0; a < m; a++) is[(a * a) % m] = 1; for (u32 v = 0; v < 3 * m; v++) qr[k][v] = is[v % m]; }
    if (argc > 1 && !strcmp(argv[1], "--selftest-isqrt")) {
        // print n (as hi lo) and isqrt for random wide values, squares, and square +- 1
        u64 s = 88172645463325252ULL;
        for (int i = 0; i < 20000; i++) {
            s ^= s << 13; s ^= s >> 7; s ^= s << 17; u64 a = s; s ^= s << 13; s ^= s >> 7; s ^= s << 17; u64 b = s;
            u128 r = ((u128)a << 64) | b; int kind = i % 4; int shift = (int)(a % 128);
            r >>= shift;
            u256 v;
            if (kind == 0) { v.hi = r; s ^= s << 13; s ^= s >> 7; s ^= s << 17; v.lo = ((u128)s << 64) | (s * 2654435761u); }
            else { v = sq128(r); if (kind == 2) v = add256(v, u256{0, 1}); if (kind == 3 && !is_zero256(v)) v = sub256(v, u256{0, 1}); }
            print_u128(stdout, v.hi); putchar(' '); print_u128(stdout, v.lo); putchar(' '); print_u128(stdout, isqrt256(v)); putchar('\n');
        }
        return 0;
    }
    if (argc > 1 && !strcmp(argv[1], "--selftest-gpu-isqrt")) return selftest_gpu_isqrt();
    { const char *e = getenv("HUNT256_GPU_MIN_PAIRS"); if (e) gpu_min_pairs = strtoull(e, 0, 10); e = getenv("HUNT256_GPU_DISABLE"); if (e && *e && *e != '0') gpu_disabled = 1;
      e = getenv("HUNT256_GPU_TRACE"); if (e && *e && *e != '0') gpu_trace = 1; }
    char line[256];
    while (fgets(line, sizeof line, stdin)) {
        unsigned long long x, budget; int mode; double W;
        /* every request line gets exactly one flushed reply: the caller blocks on it (an unflushed reply deadlocked a hunt worker) */
        if (sscanf(line, "%llu %d %lf %llu", &x, &mode, &W, &budget) != 4) { printf("{\"x\":0,\"error\":\"bad_request\"}\n"); fflush(stdout); continue; }
        if (x < 1 || x >= (1ULL << 63)) { printf("{\"x\":%llu,\"error\":\"out_of_range\"}\n", x); fflush(stdout); continue; }
        run(x, mode, W, budget);
    }
    return 0;
}
