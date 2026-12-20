# Exact six-length auxiliary module

Implemented and validated, with both post-construction optimizations **disabled
by default**. They lost the matched one-core test against direct GMP squareness.
This directory contains standalone CPU code and staged copies of two auxiliary
verifiers. It changes no live worker, GPU, canonical engine or search ledger.

## API and exact scope

`six_length.hpp` exposes these typed inputs:

| Type | Six supplied positive integer lengths | Missing length |
|---|---|---|
| `BodyKnown` | a,b,c,dab,dac,dbc | body diagonal |
| `FaceKnown` | a,b,c,dac,dbc,D | face diagonal dab |
| `EdgeKnown` | a,b,dua,dub,dab,D | edge u |

`Checker` first validates positivity, primitive gcd of all six lengths,
bit capability, and every required known identity. The optional product-G
square stripping and prime-square sieve use exactly the proofs in
`research/nearmiss_catalogue_20260908/math/GENERALIZED_SIX_LENGTH_GCD.md`.
No empirical blocker conjecture or family exclusion is used.

`screen()` returns `passed`, `rejected`, `invalid`, or `incomplete`.
`passed` means only that necessary conditions passed. `evaluate()` also performs
the exact GMP square test and reconstructs and rechecks all four cuboid
equations. A real positive result invokes a mandatory durable callback and
then throws `Found`, stopping further work; callback failure propagates.
The CLI preserves all seven lengths with source and input identity, fsyncs
the candidate log and its directory, then prints the record. It exits42 after
a preserved witness. No perfect cuboid is known or fabricated in the controls.

Default options are `strip=false`, `prime_bound=0`. Prime bounds through131
are supported. The CLI caps each known length at131072 bits, with a default
65536-bit limit; oversized or invalid inputs yield an incomplete result, never
a successful empty-search receipt. `normalize()` is an explicit helper; a
nonprimitive input is not silently accepted by `Checker`.

The C ABI `cuboid_aux_screen` in `auxiliary_c.cpp` returns0 for a necessary
pass,1 for a proved rejection,2 for invalid input/options, and3 for incomplete
capability. Its immutable table cache is bounded and thread-safe. It does not
claim or emit verified witnesses; callers retain their exact final verifier.

## Standalone operation and reciprocal closure

The native input format is one line per record:

```text
record_id B a b c dab dac dbc
record_id F a b c dac dbc D
record_id E a b dua dub dab D
```

Example, using a fresh working/output location:

```sh
builds/generic_v2/auxiliary_check \
  --input inputs/rathbun_body_failure.six --mode direct \
  --candidate-log work/verified_candidates.jsonl
```

Modes `gcd`, `p2`, and `combined` independently enable the tested options.
For the p² modes, `--prime-bound 131` is the default selected bound.
`--records 1` emits individual result records; summaries always declare zero
global interval coverage. Invalid data, parser/capability failures and output
failures return exit3 without a successful completion receipt.

`--reciprocal 1 --closure-log NEW_FILE` checks each supplied Euler brick and
its normalized reciprocal `(bc,ac,ab)`, with the corresponding scaled face
diagonals. The ledger must be fresh, is private mode0600, and is fsynced after
each result. The two domains remain distinguishable by the reciprocal flag;
no odd-edge interval coverage is credited. This is a per-seed closure with a
self-image check, not a global catalogue deduplicator. A positive witness stops
the closure immediately.

The reciprocal construction is classical. No new-space claim follows merely
from generating an image. In particular, the reciprocal of the exactly
recognized Saunderson family is excluded by an existing theorem; the module
does not infer that every Euler brick belongs to that family, or automatically
apply an unprovided family certificate. Both original and image still receive
exact arithmetic checks.

## Staged integration

`stage_integrations.py` copied the frozen previous family and geometry sources
into `integrations/` and records original/output hashes.

- Family: `--aux-strip` and `--aux-prime-bound` are optional. The hook is reached
  only after three exact face checks. Invalid/capability outcomes retain the
  original final square test. The family algebra already imposes all four
  squares at this point, so this hook is an audit facility rather than a useful
  search reduction. Fixed-x dispatch explicitly rejects unsupported auxiliary
  toggle requests rather than claiming they were applied.
- Geometry: optional `--aux-strip`, `--aux-prime-bound` and `--aux-library`
  configure the pinned C ABI after rational Euler-brick reconstruction. The
  six known lengths are cleared to primitive integers first. Only C result1
  rejects; all other outcomes retain the original exact Python verification.
  Library/bridge hashes and enabled options are recorded in the staged plan.
  Existing immediate durable positive-witness handling is preserved.

The generator-side prime-power elliptic table work in the sibling `geometry/`
directory is a separate, earlier placement. This module's post-construction
losses do not measure that earlier method.

## Validation

The final native source bundle is
`409277e916a10fb2e1b5661b7ea65f962066ace9066493eaed59b058f625e35e`.
`builds/generic_v2/build_manifest.json` and the matching sanitized manifest
pin frozen source copies, exact compiler argv and binaries.

-16 native control groups passed on both normal and ASan/UBSan builds.
-12298 independent C-ABI/oracle cases passed, including2048 real body/face/
  edge/large records, malformed inputs, primitive and bit-capability failures.
- All four modes returned the same exact rejected record set and checksum.
- Reciprocal closure used a separate durable ledger; existing-ledger and
  missing-ledger failures were rejected.
- Five family runs preserved the same160 audited roots and all original
  counters.392 geometry comparisons across98 coefficient/torsion cases
  preserved decisions, including boundaries and invalid/capability fallback.
- A separate read-only mathematical review by the geometry agent found no
  blocker in the B/F/E mappings, square-factor proof, C ABI or reciprocal path.

Reports: `review_generic_v2.json`, `review_sanitized_v2.json`,
`review_integrations.json`. No actual perfect-cuboid-positive end-to-end test
is claimed; known near cuboids reject, generic large perfect squares pass the
square arithmetic controls, and the positive callback path is statically
checked and derived from the project's existing durable writer convention.

## Matched Tiger Lake result

The benchmark ran on the i7-11800H, one logical CPU0, under the1GiB cap and
the **exclusive** `/tmp/cuboid-nearmiss-impl-20260908-cpu.lock`. Each class has512
deterministic real records, including the large sample reaching1780-digit
edges. Three alternating-order rounds use a fixed repetition count chosen
from the direct baseline. The following medians include six-length validation
and norm preparation on every call:

| Cohort | Direct GMP, µs/check | G only | p² only | Combined |
|---|---:|---:|---:|---:|
| Rathbun body |0.749|1.142|0.882|1.251|
| Rathbun face |0.809|1.033|0.856|1.156|
| Rathbun edge |0.807|1.168|0.853|1.192|
| Large Peschmann sample |10.475|35.374|10.817|34.655|

Input parsing and table setup are additionally recorded as cold wall/thread
CPU totals, along with full process elapsed time. These inputs begin at six
already generated lengths; original Mordell–Weil point construction is outside
this benchmark. The result supports retaining direct GMP in the final
verification path. Candidate-count reductions from the earlier catalogue
analysis are not throughput gains.

Exact results and raw process outputs are `benchmark_generic_v2.json`,
`benchmark_generic_v2.raw.jsonl`, and `benchmark_summary.json`. The selectable
implementation remains available for future measurements; the default stays
off. All compilation/correctness commands used the shared CPU lock; all matched
timing used the exclusive lock. No GPU was run for this auxiliary work.
