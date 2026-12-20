# OPEN_QUESTIONS — ranked (highest priority first)

## OQ1 (prime) Can any of the 328 unresolved fibers with E_uV bounds [0,2] be
eliminated by a *different* exact rank-0 certificate?
These are the most attackable: Simon 2-descent only proved rank ≥ 0 (it found no
point and the 2-Selmer didn't force one), so E_uV may genuinely be rank 0. If we
can certify rank 0 for E_uV (full Mordell-Weil, 3-descent, isogeny, or L-ratio)
AND the torsion-intersection lift argument applies (tors 8), that fiber is
eliminated and we move the 968 → 967. **This is the single most valuable concrete
result available.**

## OQ2 (CLOSED, attempt 0011) Can the 968 be partitioned into isogenous quotient families?
Many (m,n) likely give the same E_uV or E_3 j-invariant or an isogenous curve.
Dedup by conductor + j (or by isogeny class) could cut the 328 to a handful of
distinct curves to certify.
**RESOLVED: NO.** All 328 E_uV conductors are distinct; conductor is an isogeny
invariant over Q, so the 328 curves are in 328 distinct isogeny classes. No
certificate can be shared. The run is irreducible.

## OQ3 Is there a uniform structural obstruction on the 968 that the rank-0
quotient method cannot see (Track G)?
e.g. a congruence / 2-Selmer parity, a root-number argument, or a property of the
genus-3 curve H (Chabauty p-rank, Cls over a number field). The 968 all have
E_PQ, E_uV, E_3 with rank ≥ 1 (lower bound), so a single rank-0 quotient never
appears. What distinguishes the 968 from the eliminated 1,072?

## OQ4 Is (53,22) truly unresolved or just over our resource ceiling?
Reference marks it resolved via a 3468 s exact L-ratio. We corroborate
L(E_uV,1)≠0 numerically (100 digits) + root number +1 + tors 8, but have not
produced the *exact* certificate. Closing this rigorously (or finding it wrong)
is worth documenting.

## OQ5 (Track C) Modular / congruence obstructions
Is there a modulus q and a set of residue classes of (X,Y,Z) such that no
perfect cuboid exists in those classes? Local obstructions over Q_p (p=2,3,5)
and over finite fields could prune the parameter space independently of rank.
**PARTIAL (attempts 0014/0015):** the forced-divisibility prime set is EXACTLY
{3,5,7,11,19} for all p≤10000 (finite; every p≥23 allowed), with 2 edges ≡0
mod 3 and 1 edge ≡0 mod p for p∈{5,7,11,19}; no congruence law (5≡1 mod 4
forced, 13,17,23 not). **Still open:** (a) is the set provably finite in
general, or is there a larger forced prime beyond 10000? (b) what is the exact
local-solvability criterion for a given p (why do 5,7,11,19 force but not
13,17,23)? (c) composite moduli q: does combining these give a stronger
simultaneous obstruction than the prime-by-prime product? (d) Q_p (p-adic,
not just F_p) obstructions — does 2-adic analysis force anything the F_p scan
misses (the F_p scan only sees reduction mod p, not p-adic depth)?
**(d) RESOLVED (attempt 0016): YES.** The F_2 scan (k=1) reports "p=2: none
forced" (the all-odd triple is allowed mod 2), but 2-adic depth forces: at most
one of X,Y,Z has v2<=1; the two even edges have v2>=2, i.e. BOTH even edges
divisible by 4 (3-case proof; sharp on (44,117,240) pattern (0,2,4); stable to
mod 1024). Still open within OQ5: (a) odd-prime finiteness beyond 10000; (b)
the per-prime local-solvability criterion; (c) composite moduli; 2-adic depth
on the face/space-DIAGONALS (not just edges).

## OQ6 (Track D) Speed of exact search
How far can an exact (integer-only) Euler-brick / near-perfect search go on this
hardware before it is hopeless? Establish the honest boundary of brute force so
we know how much structure the rank-0 method is really doing.

## OQ7 (Track F) The genus-3 curve H: is there a Chabauty or torsion-intersection
argument that works directly on H (not just its elliptic quotients)?
The reference's torsion-intersection uses the elliptic quotients. A direct
genus-3 Mordell-Weil sieve could in principle eliminate fibers where the
quotients have rank ≥ 1 but H itself has no non-torsion rational points.

## OQ8 (UNANSWERED consultant items — the W4/W5 steering verdict, 2026-08-22)
The user-directed ask-math audit of C16 was cut off (560 s timeout) with items
4/6/8 unanswered. Items 4 (Mazur ~20>16 ⇒ rank(C_P)≥1 airtightness) and 5
(exponent) are settled locally (VERIFIED, CLAIMS C16(b)/(d)). **Still open —
items 6 and 8:** does the post-Matson high-m steering (W4/W5) rest on a sound,
self-contained argument (edge-cost: per-fiber cost ~E/m² at fixed edge-reach E;
cuboid a priori equally likely on any fiber), or does near-miss density
concentrate on small-m fibers enough that B-scaling m≤100 remains competitive?
And is the P-floor A·m ≥ 5×10⁶ a correct necessary condition for
edge > 2.5×10¹³ (the edge ~ (a·m)² bound is a proxy, ~1.5×(a·m)² measured, not an
exact edge cut)? **Data to gather first:** W5's near-miss counts per fiber as it
runs (61/890 done at 16:55, 0 near so far through m=102 — the first hard datum).
A completion re-dispatch of the audit (items 6/8 ONLY, with the new W5 data) is
the clean path — NOT a cosmetic rewording of the full brief.

## OQ9 (second compute node — Ryzen 7 9800X3D WSL host, 2026-08-22 user directive; NOT STARTED)
Add the Ryzen host as a second Track-B node for the hard TIMEOUT tail:
deterministic sharding; work ONLY fibers already durably recorded as TIMEOUT
(t=10800) by the Z840 (180 such rows at 16:55 — the shard source, from
`~/trackB/data/trackB_gp.tsv` col3==−1); NEVER duplicate a fiber owned by the
live Z840 supervisor; separate durable output `data/trackB_ryzen_retry.tsv`
(never two hosts append to one TSV); benchmark first: 6–12 representative
timed-out fibers spanning the hard tail (m≈77–89), ≤6 GP workers, 6 h per-fiber
timeout; record hostname/input shard/output/worker count/timeout/start time/PID
in RUNNING_JOBS.md; compare matched fibers' wall time against the Z840 10800 s
records to compute the actual speedup; if substantial, prefer the Ryzen for the
timeout tail while the Z840 keeps the high-volume work; merge only after
completion using (m,n) as the unique fiber key, preserving per-host provenance
and runtime. Constitution V2 designates the Ryzen as a real second compute node.
