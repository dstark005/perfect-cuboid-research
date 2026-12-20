/* e1kernel.c -- exact modular pre-screen for the e=1 decision procedure (Theorem D2) plus the
 * Lemma A* enumeration of A=1 label triples.  Companion of decide_e1_sharp.py, which solves every
 * survivor EXACTLY in Python.  Nothing here is a final criterion: a triple is dropped only when its
 * discriminant D = beta^2 - 4 alpha gamma is provably NOT a perfect square (D mod M is a non-square
 * residue for some modulus M), which is a necessary condition for the quadratic to have an integer
 * (indeed rational) root at all.
 *
 * usage:  e1kernel <full|large> <m_lo> <m_hi>        (odd m in [m_lo, m_hi])
 *         e1kernel <full|large> -                    (persistent: 'lo hi' lines on stdin, 'E' line ends each answer)
 * label exclusions (provable degeneracies, see decide_e1_sharp.py): case A b1<b2, b3 not in {b1,b2}; case D b1<b2.
 * output (stdout):
 *   S <A|B|D> i j k      survivor of the exhaustive screen; i,j,k index the ascending divisor list of m^2
 *                        (A: b1=Bs[i]<b2=Bs[j], b3=Bs[k] not in {b1,b2};  D: b1=Bs[i]<b2=Bs[j], b3=Bs[k]<m;
 *                         B: b1=Bs[i], b3=Bs[k]!=b1, b2=Bs[j]<m)
 *   T i j k              A=1 triple: a1=Bs[i], a2=Bs[j] (1<a1<=a2), a3=Bs[k] with a1^2+a2^2-a3^2 = 1
 *   M m tau nA nB nD nS nT   per-m summary (quadratics screened per case, survivors, A=1 triples)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef uint64_t u64; typedef uint32_t u32; typedef unsigned __int128 u128;

#define NST 5
/* stage moduli: products of distinct odd primes 3..17, 29..41, 43..59, 61..73, 79..97 */
static const u32 MODS[NST] = {255255u, 1363783u, 6321299u, 21185801u, 56606581u};
static uint8_t *tab[NST];
static void build_tabs(void) {
    for (int s = 0; s < NST; s++) {
        u32 M = MODS[s]; tab[s] = calloc(M / 8 + 1, 1);
        for (u64 x = 0; x < M; x++) { u64 r = x * x % M; tab[s][r >> 3] |= (uint8_t)(1u << (r & 7)); }
    }
}
static inline int issq(int s, u32 r) { return (tab[s][r >> 3] >> (r & 7)) & 1; }

/* primes for trial division */
static u32 *primes; static int nprimes;
static void sieve(u32 N) {
    uint8_t *c = calloc(N + 1, 1); primes = malloc(sizeof(u32) * (N / 2 + 2)); nprimes = 0;
    for (u32 i = 2; i <= N; i++) { if (c[i]) continue; primes[nprimes++] = i; for (u64 j = (u64)i * i; j <= N; j += i) c[j] = 1; }
    free(c);
}

static int cmpu64(const void *a, const void *b) { u64 x = *(const u64 *)a, y = *(const u64 *)b; return x < y ? -1 : x > y; }

static u64 isqrt128(u128 t) {
    u64 r = (u64)sqrtl((long double)t);
    while ((u128)r * r > t) r--;
    while ((u128)(r + 1) * (r + 1) <= t) r++;
    return r;
}
/* ---- record emission: CLI prints, library appends to an internal growable int32 buffer ---- */
typedef struct { unsigned long long m; int tau, nsmall; unsigned long long nA, nB, nD, nS, nT; } mstat_t;
static int lib_mode = 0;
static int32_t *obuf = 0; static size_t ocap = 0, olen = 0;
static inline void emit(int c, int i, int j, int k) {           /* c: 0=A 1=B 2=D 3=T(A=1 triple) */
    if (lib_mode) {
        if (olen + 4 > ocap) { ocap = ocap ? 2 * ocap : (1u << 20); obuf = realloc(obuf, ocap * sizeof(int32_t)); }
        obuf[olen++] = c; obuf[olen++] = i; obuf[olen++] = j; obuf[olen++] = k;
    } else if (c == 3) printf("T %d %d %d\n", i, j, k);
    else printf("S %c %d %d %d\n", "ABD"[c], i, j, k);
}
static int find(const u64 *Bs, int n, u64 v) {           /* binary search, returns index or -1 */
    int lo = 0, hi = n - 1;
    while (lo <= hi) { int mid = (lo + hi) / 2; if (Bs[mid] == v) return mid; if (Bs[mid] < v) lo = mid + 1; else hi = mid - 1; }
    return -1;
}

