# Even x with 16|x, always seed 7/11/19, rough=3 at 90%, smooth bits pushed toward 26, partner window 500–3000, value-per-partner-cost with strong rule bonuses and diversity jitter
def propose(rng):
    # log2 of primes 2..97
    lg = [1.0, 1.585, 2.322, 2.807, 3.459, 3.700, 4.087, 4.248, 4.524,
          4.858, 4.954, 5.209, 5.358, 5.426, 5.555, 5.728, 5.882, 5.930,
          6.066, 6.150, 6.189, 6.299, 6.383, 6.476, 6.599]
    # log2 of (2k+1)/(2k-1) for k=1..12 (partner multiplier per exponent)
    lf = [0.0, 1.585, 0.737, 0.485, 0.363, 0.290, 0.241, 0.206, 0.180,
          0.160, 0.144, 0.131, 0.120, 0.112, 0.104, 0.098, 0.092, 0.087,
          0.083, 0.079, 0.075, 0.072, 0.069, 0.066, 0.064]

    # Rough count: 3 at 90%, 2 otherwise
    rough = 3 if rng.random() < 0.90 else 2

    # Smooth bit budget: target ~26.5 average with controlled variation
    cap = (26.5 if rough == 3 else 31.0) - 4.0 * rng.random() ** 1.5

    # Partner count target: wide band near density optimum and live territory
    T = 500.0 * (6.0 ** rng.random())  # ~500..3000

    # Allow square exponents on most primes to increase partners cheaply
    sq = 2 if rng.random() < 0.60 else 1

    # Maximum exponent per prime (index 0=2, 1=3, 2=5, 3=7, ...)
    mx = [11, 5, 4, 4, 4, 3, 3, 3] + [sq] * 17

    # Strong bonuses for rule-prime exponents (7, 11, 19) and mild for 5, 13
    bon = [0.0, 1.2, 0.8, 1.8, 1.7, 0.3, 0.0, 1.8, 0.0, 0.0, 0.0, 0.0,
           0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

    # Jitter for diversity
    jit = [0.5 + 1.0 * rng.random() for _ in range(25)]

    # Initialize pattern: even edge with 16|x, and 7, 11, 19 seeded
    pat = [0] * 25
    pat[0] = 4   # 2^4 = 16
    pat[3] = 1   # 7
    pat[4] = 1   # 11
    pat[7] = 1   # 19
    bits = 4.0 + lg[3] + lg[4] + lg[7]   # 14.514
    w = 7.0 * 3.0 * 3.0 * 3.0            # 189

    # Greedy fill until partner target or bit cap reached
    while True:
        best = -1
        bs = 0.0
        bf = 1.0
        for i in range(25):
            a = pat[i]
            if a >= mx[i]:
                continue
            k = a if i == 0 else a + 1
            f = (2.0 * k + 1.0) / (2.0 * k - 1.0)
            if w * f > T or bits + lg[i] > cap:
                continue
            # Value: log2(prime) + bonus - penalty for first exponent on non-2 primes
            v = lg[i] + bon[i] - (0.9 if a == 0 and i > 0 else 0.0)
            s = jit[i] * v / lf[min(k, 24)]
            if s > bs:
                bs = s
                best = i
                bf = f
        if best < 0:
            break
        pat[best] += 1
        w *= bf
        bits += lg[best]

    return pat, rough