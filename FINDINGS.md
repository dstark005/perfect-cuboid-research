# What the searches and proofs establish

For positive integer edges $x,y,z$, the four integers $x^2+y^2$, $x^2+z^2$, $y^2+z^2$ and $x^2+y^2+z^2$ must all be squares. An Euler brick satisfies the first three conditions. A perfect cuboid satisfies all four. Scaling preserves the equations, so the mathematical notes usually assume $\gcd(x,y,z)=1$ and denote the body diagonal by $D$.

**The project has no verified perfect cuboid and no proof of nonexistence.** The observations below distinguish completed computations, historical reports and mathematical proposals. Links go directly to the underlying records.

## 1. The odd-edge search

The two September ledgers cover successive odd inputs $x$ with a target body diagonal $D>2^{53}$. The [coverage argument](archive/z840/cuboid_campaigns/20260906T011140Z/math_coverage_audit.md) explains which reductions the implementation uses, including why the body threshold applies only to targets. Earlier published bounds enter as assumptions. This project did not rerun the smaller domain to establish them.

| Campaign and record | First odd input | Last accepted odd input | Accepted jobs | Odd inputs | Status |
| --- | ---: | ---: | ---: | ---: | --- |
| [September 6](evidence/odd-edge/20260906T011140Z.csv) | 25,000,000,000,001 | 49,999,999,999,999 | 29,573 | 12,500,000,000,000 | Complete |
| [September 9](evidence/odd-edge/20260909T012433Z.csv) | 50,000,000,000,001 | 65,309,939,486,391 | 14,269 | 7,654,969,743,196 | Paused at 61.24% |

Each CSV row covers the odd values in the half-open interval $[x_0,x_1)$. The exported job receipts form one contiguous sequence of **20,154,969,743,196 odd inputs**. The next unchecked odd input in this sequence is **65,309,939,486,393**. The second campaign had a planned upper endpoint of 75,000,000,000,001, exclusive. Its accepted receipts stop well before that endpoint.

Two modular probes survived the first screen. Exact integer square roots show why they failed. Both had integral diagonals on the faces meeting the odd edge. Neither had an integral diagonal on the remaining face or through the body. The [original numeric records and exact tests](evidence/odd-edge/probes.json) preserve the 64-bit words, decoded edges, floor roots and square flags. No accepted job reported an unresolved flag or fallback.

### What the audit can reproduce

The publication export checked both SQLite databases, matched accepted jobs to their completion receipts and checked the interval arithmetic. The [standalone checker](tools/check_archive.py) repeats the continuity, count and probe checks from the public files. It does not replay every GPU computation.

At export, 25,764 first-campaign logs and 12,164 successor logs matched their recorded SHA-256 hashes on the two available systems. A zero in the raw_hash_rechecked column means that the exporter did not match a local raw log. The [original September audit](archive/z840/cuboid_campaigns/20260906T011140Z/archive_20260909/raw_log_audit.json) records all 29,573 matches for the first campaign across the then participating hosts. See also the [original ledger review](archive/z840/cuboid_campaigns/20260906T011140Z/archive_20260909/ledger_audit.json), [GPU kernel](archive/z840/cuboid_campaigns/20260906T011140Z/code/campaign_sieve.cu) and [independent GMP verifier](archive/z840/cuboid_campaigns/20260906T011140Z/code/verify_cuboid_gmp.cpp).

The [final campaign and sampling status records](evidence/campaign-status.json) preserve the last reported counts. The separate near-miss recorder sampled 8,752 inputs, recorded 608 incomplete samples and had no pending candidates. These samples add no interval coverage.

## 2. Six integral lengths and the limits of prediction

The [larger catalogue](archive/z840/cuboid_atlas/20260914/RUN_01/catalog_final/catalog.jsonl) contains **1,471 distinct keys**. All 1,313 keys in the [earlier snapshot](archive/z840/cuboid_atlas/20260914/RUN_01/catalog/catalog.jsonl) also occur in it. Summing the two counts would double-count the earlier results.

| Class | Count | Interpretation |
| --- | ---: | --- |
| B | 635 | Euler bricks, with all three face diagonals integral |
| F | 499 | Face cuboids, with one face diagonal left out |
| E | 187 | Edge cuboids, with one edge left out |
| I | 150 | Imaginary-edge cases, retained as algebraic controls |

The checker reconstructs the squared-edge keys and repeats the integer identities for all four classes. None is a positive seven-length solution. The catalogue's “beyond” and “compatible” flags refer to the thresholds and rules in the [historical search code](archive/z840/cuboid_atlas/20260914/LAB/hunt_loop.py). Those thresholds changed during the project. The flags are unsuitable for claiming a new exhaustive interval.

The [ranking experiment](archive/z840/cuboid_atlas/20260914/RUN_01/PROGRAM.md) reported that, at a budget of 1% of tests on its larger sample, the neural model recovered 88.3% of the examples and boosted trees recovered 85.4%. At 0.1% the order reversed, with 45.2% and 52.2% respectively. These measurements concern finding examples of the relaxed problems. They provide no estimate of the probability of finding a perfect cuboid.

