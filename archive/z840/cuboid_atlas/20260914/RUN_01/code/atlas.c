// atlas.c - exact constraint atlas of cuboid relaxations over partner pairs.
//
// For every integer edge x in [XLO, XHI) enumerate the complete partner set
//   P_x = { y > 0 : x^2 + y^2 is a square }
// from the divisors of x^2, then test every unordered pair y < z in P_x:
//   T1  y^2 + z^2        square  -> Euler brick (body cuboid)   edges (x,y,z)
//   T2  x^2 + y^2 + z^2  square  -> face cuboid, apex x          edges (x,y,z)
//   T3  x^2 + z^2 - y^2  square  -> edge cuboid, edges (x,y,sqrt(z^2-y^2))
//   T4  |x^2 + y^2 - z^2| nonzero square -> imaginary edge cuboid, edges (x,z,sqrt(y^2-z^2)), edge^2<0
//       (Rathbun's convention: the face diagonal to the imaginary edge may itself be imaginary)
// T1&T2, or T3 with z^2-y^2 square, is a perfect cuboid (alert + stop).
// Only primitive objects (gcd(x,y,z)=1) are emitted; every pair is counted.
// Exact: y,z < 2^63 for x < 2^32 and all tested values are < 2^127 in u128.
//
// Output (all under PREFIX):
//   PREFIX.hits.csv   type,x,y,z,dy,dz        (every primitive hit; type B,F,E,I or P)
//   PREFIX.neg.csv    x,y,z,dy,dz,g1,g2,g3,g4,neg4,u,k1,k2,k3,k4 (g4 = gap of |x^2+y^2-z^2|, neg4=1 if negative)
//                     u=1: seeded uniform pair sample, rate 2^-SHIFT
//                     kk=1: seeded hard sample (passes Tk residue prefilter, not square), rate 2^-HSHIFT
//                     gk = exact integer gap V - floor(sqrt V)^2 (all three always given)
//   PREFIX.xsum.csv   x,np,f1..f4,h1..h4,n1..n4,sampled  (per-x population: np=|P_x|,
//                     fk = pairs passing the residue prefilter of Tk, hk = primitive hits,
//                     nk = non-primitive hits). Rows: every x with a primitive hit, plus a
//                     seeded 2^-XSHIFT sample of x with np>=2 (sampled=1 marks the sample).
//   PREFIX.hist.csv   exact per-task histogram over all x: np, x_count, pairs, f1..f4, h1..h4
//   PREFIX.done.json  counters; written last (atomic rename) => COMPLETE
//   PREFIX.ALERT      only if a perfect cuboid is found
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

#define NMOD 10
static const u32 MODS[NMOD] = {64, 63, 65, 11, 17, 19, 23, 29, 31, 37};
static uint8_t qr[NMOD][3 * 65];   // qr[k][v] for v < 3*m: v mod m is a square mod m

static u64 isqrt128(u128 n) {
    if (n == 0) return 0;
    long double s = sqrtl((long double)n);
    u64 r = (u64)s;
    while ((u128)r * r > n) r--;
    while ((u128)(r + 1) * (r + 1) <= n) r++;
    return r;
}

static u64 gcd64(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }

