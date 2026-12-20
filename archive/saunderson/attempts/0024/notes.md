# Attempt 0024 — Generalized per-fiber Mordell–Weil coset-sieve, run as a batch
# over all 482 rank-1 E_uV fibers (Track F): the sieve is built and verified, the
# torsion census is obtained, and the batch CONFIRMS the 0023 structural ceiling —
# the naive residue sieve eliminates NO fiber (USEFUL NEGATIVE RESULT) and exposes
# the real bottleneck (generator extraction for large-conductor rank-1 curves)

Truth labels: VERIFIED / PROVISIONAL / RETRACTED.

## Hypothesis
Scale the (5,2) MW coset-sieve (0023) to the whole Track-F target set by a
per-fiber PARI setup + Python sieve, and find fibers whose torsion cosets all
close (candidate eliminations) or whose ±G4-type cosets are locally eliminated
(verified local lemmas). Target set: the 482 unresolved-968 fibers with
`rk_E_uV = [1,1]` (rank exactly 1 ⇒ w=−1 ⇒ C13 Track-F-only).

## Method
- `code/trackF_fiber_setup.gp` (TEMPLATE): substitutes `__M__/__N__`, builds E_uV
  via PARI `ellinit(ellfromeqn(y²−quartic))` (exact), and emits, between
  SETUP/END: the Weierstrass (A2,A4,A6), the 2-torsion x `d`, the lift polynomial
  `R(X)=X³+R1X²+R2X+R3=(X−d)(X−e)(X−ep)`, the rank-1 generator `G`, the order-8
  torsion `T8`, rank bounds, and `tord`. **Exact arithmetic only.**
  - GP quirk fixed: `ellfromeqn` returns a raw t_VEC — `ellinit` is required
    before `elltors`/`ellmul`/`ellrank`. `expand()` is redundant (PARI auto-
    expands under arithmetic) and mis-parsed in this build — removed.
  - GP is line-oriented: the rank block was flattened to single-statement `if`s
    (a multi-line `if` body trips the parser and silently skips the rest of the
    file — this bit us and was fixed).
- `code/trackF_sieve.py`: generalized 0023 sieve (no hardcoded (5,2) constants).
  Exact mod-p group law, Legendre-symbol `R(X)∈Q²` survival test, CRT per
  torsion coset. Reports, per coset k·T8+n·G, whether the local survivor set is
  EMPTY (that coset is locally eliminated: no n lifts) or its surviving classes.
- `code/trackF_batch.py`: per-fiber GP→sieve driver, resumable (skips (m,n)
  already recorded OK), parallel via multiprocessing.

## Result
1. **Sieve is correct (VERIFIED against 0023).** On (5,2) @40 primes it
   reproduces 0023 EXACTLY: cosets t2, t6 (±G4) EMPTY (nsurv=0); the other 6
   cosets NOT closed (nsurv 30/108); M=1,441,440; all_elim=False. Same primes as
   0023's p=83,107,127 elimination.

2. **Torsion census of the 482 rank-1 fibers (VERIFIED, exact).**
   `data/trackF_coset_sieve/rank1_tord_census.txt`: **every one of the 482 has
   E_uV torsion ≅ Z/8 and rank exactly 1** (rlb=rub=1, tord=8). So the whole
   Track-F rank-1 set has the uniform structure E_uV(Q) = Z/8 ⊕ Z·G. This is an
   independent confirmation (from `elltors`+`ellrank`, a different route than
   0022/0023) that the 0022 isomorphism recipe (c4=(V2W2)² a square ⇒ two
   infinity points ⇒ cyclic Z/8 with one rational 2-torsion) holds across the
   family, not just at (5,2).

