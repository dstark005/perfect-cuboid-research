# Native exact cofactor family engine

Isolated auxiliary engine; no live worker, GPU source, or coverage ledger is
changed by these files. Requires a C++17 compiler, GMP, and GMP C++ bindings.
It is intended for trusted CPU hosts; it is not a rental worker deployment.

The complete stated domain is an odd **exponent-one** outside prime P:

`x=R*P`, `gcd(R,P)=1`, `x0<=x<x1`, and body diagonal strictly above
`body_min`. R is supplied as a complete, validated prime factorization.
The only supported body minima are0 and2^53. Results never claim coverage
of other R, repeated outside prime powers, or a physical odd-edge interval.

## Algorithms and independent switches

The baseline generates every support-compatible endpoint or mixed
quadratic. The proved universal gate `P²<2R²`, mixed-form restriction
`P<R`, negative-discriminant target ordering, and target-only body bounds
are common to every mode. All coefficients, rational roots, square roots,
and length reconstruction use exact GMP arithmetic. Supplied and recovered
64-bit primes use the established seven-base deterministic Miller–Rabin
test, with exact128-bit modular products.

* `--annulus 0|1`: in `R<=P<sqrt(2)R`, replace the third endpoint-divisor
  loop by the exact lookup `B_k²=B_i²+B_j²-1`. The baseline already skips
  coefficients other than1 in this annulus, so comparisons do not charge
  unnecessary square roots to the reference.
* `--sieve-bound 0|31|101|251`: trial-discover primes in primitive endpoint
  sum norms, compute their exact valuations, and intersect target residue
  bitsets for each odd valuation. Unknown residual factors are left
  unsieved. This does not factor arbitrary norms or assume independence
  of residue conditions. The mixed-form search remains complete.

Both switches can be enabled together. The optional sieve may lose on a
small annulus because its preparation exceeds the remaining search work;
the comparison driver reports each mode separately.

The body gate retains the whole physical form pool. For a target endpoint
its doubled body diagonal is `B*P²+A`; for a middle target it is
`P*(A+B)`. These are monotone in positive P. A target can be omitted over
a parameter interval only when its value at the upper bound is at most
`2*body_min`. Every recovered root also receives the exact body test.

With `body_min>0`, completeness of these bounds is claimed only for the
stated **odd integer prime-P family**. Clearing denominators or normalizing
an extra rational/even parameter can change its integer body height; the
body-filtered run does not promise coverage of those bonus roots. Use
`--body-min 0` to avoid this height restriction when inspecting such bonus
roots, still within this solver's stated forms and parameter subintervals,
not as a global rational-point enumeration. Any retained nondegenerate
root is independently verified before it is called a cuboid.

## CLI

From the project root, after building:

```
campaigns/20260906T011140Z/math_optimization_20260907/family/family_engine_generic \
  --factors 3:2,5:1,7:1,11:1,1423:1 \
  --x0 33500000000001 --x1 50000000000001 \
  --body-min 9007199254740992 --annulus 1 --sieve-bound 0 \
  --candidate-log /absolute/owned/job-directory/candidates.jsonl
```

Arguments use strict unsigned decimal syntax. x0 and x1 are odd, with x0
inclusive and x1 exclusive; both must lie below2^50. R must be below2^50.
The source supports at most8192 endpoint divisors; the default limit is4096.
Default limits are100million tested templates,10million compatible-pair
visits,100000 diagnostic roots, and120seconds wall time. Lowering a limit
cannot certify an empty family: a reached limit produces an incomplete
record and nonzero exit. The norm cache evicts after100000 entries,
affecting only reuse. The caller should additionally impose an OS memory
and process-time cap.

`--audit-roots 1` includes sorted exact rational-parameter diagnostic
records. They include nonempty degenerate controls within the integer-prime
parameter subintervals searched. They are not a claimed enumeration of
all rational points or all rational P.

Stdout is JSON Lines:

* `type=RESULT,status=complete`, exit0: the stated family/predicate is complete.
* `status=incomplete`, exit2: invalid input, resource exhaustion, arithmetic
  failure, output error, or an unhandled identity. Never credit coverage.
