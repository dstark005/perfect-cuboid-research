# Independent campaign mathematics and coverage audit

Date: 2026-09-06 UTC. Campaign `20260906T011140Z`. No GPU or remote jobs were run by this review.

**Mathematical go decision:** start the new odd-edge ledger at **25,000,000,000,001**, use the repaired campaign engine, and credit only completely accepted, disjoint odd intervals. The optional body target bound is **D > 9,007,199,254,740,992 = 2^53**. Deployment, final hardware calibration and service health are separate operational checks owned by the campaign coordinator. This report does not assert that a perfect cuboid exists or that any new interval is already complete.

## Published boundary and scope

Matson reports the exhaustive odd-edge bound 25 trillion and smallest-even-edge bound 500 billion in [Results of computer search for a perfect cuboid](https://unsolvedproblems.org/S58.pdf). The hosting site's [February 2015 update](https://unsolvedproblems.org/index_files/WhatsNew.htm) independently records the raised 25-trillion bound. These are reported external computations; this campaign has not recomputed them. The cutoff is even, so either strict-bound wording gives the same next odd input.

The project author's [17 October 2018 completion announcement](https://www.rechenkraft.net/forum/viewtopic.php?f=56&start=216&t=11559) and the [official news archive](https://www.rechenkraft.net/yoyo/all_news.php) report completion through body diagonal 2^53. The latter records the third batch's 597,095 workunits. The proposed body gate explicitly depends on this external result.

Web verification on 6 September 2026 found no later primary report establishing a larger exhaustive **whole odd-edge interval** or **whole body-diagonal interval**. This is a bounded literature check, not a claim that every search worldwide is known. Later work includes the [2024 de Grey–Gibbs–Helm algorithms and aspect-ratio restrictions](https://arxiv.org/abs/2401.06784), and an [April 2026 preprint reporting 1,072 specific excluded master-tuple fibres](https://arxiv.org/abs/2604.28072). These have different parameter domains; their existence prevents any assertion that all large parameterized families are unvisited. This campaign does not import those newer fibre claims as filters.

## Why the odd-edge search is complete in its stated domain

Normalize an integer perfect cuboid by the gcd of its edges. Two odd edges would make their face square 2 modulo 4, while three even edges contradict primitivity. Thus every primitive solution has exactly one odd edge x. Equal positive edges are impossible because their face would require an integer multiple of sqrt(2).

If x^2+s^2=h^2 with x odd and s positive, set u=h-s, v=h+s. Then u,v are positive odd integers, uv=x^2 and u<v. Conversely every such divisor pair gives s=(v-u)/2 and h=(v+u)/2. Hence

`S_x = {(v-u)/2 : uv=x², 0<u<v}`

is the complete, unique partner list. A primitive perfect cuboid with odd edge x exists exactly when positive y,z,c belong to S_x, y<z, gcd(x,y,z)=1, and y²+z²=c². Membership of c supplies the fourth square x²+c²=D². There is no ordering restriction requiring x to be the smallest edge.

For x=product p^e and divisor exponent f, p divides the partner precisely when 0<f<2e. Disjoint partner masks are therefore exactly gcd(x,y,z)=1. Modular-square and divisibility tests are necessary predicates; a genuine equality survives low-64 arithmetic. Every colliding target label must remain available for exact reconstruction.

The automatic omega(x)>=3 exclusion relies on the project's independently checked Theorem R2 and the prime-power case, as recorded in [elimination ledger E10](../../ultimate_gpu_sieve/ELIMINATION_LEDGER.md). It is not attributed to Korec's distinct body-diagonal theorem. The exponent-one largest-prime balance gate is the conservative, overflow-safe necessary inequality proved in [the interval mathematics report](../../reports/INTERVAL_GPU_MATH_2026-09-05.md). Both are body-dependent and apply only to full-cuboid mode; control, planted and diagnostic modes bypass them.

## Exact body gate and arithmetic limits

Only target insertion is restricted. For target c, test x²+c²>2^106. If c has a nonzero high word or c>=2^53, it passes immediately because x>0. Otherwise x<2^47 and c<2^53 make the sum less than 2^107. The device's two-word square/add/carry comparison is exact. Partner arrays remain complete even when a partner fails the target test.

[The independent arithmetic control](math_coverage_review.json) checked 20,060 boundary/random cases against unrestricted Python integers. Its x=32,985,348,833,265 fixture has a valid small partner whose associated diagonal lies below 2^53, alongside a large eligible partner, exercising the reason those roles must stay separate. The source agent additionally records 144,480 device comparisons and bypass controls in [campaign validation](code/campaign_sieve_validation.json).

For x<2^47, each partner is at most (x²-1)/2<2^93. Coordinates fit 128 bits and exact squared norms fit 256 bits. There are at most 11 distinct odd prime factors, since the first 12 odd primes have product exceeding 2^47. The existing giant arena has a stricter capacity boundary: its first overflow is x=100,179,964,819,935. Keep the current campaign below that boundary unless a separately validated fallback/arena change is introduced. Any F or overflow is incomplete work, never negative coverage.

## Archived coverage cannot advance this campaign's starting frontier

The snapshot contains 375 V100 completion rows, 125 per lane, internally contiguous over [27,500,000,000,001,29,000,000,000,001), representing 750 billion odd inputs. All checkpoints pin source SHA256 `b6dd0c9e8626bd2b3d013ed4e3eaa02400f97891a3a155e947941b4d37ac08f6`; the archived file matches that hash and contains the old `(packed>>16)<=oa` tie-break. Its truncated giant index can omit valid primitive pair tests when the original index exceeds 65,535. The earlier [concrete omission audit](../../reports/SPEEDUP_ODDEDGE_SUPPORT_2026-09-05.md) documents the defect.

Consequently **zero of those 375 rows is imported as new complete coverage**. This does not say every historical operation was wrong; the affected tail could be repaired separately with an explicit certificate. No such repair certificate is supplied here. Boundary/elliptic-family jobs from the shutdown catalogue also do not certify a contiguous odd-edge interval. Exact snapshot hashes and endpoint checks are preserved in [math_coverage_review.json](math_coverage_review.json).

## Completion and witness requirements

Each job is [x0,x1), both endpoints odd, with exact count (x1-x0)/2. Only accepted complete jobs advance the union; retries are identified by immutable job and lease tokens and are never credited twice. A later finished chunk cannot bridge a gap. Interrupted, stale or failed attempts earn zero coverage. Expired completions are preserved in quarantine before recovery.

The independent [GMP verifier](code/verify_cuboid_gmp.cpp) parses unrestricted strict decimal edges and checks all four squares using `mpz_sqrtrem`; exit 0 is reserved for an actual perfect cuboid. Its arithmetic selftest deliberately returns 10. [Verifier review](verifier_review.json) includes malformed input, known near-bricks, 1,000-digit controls, and independently computed Python results. No true cuboid positive fixture is known.

The [worker](code/campaign_worker.py) persists every raw P/F record before interpretation, saves a Python exact pass before GMP/API waits, sends a pending global alert, verifies the identical full seven lengths with GMP, then saves and alerts VERIFIED or DISAGREEMENT. It pins engine/verifier hashes, holds process/GPU singleton locks, kills its own engine on lease loss/timeout, and requires exact final range/count/probe summaries. [Sixteen marked loopback controls](worker_review.json) passed without GPU access or fabricated PC confirmations, including transient network recovery, stale-lease quarantine, blocking hash rejection, timeout, malformed output and duplicate-worker prevention.

The [actual HTTP coordinator/worker integration](protocol_review.json) now passes normal completion, a rejected Euler-brick P probe, F failure with zero coverage, and live stale-lease recovery/restart. All fixtures use a marked test campaign and fake engine; no production coverage was changed. Root reran this integration after the coordinator's final update. The latest passing record pins worker SHA256 `4a42f43aa2659d63941a4e4891597adb887ec1498c27e3cffb36f29fbe40e430` and coordinator SHA256 `a655286b9bfc1b14b043b84600167a50fced724751994d190cd70245333e6ea8`.

Operational handoff scope: final per-host binary hashes must match config. The source agent reports that all four remote GPUs passed selftests, light/wide-medium positive controls, giant positive controls, and 144,480 direct body-gate device checks each. Emitted positive controls were checked with Python and GMP as probes, not perfect-cuboid witnesses. The deliberate output-overflow GPU control was run locally; it was not repeated remotely. Campaign source SHA256 remains `71ac39b7902d80467fc6549ca3447bd04d45822daf21cdd3176ede930fcbaf62`. Root owns the final hardware go decision. Production alerts must retain full seven lengths and raw artifacts even if either independent verifier or the network fails.

The planned campaign interval is [25,000,000,000,001,50,000,000,000,001): **12,500,000,000,000 odd inputs**, subject to a ten-day maximum deadline. The endpoint is below the current giant-arena boundary. If the deadline arrives before the interval is complete, report the exact accepted contiguous frontier and any completed intervals beyond gaps; do not equate the target with achieved coverage.

The independent [launch-audit review](live_audit_review.json) corrected two summary-validation false positives and made every SQL audit query read the same immutable online backup. Eight marked controls pass, including a deliberately changed live ledger during the simulated audit, nonzero flags, mismatched probe totals and mismatched pinned build hashes. This checks the audit implementation without accessing real services or GPUs; actual first-chunk launch results are recorded separately by root.
