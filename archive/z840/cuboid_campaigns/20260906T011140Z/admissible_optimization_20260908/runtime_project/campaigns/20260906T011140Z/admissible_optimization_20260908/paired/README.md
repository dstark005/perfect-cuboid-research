# Paired global coefficient search

This isolated tool generates common-parameter candidates from two supplied
elliptic subgroups. It implements the proposed paired mechanism; it does not
enumerate rational parameters with `hyperellratpoints` first. There is no odd-edge
interval ledger, campaign endpoint, background service, or registry update.

The first implementation is Python with exact rational/integer arithmetic.
No performance winner or default production replacement is claimed. A paired
CRT join can cost more than independent one-sided sieves. All three methods
below are retained for honest comparison on the same domain.

## Exact domain and maps

For a selected primitive Euclid fibre `(m,n)`, set `a=m²−n²`, `b=2mn`,
`c=m²+n²`. The two curves are

```
E_P: Y²=X(X+a²)(X+b²)
E_Q: Y²=X(X+a²)(X+c²).
```

The reviewed `paired_models.py` maps these birationally to the master quartics
with shared parameter `t=L(X+a²)/Y`, with `L=b` or `c`. All infinity, zero and
two-torsion charts are handled explicitly. This t is the reciprocal of the old
trackC parameter on BOTH curves. The quartics are reciprocal, so this preserves
the same cuboid shapes and parameter-height bounds.

A run covers exactly the declared coefficient boxes in
`offset + sum(n_i*generator_i)` on both curves. Every supplied direction is
retained, including dependent/repeated directions. The implementation supports
at most eight directions per side and32 offsets; larger inputs are refused,
never silently truncated. These are capability limits, not a rank theorem.
Offsets need not be torsion for box searching. Optional rank-one height pruning
requires every actual offset to have verified finite order.

The sample `(17,16)` contains one transported archived point and eight explicit
torsion points on each side. The archived basis/index record is provenance,
not a newly proved rank or saturation certificate. Accordingly no completed
run claims the full rational-point set of a face. The current selected live
fibre list is read and pinned at every CLI run; absence/exclusion refuses work.

## Three methods

* `paired`: walk finite generator cycles, group by projective t, intersect
  matching tuples with generalized CRT, and clip every coset to the box.
  The same FULL coefficient vector is retained at every prime. Only emitted
  modular candidates undergo exact rational expansion, cached by single-side
  point identity.
* `independent`: use the same finite images as one-sided necessary filters;
  enumerate each side's coefficient box, expand passing points, and hash-join
  equal exact projective t. This is the stronger simple baseline.
* `exact`: enumerate each side and hash-join exact t. The rank-one implementation
  walks by adjacent exact group additions. It does not scan the Cartesian
  product or independently scalar-multiply every successive rank-one point.

All good-prime maps include parameter infinity; bad or unresolved maps skip the
whole prime. CRT/local-pair caps keep the prior cosets and apply unused prepared
prime constraints to each emitted vector before expansion. Hard aggregate,
coefficient-enumeration, coordinate-bit, exact-cache, and time caps return
`INCOMPLETE`. Unknown never means an empty solution set. Memory limits bound
the aggregate images/cosets/exact cache as well as individual tables.

## Certified physical-height option

`--body-max H` specifies the primitive body-diagonal domain inside the declared
box. Exact parameters use the proved necessary `A²+B²<=2H` bound before large
integer reconstruction. By itself this does not bound omitted coefficients.

`--height-cap required --height-certificates sample_height_certificates.json`
verifies the integer homogeneous Bezout/doubling certificates supplied by the
independent geometry lane. It gives a positive canonical-height lower bound
for each actual seed and an upper bound forced by body size. The actual offsets
are checked to be annihilated by24. This safely clips the requested boxes; it
does not enlarge them. If the requested box contains both full derived caps,
the result explicitly records complete body-height coverage for those TWO
CYCLIC GROUPS AND DECLARED TORSION OFFSETS. It still does not certify a full
Mordell–Weil basis, every fixed face, or an odd-edge interval.

At `H=5000000000000000000000000000`, the sample certificates prove bounds5
and3. `auto` falls back to the old box if a certificate is unavailable or
unsupported; `required` returns incomplete. `off` disables coefficient pruning
independently of the method. Supplying prebuilt certificates needs only Python
stdlib. Building a new certificate on demand additionally requires SymPy;
missing SymPy is never treated as a valid empty computation.

