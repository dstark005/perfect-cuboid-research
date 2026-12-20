# Generator-side prime-square lift

This staged auxiliary engine adds an optional body-square condition modulo p² **before exact rational point reconstruction**. It searches the same supplied two-generator coefficient domains and explicit torsion translates as the prior native geometry tool. The native C++ lattice arithmetic is unchanged. **The final selection is off by default:** full-cost measurements show a useful gain on one reconstruction-heavy case and losses on the other two. No physical odd-edge campaign or live configuration is modified.

For the default live face `(483,44,485)`, p=13 gives an elliptic group of order16 modulo13. The original supplied generators produce104 local classes modulo169;48 fail the nonsingular body-square lift. Modulo13 alone none of these classes is excluded. For the doubled-generator modes, every local class survives and the gate compresses to an identity table. The46.2% local rejection rate is a finite-image property, not a whole-search speedup claim.

## Use

```sh
venv/bin/python campaigns/20260906T011140Z/near_miss_optimization_20260908/geometry/build.py

campaigns/20260906T011140Z/near_miss_optimization_20260908/geometry/geometry_job.sh \
  --output-dir NEW_JOB_DIRECTORY \
  --generator-mode original --torsion both --images full --prime-policy fixed \
  --prime-count 7 --bound 24 --prime-power-lift p2 --lift-prime 13
```

`--prime-power-lift off|p|p2` separates the baseline, prime-only condition and prime-square lift. `--lift-position first|last` controls insertion order without changing the mathematical predicate. The initial released control target is13; the implementation accepts proved odd primes3..43 with good reduction and its4096-element image cap. Unsupported primes fail the driver rather than silently changing the request. A bad-reduction or unresolved local-arithmetic branch produces a recorded all-allowed gate.

The wrapper and builder use the shared `/tmp/cuboid-nearmiss-impl-20260908-cpu.lock`, one CPU at nice19 and the1GiB resource cap. The production driver still rereads the canonical live-fibre list, verifies its source/binary/module pins, refuses existing output directories, retains exact reconstruction budgets/pending records, and immediately persists/stops with exit42 on a verified perfect cuboid. No exact square condition is omitted.

## The group over p², without large coordinates

Write the fixed-face curve as

```text
E: y² = f(x) = x³ + A x² + B x,
A = a²+b² = c², B = a²b².
```

Require p odd and p not dividing `ab(a²-b²)`. The integral curve has good reduction. Smoothness gives an exact sequence

```text
0 → Fp → E(Z/p²Z) → E(Fp) → 0,
```

where the kernel has formal parameter `t=-x/y = p k`, k in Fp. Thus the group has `p*#E(Fp)` elements, and this number annihilates every local point. All rational curve points reduce into this group through the proper integral model; full global Mordell–Weil saturation is not needed for this necessary test on a supplied subgroup.

Choose a section sigma of reduction. At a finite point `(x0,y0)` with y0 nonzero, fix the integer representative x0 and choose the unique Hensel lift of y0. At the three two-torsion points use the exact roots `0,-a²,-b²` with y=0. Infinity lifts to infinity. This choice satisfies `sigma(-P)=-sigma(P)`.

Every local point is uniquely represented by `(P0,k) = sigma(P0)+K(pk)`. Translation by the formal kernel is

```text
x = x_sigma + 2*y_sigma*p*k              (mod p²),
y = y_sigma + f'(x_sigma)*p*k            (mod p²).
```

The tangent is `(2y,f')`, corresponding to invariant differential `dx/(2y)` and formal parameter `-x/y`. At y0=0, good reduction makes f' a unit, so the y coordinate recovers k; elsewhere the x coordinate does.

The small section-addition table supplies the cocycle in

```text
(P0,k)+(Q0,l) = (P0+Q0, k+l+c(P0,Q0)).
```

Affine section sums only invert units: distinct nonopposite reductions have unit x difference, and doubling a non-two-torsion point has unit2y. Opposite points and exact two-torsion doubling are handled as exact identities, with cocycle zero. A rational seed with a denominator divisible by p is reduced using the formal parameter `-x/y`; an unresolved chart is conservatively bypassed, never inverted as if it were a unit.

The generated local subgroup is enumerated exactly. If M is the local order of P and `hQ=lambda P`, then

```text
m = qh+j → nP+mQ+T = (n+q*lambda)P+jQ+T.
```

This is precisely the existing native table format. The new table uses zero GF(2) masks and labels0 for allowed/unknown or128 for rejected. It adds a necessary coefficient condition without changing any global squareclass equation. The table has at most `p*#E(Fp)` entries, rather than a quadratic table over an unnecessarily large rectangular period. In the default case M=104,h=1,lambda=74 for both supplied torsion cosets. Existing native integer, state, explicit-point and output caps remain unchanged.

## Body-square lift

The original cuboid map has

```text
z = (x²-B)/(2y),
z²+c² = F(x,y)/(4y²),
F(x,y) = (x²-B)² + 4c² y².
```

