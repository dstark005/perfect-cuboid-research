// hunt256.c - exact cuboid-relaxation kernel for arbitrary edges x < 2^63.
//
// For each requested edge x: factor x (deterministic Miller-Rabin + Pollard-Brent), build the
// complete partner set P_x = { y : x^2 + y^2 square } from the divisors of N (x^2, or x^2/4 for
// even x; partners fit in u128), then examine pairs y < z under a policy and test EXACTLY with
// 256-bit integers:
//   B  y^2+z^2 square        F  x^2+y^2+z^2 square      E  x^2+z^2-y^2 square
//   I  |x^2+y^2-z^2| nonzero square (Rathbun's imaginary edge cuboid convention)
//   P  perfect cuboid: B&F, or E with z^2-y^2 square.
// Policies: mode 0 = every pair; mode 1 = primitive pairs with log2(z/y) <= W (support masks,
// two-pointer window, never enumerates excluded pairs); mode 2 = window without the primitive filter;
// mode 3 = mode 1 restricted to COMPATIBLE pairs: beyond all published bounds, passing every proven congruence
// condition, on an edge not excluded by the proven edge theorems (excluded edges are skipped before any work).
// A per-edge pair budget truncates examination (reported as complete=false).
//
// Input  (stdin): one request per line:  x mode W budget
// Output (stdout): one JSON object per request (hits list includes primitive hits only; counts cover all).
// Self-test: `hunt256 --selftest-isqrt` prints random 256-bit isqrt checks for external verification.
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

typedef unsigned __int128 u128;
typedef uint64_t u64;
typedef uint32_t u32;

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
static inline u256 mul128(u128 a, u128 b) {
    u64 a0 = (u64)a, a1 = (u64)(a >> 64), b0 = (u64)b, b1 = (u64)(b >> 64);
    u128 p00 = (u128)a0 * b0, p01 = (u128)a0 * b1, p10 = (u128)a1 * b0, p11 = (u128)a1 * b1;
    u128 mid = (p00 >> 64) + (u64)p01 + (u64)p10;
    u256 r; r.lo = (mid << 64) | (u64)p00; r.hi = p11 + (p01 >> 64) + (p10 >> 64) + (mid >> 64); return r;
}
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
    // then wrap mod 2^128 and loop forever. Clamp, and never step above 2^64-1.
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

/* ---------------- kernel ---------------- */
#define NMOD 10
static const u32 MODS[NMOD] = {64, 63, 65, 11, 17, 19, 23, 29, 31, 37};
static uint8_t qr[NMOD][3 * 65];

typedef struct { u128 y; u64 d; u64 mask; double lg; uint8_t r[NMOD]; u32 s256, s81, sp; } partner;
static int cmp_partner(const void *a, const void *b) { u128 x = ((const partner *)a)->y, y = ((const partner *)b)->y; return x < y ? -1 : x > y; }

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
    u64 *divs = malloc(sizeof(u64) * (np_expect + 2)); size_t n = 0;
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
    partner *pa = malloc(sizeof(partner) * (n + 1));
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
    u64 examined = 0, window_pairs = 0, f[4] = {0}, h[4] = {0}, nn[4] = {0}, perfect = 0, novel = 0, novel_brick = 0, compatible = 0; int truncated = 0;
    printf(",\"np\":%zu,\"np_expected\":%zu,\"pairs_total\":\"", n, np_expect);
    print_u128(stdout, (u128)n * (n ? n - 1 : 0) / 2);
    printf("\",\"hits\":[");
    int first_hit = 1;
    for (size_t a = 0; a < n && !truncated; a++) {
        const partner *A = &pa[a];
        for (size_t b = a + 1; b < n; b++) {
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
            if (mode == 4 && !is_novel) continue;   // live territory only, every congruence class: a 6-of-7 near miss need not
                                                    // satisfy the perfect-cuboid congruences, so mode 3 finds almost none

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
    clock_gettime(CLOCK_MONOTONIC, &t1);
    printf("],\"compatible_pairs\":%llu,\"novel_pairs\":%llu,\"novel_pairs_brick_chart\":%llu,\"examined\":%llu,\"policy_pairs_seen\":%llu,\"complete\":%s,\"prefilter\":[%llu,%llu,%llu,%llu],\"prim_hits\":[%llu,%llu,%llu,%llu],\"nonprim_hits\":[%llu,%llu,%llu,%llu],\"perfect\":%llu,\"seconds\":%.6f}\n",
           (unsigned long long)compatible, (unsigned long long)novel, (unsigned long long)novel_brick, (unsigned long long)examined, (unsigned long long)window_pairs, truncated ? "false" : "true",
           (unsigned long long)f[0], (unsigned long long)f[1], (unsigned long long)f[2], (unsigned long long)f[3],
           (unsigned long long)h[0], (unsigned long long)h[1], (unsigned long long)h[2], (unsigned long long)h[3],
           (unsigned long long)nn[0], (unsigned long long)nn[1], (unsigned long long)nn[2], (unsigned long long)nn[3],
           (unsigned long long)perfect, (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec));
    fflush(stdout);
    free(pa);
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
            else { v = sq128(r); if (kind == 2) v = add256(v, (u256){0, 1}); if (kind == 3 && !is_zero256(v)) v = sub256(v, (u256){0, 1}); }
            print_u128(stdout, v.hi); putchar(' '); print_u128(stdout, v.lo); putchar(' '); print_u128(stdout, isqrt256(v)); putchar('\n');
        }
        return 0;
    }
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
