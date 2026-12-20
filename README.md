# Perfect cuboid research

**Project Saunderson · August–December 2026**

Can a rectangular box have three positive integer edges, three integer face diagonals and an integer body diagonal? This archive brings together the search programs, the mathematical arguments and the records needed to examine their limits.

**No perfect cuboid was verified. The existence question remains unresolved in this work.**

[Findings and limitations](FINDINGS.md) · [Index of 100 research notes](INDEX.md) · [Reproduction guide](REPRODUCE.md) · [Download the computational supplements](https://github.com/dstark005/perfect-cuboid-research/releases/tag/research-2026-12-20)

## What the search found

The accepted September jobs cover **20,154,969,743,196 consecutive odd inputs**, from 25,000,000,000,001 through 65,309,939,486,391, with the [configured body-diagonal threshold](archive/z840/cuboid_campaigns/20260906T011140Z/math_coverage_audit.md) of $D>2^{53}$. The first campaign finished. The second stopped short of its planned endpoint. Both modular hits failed exact square tests on the third face and the body.

The [atlas](archive/z840/cuboid_atlas/20260914/RUN_01/catalog_final/catalog.jsonl) records 1,471 distinct related objects, including 635 Euler bricks. The [norm-power experiment](archive/z840/cuboid_norm_power/20260913/CAMPAIGN_V1/code/COVERAGE.md) covered 395,761 templates. All [six collisions](evidence/supplements/norm-verdicts.json) reduced to constant maps or shared polynomial factors.

## Where to start

| Question | Reading path |
| --- | --- |
| What did the early project try? | [Claims ledger](archive/saunderson/CLAIMS.md) · [Attempt notes](archive/saunderson/attempts/) · [Failed ideas](archive/saunderson/FAILED_IDEAS.md) · [December reassessment](research/cuboid_archive_bridge.md) |
| What exactly was searched? | [Intervals and exact checks](FINDINGS.md#1-the-odd-edge-search) · [Job tables](evidence/odd-edge/) · [Two rejected probes](evidence/odd-edge/probes.json) |
| Why can a near miss pass so many tests? | [Local obstructions](research/cuboid_archive_patterns.md) · [Euler bricks and local agreement](research/cuboid_local_density.md) · [Learning experiments](archive/z840/cuboid_atlas/20260914/RUN_01/PROGRAM.md) |
| What conditions must a solution satisfy? | [Rotations](research/cuboid_rotations.md) · [Denominators](research/cuboid_lcm.md) · [Elliptic ranks](research/cuboid_twin_ranks.md) · [Mismatch tests](research/cuboid_cutoff_100m.md) |
| What remains conditional? | [Finiteness paper, PDF](output/pdf/Perfect-cuboid-finiteness.pdf) · [Geometric inputs](research/cuboid_absolute_finiteness.md) · [Proposed height bounds](research/cuboid_amplify.md) |

## Check the records

With Python 3.10 or later, run the following from the repository root.

```sh
python3 tools/check_archive.py
```

The script checks the interval counts and continuity, repeats the integer tests on both probes and both catalogues, and compares the 95 primary Lean files with their [recorded checks](evidence/lean-checks.csv). These files passed individual Lean 4.29.1 checks against the existing build. The wider geometric arguments and conditional estimates still need mathematical review.

The [archive](archive/) preserves historical work from the Z840 and WSL. Original notes include partial results, earlier conjectures and superseded experiments. The [reproduction guide](REPRODUCE.md) explains the source layout, the external dependencies, the [release checksums](evidence/SHA256SUMS) and which bulk data were omitted.
