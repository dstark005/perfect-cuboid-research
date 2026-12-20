# Exact correlated-rotation campaign

The 16-hour Z840 production run is launched and independently checked live.
No perfect cuboid has been found in the startup receipts. The mathematical
question and full derivation are in [RESEARCH_REPORT.md](RESEARCH_REPORT.md).

## Live access and runtime

- Dashboard: <http://192.0.2.1:8800>.
- Start: **2026-09-14 03:17:38.709912 UTC**, or Sunday September 13,
  **10:17:38 PM CDT**.
- Hard deadline: **2026-09-14 19:17:38.709912 UTC**, or Monday September 14,
  **2:17:38 PM CDT**.
- Remote directory: `/home/researcher/cuboid_novel_exact/20260914/RUN_01`.
- Controller: `cuboid-correlated-rotation-20260914-v1.service`.
- Dashboard: `cuboid-correlated-rotation-dashboard-20260914-v1.service`.
- Forty-four worker processes, affinity one distinct physical core each,
  logical CPU IDs 0–43, Nice10. The controller has a 96-GiB memory cap.
- No GPU workload was started or altered. The legacy coordinator remains
  active and untouched. No other production job was killed.

The controller enforces 57,600 seconds. Its systemd safety guard is 57,900
seconds, allowing bounded cleanup rather than another five minutes of search.
The original deadline survives a resume. Only completed cofactor receipts
receive coverage credit; interrupted tasks remain OPEN. A candidate stops
the owned workers for independent original-equation verification.

The apparent unused CPU bars in htop are Hyper-Threading siblings, not unused
physical cores. The actual topology pairs logical CPUs `(0,44)`, `(1,45)`,
through `(43,87)` on the same physical cores. IDs 0–21 span the first socket,
and 22–43 the second. All 44 selected IDs have distinct `(socket,core)` pairs.
The independent live audit measured approximately 43.96 CPU-core equivalents
busy during its sample. Eighty-eight workers would share these same 44 cores;
their throughput has not been benchmarked and no automatic doubling is claimed.

## Explicit structural domain

There are **13,431 distinct cofactor tasks**, not 13,431 individual cuboids:

1. Every sorted three-prime subset of the 24-prime pool
   `1009,1013,1021,1033,1049,1061,1069,1093,1097,1109,1117,1129,
   1153,1181,1193,1201,1213,1217,1229,1237,1249,1277,1289,1297`,
   at the six ordered exponent patterns `(8,8,8)`, `(8,9,10)`, `(16,16,16)`,
   `(16,17,18)`, `(24,24,24)`, and `(24,25,26)`: 12,144 tasks.
2. Every four-prime subset of the first 12 pool primes, each exponent four:
   495 tasks.
3. Every five-prime subset of the first 12 pool primes, each exponent two:
   792 tasks.

Six three-prime tasks are followed by one task from each broader-support
stream while those finite streams last. All cofactors have 31–234 decimal
digits and exceed both the reported historical cofactor cutoff 11,000,000
and the reported historical complete body bound 2^53. Neither historical
computation was independently replayed here.

A completed cofactor m resolves every primitive cuboid with body D=m*p,
prime p not dividing m, including p<m. There is no scan limit on that prime:
the shared rotation equation solves for it. All three partner configurations
and permitted allocation branches are retained. Every cofactor exponent is
at least two, so p is the body's unique exponent-one prime. Consequently
these prime-branch body families are mutually disjoint, including across
the three cohorts.

Composite rotation norms and zero-angle lifts are also checked for actual
witnesses, after the external-prime support masks. This does not cover all
composite allocations or all possible cancellations. No complete odd-edge
interval, largest-edge bound, or count of newly excluded odd edges relative
to every prior theorem/search is claimed. Potential recovered body lengths
can have hundreds of digits; D<4m^3 bounds a recovered finite-slope candidate,
not every body in a searched size interval.

## Measured work and queue sizing

The Z840 pilot ran 44 copies of one already-controlled exponent-eight task
concurrently. Every copy completed the same 4,113,600 quadratics and rejected
the same 336 degenerate norm lifts. The total was **180,998,400 quadratics in
14.5624 seconds**, about 12.43 million per second across the machine. These
were repeated technical controls, with **no new-coverage credit**.

