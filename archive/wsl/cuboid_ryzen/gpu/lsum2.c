// lsum2.c -- SEGMENTED, multithreaded assembly of  L(E,1) = 2 sum_{n<=K} (a_n/n) e^{-2 pi n / sqrt N}
// from binary a_p tables, for conductors where 8 bytes per n would not fit in RAM
// (K ~ 4e10 for the largest fibers => 320 GB unsegmented).
//
// Inputs:  argv[1] = N (decimal string, may exceed 2^64)
//          argv[2] = K
//          argv[3] = fixups.txt   ("p a_p" lines: PARI values for p in {2,3}, bad primes, and
//                                   every prime the GPU flagged; these OVERRIDE the binary tables)
//          argv[4..] = binary apgpu outputs {u64 p, i32 ap, i32 flag}, in increasing p, covering
//                      every prime 5 <= p <= K that does not divide the discriminant.
// Method: blocks of B = 2^27 integers (1 GB per thread at 8 bytes/entry), each block sieved
// independently by the multiplicative rule a_{p^e} = a_p a_{p^{e-1}} - p a_{p^{e-2}} (good p)
// or a_p^e (bad p), then summed with Kahan compensation. Blocks are distributed over OpenMP
// threads; each keeps its own running sum. Primes > B contribute at most one multiple per
// block and are located directly. Primes are read once into RAM (12 bytes each).
// Build: gcc -O3 -fopenmp -o lsum2 lsum2.c -lm
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <omp.h>

typedef struct { uint64_t p; int32_t ap; int32_t flag; } Rec;

// E_1(x) = int_x^inf e^{-t}/t dt, x > 0.  Series for x < 1, Lentz continued fraction for x >= 1
// (Numerical Recipes expint, n=1). Double precision, relative accuracy ~1e-15.
static double expint1(double x) {
    const double EULER = 0.57721566490153286061;
    if (x <= 0) return 1e300;
    if (x < 1.0) {
        double sum = 0, term = 1; int k;
        for (k = 1; k < 200; k++) { term *= -x / k; double t = -term / k; sum += t; if (fabs(t) < fabs(sum) * 1e-17) break; }
        return -EULER - log(x) + sum;   // = -gamma - ln x + sum_{k>=1} (-1)^{k+1} x^k/(k k!)
    }
    // continued fraction (modified Lentz)
    double b = x + 1.0, c = 1e300, d = 1.0 / b, h = d;
    for (int i = 1; i < 500; i++) {
        double a = -(double)i * (double)i; b += 2.0;
        d = 1.0 / (a * d + b); c = b + a / c; double del = c * d; h *= del;
        if (fabs(del - 1.0) < 1e-16) break;
    }
    return h * exp(-x);
}

static int cmp_u64(const void* a, const void* b) { uint64_t x = *(const uint64_t*)a, y = *(const uint64_t*)b; return x < y ? -1 : x > y; }