static u64 splitmix(u64 *s) {
    u64 z = (*s += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

static void print_u128(FILE *f, u128 v) {
    char buf[48]; int i = 47; buf[i] = 0;
    if (v == 0) { fputc('0', f); return; }
    while (v) { buf[--i] = '0' + (int)(v % 10); v /= 10; }
    fputs(buf + i, f);
}

typedef struct { u64 y, d; uint8_t r[NMOD]; } partner;

static int cmp_partner(const void *a, const void *b) {
    u64 x = ((const partner *)a)->y, y = ((const partner *)b)->y;
    return x < y ? -1 : x > y;
}

// global counters
static u128 C_pairs, C_f[4], C_h[4], C_n[4], C_np_total, C_neg, C_hard;
static u64 C_x, C_alerts;

int main(int argc, char **argv) {
    if (argc != 8) {
        fprintf(stderr, "usage: atlas XLO XHI PREFIX SAMPLE_SHIFT SEED HARD_SHIFT X_SHIFT\n");
        return 2;
    }
    u64 XLO = strtoull(argv[1], 0, 10), XHI = strtoull(argv[2], 0, 10);
    const char *P = argv[3];
    int SHIFT = atoi(argv[4]);
    u64 SEED = strtoull(argv[5], 0, 10);
    int HSHIFT = atoi(argv[6]), XSHIFT = atoi(argv[7]);
    if (XLO < 1 || XHI <= XLO || XHI > (1ULL << 32) || SHIFT < 0 || SHIFT > 62 || HSHIFT < 0 || HSHIFT > 62 || XSHIFT < 0 || XSHIFT > 62) {
        fprintf(stderr, "bad range/shift\n");
        return 2;
    }
    for (int k = 0; k < NMOD; k++) {
        u32 m = MODS[k];
        uint8_t is[65] = {0};
        for (u32 a = 0; a < m; a++) is[(a * a) % m] = 1;
        for (u32 v = 0; v < 3 * m; v++) qr[k][v] = is[v % m];
    }
    char fn[4096];
    snprintf(fn, sizeof fn, "%s.hits.csv", P); FILE *fh = fopen(fn, "wx");
    snprintf(fn, sizeof fn, "%s.neg.csv", P);  FILE *fn_ = fopen(fn, "wx");
    snprintf(fn, sizeof fn, "%s.xsum.csv", P); FILE *fx = fopen(fn, "wx");
    if (!fh || !fn_ || !fx) { perror("open outputs (must not exist)"); return 3; }
    fputs("type,x,y,z,dy,dz\n", fh);
    fputs("x,y,z,dy,dz,g1,g2,g3,g4,neg4,u,k1,k2,k3,k4\n", fn_);
    fputs("x,np,f1,f2,f3,f4,h1,h2,h3,h4,n1,n2,n3,n4,sampled\n", fx);
    // exact histogram keyed by np (partner count), capped index
    enum { HMAX = 1 << 16 };
    u128 *H_x = calloc(HMAX, sizeof(u128)), *H_pairs = calloc(HMAX, sizeof(u128));
    u128 (*H_f)[4] = calloc(HMAX, sizeof *H_f), (*H_h)[4] = calloc(HMAX, sizeof *H_h);
    time_t t0 = time(0);

    // primes up to sqrt(XHI)
    u32 lim = (u32)sqrt((double)XHI) + 2;
    uint8_t *comp = calloc(lim + 1, 1);
    u32 *primes = malloc(sizeof(u32) * (lim / 2 + 10)); u32 npr = 0;
    for (u32 i = 2; i <= lim; i++) if (!comp[i]) { primes[npr++] = i; for (u64 j = (u64)i * i; j <= lim; j += i) comp[j] = 1; }

    enum { SEG = 65536, MAXF = 12 };
    static u64 rem[SEG];
    static u32 fp[SEG][MAXF];
    static uint8_t fe[SEG][MAXF], nf[SEG];
    size_t cap = 1 << 16;
    partner *pa = malloc(cap * sizeof(partner));
    u64 *divs = malloc(cap * 2 * sizeof(u64));
    size_t dcap = cap * 2;

    for (u64 lo = XLO; lo < XHI; lo += SEG) {
        u64 hi = lo + SEG < XHI ? lo + SEG : XHI;
        u64 L = hi - lo;
        for (u64 i = 0; i < L; i++) { rem[i] = lo + i; nf[i] = 0; }
        for (u32 k = 0; k < npr; k++) {
            u64 p = primes[k];
            if (p * p >= hi) break;
            u64 st = (lo + p - 1) / p * p;
            for (u64 v = st; v < hi; v += p) {
                u64 i = v - lo; uint8_t e = 0;
                while (rem[i] % p == 0) { rem[i] /= p; e++; }
                fp[i][nf[i]] = (u32)p; fe[i][nf[i]] = e; nf[i]++;
            }
        }
        for (u64 i = 0; i < L; i++) if (rem[i] > 1) { fp[i][nf[i]] = (u32)rem[i]; fe[i][nf[i]] = 1; nf[i]++; }

        for (u64 i = 0; i < L; i++) {
            u64 x = lo + i;
            C_x++;
            // N = x^2 (odd x) or x^2/4 (even x); partners y = (N/d - d)/2 or N/d - d, d < B
            int odd = x & 1;
            u64 N = odd ? x * x : (x / 2) * (x / 2) * 1;   // (x/2)^2 = x^2/4
            u64 B = odd ? x : x / 2;
            // exponents of N
            u32 np_ = nf[i]; u32 pr[MAXF]; uint8_t ex[MAXF];
            size_t ndiv = 1;
            for (u32 k = 0; k < np_; k++) {
                pr[k] = fp[i][k]; ex[k] = 2 * fe[i][k];
                if (!odd && pr[k] == 2) ex[k] -= 2;
                ndiv *= (size_t)ex[k] + 1;
            }
            if (ndiv > dcap) { dcap = ndiv * 2; divs = realloc(divs, dcap * sizeof(u64)); }
            size_t cnt = 1; divs[0] = 1;
            for (u32 k = 0; k < np_; k++) {
                size_t base = cnt; u64 pk = 1;
                for (uint8_t e = 1; e <= ex[k]; e++) {
                    pk *= pr[k];
                    for (size_t t = 0; t < base; t++) divs[cnt++] = divs[t] * pk;
                }
            }
            size_t n = 0;
            if (cnt > cap) { cap = cnt; pa = realloc(pa, cap * sizeof(partner)); }
            u64 xx = x;
            for (size_t t = 0; t < cnt; t++) {
                u64 d = divs[t];
                if (d >= B) continue;
                u64 y = odd ? (N / d - d) / 2 : (N / d - d);
                pa[n].y = y; pa[n].d = d;
                for (int k = 0; k < NMOD; k++) { u64 r = y % MODS[k]; pa[n].r[k] = (uint8_t)((r * r) % MODS[k]); }
                n++;
            }
            qsort(pa, n, sizeof(partner), cmp_partner);
            uint8_t xr[NMOD];
            for (int k = 0; k < NMOD; k++) { u64 r = xx % MODS[k]; xr[k] = (uint8_t)((r * r) % MODS[k]); }
            u128 X2 = (u128)xx * xx;
            u64 f[4] = {0, 0, 0, 0}, h[4] = {0, 0, 0, 0}, nn[4] = {0, 0, 0, 0};
            u64 pairs = (u64)n * (n ? n - 1 : 0) / 2;
            C_pairs += pairs; C_np_total += n;

            u64 rng = SEED ^ (xx * 0xD1B54A32D192ED03ULL);

            u64 rngh = (SEED * 0x9E3779B97F4A7C15ULL) ^ (xx * 0xA24BAED4963EE407ULL) ^ 0x5851F42D4C957F2DULL;
            u64 hmask = HSHIFT ? ((1ULL << HSHIFT) - 1) : 0;
            // Each pair is sampled independently with probability p = 2^-SHIFT: the number
            // of skipped pairs before the next sample is Geometric(p), drawn in O(1) by
            // inversion from one seeded 64-bit hash (u in (0,1], gap = floor(log u / log(1-p))).
            u64 next = 0, pidx = 0;
            #define NEXT_SAMPLE(base) do { \
                u64 g_ = 0; \
                if (SHIFT) { \
                    double u_ = ((double)(splitmix(&rng) >> 11) + 1.0) * 0x1.0p-53; \
                    double gd_ = floor(log(u_) / log1p(-ldexp(1.0, -SHIFT))); \
                    g_ = gd_ >= 1.8e19 ? UINT64_MAX / 2 : (u64)gd_; \
                } \
                next = (base) + 1 + g_; \
            } while (0)
            NEXT_SAMPLE(UINT64_MAX);

            for (size_t a = 0; a < n; a++) {
                const partner *A = &pa[a];
                for (size_t b = a + 1; b < n; b++, pidx++) {
                    const partner *Bp = &pa[b];
                    int p1 = 1, p2 = 1, p3 = 1, p4 = 1, p4n = 1;
                    for (int k = 0; k < NMOD && (p1 | p2 | p3 | p4 | p4n); k++) {
                        u32 m = MODS[k];
                        u32 s12 = (u32)A->r[k] + Bp->r[k];
                        if (p1 && !qr[k][s12]) p1 = 0;
                        if (p2 && !qr[k][s12 + xr[k]]) p2 = 0;
                        if (p3 && !qr[k][(u32)Bp->r[k] + xr[k] + m - A->r[k]]) p3 = 0;
                        if (p4 && !qr[k][(u32)A->r[k] + xr[k] + m - Bp->r[k]]) p4 = 0;
                        if (p4n && !qr[k][(u32)Bp->r[k] + 2 * m - A->r[k] - xr[k]]) p4n = 0;
                    }
                    int sampled = (pidx == next);
                    if (!(p1 | p2 | p3 | p4 | p4n) && !sampled) continue;
                    int hard[4] = {0, 0, 0, 0}, anyhard = 0;
                    u64 y = A->y, z = Bp->y;   // y < z
                    u128 Y2 = (u128)y * y, Z2 = (u128)z * z;
                    u128 V1 = Y2 + Z2, V2 = X2 + Y2 + Z2, V3 = X2 + Z2 - Y2;
                    int neg4 = (X2 + Y2 < Z2);
                    u128 V4 = neg4 ? Z2 - X2 - Y2 : X2 + Y2 - Z2;   // |x^2+y^2-z^2|
                    if (neg4) p4 = p4n;
                    if (!(p1 | p2 | p3 | p4) && !sampled) continue;
                    f[0] += p1; f[1] += p2; f[2] += p3; f[3] += p4;
                    int s1 = 0, s2 = 0, s3 = 0, s4 = 0;
                    u64 r1 = 0, r2 = 0, r3 = 0, r4 = 0;
                    if (p1 || sampled) { r1 = isqrt128(V1); s1 = ((u128)r1 * r1 == V1); }
                    if (p2 || sampled) { r2 = isqrt128(V2); s2 = ((u128)r2 * r2 == V2); }
                    if (p3 || sampled) { r3 = isqrt128(V3); s3 = ((u128)r3 * r3 == V3); }
                    if (p4 || sampled) { r4 = isqrt128(V4); s4 = ((u128)r4 * r4 == V4) && V4 > 0; }
                    {
                        int pp[4] = {p1, p2, p3, p4}, sq_[4] = {s1, s2, s3, s4};
                        for (int k = 0; k < 4; k++)
                            if (pp[k] && !sq_[k] && ((splitmix(&rngh) & hmask) == 0)) { hard[k] = 1; anyhard = 1; }
                    }
                    if (sampled || anyhard) {
                        if (!(p1 || sampled)) { r1 = isqrt128(V1); }
                        if (!(p2 || sampled)) { r2 = isqrt128(V2); }
                        if (!(p3 || sampled)) { r3 = isqrt128(V3); }
                        if (!(p4 || sampled)) { r4 = isqrt128(V4); }
                        fprintf(fn_, "%llu,%llu,%llu,%llu,%llu,", (unsigned long long)xx, (unsigned long long)y,
                                (unsigned long long)z, (unsigned long long)A->d, (unsigned long long)Bp->d);
                        print_u128(fn_, V1 - (u128)r1 * r1); fputc(',', fn_);
                        print_u128(fn_, V2 - (u128)r2 * r2); fputc(',', fn_);
                        print_u128(fn_, V3 - (u128)r3 * r3); fputc(',', fn_);
                        print_u128(fn_, V4 - (u128)r4 * r4);
                        fprintf(fn_, ",%d,%d,%d,%d,%d,%d\n", neg4, sampled, hard[0], hard[1], hard[2], hard[3]);
                        if (sampled) { C_neg++; NEXT_SAMPLE(pidx); }
                        if (anyhard) C_hard++;
                    }
                    if (s1 | s2 | s3 | s4) {
                        u64 g = gcd64(gcd64(xx, y), z);
                        int prim = (g == 1);
                        int perfect = (s1 && s2);
                        if (s3) {
                            u128 T = Z2 - Y2; u64 rt = isqrt128(T);
                            if ((u128)rt * rt == T) perfect = 1;
                        }
                        if (perfect) {
                            C_alerts++;
                            char an[4096]; snprintf(an, sizeof an, "%s.ALERT", P);
                            FILE *fa = fopen(an, "a");
                            if (fa) { fprintf(fa, "PERFECT_CANDIDATE x=%llu y=%llu z=%llu s1=%d s2=%d s3=%d\n",
                                              (unsigned long long)xx, (unsigned long long)y, (unsigned long long)z, s1, s2, s3); fclose(fa); }
                            fprintf(fh, "P,%llu,%llu,%llu,%llu,%llu\n", (unsigned long long)xx, (unsigned long long)y,
                                    (unsigned long long)z, (unsigned long long)A->d, (unsigned long long)Bp->d);
                        }
                        const char T[4] = {'B', 'F', 'E', 'I'};
                        int ss[4] = {s1, s2, s3, s4};
                        for (int k = 0; k < 4; k++) if (ss[k]) {
                            if (prim) {
                                h[k]++;
                                fprintf(fh, "%c,%llu,%llu,%llu,%llu,%llu\n", T[k], (unsigned long long)xx, (unsigned long long)y,
                                        (unsigned long long)z, (unsigned long long)A->d, (unsigned long long)Bp->d);
                            } else nn[k]++;
                        }
                    }
                }
            }
            {
                u64 xs = SEED ^ 0x632BE59BD9B4E019ULL ^ (xx * 0x9E3779B97F4A7C15ULL);
                int xsampled = XSHIFT == 0 || ((splitmix(&xs) & ((1ULL << XSHIFT) - 1)) == 0);
                if (n >= 2 && (xsampled || h[0] || h[1] || h[2] || h[3])) {
                    fprintf(fx, "%llu,%zu", (unsigned long long)xx, n);
                    for (int k = 0; k < 4; k++) fprintf(fx, ",%llu", (unsigned long long)f[k]);
                    for (int k = 0; k < 4; k++) fprintf(fx, ",%llu", (unsigned long long)h[k]);
                    for (int k = 0; k < 4; k++) fprintf(fx, ",%llu", (unsigned long long)nn[k]);
                    fprintf(fx, ",%d\n", xsampled);
                }
                size_t hi_ = n < HMAX ? n : HMAX - 1;
                H_x[hi_]++; H_pairs[hi_] += pairs;
                for (int k = 0; k < 4; k++) { H_f[hi_][k] += f[k]; H_h[hi_][k] += h[k]; }
            }
            for (int k = 0; k < 4; k++) { C_f[k] += f[k]; C_h[k] += h[k]; C_n[k] += nn[k]; }
        }
    }
    snprintf(fn, sizeof fn, "%s.hist.csv", P); FILE *fq = fopen(fn, "wx");
    if (!fq) { perror("hist"); return 4; }
    fputs("np,x_count,pairs,f1,f2,f3,f4,h1,h2,h3,h4\n", fq);
    for (size_t b = 0; b < HMAX; b++) if (H_x[b]) {
        fprintf(fq, "%zu,", b); print_u128(fq, H_x[b]); fputc(',', fq); print_u128(fq, H_pairs[b]);
        for (int k = 0; k < 4; k++) { fputc(',', fq); print_u128(fq, H_f[b][k]); }
        for (int k = 0; k < 4; k++) { fputc(',', fq); print_u128(fq, H_h[b][k]); }
        fputc('\n', fq);
    }
    if (fclose(fq) || fclose(fh) || fclose(fn_) || fclose(fx)) { perror("close"); return 4; }
    char tmp[4096], fin[4096];
    snprintf(tmp, sizeof tmp, "%s.done.json.tmp", P);
    snprintf(fin, sizeof fin, "%s.done.json", P);
    FILE *fd = fopen(tmp, "wx");
    if (!fd) { perror("done"); return 5; }
    fprintf(fd, "{\"status\":\"COMPLETE\",\"xlo\":%llu,\"xhi\":%llu,\"sample_shift\":%d,\"hard_shift\":%d,\"x_shift\":%d,\"seed\":%llu,\"x_count\":%llu,\"pairs\":\"",
            (unsigned long long)XLO, (unsigned long long)XHI, SHIFT, HSHIFT, XSHIFT, (unsigned long long)SEED, (unsigned long long)C_x);
    print_u128(fd, C_pairs); fputs("\",\"partners\":\"", fd); print_u128(fd, C_np_total);
    fputs("\",\"prefilter_pass\":[", fd);
    for (int k = 0; k < 4; k++) { fputs(k ? ",\"" : "\"", fd); print_u128(fd, C_f[k]); fputc('"', fd); }
    fputs("],\"primitive_hits_BFEI\":[", fd);
    for (int k = 0; k < 4; k++) { fputs(k ? ",\"" : "\"", fd); print_u128(fd, C_h[k]); fputc('"', fd); }
    fputs("],\"nonprimitive_hits_BFEI\":[", fd);
    for (int k = 0; k < 4; k++) { fputs(k ? ",\"" : "\"", fd); print_u128(fd, C_n[k]); fputc('"', fd); }
    fputs("]", fd);
    fputs(",\"negative_samples\":\"", fd); print_u128(fd, C_neg);
    fputs("\",\"hard_negative_rows\":\"", fd); print_u128(fd, C_hard);
    fprintf(fd, "\",\"perfect_alerts\":%llu,\"elapsed_seconds\":%ld}\n", (unsigned long long)C_alerts, (long)(time(0) - t0));
    fflush(fd);
    if (fclose(fd) || rename(tmp, fin)) { perror("finalize"); return 6; }
    return C_alerts ? 7 : 0;
}