A separate 45-second exponent-24 cost control processed 6,316,032 quadratics
on one core and remained **OPEN**. Its peak resident memory was about 174 MiB;
its partial rate was about 140,000 quadratics per second. Later branches and
all-core clock behavior may differ. The large-integer costs plainly prevent
using the easy-task rate as a reliable full-campaign estimate.

An independently proved orbit-count formula gives the exact mandatory number
of quadratics for each completed task. Put
N=prod(2e+1), K=prod(24e−4), and F=2^r. Then

\[
Q_{EEE}=(K-3FN+3F)/4,\quad Q_{EEC}=(K-F^2)/8,
\quad Q_{CEE}=(K-F^2-F(N-1))/4.
\]

The entire backlog requires **775,109,548,224 quadratics** if completed by
this kernel. A 16-hour run is expected to finish a subset, not the whole
manifest. No forecast is inferred from the initially fast completed tasks.
The exact domain actually completed is the set of accepted task IDs.

The formula and Burnside proof are in
`research/body_cofactor_audit_20260913/QUADRATIC_COUNT_LEMMA.md`.
`audit_completed_receipts.py` independently checks these branch counts,
source and receipt hashes, the cofactor, time window and duplicate handling.
It imports neither the search kernel nor the controller. This is an additional
whole-loop accounting certificate, **not** a second evaluation of every
production integer square test.

## Startup validation and retained evidence

The frozen mathematical worker passed ten independent complete intermediate
configuration/root-set comparisons, with the modular square sieve both on
and off. The audit includes higher exponents, nonempty norm lifts, exact
circle sets, degeneracies and exceptional branches. A separate binomial
construction reproduced all 4,913 labels at exponent pattern (8,8,8).

Operational tests passed 17 lifecycle groups and 15 dashboard groups.
Two actual kernel tasks had identical complete intermediate outputs under
direct and multiprocessing execution. Tests cover source corruption,
duplicate receipts, false hits, crashes, deadline expiry, owned-descendant
cleanup, preservation of an unrelated sentinel process, and resume without
extending the clock. No positive cuboid fixture is available; none is invented.

At **2026-09-14 03:22:38 UTC**, the independent live count audit accepted
**55 completed cofactor receipts** with **1,758,665,440 mandatory quadratics**.
All 44 workers were active, and the dashboard reported no errors or findings.
This is a dated startup checkpoint, not the final 16-hour result.

Evidence files:

- `LIVE_OPERATIONS_AUDIT.json`.
- `REMOTE_RECEIPTS/pilot/LIVE_COUNT_AUDIT_01.json`.
- `REMOTE_RECEIPTS/pilot/E8_44_CORES.json`.
- `REMOTE_RECEIPTS/pilot/E24_TIMED_COST.json` (OPEN).
- `CPU_CAMPAIGN_TEST_CERTIFICATE.json`.
- `BODY_CAMPAIGN_INTEGRATION_CERTIFICATE.json`.
- `DASHBOARD_TEST_CERTIFICATE.json`.
- `research/body_cofactor_audit_20260913/WORKER_INDEPENDENT_AUDIT.json`.

The manifest SHA256 is
`fe7ee960acf05600ead10e596ba12c02bd72369e7df5e658fce3cf4654562281`.
The mathematical worker SHA256 is
`6b72c856ca86ede05c45b341aa1a2c4ff82a1d2efbc4d96f88b08b1d85d23486`.
Full runtime/source pins are in `CAMPAIGN_MANIFEST.json` and the public
dashboard configuration. Frozen production source must not be edited in place.

## Reproduction and next operation

The dashboard shows completed-task counters, separate per-worker partial
progress, the exact deadline and a visible error/candidate state. Browser
audio is opt-in using **Enable verified-hit sound**. Only a standalone
verification of all four original equations permits VERIFIED_CUBOID.

For one cofactor locally:

```sh
python3 -B research/novel_exact_search_20260914/body_search.py --factors 1009:8,1013:8,1021:8
```

For read-only live collection:

```sh
python3 -B research/novel_exact_search_20260914/deploy.py status
python3 -B research/novel_exact_search_20260914/deploy.py collect
```

After the deadline, run the independent completed-receipt auditor on the
remote base, collect its report and the controller's final session receipt,
and report exactly the completed factor tuples. Do not count OPEN attempts
or project a complete odd-edge interval. A tiny UI-only carryover can show
the previous task's phase until the next new-task progress callback; it never
changes completed coverage counters.