For a true cuboid, F must be a rational square. At a unit-y local point this is the ordinary integral square condition. If F is nonzero modulo p, its quadratic character already decides local squareness; a square unit has a lift modulo p². If F is zero modulo p, a square modulo p² must itself be zero modulo p².

Along the invariant tangent,

```text
dF = 8y [x(x²-B)+c² f'(x)] dt.
```

For a nonsingular zero and a local point `(P0,k)`, the required equation is

```text
F(sigma(P0))/p + dF(sigma(P0))*k = 0 (mod p).
```

A unit derivative retains exactly one of the p lifts. Singular lifts and unresolved/nonunit cases survive. At a finite two-torsion reduction the denominator is nonunit, but the numerator is a square unit under the good-reduction hypothesis, so it is retained. Formal-infinity points also pass. No existence claim follows from an allowed local lift; every survivor still faces the original exact rational and integer square tests.

A concrete default-curve control has base point `(2,5)` modulo13. The lift `(2,161)` modulo169 has F=26 and is rejected; the lift `(132,83)` has F=0 and is retained. These are local controls, not perfect cuboids.

## Verification and measurement

[lift_review.json](lift_review.json) records:

- All195 finite affine points modulo169 matched direct enumeration; including the13 formal-infinity classes gives208 local points.
- All4,096 base-section cocycle associativity cases passed, and208 local points satisfy the proved period bound.
-676 independent exact Fraction points matched the ring group and body predicate, including121 nonzero formal-chart occurrences and144 rejected nonzero coefficient occurrences.
-64 native integration cases matched independent exact-point-filtered coefficient sets: original/doubled directions, both torsion offsets, cyclic/full original images, one-block off/on and first/last insertion. They contain2,456 nonzero survivor occurrences.
- A singular negative control retains52 otherwise nonsquare ring points as UNKNOWN; bad reduction at17 is bypassed.

The existing nine driver regression controls also pass. The mathematical core received a bounded independent static review; the group law, formal parameter sign and derivative formula were checked separately. The C++ executable is the unchanged previously tested native engine.

For a clean full-cost comparison, reserve the **exclusive** implementation lock:

```sh
flock -x /tmp/cuboid-nearmiss-impl-20260908-cpu.lock code/kroute/capped.sh 1 \
  nice -n 19 taskset -c 0 venv/bin/python \
  campaigns/20260906T011140Z/near_miss_optimization_20260908/geometry/benchmark_lift.py \
  --output NEW_BENCHMARK.json --repeats 3
```

The benchmark uses the actual driver, including Python startup, fresh tables, native processing, durable records and every emitted exact reconstruction. It compares off,p,p² on identical coefficient domains and refuses to describe pending or failed reconstruction as a completed fast search. Every coefficient omitted by p² is checked against the baseline's exact rejection result. The short/moderate cases use7 original finite images and bounds24/48; the closed case uses32 images and bound1,000,000. These are auxiliary constructive domains, not contiguous odd-edge intervals or a certified full Mordell–Weil basis.

### Final clean results

All27 alternating cold-driver runs passed, including all exact reconstructions. [Raw measurements and pins](benchmark_lift_clean.json).

| Case | Coefficients off → p² | Whole-process median off → p² | Exact reconstruction median off → p² |
|---|---:|---:|---:|
| H=24,7 finite images |18 →16|0.4454 →0.4608s|0.03003 →0.02864s|
| H=48,7 finite images |26 →16|0.7411 →0.4599s|0.28182 →0.02781s|
| H=1,000,000,32 finite images |2 →2|0.4290 →0.5161s|0.000096 →0.000077s|

The moderate case improves1.61× over the entire cold process,2.95× over the timed driver body, and10.13× over exact reconstruction alone. The component ratio must not replace the whole-process ratio. The short case is3.5% slower; the closed case is20.3% slower and retains the same two degenerate origins. Prime-only mode retains exactly the unfiltered coefficient sets. The new table adds lattice work, so no unconditional default enablement is warranted by these samples.

The primitive body-square lift is useful when it removes expensive nonzero survivors; it is unnecessary for the default doubled-generator images and unhelpful for already-closed boxes. Enabling it for another fibre or domain should be supported by that domain's complete-cost measurement. No10× whole-job, interval-search or GPU multiplier is established here.

## Installation package

`source_bundle_manifest.json` pins the native source, base table preparation, driver, prime-square module, wrapper, executable, build metadata, reviews and finite replay fixtures. `dependency_manifest.json` lists the required interpreter, SymPy, C++ runtime and repository-relative support files. Preserve the directory layout on a trusted project host so the live-fibre gate continues reading the current canonical list. The generic native executable uses no CUDA or architecture-specific compile flag; rebuild where the host's C++ runtime is incompatible.

The prepared fixtures are completed control inputs, not new search coverage. They contain both torsion offsets for the short original-generator p² case and their expected coefficients/exact classifications. Real jobs should use `geometry_job.sh`, which prepares fresh tables and rereads the live list. Installation does not start a service, modify `CURRENT_ENGINE.json`, credit the odd-edge ledger or launch additional searches.
