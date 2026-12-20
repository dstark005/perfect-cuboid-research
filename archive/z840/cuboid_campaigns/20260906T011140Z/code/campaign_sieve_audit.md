# Campaign sieve: validated builds and calibration

The staged campaign engine passed local correctness controls and native execution on all four Z840 GPUs. Search source SHA-256 is `71ac39b7902d80467fc6549ca3447bd04d45822daf21cdd3176ede930fcbaf62`, derived from retained source `371ecf66e8f8484f7b02bb912fdd6eabfff7021c6513dcfe075e0fbd5526d183`. The original source, binaries, and historical records remain unchanged.

The user explicitly authorized stopping the previous Z840 compute workloads and using its GPUs for this new campaign. The parent agent handled inventory, shutdown, and deployment. This subtask launched only the authorized bounded preflight and calibration jobs, then handed back all devices before the scheduled campaign start. No verified cuboid was found during validation.

## Preserved search and hardening

The original complete divisor-leg enumeration, prime-support masks, direct light/medium hash path, large-job residue cascade, and adaptive giant ownership are retained. The x range is half-open, x is odd, and x<2⁴⁷. All original target indices and all equal-key hash entries remain available; no 16-bit truncation was reintroduced.

The staged copy adds strict numeric/range/mode/option checks and compile-time hash/warp/capacity checks. Earlier factor-overflow flags remain in the flag list when giant jobs append their own flags. Raw candidate records are emitted and flushed after the light, medium, and giant stages. If a probe buffer overflows, the stored records are printed before a nonzero exit; they are not discarded because the chunk is incomplete. Flag overflow also fails closed. Output write failure is nonzero.

The campaign controller must continue treating every `P` line as an unverified candidate, every unresolved `F` or nonzero native exit as incomplete, and stdout on failed runs as potentially valuable. The staged arbitrary-precision GMP verifier was independently checked against Python for every remote positive-control record. No fixed 62-bit acceptance limit is used.

## Optional body-diagonal cutoff