* `status=not_applicable`, exit4: fixed-x dispatch refused its scope.
* `type=VERIFIED_CANDIDATE` followed by `status=found`, exit42: exact positive
  seven-length witness; the job stops immediately and is not credited as
  completed work.

Result records include the source bundle hash, effective P bounds, both
switches, body minimum, operation counts, exact diagnostic root count/hash,
wall time and `CLOCK_THREAD_CPUTIME_ID` time. The hash is a diagnostic
checksum, not a proof; controls compare complete root sets.

## Witness handling

The library requires a candidate callback before beginning a search. Every
nondegenerate root is reconstructed and checked against all four original
square equations with GMP, normalized by the gcd, then passed to the
callback. The callback returning does **not** continue the search: the
library throws `Found` immediately.

The CLI independently rechecks the seven lengths at the persistence
boundary, appends the complete decimal record to a regular non-symlink log,
fsyncs the file and parent directory, then emits/flushed stdout. New logs
have mode0600. A log failure emits the full record to stderr and fails;
a broken stdout pipe retains the durable file and fails. SIGPIPE is ignored
only in this standalone process. No perfect cuboid is fabricated for tests:
positive persistence fixtures are explicitly marked `TEST_RECORD`.

## Fixed-x integration interface

`cuboid_family::fixed_x_annulus(x, factors, callback, statistics, limits,
body_min)` in `family_engine.hpp` validates the complete factorization and
applies only when its largest prime has exponent one and
`R<=P<sqrt(2)R`. It constructs a family interval containing exactly that x.
It returns `Dispatch::complete` only after that fixed x is completely
searched, `not_applicable` for other valid inputs, and throws for a resource
or arithmetic failure. A missing callback can accompany a not-applicable
query, but an actual search requires a callback. Each Engine is single-use;
all caches and counters belong to its job instance.

A future CPU caller must keep existing ownership bookkeeping, use its
common candidate-output mutex and durable verifier callback, and leave a
failed or not-applicable x with the established complete fallback. Do not
credit selected R-family certificates through the contiguous coordinator's
range-completion endpoint. No integration is performed here. The current
GPU owner is independently testing fixed-x annulus processing.

## Build and verification

All local CPU-heavy work during campaign benchmarking must use the shared
coordination lock and the requested cap/affinity:

```
code/kroute/capped.sh 1 nice -n 19 taskset -c 0 \
  flock -s /tmp/cuboid-math-20260907-cpu.lock \
  venv/bin/python campaigns/20260906T011140Z/math_optimization_20260907/family/build.py
```

`build.py` supports generic, Tiger Lake, and Broadwell targets; do not run a
host-specific binary on a CPU lacking its required features. The default
generic executable plus GMP is the standalone installation artifact.
`build.py --sanitize` produces ASan/UBSan controls. Build manifests pin both
engine sources, compiler flags, and each executable hash. No CUDA compiler
or GPU is used.

`review_native.py --exe PATH` compares independent Python Fraction root
sets against all four native modes and tests invalid inputs and budget
failures. `review_boundaries.py` exercises actual persistence helpers,
10001 exact primality comparisons, a valid fixed-x dispatch, missing/symlink
paths, rejection of a near cuboid, and broken stdout pipes. The actual
Euler brick `(117,44,240)` is a required negative perfect-cuboid control.

For a clean benchmark the campaign owner should hold the **exclusive**
coordination lock around `compare_modes.py --exe PATH --output NEW.json`.
Default cases include the actual-range R4930695 annulus and complete
lower-P families R20644155 and R9460605 over33.5T–50T, all with body minimum
2^53. The driver charges preparation, checks mode-to-mode result equality,
and records both native CPU/wall and full process wall time. It labels any
sample that reaches its iteration cap before the requested CPU duration.
These are family computations, not a GPU rate or whole-interval speedup.

Proof provenance: `research/orders_20260907/cofactor/COFACTOR_REDUCTIONS.md`
and its independently replayed exact controls. The initial implementation
is new; it does not alter `CURRENT_ENGINE.json` or its pinned sources.
