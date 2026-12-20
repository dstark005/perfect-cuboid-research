# Project Saunderson — 1000 autonomous research attempts on the Perfect Cuboid

Autonomous research program (2026-08-19 →) on whether a **perfect cuboid**
(positive integers X,Y,Z,D_XY,D_XZ,D_YZ,D with all three face diagonals and the
body diagonal integral) exists.

## Layout
| Path | Purpose |
|------|---------|
| `STATE.md` | **Live source of truth** — what's established, best algorithms, next steps. Read this first. |
| `CLAIMS.md` | Every mathematical claim, labeled PROVEN / CONDITIONAL / EMPIRICAL, with pointers. |
| `FAILED_IDEAS.md` | Dead ends + why (so we don't repeat them). |
| `OPEN_QUESTIONS.md` | Ranked open questions. |
| `attempts/NNNN/notes.md` | Per-attempt record (hypothesis/reason/method/result/verification/classification). |
| `attempts.jsonl` | One machine-readable line per attempt. |
| `code/` | All scripts (Python + PARI/GP + Sage). |
| `data/` | Computed data (scans, fiber lists, near-misses). |
| `results/` | Candidate cuboids (none so far) + major results. |
| `proofs/` | Self-contained certificates. |
| `benchmarks/` | Timings + methodology. |
| `papers/` | Reference material (cloned repo `euler-brick-obstructions`, paper PDFs). |
| `checkpoints/checkpoint_NNNN.md` | Full resume snapshot every 100 attempts. |
| `venv/` | Python env (gmpy2, sympy, numpy). |

## Toolchain (installed, verified)
- PARI/GP 2.15.4 (`/usr/bin/gp`) — Simon 2-descent `ellrank`, `elltors`.
- SageMath 10.9 (`/home/researcher/miniforge3/envs/sage/bin/python`) — **exact
  modular-symbol L-ratios** `E.lseries().L_ratio()`. Use the env's `python`,
  not the `sage` CLI.
- Python 3.12 + gmpy2/sympy in `venv/`.

## Reproduce the headline result (1,071/2,040 independent fiber elimination)
```bash
cd /home/researcher/perfect_cuboid_1000
# 1) independent derivation + cross-check
venv/bin/python code/attempt0001.py
# 2) PARI rank+torsion scan of all 2040 fibers (16-way)
venv/bin/python code/gen_scan_drivers.py
for i in $(seq -w 0 15); do gp -q code/_scan_shard_$i.gp > data/scan_independent/shard_$i.tsv 2>/dev/null & done; wait
cat data/scan_independent/shard_*.tsv | sort -n > data/scan_independent/full.tsv
# 3) Sage exact L-ratio refinement of the 443 ambiguous fibers (resumable)
for i in $(seq 0 15); do /home/researcher/miniforge3/envs/sage/bin/python code/sage_lratio.py $i 16 & done; wait
```

## What counts as progress here
See `STATE.md`. Headline so far: independent reproduction of the 2026
fiber-elimination computation (1071/2040; the 2039/2040 agreement with the
reference is recorded in `data/scan_independent/`), plus a verified
master-tuple reduction. The 968 unresolved fibers are the active frontier.