`--body-min 9007199254740992` enables a **target-only** cutoff. Its documented external dependency is the [YoYo completion announcement of 17 October 2018](https://www.rechenkraft.net/yoyo/all_news.php), reporting the body-diagonal search through 2⁵³. The default is disabled; the campaign enables it explicitly.

For a natural target c∈S_x, the body diagonal is D=√(x²+c²). Insert c into the hash only when D>2⁵³. If the target has a nonzero high word, or its low word is at least 2⁵³, the condition is automatic for positive x. Otherwise the kernel forms x²+c² using two exact 64-bit limbs and a carry, then compares it with 2¹⁰⁶. Every intermediate fits the proved 107-bit bound. No floating-point square root or approximation is used.

All partner legs remain in their original arrays and pair loops. Only the three hash-insertion paths are gated. Unfiltered mode, Euler-safe mode, planted controls, and diagnostic dumps bypass the cutoff. Thus the new coverage domain is explicitly the requested odd-edge interval with D>2⁵³; combining it with the prior D≤2⁵³ result requires citing that dependency.

On the 114,817-leg diagnostic input, 46,975 targets satisfy the cutoff while **all 114,817 edge candidates** remain. Actual-device comparisons checked 12,040 independent boundary/random inputs across six switch/bypass states: 144,480 comparisons locally and another 144,480 on each remote GPU.

## Validation scope

Local controls passed full natural leg/residue/support-mask comparisons, including all 114,817 legs of x=24938113575375. Independent Python enumeration matched complete small and direct-path probe sets. Positive controls exercised light, wide medium, and giant paths. A one-record output arena deliberately overflowed: its saved `P` line was returned before exit 3 and no success summary was issued. CUDA memcheck and synccheck reported zero errors on the wide medium control.

Each remote GPU passed its native selftest, light positive control, wide medium positive control, giant positive control, and direct body-cutoff/bypass checks. Every emitted `P` was saved and verified by Python arbitrary-precision arithmetic and the GMP executable. The expected planted probes are weaker geometric controls, not perfect cuboids. The artificial overflow and CUDA sanitizer tests were performed **locally**, not repeated on every remote architecture.

Actual verified remote hashes match the pinned build manifest:

| Artifact | SHA-256 |
|---|---|
| sm_61 P600 binary | `e504996644696ab38f415b5c25982a4be0339c79c25be8eeaab4396bc0968226` |
| sm_70 PG500/V100-class binary | `54be4402cef1854626561b7d69898411aa510e7584039e927fcad30e801c6b6c` |
| GMP verifier | `16e597ae9c36454a5a93055b418af939ee1f4bb1ebc34356afe6cdfe0a132d10` |

No remote recompilation or replacement hash was needed.

## Rates at the actual search magnitude

The local RTX 3050 ran three alternating repetitions of two-million-odd windows. At 25 trillion, retained/campaign-unrestricted/campaign-body-cutoff medians were 1.144006/1.139027/1.049353 s. At 29 trillion they were 1.082399/1.078718/0.991216 s. The hardening caused no measured regression; the body cutoff improved these complete native search times by approximately 9%.

The first remote calibration used two repetitions of eight million odd edges per large card and 500,000 per P600, at each of three heights. Mean rates below divide total evaluated edges by total native time. Values are millions of odd edges/s.

| Device | Near 25T | Near 40T | Near 55T |
|---|---:|---:|---:|
| V100-class 0 | 4.263 | 4.391 | 3.863 |
| V100-class 1 | 4.259 | 4.382 | 3.874 |
| V100-class 2 | 4.258 | 4.385 | 3.888 |
| P600 | 0.240 | 0.226 | 0.215 |

The subsequent concurrent run used **200 million odd edges on each large card and 12 million on the P600**, beginning near 40T. All four started within 0.001 s. It included source startup, prime-table preparation, allocation, native search, output checks, and process/scope cleanup in the wall measurement:

| Device | Native time | Wall time | Native million odd/s | Wall million odd/s |
|---|---:|---:|---:|---:|
| V100-class 0 | 49.234 s | 50.835 s | 4.062 | **3.934** |
| V100-class 1 | 49.240 s | 50.713 s | 4.062 | **3.944** |
| V100-class 2 | 49.273 s | 50.776 s | 4.059 | **3.939** |
| P600 | 53.036 s | 54.450 s | 0.226 | **0.220** |

Real calibration runs had zero probes and zero flags. The longer-window native rates were lower than the short 40T sample, so the short-sample maximum should not be used as a guaranteed campaign rate. Calibration deliberately repeats ranges across devices and repetitions; evaluation counts are not distinct new coverage and were not imported into the production ledger.

Temperatures peaked at 39/40/38°C on the three large cards and 51°C on the P600. Loaded clocks remained 1380 MHz on the large cards and 1620 MHz on the P600. Observed peak GPU memory was 4310 MiB per large card and 361 MiB on the P600. No thermal or capacity failure appeared in this bounded run; it is not a ten-day reliability test.

## Architecture settings and remaining limits

All architectures use the same validated configuration:

```
-O3 -std=c++17 -DMAXS_L=128 -DNT=128 -DCAPM_D=4096u
-DNTH=256 -DGSPLIT=16u -DNB2D=128u -DDIRECT_M=512u
```

Build `campaign_sieve.cu` with `-arch=sm_61`, `-arch=sm_70`, or `-arch=sm_86`, and use the corresponding native binary. The remote lanes select their recorded GPU UUID through `CUDA_VISIBLE_DEVICES` and pass logical device 0. Actual architecture-specific memory observations support keeping the common configuration; no special reduced P600 arena is necessary.

The internal batch is 1,048,576 odd edges. External chunks should amortize startup while retaining manageable restart latency; the coordinator owns their final sizes. A V100-class chunk of roughly 10⁹ odd edges, a P600 chunk of roughly 10⁷, and a laptop chunk of roughly 10⁸ are reasonable initial scales from the measured rates. External chunks do not change the internal batch or arena allocation.

The giant arena remains capped at 262,144 legs. Its first insufficient odd edge is 100179964819935, earlier than the 2⁴⁷ arithmetic limit. The planned 25T-to-50T campaign lies below both. Extending past the arena threshold requires a capable exact fallback or a separately validated capacity change; a flagged input cannot be counted as completed GPU coverage.

The operational deadline and target are controlled by the campaign configuration. Combining the sustained remote wall rates with the parent's approximately 1.9-million/s laptop observation gives roughly 13.9 million odd edges/s. At a fixed rate, a 25T numerical extension would take about 10.4 days; the actual ten-day reached endpoint depends on the workload and operational interruptions. This audit does not promise the 50T target by the deadline.

## Durable artifacts

`campaign_sieve_manifest.json` remains the pinned source/build manifest. The separate `campaign_sieve_remote_manifest.json` adds verified native hashes, UUIDs, per-height rates, sustained timings, temperatures, and the precise local/remote control scope. Detailed local controls are in `campaign_sieve_validation.json`; raw remote results are in `remote_preflight_result.json`, `remote_sustained_result.json`, and `remote_body_direct_result.json`.

All completed remote stdout/stderr, GMP probe records, telemetry, and result files were copied to `../audit/remote_gpu_validation/` and its preserved tar archive. No GPU work remained at handoff. Subsequent production workers are owned by the parent agent's coordinator.
