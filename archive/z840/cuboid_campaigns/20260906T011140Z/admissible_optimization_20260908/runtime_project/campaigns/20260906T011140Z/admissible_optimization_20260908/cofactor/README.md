# Exact target-divisor prototype

This isolated CPU prototype replaces endpoint-target filtering inside the existing complete exponent-one `x=R*P` family solver. Matched tests select the retained-label scan with additional certified prime witnesses; the CRT/MITM iterator loses on the tested families. It does not provide contiguous odd-edge coverage.

The frozen runtime bundle is `58dbaa9c80dcecf02df320b75698434cefeba3b59bbf726ea9e8be36c9f2cdf2`. Use [family_target_generic_v2](family_target_generic_v2), pinned in [build_manifest_generic_v2.json](build_manifest_generic_v2.json). Earlier binaries and manifests remain historical snapshots. The [proof and scope](PROOF_AND_SCOPE.md) identify the necessary conditions, complete iterator, and fallbacks.

The new module has five selectable paths:

| `--target-mode` | Path |
|---|---|
| 0 | Retained dense cached small-prime bitsets, unchanged reference behavior |
| 1 | Sparse cached bitsets using the discovered witnesses |
| 2 | Actual target-divisor generation by exact CRT plus progression or factor-axis meet-in-the-middle |
| 3 | Adaptive generation; scan a small retained set when a table is uncached |
| 4 | Scan only the retained target labels; a deliberately simple strong comparator |

Modes 1–4 accept `--target-extra-prime 1`, adding a residual factor only when deterministic 64-bit primality proves it is a prime of odd valuation outside `R`. Unfactored composite or oversized residuals give no new exclusion. Mode 0 rejects this option. `--target-max-classes` bounds CRT branching; a limit of zero exercises exact fallback.

The counter `lenstra_threshold` merely records that the CRT modulus exceeds the cube root of `R²`. **Lenstra's general divisor algorithm is not implemented.** The implemented algorithms are direct progression enumeration and a complete split-factor join.

Small-domain validation passed in both optimized and AddressSanitizer/UndefinedBehaviorSanitizer builds:

- 161 independently generated target cases, 1,288 complete target-set comparisons per build; 118 input cases have nonempty outputs and 109 prune at least one input label. Controls include additional large prime witnesses, even valuations, no witnesses, wide arithmetic, and explicit capacity fallback.
- 61 full-family controls per build against the retained Python rational-arithmetic oracle, including nonempty diagnostic root sets of 142, 156, and 196 roots, all modes, body threshold zero and `2^53`, incomplete resource failures, and exact adapter regeneration.
- Independent static review found no mathematical/completeness blocker in the final bundle. That review added no runtime measurements.

Evidence: [target oracle](target_oracle.json), [native controls](target_control_result_generic_v2.json), [sanitized controls](target_control_result_generic_asan_v2.json), [full-family controls](adapter_review_generic_v2.json), [sanitized full-family controls](adapter_review_generic_asan_v2.json). No perfect cuboid is supplied by these controls; nonempty roots include degeneracies and are compared to prevent empty-output tests from hiding omissions.

The [benchmark driver](benchmark_targets.py) compares all paths against the retained `math_optimization_20260907/family/family_engine_generic` with `--annulus 1 --sieve-bound 251 --body-min 9007199254740992`. Its six [fixtures](benchmark_fixtures.json) cover supplied `R*P` families in 50–75T and 75–100T windows. Every run includes preparation, witness discovery, mixed forms, exact root processing, and native summary; process time additionally includes startup. It compares full diagnostic root sets, preserves raw logs, and credits no campaign coverage.

Run compilation and controls under the shared research CPU lock and the 1 GiB/core-zero restriction. The campaign owner runs timed comparisons under the exclusive lock. Example compilation from the project root:

```sh
flock -s /tmp/cuboid-admissible-20260908-cpu.lock code/kroute/capped.sh 1 nice -n 19 taskset -c 0 python3 campaigns/20260906T011140Z/admissible_optimization_20260908/cofactor/build.py --tag fresh
```

The final [selection report](FINAL_SELECTION_01/SELECTION.md) contains 120 matched complete-family invocations: six windows, four profiles and five repeats. The selected scan's median six-family process time is 3.520 seconds, compared with 3.844 seconds for the stronger retained sieve251 baseline and 4.433 seconds for the retained default sieve0. That is 1.092× and 1.259× throughput respectively, or 8.4% and 20.6% less runtime. The same new executable's legacy path takes 3.739 seconds; the incremental scan improvement within that executable is 1.062×. Identical counted work differs slightly between the two legacy binaries, so the entire gain cannot be attributed to added mathematical pruning. Individual short-case ranges overlap; every aggregate repeated six-family pass favors the scan.

The earlier [eight-mode screen](ROOT_MATCHED_01/summary.json) includes sparse, iterator, and adaptive alternatives. The complete divisor iterator does not win against the scan or retained cached bitsets. No GPU throughput improvement is measured or implied. Reported thread-CPU time exceeds native elapsed time by approximately 5–10% on this WSL host, also seen in external child CPU accounting; elapsed and process time are the primary selection evidence, and the clock ratio is not a CPU-utilization estimate.

## Pinned auxiliary launcher

[family_job.sh](family_job.sh) applies the shared CPU research lock, a 1 GiB cgroup cap, nice19 and core0. [family_job.py](family_job.py) verifies the exact three-source bundle and native binary before execution. It also checks the resource restrictions. The launcher has separate [pins and policy](launcher_manifest.json); frozen runtime hashes are unchanged. The launcher is staged for the owner's auxiliary registry/package acceptance and does not modify the live GPU worker registry.

Default `--profile auto` enables `--annulus 1 --sieve-bound 251 --target-mode 4 --target-extra-prime 1 --body-min 9007199254740992` when the supplied interval lies within `[50000000000001,100000000000001)`. Explicit options, including `--body-min 0`, prevail. Outside that interval, auto retains native defaults: mode0, sieve0, body0 and annulus0. An explicit `--profile scan` can select the scan elsewhere without extending its measured performance claim. Fixed-x requests use the original applicable-annulus dispatcher, sieve0 and mode0, with body0 unless explicitly supplied; experimental target settings are rejected. Native `not_applicable` exit4 still requires ordinary complete fallback.

Each actual family job creates an owned mode0700 job directory and a durable `launcher_receipt.json` recording the effective options. Without an explicit candidate path, it creates a private mode0600 candidate log there. An explicit candidate log must be a private owned regular file; symlinks are rejected. The receipt says `PREPARED_NOT_COVERAGE`. The native engine retains its full seven-length, fsynced candidate record and exit42, which the launcher inherits unchanged. `--dry-run` verifies assets and shows the effective plan without starting a job or creating its directory.

[Launcher controls](launcher_review.json) pass 31 checks, including profile boundaries, explicit overrides, fixed-x exclusions, source/binary tampering, private paths, and one existing small native fixture with the exact 142-root diagnostic set. No new broad benchmark was run for launcher validation.
