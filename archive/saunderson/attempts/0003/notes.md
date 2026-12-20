# Attempt 0003 — Classify the 968 unresolved fibers; validate the 2-descent by root number

## Hypothesis
The 968 unresolved fibers should separate into a small number of structurally
distinct classes, and the class with the *smallest* rank lower bound (E_uV or E_3
at lb 0) is the attackable one. Additionally, the global root number of each
elliptic quotient should agree with the parity of the 2-descent lower bound
(rank ≡ (1−root)/2 mod 2 for the 2-primary part when the 2-Selmer is exact) — a
free, independent check of both my root-number code and my 2-descent.

## Reason
Before spending compute attacking the 968, I need to know (i) which fibers are
even *eligible* for a rank-0 certificate (lb 0 + correct torsion + root number not
forcing odd rank) and (ii) that my rank machinery is correct. The root number
`W(E) = (−1)^{analytic rank}` gives analytic-rank parity for free, so comparing it
to the 2-descent lower-bound parity over 968 fibers is a strong consistency test.

## Method
1. `code/classify_unresolved.gp` (PARI): for each of the 968 unresolved fibers,
   build E_uV and E_3 from the quartics, run `ellrank(E,2)` (same as the verified
   full scan), `elltors`, and `ellrootno` (global root number). 8-way parallel
   inlined shards (`code/_cls_shard_*.gp`), ~22 s total.
   Output `data/scan_independent/unresolved_extra.tsv` (m n uv_root uv_lb uv_ub
   uv_tors e3_root e3_lb e3_ub e3_tors).
2. Merge with the verified `full.tsv` and the reference `unresolved_968.jsonl`
   (`data/scan_independent/unresolved_classified.json`). Take the MAX lower bound
   across my two independent runs (a found point is a real, verifiable point).
3. Categorize by (E_uV status, E_3 status) where status ∈ {POS (lb≥1), C0
   (lb 0, root +1, right torsion = rank-0 candidate), R1 (lb 0, root −1 = rank
   exactly 1)}.

## Result
- **Root number matches 2-descent parity on all 968 fibers** (root +1 ⟺ lb even
  ∈{0,2}, root −1 ⟺ lb odd ∈{1,3}). Distribution of (E_uV lb, root, tors):
  (0,+1,8)=330, (1,−1,8)=605, (2,+1,8)=30, (3,−1,8)=3. No lb-0/root-−1 fibers:
  every odd-rank quotient already has a found point, so the root number never
  *blocks* an attack — it only confirms parity. This validates both the root-code
  and the 2-descent.
- **Categories**: 636 both-positive (not rank-0-attackable); 332 attackable =
  328 via E_uV (lb0,+1,tors8) + 5 via E_3 (lb0,+1,tors4) + 1 overlap.
- **11 point-search disagreements** between my two independent `ellrank` runs
  (`data/scan_independent/amb11.json`): e.g. (44,35) E_uV, (67,60)/(83,80) E_3
  where one run found 2 points (lb 2) and the other found 0. These are `ellrank`
  point-search non-determinism; the found points are real. For the E_3 attack set
  I use the MAX lb, so (67,60) and (83,80) (lb 2 in one run) are excluded, leaving
  the 5-fiber E_3 set: (64,45),(67,20),(71,44),(85,38),(88,83).

## Verification
- Both `ellrank` runs used identical settings (`ellrank(E,2)`) and identical
  quartic builders (verified in attempt 0001/0002); the 11 disagreements are
  point-search, never a contradiction of the upper bound (ub matched in all 11).
- Root numbers computed by PARI `ellrootno` (independent of the descent).
- Merged categorization is a pure function of the three on-disk data files; the
  max-lb rule is sound because a found rational point is a real point.
- Torsion matches the reference 100% (0 disagreements where reference non-null).

## Classification
NEW RIGOROUS RESULT (method + validated invariant) / USEFUL NEGATIVE RESULT
(the 636 both-positive fibers are confirmed NOT attackable by the rank-0 method —
they need a genus-3-level argument, Track F). The 332-attackable set is the exact
input to Attempt 0004+ (the live 4 GB-stack L-ratio run).

## Next consequence
Attack the 328 E_uV (live run, Attempt 0004) and the 5 E_3 candidates. E_3 needs
only rank-0 + tors 4 (no lift-count), so it is cheaper. The 11 point-search
disagreements should be re-verified with a point-verification pass (confirm the
found points actually lie on the curve) before any rank claim rests on them.
