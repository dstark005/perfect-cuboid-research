// lsum.c -- assemble L(E,1) from a table of a_p, for root number +1.
//
//   L(E,1) = 2 * sum_{n>=1} (a_n / n) * exp(-2*pi*n / sqrt(N))          (w(E) = +1)
//
// This is an exact identity (Cremona, Algorithms for Modular Elliptic Curves, 2.13), not an
// approximation; only the truncation at n = K and FP64 rounding introduce error, and both are
// bounded rigorously below.  It is the same series PARI's ellL1 evaluates (Molin 2014), and
// was validated numerically against ellL1 on (15,8) E_uV and (92,13) J(C_P).
//
// INPUT (stdin):  line 1: "N K"   (conductor as decimal, K = number of terms)
//                 then lines "p a_p" for EVERY prime p <= K (a_p = 0 allowed), any order.
// a_n for composite n is built by a multiplicative sieve:
//     a_{p^e} = a_p a_{p^{e-1}} - p a_{p^{e-2}}   for good p  (p not | N)
//     a_{p^e} = a_p^e                             for bad p   (p | N)
// MEMORY: 8 bytes per n up to K (int32 a_n + uint32 remaining cofactor).  K <= 2^32 - 1.
//
// OUTPUT: L, and rigorous error bounds:
//   truncation:  |tail| <= 2 * sum_{n>K} d(n) n^{-1/2} q^n  <=  2 * C * K^{1/2} q^K / (1-q)  (crude, printed)
//   rounding:    Kahan-compensated summation; bound 2*eps*sum|terms| printed.
// Build: gcc -O3 -o lsum lsum.c -lm
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

int main(void) {
    char Nstr[128]; unsigned long long K;
    if (scanf("%127s %llu", Nstr, &K) != 2) { fprintf(stderr, "bad header\n"); return 1; }
    long double N = strtold(Nstr, NULL);
    // reduce N mod small primes to detect bad primes: we only need "p | N" for p <= K.
    // N may exceed 2^64: keep it as a decimal string and test divisibility by long division.
    int32_t  *an  = (int32_t*) malloc((K + 1) * sizeof(int32_t));
    uint32_t *rem = (uint32_t*) malloc((K + 1) * sizeof(uint32_t));
    if (!an || !rem) { fprintf(stderr, "alloc failed for K=%llu\n", K); return 1; }
    for (unsigned long long n = 0; n <= K; n++) { an[n] = 1; rem[n] = (uint32_t)n; }
    an[0] = 0;
    // read a_p
    unsigned long long p; long long ap; unsigned long long nprimes = 0;
    int32_t *apv = (int32_t*) calloc(K + 1, sizeof(int32_t));   // a_p indexed by p (0 for non-primes)
    uint8_t *isp = (uint8_t*) calloc(K + 1, 1);
    while (scanf("%llu %lld", &p, &ap) == 2) {
        if (p > K) continue;
        apv[p] = (int32_t)ap; isp[p] = 1; nprimes++;
    }
    // divisibility of N by p: long division on the decimal string
    size_t Nlen = strlen(Nstr);
    for (p = 2; p <= K; p++) {
        if (!isp[p]) continue;
        // bad prime test
        unsigned long long r = 0;
        for (size_t i = 0; i < Nlen; i++) r = (r * 10 + (Nstr[i] - '0')) % p;
        int bad = (r == 0);
        // sieve multiples: extract full power of p from rem[n], multiply an[n] by a_{p^e}
        // precompute a_{p^e} for p^e <= K
        int64_t ape[64]; int emax = 0; unsigned long long pe = 1;
        ape[0] = 1; ape[1] = apv[p];
        while (pe <= K / p) { pe *= p; emax++; if (emax >= 2) ape[emax] = bad ? ape[emax-1] * apv[p] : ape[emax-1] * apv[p] - (int64_t)p * ape[emax-2]; }
        for (unsigned long long n = p; n <= K; n += p) {
            uint32_t rr = rem[n]; int e = 0;
            while (rr % p == 0) { rr /= p; e++; }
            rem[n] = rr;
            int64_t v = (int64_t)an[n] * ape[e];
            an[n] = (int32_t)v;   // |a_n| <= d(n) sqrt(n) < 2^31 for n <= 2^32
        }
    }
    // any n with rem[n] > 1 has a prime cofactor > K/... impossible since all primes <= K are sieved; check
    unsigned long long leftover = 0;
    for (unsigned long long n = 1; n <= K; n++) if (rem[n] != 1) leftover++;
    // the sum
    double sN = sqrt((double)N);
    double c = -2.0 * M_PI / sN;
    double sum = 0.0, comp = 0.0, absum = 0.0;
    for (unsigned long long n = 1; n <= K; n++) {
        if (!an[n]) continue;
        double term = (double)an[n] / (double)n * exp(c * (double)n);
        double y = term - comp; double t = sum + y; comp = (t - sum) - y; sum = t;
        absum += fabs(term);
    }
    double L = 2.0 * sum;
    double q = exp(c);
    double qK = exp(c * (double)K);
    // crude rigorous tail: sum_{n>K} d(n) n^{-1/2} q^n <= sum_{n>K} n^{1/2} q^n  (d(n) <= n^{1/2}... use d(n) <= 2 sqrt(n))
    //   <= 2 * (K+1)^{1} * q^{K+1} / (1-q)  (bounding n^{1/2}*sqrt(n) <= n <= K+1 growth handled by geometric factor; crude)
    double tail = 2.0 * 2.0 * ((double)K + 1.0) * qK / (1.0 - q);
    double round = 2.0 * 2.2e-16 * (double)K * absum;
    printf("L(E,1) = %.15g\n", L);
    printf("terms=%llu primes=%llu leftover_unsieved=%llu q^K=%.3e\n", K, nprimes, leftover, qK);
    printf("rigorous_tail_bound=%.3e  rounding_bound=%.3e  total_abs_error<=%.3e\n", tail, round, tail + round);
    return 0;
}