If both exact global points have already been expanded and have the same
nonboundary t, the full witness is checked/preserved even when its final body
is outside the requested bound. The record states whether it lies within H.

## Commands

From the repository root, after setting `P` to this directory:

```sh
P=campaigns/20260906T011140Z/admissible_optimization_20260908/paired
flock -s /tmp/cuboid-admissible-20260908-cpu.lock \
  code/kroute/capped.sh 1 nice -n 19 taskset -c 0 \
  python3 "$P/paired_search.py" --config "$P/sample_17_16.json" \
  --output-dir "$P/NEW_RUN" --method paired --bound 8 \
  --body-max 5000000000000000000000000000 \
  --height-cap required --height-certificates "$P/sample_height_certificates.json"
```

The output directory must be new. Replace `paired` with `independent` or
`exact`; toggle coefficient-height pruning with `--height-cap off`.

Correctness replay (small CPU only):

```sh
flock -s /tmp/cuboid-admissible-20260908-cpu.lock \
  code/kroute/capped.sh 1 nice -n 19 taskset -c 0 python3 "$P/review.py"
flock -s /tmp/cuboid-admissible-20260908-cpu.lock \
  code/kroute/capped.sh 1 nice -n 19 taskset -c 0 python3 "$P/io_review.py"
```

Root-controlled clean comparison, not run as part of implementation:

```sh
flock -x /tmp/cuboid-admissible-20260908-cpu.lock \
  code/kroute/capped.sh 1 nice -n 19 taskset -c 0 \
  python3 "$P/benchmark.py" --output-dir "$P/NEW_MATCHED_BENCH" \
  --bound 8 --rounds 3
```

This compares three methods times two height settings on the same requested
box/body domain. The external process clock includes interpreter/setup,
certificate verification, tables, exact work, and durable output. Per-phase
wall and thread-CPU times are also recorded. No ratio is accepted for an
incomplete case. These are auxiliary same-domain timings, not a comparison
against an unrelated parameter-height or campaign interval domain.

## Output and witness handling

`result.json` is atomically replaced and fsynced. It records exact source/input/
live-list pins, requested and retained bounds, scope, phase times, capacities,
prepared/skipped primes, exact counts, and pending state.

* `COMPLETE_STATED_SUBGROUP_BOX`, exit0: all required candidates finished.
* `INCOMPLETE`, exit3: uncredited work remains or a capability failed.
* `VERIFIED_PERFECT_CUBOID_FOUND_SEARCH_STOPPED`, exit42: a verified witness
  was found; stop and invoke the separately maintained GMP verifier/alert path.

`input.json` snapshots the exact public mathematical input. `cosets.json`
preserves retained coefficient classes. `modular_candidates.jsonl` is fully
fsynced before paired exact expansion, so a later coordinate/cap failure
preserves the remaining tuples. `exact_checks.jsonl` records actual outcomes.
The initial implementation does not resume a partial journal in place; replay
the pinned input into a NEW directory. The old incomplete artifacts remain.

Every discovered nonboundary common t is reconstructed from scratch into
integer edges/diagonals. All FOUR equalities are tested again after primitive
normalization. Before further work, the complete seven lengths are sent to
stderr and written to a private `VERIFIED_CANDIDATES.jsonl`, flushed and fsynced;
stdout receives the same record and exit42 stops the run. Disk failures remain
incomplete, with the full stderr record attempted before file creation.
This exact Python gate is not labelled as an independent GMP certification.

Known cuboid-positive controls cannot be supplied because no perfect cuboid
is known. Instead the core has an actual same-quartic/same-map control with64
nonboundary exact common pairs. It is never fed to the perfect-cuboid CLI.
The durability fixture is explicitly marked `TEST_ONLY_NOT_A_CUBOID`.

## Readiness and limits

The implementation and exact controls support isolated auxiliary use and
matched benchmark comparison. No production default, speedup, or complete
historical basis claim is selected here. Runtime core dependencies are Python
3.11+ stdlib plus the included exact model/height helpers (tested on3.12). Regenerating sample
provenance requires the original archived basis file. Preparing new height
certificates requires SymPy. The root will handle any trusted-host packaging,
independent GMP trigger, registry change, or deployment after review.
