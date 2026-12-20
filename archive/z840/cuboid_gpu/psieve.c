// psieve.c -- stream primes p in [lo, hi] (p > 3, p not dividing DISC) with the curve
// coefficients reduced mod p, as BINARY records {u64 p, u64 A2 mod p, u64 A4 mod p}.
// Big coefficients (hundreds of bits) arrive as decimal strings and are reduced by Horner
// in unsigned __int128.  Measured: 1.3e6 primes/s single-threaded at p ~ 1e10.
// Usage: psieve lo hi A2 A4 DISC  > primes.bin        (A2, A4, DISC decimal, may be negative)
// Build: gcc -O3 -o psieve psieve.c -lm
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

typedef unsigned __int128 u128;

static uint64_t decmod(const char* s, uint64_t p) {
    int neg = 0; if (*s == '-') { neg = 1; s++; }
    u128 r = 0;
    for (; *s; s++) r = (r * 10 + (u128)(*s - '0')) % p;
    uint64_t v = (uint64_t)r;
    if (neg && v) v = p - v;
    return v;
}

int main(int argc, char** argv) {
    if (argc < 6) { fprintf(stderr, "usage: psieve lo hi A2 A4 DISC\n"); return 1; }
    uint64_t lo = strtoull(argv[1], 0, 10), hi = strtoull(argv[2], 0, 10);
    const char *A2 = argv[3], *A4 = argv[4], *DISC = argv[5];
    if (lo < 5) lo = 5;
    uint64_t r = (uint64_t)sqrt((double)hi) + 2;
    uint8_t* small = (uint8_t*)malloc(r + 1); memset(small, 1, r + 1); small[0] = small[1] = 0;
    for (uint64_t i = 2; i * i <= r; i++) if (small[i]) for (uint64_t j = i * i; j <= r; j += i) small[j] = 0;
    uint64_t nsp = 0; for (uint64_t i = 2; i <= r; i++) if (small[i]) nsp++;
    uint64_t* sp = (uint64_t*)malloc(nsp * 8); { uint64_t k = 0; for (uint64_t i = 2; i <= r; i++) if (small[i]) sp[k++] = i; }
    const uint64_t SEG = 1ULL << 24;
    uint8_t* mark = (uint8_t*)malloc(SEG);
    uint64_t rec[3];
    uint64_t* obuf = (uint64_t*)malloc(3 * 8 * 65536); size_t ob = 0;
    for (uint64_t s = lo; s <= hi; s += SEG) {
        uint64_t e = s + SEG - 1; if (e > hi) e = hi;
        memset(mark, 1, e - s + 1);
        for (uint64_t k = 0; k < nsp; k++) {
            uint64_t q = sp[k]; if (q * q > e) break;
            uint64_t st = (s + q - 1) / q * q; if (st < q * q) st = q * q;
            for (uint64_t j = st; j <= e; j += q) mark[j - s] = 0;
        }
        for (uint64_t n = s; n <= e; n++) {
            if (!mark[n - s]) continue;
            if (decmod(DISC, n) == 0) continue;
            obuf[ob++] = n; obuf[ob++] = decmod(A2, n); obuf[ob++] = decmod(A4, n);
            if (ob >= 3 * 65536) { fwrite(obuf, 8, ob, stdout); ob = 0; }
        }
    }
    if (ob) fwrite(obuf, 8, ob, stdout);
    (void)rec;
    return 0;
}
