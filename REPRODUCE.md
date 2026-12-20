# Checking the archive

## Start with the short checks

Run from the repository root with Python 3.10 or later. The first check uses only the standard library and reads the published CSV and JSON files.

```sh
python3 tools/check_archive.py
```

The script checks all 43,842 half-open job intervals, the two modular probe records, the two near-miss catalogues and the normalized source hashes for the 95 primary Lean files. It prints the number of raw logs matched **at export**. The source logs themselves are outside the publication. Each campaign CSV includes the original configuration, executable, source and log digests associated with its accepted jobs. A digest can identify a historical build even when this snapshot does not contain the binary.

## Lean and Mathlib

The project pins Lean 4.29.1 and [Mathlib at 5e932f9](https://github.com/leanprover-community/mathlib4/tree/5e932f97dd25535344f80f9dd8da3aab83df0fe6). The root Lake configuration declares 86 libraries and selects only some of them as default targets. Nine later modules live in research. The original runners used a flat directory with all source files together.

With Elan, Bash 4 or newer, Git and Python 3.11 or newer, use a new directory on a machine with enough space for Lean and Mathlib.

```sh
here=$PWD
python3 tools/prepare_lean.py ../cuboid-check
cd ../cuboid-check
bash "$here/tools/check_lean.sh"
```

The preparation script refuses to overwrite an existing directory. The shell script fetches the cache, requests all declared libraries, then compiles the remaining modules in dependency order. This is a reconstruction recipe. The [publication check](evidence/lean-checks.csv) instead ran each matching source with Lean on the existing Z840 build and recorded its exit code, elapsed time and SHA-256 after normalizing line endings. Those 95 invocations succeeded. The earlier exploratory files in the [Lean audit archive](archive/z840/lean-audit/) are separate and can contain incomplete experiments.

Many notes link to shell runners, output files and historical hash checks. Read the runner before using it in a scratch directory. Some require SageMath, PARI/GP, SymPy, GMP, a C++ compiler or a GPU. Some depend on historical versions of intermediate files. The [amplification record](research/cuboid_amplify_receipt.txt) is one example of an axiom report and numerical checks. Reading a Lean theorem's hypotheses is essential before applying it to the geometric problem.

## Computational supplements

Download the [six release archives](https://github.com/dstark005/perfect-cuboid-research/releases/tag/research-2026-12-20) into one directory. On Linux, verify all six using the repository copy of [SHA256SUMS](evidence/SHA256SUMS). The following commands assume you are back in the repository root. Set downloads to the directory holding the files.

```sh
here=$PWD
downloads=../downloads
(cd "$downloads" && sha256sum -c "$here/evidence/SHA256SUMS")
mkdir ../norm-check
tar --zstd -xf "$downloads/norm-power-receipts.tar.zst" -C ../norm-check
python3 tools/check_norm.py ../norm-check
```

The norm checker recomputes the hash chains, compares the expected and visited pair counts, checks the six rejected verdicts and matches the published [per-anchor table](evidence/supplements/norm-power-receipts.csv). It does not regenerate the original fingerprints or rerun the polynomial engine. The [engine and coverage notes](archive/z840/cuboid_norm_power/20260913/CAMPAIGN_V1/code/) specify that computation.

| Archive | How to interpret it |
| --- | --- |
| [Cylinder certificates](evidence/supplements/cylinder-certificates.csv) | The 686 files expand to about 7.9 GB. Inspect capped counts and unfinished states before using any cylinder as evidence. |
| [Body diagonal, Z840](evidence/supplements/body-diagonal-z840.csv) and [WSL](evidence/supplements/body-diagonal-wsl.csv) | Use [testD_verify.py](archive/z840/pc1000/glob/bodydiag/testD_verify.py) with SymPy and the extracted certificate path. Check the reported failure count. These large arithmetic checks were not rerun for the publication. |
| [Task receipts](evidence/supplements/task-receipts.csv) | Five JSON Lines files cover the structural GPU, learning and rotation campaigns. The z and w directories identify Z840 and WSL respectively. Raw rotation results include unfinished attempts. Count only the completion records for completed coverage. |
| [Model weights](evidence/supplements/model-weights.csv) | 32 PyTorch checkpoint files for the atlas and training experiments. Use weights-only loading. The full training populations and raw candidate streams are excluded. |

## What was preserved

The August [Saunderson snapshot](archive/saunderson/) contains 26 recorded attempts, numbered through 0027, plus the surviving ledger, open questions, analyses, consultations and data. The original 1,000 attempts were a program goal. Historical status notes describe what was running when they were written.

The [Z840 tree](archive/z840/) contains the research code, mathematical notes, audit records, results, early witness and rank work, search families, ML experiments and additional December calculations. The [WSL tree](archive/wsl/) adds distinct files from the companion workers. Duplicate copies at the same path were omitted. In the December [project29 folder](archive/z840/lean-audit/project29/), files identical to those in the main project were omitted. Use the main [research index](INDEX.md) for the maintained versions.

The publication omits private configuration, credentials, deployment details, personal screenshots, downloaded dependencies, executables, bulk search streams, training shards and cache files. Machine paths and identifiers were generalized in the public copies. Historical build hashes and operational references can therefore differ from the public tree. Prior log and source references describe the original experiments. No active jobs are implied by those documents.

## External source snapshots

- The early comparison used [Euler brick obstructions](https://github.com/renpe/euler-brick-obstructions/tree/358593717e23b3d867f9aea1e774831dca2deff7). The December audit also consulted [968-fibers](https://github.com/mrricky22/968-fibers/tree/f476f5c2073371117711917644cd913d926d8de7).
- The [quadratic Chabauty scripts and local patches](archive/z840/QC_bielliptic/) relate to [QC_bielliptic](https://github.com/bianchifrancesca/QC_bielliptic/tree/209117b1647f1114e10abb99c720bf911eb10e6f). The archival environment also had [twocover-descent](https://github.com/HastD/twocover-descent/tree/368f283ffd60690d771c87173730223326470c43).
- See the [finiteness note](research/cuboid_absolute_finiteness.md) for the paper references and [external proof replay record](research/vojta_replay_receipt.txt) for the proof export. The project includes the replay evidence and scripts, without vendoring the external proof libraries.