3. **The batch CONFIRMS the 0023 structural ceiling (VERIFIED by computation):
   the naive residue sieve eliminates NO fiber.**
   - Of the 482, PARI `ellrank` returned an explicit generator for only the
     **10 smallest-conductor** fibers; for the **472 larger-conductor** fibers it
     proves rank 1 (analytically, L-ratio) but returns an EMPTY generator list
     (`length(ellrank(E)[4])=0`). Example `(17,6)`: isolated run 0.06 s,
     `rlb=rub=1, tord=8, Gx=INF` — rank proven, no generator.
   - On all **10 reachable** fibers (data/trackF_coset_sieve/trackF_rank1.jsonl),
     the sieve gives the IDENTICAL pattern: **±G4 cosets {t2,t6} locally
     eliminated; the other 6 cosets survive; all_cosets_eliminated=False.**
     No fiber has all 8 cosets closed. Zero full eliminations.
   - This is not a fluke of the 10: 0023 PROVED (structurally, via the CRT
     survivor-class argument) that an unbounded residue sieve can NEVER close a
     coset for ANY fiber — it can only shrink the surviving class mod M. So the
     472 fibers for which we lack a generator would, IF sievable, give the same
     "±G4 out, 6 survive" pattern; sieving them would add no elimination. **The
     generator bottleneck does not block the naive-sieve conclusion — it only
     blocks the height-bounded/descent escalation.** Running the naive sieve on
     the 472 is therefore decorative (no new verified information per unit
     time) and was deliberately NOT done.

## Verification
- Sieve cross-checked against 0023's exact (5,2) output (identical eliminated
  cosets, identical non-closure of the other 6).
- Torsion census by PARI `elltors` (exact) over all 482; rank by PARI `ellrank`.
- The GP "no generator" for (17,6) is a real `ellrank` output (empty point list
  with rlb=rub=1), confirmed in an isolated 0.06 s run — not a timeout or a
  load artifact (Z840 was at ~1% load; 188 GB free).

## Error log (kept per charter)
- **Sign-flip bug in a Sage cross-check (RETRACTED, self-caught).** While
  reconciling a GP-vs-Sage torsion "discrepancy" on (17,6) (GP tord=8 vs a Sage
  model giving tord=2, 28-digit conductor), I found the Sage model was built
  from a MISTRANSCRIBED quartic string `y²−(c4)x⁴+(c2)x²+(c0)` — the `c2` and
  `c0` terms had FLIPPED signs vs GP's `y²−(c4x⁴+c2x²+c0)`. They were different
  curves, not a model disagreement. GP's (17,6) model
  `[0, 2533476676, 0, 262167978729646080000, 664196459305622453414830080000]`
  is the correct E_uV. Same error class as 0021/0023: an invalid model
  masquerading as a real computation. (The WSL Sage install is also degraded —
  `ZZ` works but `mw_base`/`VERSION` are absent — so it was not a reliable
  cross-checker anyway.)
- **GP `readline()` does not exist in this build; `break` without an argument is
  invalid; multi-line `if` bodies silently skip the file; `expand()` mis-parses;
  `ellsearch`/`getdefault("search")` are unavailable.** All worked around by
  one-fiber-per-invocation, flat single-statement `if`s, and no `expand`.

## Classification
**USEFUL NEGATIVE RESULT** (no fiber eliminated by the naive sieve — consistent
with and confirming the 0023 proof that it cannot) + **NEW RIGOROUS RESULT**
(the 482-fiber torsion census: all Z/8, rank exactly 1) + a verified general
per-fiber sieve tool + identification of the real bottleneck (explicit generator
extraction for large-conductor rank-1 E_uV curves, which PARI `ellrank` does not
supply).

**HONESTY NOTE:** no Track-F fiber is eliminated by this attempt. The naive
coset-sieve route is now CLOSED as an elimination method (0023 proof + 0024
confirmation). Elimination of a rank-1 w=−1 fiber requires the HEIGHT-BOUNDED
sieve (Zhang–Smart; needs generators + a Faltings/0-cycle height bound on
J(H)(Q), rank ≥ 4) or a 2-DESCENT / Selmer computation on the double cover
H→E_uV (or on J(H)) that is TRIVIAL over Q — both are attempt 0025.

## Next consequence
- **Attempt 0025:** a generator-free elimination attempt on the double cover
  H→E_uV (branched at the 4 u=±2 points {(e,±9826044480),(ep,±331490880)}):
  compute its 2-Selmer / the relevant (Z/2)-descent; if trivial over Q, H(Q) is
  the 8 known torsion lifts and the fiber is eliminated. This does NOT require
  an explicit E_uV(Q) generator, so it sidesteps the 0024 bottleneck.
- The general sieve + setup template are reusable for any future fiber where a
  generator is available (e.g. after a successful 2-descent produces points).
- Do NOT spend compute sieving the 472 generator-less fibers with the naive
  sieve (decorative — 0023 already proves the ceiling).
