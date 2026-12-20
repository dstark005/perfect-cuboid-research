# uniform.py stalls forever — diagnosis 2026-09-01

30 processes (`uniform.py SLO SHI 3`, s in 3..102) ran 28 h at 99.9% CPU and produced ZERO output.
Killed 2026-09-01 20:28 UTC after diagnosis. Nothing was lost: the script prints only a single
summary at the END of a range, so the 28 h had produced no durable result and never would have.

CAUSE. Post-processing calls `linkstar(ns)` -> `fac(n)` with

    while d*d <= n: ... d += 2

i.e. TRIAL DIVISION. The arguments are `nb*db`, `nc*dc` — products of numerator and denominator of
elliptic-curve point coordinates from `ellmul(E,G,k)`. Those are routinely 40+ digits, so the loop
needs ~10^20 iterations. Evidence at kill time: 29 of the 30 processes had NO `gp` child left (the
PARI work was long finished), each had accumulated 1-03:59 of CPU, and wchan was 0 (on-CPU, not
blocked). Even the smallest range (s in [7,10]) was stuck.

FIX before rerunning:
  * factor with `sympy.factorint` / `gmpy2` (Pollard rho + ECM), not trial division; or
  * avoid full factorization altogether — LINK* only needs, for each prime p in the common support,
    whether the top two p-valuations among the n_e are equal. Compute pairwise gcds of the n_e and
    factor only those; primes outside the common support cannot affect the test.
  * print a per-(r,s) progress line so a long run has a durable record and can be resumed.

## collide.py has the SAME defect (killed 2026-09-01 21:47 UTC)

24 processes (`collide.py SLO SHI 5`), 1-04:14 of CPU each at 99.9%, **every output file 0 bytes**
since launch (Aug 31 17:32), and only 1 `gp` child left across all 24 — so the PARI stage had long
finished and all of them were in Python. `collide.py` line 51 defines the identical trial-division
`fac()` and `linkstar()` (line 63) calls it on the same elliptic-curve numerator/denominator
products. ~677 core-hours produced nothing; `uniform.py` cost another ~810.

Same fix applies to both. Do not relaunch either until `fac()` is replaced.