static u32 pf[32]; static int ef[32];
static u64 *Bs; static u32 *A2[NST], *B2[NST], *U4[NST], *U4sq[NST], *BD[NST];
static int inited = 0;
int e1_init(int full) {
    if (inited) return 0;
    sieve(100000);
    if (full) build_tabs();
    Bs = malloc(sizeof(u64) * 70000);
    for (int s = 0; s < NST; s++) { A2[s] = malloc(4 * 70000); B2[s] = malloc(4 * 70000); U4[s] = malloc(4 * 70000); U4sq[s] = malloc(4 * 70000); BD[s] = malloc(4 * 70000); }
    inited = 1; return 0;
}
/* process one odd m; records via emit(); statistics into *st */
static void do_m(u64 m, int full, mstat_t *st) {
    {
        /* factor m */
        int npf = 0; u64 r = m;
        for (int i = 0; i < nprimes && (u64)primes[i] * primes[i] <= r; i++) {
            if (r % primes[i] == 0) { pf[npf] = primes[i]; ef[npf] = 0; while (r % primes[i] == 0) { r /= primes[i]; ef[npf]++; } npf++; }
        }
        if (r > 1) { pf[npf] = (u32)r; ef[npf] = 1; npf++; }
        /* divisors of m^2 */
        int tau = 1; Bs[0] = 1;
        for (int i = 0; i < npf; i++) {
            int cur = tau; u64 pp = 1;
            for (int e = 1; e <= 2 * ef[i]; e++) { pp *= pf[i]; for (int t = 0; t < cur; t++) Bs[tau++] = Bs[t] * pp; }
        }
        qsort(Bs, tau, sizeof(u64), cmpu64);
        u64 m2 = m * m;
        int nsmall = 0; while (nsmall < tau && Bs[nsmall] < m) nsmall++;   /* Bs[0..nsmall) are the b < m */
        u64 nA = 0, nB = 0, nD = 0, nS = 0, nT = 0;

        if (full) {
            for (int s = 0; s < NST; s++) {
                u64 M = MODS[s];
                for (int i = 0; i < tau; i++) {
                    u64 b = Bs[i] % M, a = (m2 / Bs[i]) % M;
                    A2[s][i] = (u32)(a * a % M); B2[s][i] = (u32)(b * b % M);
                    if (i < nsmall) {
                        u64 d = ((m2 / Bs[i]) - Bs[i]) % M;            /* a-b = 2u, so (a-b)^2 = 4u^2 */
                        u64 u4 = d * d % M; U4[s][i] = (u32)u4; U4sq[s][i] = (u32)(u4 * u4 % M);
                        u64 bt = (4 * (m2 % M) + u4) % M;               /* -beta for case D: 4m^2+4w^2 */
                        BD[s][i] = (u32)(bt * bt % M);
                    }
                }
            }
            u64 betaA2[NST], MM[NST];
            for (int s = 0; s < NST; s++) { u64 M = MODS[s]; u64 t = (2 * (m2 % M)) % M; betaA2[s] = t * t % M; MM[s] = M; }

            /* ---- case A: b1<=b2 all, b3 all.  alpha=a1^2+a2^2-a3^2, beta=-2m^2, gamma=b1^2+b2^2-b3^2 ---- */
            for (int i = 0; i < tau; i++) for (int j = i + 1; j < tau; j++) {      /* y != z */
                u64 M = MM[0]; u64 sa = A2[0][i] + A2[0][j] + M, sb = B2[0][i] + B2[0][j] + M;   /* + M so subtraction stays >= 0 */
                const u32 *a2k = A2[0], *b2k = B2[0]; u64 bA2 = betaA2[0];
                nA += tau - 2;
                for (int k = 0; k < tau; k++) {
                    if (k == i || k == j) continue;                                      /* c != y, c != z */
                    u64 al = (sa - a2k[k]) % M, ga = (sb - b2k[k]) % M;
                    u64 D = (bA2 + M - (4 * al * ga) % M) % M;
                    if (!issq(0, (u32)D)) continue;
                    int ok = 1;
                    for (int s = 1; s < NST && ok; s++) {
                        u64 Ms = MM[s];
                        u64 al2 = (A2[s][i] + A2[s][j] + Ms - A2[s][k]) % Ms, ga2 = (B2[s][i] + B2[s][j] + Ms - B2[s][k]) % Ms;
                        u64 D2 = (betaA2[s] + Ms - (4 * al2 * ga2) % Ms) % Ms;
                        ok = issq(s, (u32)D2);
                    }
                    if (ok) { emit(0, i, j, k); nS++; }
                }
            }
            /* ---- case D: b1<=b2 all, b3<m.  alpha=a1^2+a2^2, beta=-(4m^2+4w^2), gamma=b1^2+b2^2 ---- */
            for (int i = 0; i < tau; i++) for (int j = i + 1; j < tau; j++) {      /* y != z */
                u64 M = MM[0]; u64 al = (A2[0][i] + A2[0][j]) % M, ga = (B2[0][i] + B2[0][j]) % M;
                u64 P = (4 * al * ga) % M; const u32 *bd = BD[0];
                nD += nsmall;
                for (int k = 0; k < nsmall; k++) {
                    u64 D = (bd[k] + M - P) % M;
                    if (!issq(0, (u32)D)) continue;
                    int ok = 1;
                    for (int s = 1; s < NST && ok; s++) {
                        u64 Ms = MM[s]; u64 al2 = (A2[s][i] + A2[s][j]) % Ms, ga2 = (B2[s][i] + B2[s][j]) % Ms;
                        u64 D2 = (BD[s][k] + Ms - (4 * al2 * ga2) % Ms) % Ms;
                        ok = issq(s, (u32)D2);
                    }
                    if (ok) { emit(2, i, j, k); nS++; }
                }
            }
            /* ---- case B: b1 all, b3!=b1 all, b2<m.  alpha=a1^2-a3^2, beta=4u^2, gamma=b1^2-b3^2 ---- */
            for (int i = 0; i < tau; i++) for (int k = 0; k < tau; k++) {
                if (k == i) continue;
                u64 M = MM[0]; u64 al = (A2[0][i] + M - A2[0][k]) % M, ga = (B2[0][i] + M - B2[0][k]) % M;
                u64 P = (4 * al * ga) % M; const u32 *usq = U4sq[0];
                nB += nsmall;
                for (int j = 0; j < nsmall; j++) {
                    u64 D = (usq[j] + M - P) % M;
                    if (!issq(0, (u32)D)) continue;
                    int ok = 1;
                    for (int s = 1; s < NST && ok; s++) {
                        u64 Ms = MM[s]; u64 al2 = (A2[s][i] + Ms - A2[s][k]) % Ms, ga2 = (B2[s][i] + Ms - B2[s][k]) % Ms;
                        u64 D2 = (U4sq[s][j] + Ms - (4 * al2 * ga2) % Ms) % Ms;
                        ok = issq(s, (u32)D2);
                    }
                    if (ok) { emit(1, i, j, k); nS++; }
                }
            }
        }
        /* ---- Lemma A* enumeration: a1<=a2, a3^2 = a1^2+a2^2-1, all a_i | m^2 (a-values are the same list Bs) ---- */
        for (int i = 1; i < tau; i++) {                  /* a1 = 1 (i = 0) forces a3 = a2, i.e. c = z: excluded */
            u128 a1 = Bs[i], a1sq = a1 * a1;
            for (int j = i; j < tau; j++) {
                u128 t = a1sq + (u128)Bs[j] * Bs[j] - 1;
                u64 rr = isqrt128(t);
                if ((u128)rr * rr != t) continue;
                int k = find(Bs, tau, rr);
                if (k >= 0) { emit(3, i, j, k); nT++; }
            }
        }
        st->m = m; st->tau = tau; st->nsmall = nsmall; st->nA = nA; st->nB = nB; st->nD = nD; st->nS = nS; st->nT = nT;
    }
}
/* library entry: returns number of int32 records (4 ints each: case,i,j,k) in *out for this m */
long long e1_run(unsigned long long m, int full, mstat_t *st, int32_t **out) {
    lib_mode = 1; olen = 0;
    e1_init(full);
    do_m(m, full, st);
    *out = obuf; return (long long)(olen / 4);
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: e1kernel <full|large> m_lo m_hi  |  e1kernel <full|large> -   (ranges on stdin)\n"); return 2; }
    int full = strcmp(argv[1], "full") == 0;
    int stdin_mode = strcmp(argv[2], "-") == 0;
    u64 mlo = 0, mhi = 0;
    if (!stdin_mode) { mlo = strtoull(argv[2], 0, 10); mhi = strtoull(argv[3], 0, 10); }
    e1_init(full);
    static char obuf_[1 << 20]; setvbuf(stdout, obuf_, _IOFBF, sizeof obuf_);
    for (;;) {
        if (stdin_mode) { unsigned long long a, b; if (scanf("%llu %llu", &a, &b) != 2) break; mlo = a; mhi = b; }
        if (mlo % 2 == 0) mlo++;
        for (u64 m = mlo; m <= mhi; m += 2) {
            mstat_t st; do_m(m, full, &st);
            printf("M %llu %d %llu %llu %llu %llu %llu\n", (unsigned long long)m, st.tau, (unsigned long long)st.nA, (unsigned long long)st.nB,
                   (unsigned long long)st.nD, (unsigned long long)st.nS, (unsigned long long)st.nT);
        }
        printf("E\n"); fflush(stdout);
        if (!stdin_mode) break;
    }
    return 0;
}