int main(int argc, char** argv) {
    if (argc < 5) { fprintf(stderr, "usage: lsum2 N K fixups.txt table1.bin [table2.bin ...]\n"); return 1; }
    const char* Nstr = argv[1];
    int lprime = 0;
    if (strncmp(Nstr, "Lprime:", 7) == 0) { lprime = 1; Nstr += 7; }
    uint64_t K = strtoull(argv[2], 0, 10);
    // ---- load tables ----
    size_t cap = 1 << 20, cnt = 0;
    uint64_t* pr = (uint64_t*)malloc(cap * 8); int32_t* ap = (int32_t*)malloc(cap * 4);
    for (int i = 4; i < argc; i++) {
        FILE* f = fopen(argv[i], "rb"); if (!f) { fprintf(stderr, "cannot open %s\n", argv[i]); return 1; }
        Rec buf[65536]; size_t got;
        while ((got = fread(buf, sizeof(Rec), 65536, f)) > 0) {
            if (cnt + got > cap) { cap = (cnt + got) * 2; pr = (uint64_t*)realloc(pr, cap * 8); ap = (int32_t*)realloc(ap, cap * 4); }
            for (size_t j = 0; j < got; j++) { pr[cnt] = buf[j].p; ap[cnt] = buf[j].flag ? INT32_MIN : buf[j].ap; cnt++; }
        }
        fclose(f);
    }
    // ---- fixups (2, 3, bad primes, flagged) ----
    size_t nfix = 0, fcap = 1024; uint64_t* fp = (uint64_t*)malloc(fcap * 8); int32_t* fa = (int32_t*)malloc(fcap * 4);
    { FILE* f = fopen(argv[3], "r"); if (!f) { fprintf(stderr, "cannot open fixups\n"); return 1; }
      unsigned long long p; long long a;
      while (fscanf(f, "%llu %lld", &p, &a) == 2) { if (nfix == fcap) { fcap *= 2; fp = (uint64_t*)realloc(fp, fcap * 8); fa = (int32_t*)realloc(fa, fcap * 4); } fp[nfix] = p; fa[nfix] = (int32_t)a; nfix++; }
      fclose(f); }
    // merge fixups: override existing entries, append missing ones (2, 3, bad primes), then sort by p
    size_t added = 0, overridden = 0;
    for (size_t i = 0; i < nfix; i++) {
        // binary search in pr (sorted ascending by construction)
        size_t lo = 0, hi = cnt; int found = 0;
        while (lo < hi) { size_t mid = (lo + hi) / 2; if (pr[mid] < fp[i]) lo = mid + 1; else hi = mid; }
        if (lo < cnt && pr[lo] == fp[i]) { ap[lo] = fa[i]; overridden++; found = 1; }
        if (!found) { if (cnt == cap) { cap *= 2; pr = (uint64_t*)realloc(pr, cap * 8); ap = (int32_t*)realloc(ap, cap * 4); } pr[cnt] = fp[i]; ap[cnt] = fa[i]; cnt++; added++; }
    }
    // The GPU tables are sorted ascending; the `added` fixups (2, 3, and the BAD primes, which
    // psieve excludes and which can be large, e.g. 1033, 17903) sit unsorted at the end. Merge them
    // IN PLACE from the back (O(n), no second copy -- sorting the whole table as pairs made three
    // copies and got lsum2 OOM-killed on the 15 GB node, F25).
    if (added) {
        size_t base = cnt - added;
        typedef struct { uint64_t p; int32_t a; } PA; PA* tail = (PA*)malloc(added * sizeof(PA));
        for (size_t i = 0; i < added; i++) { tail[i].p = pr[base + i]; tail[i].a = ap[base + i]; }
        int cmpPA(const void* x, const void* y) { uint64_t a = ((const PA*)x)->p, b = ((const PA*)y)->p; return a < b ? -1 : a > b; }
        qsort(tail, added, sizeof(PA), cmpPA);
        long long ii = (long long)base - 1, jj = (long long)added - 1, kk = (long long)cnt - 1;
        while (jj >= 0) {
            if (ii >= 0 && pr[ii] > tail[jj].p) { pr[kk] = pr[ii]; ap[kk] = ap[ii]; ii--; }
            else { pr[kk] = tail[jj].p; ap[kk] = tail[jj].a; jj--; }
            kk--;
        }
        free(tail);
    }
    // sanity: no unresolved flags, no duplicates
    size_t unresolved = 0, dups = 0;
    for (size_t i = 0; i < cnt; i++) { if (ap[i] == INT32_MIN) unresolved++; if (i && pr[i] == pr[i-1]) dups++; }
    if (unresolved) { fprintf(stderr, "ERROR: %zu flagged primes without fixup\n", unresolved); return 2; }
    if (dups) {   // tolerate IDENTICAL duplicates (range-boundary prime emitted twice); refuse conflicting ones
        size_t w = 0, conflict = 0;
        for (size_t i = 0; i < cnt; i++) { if (i && pr[i] == pr[i-1]) { if (ap[i] != ap[w-1]) conflict++; continue; } pr[w] = pr[i]; ap[w] = ap[i]; w++; }
        if (conflict) { fprintf(stderr, "ERROR: %zu conflicting duplicate primes\n", conflict); return 2; }
        fprintf(stderr, "note: %zu identical duplicate primes removed\n", dups); cnt = w;
    }
    // bad-prime flags via N divisibility (long division on the decimal string), computed once per prime lazily below
    size_t Nlen = strlen(Nstr);
    uint8_t* bad = (uint8_t*)calloc(cnt, 1);
    #pragma omp parallel for schedule(static)
    for (size_t i = 0; i < cnt; i++) { uint64_t r = 0, p = pr[i]; for (size_t k = 0; k < Nlen; k++) r = (r * 10 + (Nstr[k] - '0')) % p; bad[i] = (r == 0); }
    long double Nld = strtold(Nstr, NULL);
    double sN = sqrt((double)Nld), c = -2.0 * M_PI / sN;
    const uint64_t B = 1ULL << 25;
    uint64_t nblocks = (K + B - 1) / B;
    int nth = omp_get_max_threads();
    double* psum = (double*)calloc(nth, sizeof(double)); double* pabs = (double*)calloc(nth, sizeof(double));
    fprintf(stderr, "primes=%zu (fixups: %zu overridden, %zu added)  K=%llu  blocks=%llu  threads=%d\n", cnt, overridden, added, (unsigned long long)K, (unsigned long long)nblocks, nth);
    #pragma omp parallel
    {
        int t = omp_get_thread_num();
        int32_t*  an  = (int32_t*) malloc(B * 4);
        uint64_t* rem = (uint64_t*)malloc(B * 8);
        double sum = 0, comp = 0, absum = 0;
        #pragma omp for schedule(dynamic, 1)
        for (uint64_t bl = 0; bl < nblocks; bl++) {
            uint64_t L = bl * B + 1, R = L + B - 1; if (R > K) R = K;
            uint64_t len = R - L + 1;
            for (uint64_t i = 0; i < len; i++) { an[i] = 1; rem[i] = L + i; }
            for (size_t i = 0; i < cnt; i++) {
                uint64_t p = pr[i]; if (p > R) break;
                uint64_t st = (L + p - 1) / p * p; if (st > R) continue;
                int64_t ape[64]; int emax = 1; uint64_t pe = p; ape[0] = 1; ape[1] = ap[i];
                while (pe <= R / p) { pe *= p; emax++; ape[emax] = bad[i] ? ape[emax-1] * ap[i] : ape[emax-1] * ap[i] - (int64_t)p * ape[emax-2]; }
                for (uint64_t n = st; n <= R; n += p) {
                    uint64_t k = n - L; uint64_t rr = rem[k]; int e = 0;
                    while (rr % p == 0) { rr /= p; e++; }
                    rem[k] = rr; an[k] = (int32_t)((int64_t)an[k] * ape[e]);
                }
            }
            for (uint64_t i = 0; i < len; i++) {
                if (rem[i] != 1) { fprintf(stderr, "ERROR: n=%llu not fully sieved (rem=%llu) -- missing prime in table\n", (unsigned long long)(L + i), (unsigned long long)rem[i]); exit(3); }
                if (!an[i]) continue;
                double n = (double)(L + i);
                double term = (double)an[i] / n * (lprime ? expint1(-c * n) : exp(c * n));
                double y = term - comp; double s2 = sum + y; comp = (s2 - sum) - y; sum = s2; absum += fabs(term);
            }
        }
        psum[t] = sum; pabs[t] = absum;
        free(an); free(rem);
    }
    double sum = 0, absum = 0; for (int t = 0; t < nth; t++) { sum += psum[t]; absum += pabs[t]; }
    double Lval = 2.0 * sum, q = exp(c), qK = exp(c * (double)K);
    double tail = 4.0 * ((double)K + 1.0) * qK / (1.0 - q);
    double rnd = 2.0 * 2.2e-16 * (double)nth * absum + 2.2e-16 * absum;   // Kahan per thread + final combine
    printf(lprime ? "L'(E,1) = %.15g\n" : "L(E,1) = %.15g\n", Lval);
    printf("terms=%llu primes=%zu q^K=%.3e\n", (unsigned long long)K, cnt, qK);
    printf("rigorous_tail_bound=%.3e  rounding_bound=%.3e  total_abs_error<=%.3e\n", tail, rnd, tail + rnd);
    return 0;
}
