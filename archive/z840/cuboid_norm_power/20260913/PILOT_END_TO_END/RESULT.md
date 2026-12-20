# End-to-end44-core degree-pooled benchmark and independent certificate

2026-09-13. All44 copies completed. This benchmark repeats ONE nine-degree
input pool; it receives **zero distinct search credit**. No unrelated
workload or existing production search was stopped or altered.

The final engineSHA7be4b135... first passed byte-for-byte comparison with
the independently constructed large-evaluation-point input. This engine,
the frozen audited native scanner, and a fresh bounded benchmark harness
were deployed to `/home/researcher/cuboid_norm_power/20260913/PILOT_END_TO_END`.
Previous pilot directories were preserved.

## Precisely measured work

Each of44 processes, pinned to its own physical CPU0 through43, processed
all degrees8 through16 for shifts{0,...,7}, targetQ=t^2-2, and the fixed
seven multipliers. Every degree performed actual Python fingerprint
generation, binary writes/fsync, native scanning, full verification of
any collision, and durable JSON evidence. Inputs were regenerated for
every copy; no precomputed fingerprint table or native result was reused.
Each worker had a120-second wall limit and scoped child cleanup; none
timed out.

| Quantity | Measurement |
| --- | ---: |
| Degrees per repeated pool | 9 |
| Pair slots per pool | 1,688,330,895 |
| Completed repeated pools | 44 |
| Total repeated pair slots | 74,286,559,380 |
| Entire44-core batch wall time | 32.821608 seconds |
| Aggregate measured throughput | 2,263,343,067 pair slots/second |
| Measured pool throughput | 4,826.089 pools/hour |
| Collisions, discoveries, errors, incomplete degrees | 0 |

Median per-copy phase timings:

| Phase | Seconds |
| --- | ---: |
| Entire worker | 31.875710 |
| Python generation including binary output/fsync | 2.103078 |
| Native invocation including native-output fsync | 29.687882 |
| Collision-verification loop (zero candidates here) | 0.000013 |
| Separately timed metadata/verification-record storage | 0.057364 |

These phase medians need not sum exactly. The storage phase excludes its
own receipt writes and final-summary writes; those costs ARE included in
the overall end-to-end wall time. Remaining directory/process/import/
receipt overhead is not disguised as kernel work. Worker wall times
ranged31.525 to32.648seconds.

## Independent final audit

`verify_end_to_end.py` independently reconstructed ALL NINE fingerprint
arrays using direct unrestricted-integer products and global-ID decoding,
without calling the engine's allocation or modular-evaluation routines.
It verified45,926 original through-edge square identities. It then checked
all396 retained binary inputs against those independent arrays' hashes,
alongside every generation/native/verification/receipt record and its
parameters, completeness, counts and source pins. All115,928,736 input
bytes matched. All44 candidate arrays agreed degree by degree; all were
empty. The audited native loops themselves were not rerun yet again.

The independent audit passed in0.636seconds and is recorded in
`INDEPENDENT_FINAL_AUDIT.json`. All2,513 inputs, sources, receipts and logs
were copied back to the local `REMOTE` subdirectory without removing
remote evidence.

## What an eight-hour estimate can honestly mean

At the measured rate, eight hours corresponds arithmetically to about
38,609 repetitions of this E8 nine-degree workload. This is a calibrated
work-budget reference, NOT an established throughput for every other
anchor, target, degree or coefficient size, and not an odd-edge bound.
Production should retain wall limits and checkpoint completed templates;
its completion forecast must allow overhead and target-dependent collision
cost. A25,000-30,000 E8-equivalent-pool initial budget would leave about
22-35percent of the measured eight-hour capacity as headroom, if its
operation counts and collision behavior remain comparable.

Do not extend this estimate unchanged to E9 or E10. Their label counts
and quadratic pair counts increase sharply; calculate each configured
degree's exact N*(N-1)/2 and charge it against the measured work budget.
Likewise, nonzero collision pools can require substantial exact arithmetic
beyond the zero-collision verification timing measured here.

## Frozen code and receipts

EngineSHA256:
`7be4b1358a809d9edc35e6a84f66090cb8fc05283df0055f99c6ba6723f6e815`.

NativeSHA256:
`dd9d7adcfbe8414b2166e14a2ce7cee55c020d9609d4028c6209d3114946725c`.

Full timings are in `REMOTE/FINAL.json`; configuration/source provenance
is in `REMOTE/MANIFEST.json`. This is a completed engineering/coverage-
integrity benchmark, not a claim of a perfect cuboid or a new infinite
bounded-defect family.