The [exact-lift census](archive/z840/cuboid_learning/20260914/RUN_01/audit/CENSUS_V2/CENSUS_FINAL.json) records 9,550,780 retained rows from 3,580 blocks. The [fleet training record](archive/z840/cuboid_training/near_miss_fleet_20260910/work/TRAINING_COMPLETE.json) describes 31,449,088 materialized rows in a separate experiment. Neither dataset contributes to the odd-edge count.

## 3. Independent search families

The units in these experiments differ. In particular, a template, a polynomial pair and a candidate edge are different objects.

| Experiment | Recorded result | Limit of the result |
| --- | --- | --- |
| [Pell constant-defect search](archive/z840/cuboid_pell_family/20260913/E5_campaign_279/FINAL.json) | 279 jobs, 1,489,641,296,364 pair slots, zero constant identities | Restricted fields, root-index sets, allocations and multipliers |
| [Norm-power campaign](archive/z840/cuboid_norm_power/20260913/CAMPAIGN_V1/run/FINAL.json) | 969 anchors, 395,761 templates, 14,465,203,221,783 pairs | All six collisions rejected. Three were constant maps and three had a common polynomial factor. See the [six verdicts](evidence/supplements/norm-verdicts.json) and [domain definition](archive/z840/cuboid_norm_power/20260913/CAMPAIGN_V1/code/COVERAGE.md). |
| [Correlated rotations](archive/z840/cuboid_novel_exact/20260914/RUN_01/code/RESEARCH_REPORT.md) | [5,441 completed tasks and 7,990 open](archive/z840/cuboid_novel_exact/20260914/RUN_01/run/STATUS.json) | The time limit ended the search. Open tasks receive no credit. |
| [Structural GPU search](archive/z840/cuboid_structural_gpu/20260913/work/status.json) | 22,100,465,484,840 endpoint pair slots on the first loaded batches | The [next](archive/z840/cuboid_structural_gpu/20260913_next8h/work/status.json) and [resumed](archive/z840/cuboid_structural_gpu/20260913_resume8h/work/status.json) windows were paused. Loaded batches cover only part of the parameter space. |
| [Quadratic Chabauty batch](archive/z840/kroute_out/BATCH_STOPPED_2026-09-01.md) | 16 of 45 targets attempted, zero complete verdicts | The search for non-torsion generators failed. The release preserves cylinder states, including capped states. |

## 4. From bounded scans to arithmetic restrictions

The [August ledger](archive/saunderson/CLAIMS.md), [attempt notes](archive/saunderson/attempts/) and [failed ideas](archive/saunderson/FAILED_IDEAS.md) document the early fibre-by-fibre approach. The [December review](research/cuboid_archive_bridge.md) revisits the torsion arguments and two parameterized families. The surviving August ledger ends before some claim numbers cited in September. A later reference to a number alone is insufficient evidence for that claim.

- **Prime obstructions.** The [local classification](research/cuboid_archive_patterns.md) identifies 3, 5, 7, 11 and 19 as the odd primes forcing at least one zero edge modulo the prime. The companion [density argument](research/cuboid_local_density.md) explains how finitely many local square tests can all succeed on bricks whose body sum remains a nonsquare over the rationals.
- **Denominators.** The [signed-sum scan](research/cuboid_lcm.md) reports that each pair of reduced denominator roots must have least common multiple greater than 3,000,000,000. The [mismatch audit](research/cuboid_cutoff_100m.md) excludes the tested initial range through 100,000,000. A universal reason for a candidate to lie in that range remains missing.
- **Rotations and ranks.** The [reciprocal frame](research/cuboid_reciprocal_frame.md), [map classification](research/cuboid_archive_maps.md) and [rank tests](research/cuboid_twin_ranks.md) constrain simultaneous rational points. The [dependence analysis](research/cuboid_dependence.md) identifies the unresolved step of forcing a dependent pair.

## 5. Finiteness, explicit bounds and remaining assumptions

The [finiteness note](research/cuboid_absolute_finiteness.md) argues from two cited preprints, including a low-genus curve classification. The [three-page paper](output/pdf/Perfect-cuboid-finiteness.pdf) gives the short version. The external results and the geometric application require independent review. Even a correct finiteness argument allows the set of primitive solutions to be empty.

The [height calculations](research/cuboid_explicit_cutoff.md) and [later amplification argument](research/cuboid_amplify.md) are proposals with stated inputs. With $T_0(x)=x$ and $T_{i+1}(x)=2^{T_i(x)}$, the smallest proposed ceiling in the last table is $T_3(466)$. It depends on additional geometric, arithmetic and height assumptions. The note lists the parts still requiring review. Checking numerical implications in Lean leaves those hypotheses in place.

For the wider argument, follow [Witt vectors](research/cuboid_witt_cover.md), [lattices](research/cuboid_length_lattice.md), [short moments](research/cuboid_prime.md), [power membership](research/cuboid_global_power.md) and [amplification](research/cuboid_amplify.md). The [full index](INDEX.md) links all 100 notes.
