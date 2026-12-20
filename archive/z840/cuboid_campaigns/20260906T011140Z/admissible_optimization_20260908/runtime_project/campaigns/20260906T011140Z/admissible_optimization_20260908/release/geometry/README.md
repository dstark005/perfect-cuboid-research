# Pinned constructive-geometry selector

Staged on2026-09-08 for the existing constructive-geometry auxiliary. No
registry, host installation, campaign service or interval ledger was changed.
The frozen mathematical runtime remains `../../geometry_direct/`, source
bundle `027ac004fb5d0424b67798d87cafe3e133776140c6a105947d08258a8404872d`.
Its full `DIRECT_BUNDLE.json` digest is pinned, not merely its source-field
label. Every listed source, binary, certificate and metadata asset is checked.

## Entry point and defaults

The CLI intentionally preserves the old driver style; there is no `run`
subcommand:

```bash
selector=campaigns/20260906T011140Z/admissible_optimization_20260908/release/geometry/geometry_job.sh
"$selector" --output-dir NEW_RUN \
  --body-max 5000000000000000000000000000 \
  --generator-mode original --torsion both
```

The body height above safely contains perfect cuboids with odd edge at most
100trillion. It does not turn this selected-face search into interval coverage.

| Supplied options | Profile defaults |
|---|---|
| No positive body bound | Native engine; height clipping off |
| Positive body bound and default configuration | Automatic engine/height clipping; matching original/doubled prebuilt certificate |
| Custom configuration | Native engine; conservative automatic height handling |

Explicit driver flags follow the profile defaults and override them. For
example `--engine native --height-cap off` requests the baseline path. A
custom configuration with a mismatching certificate stays on native without
clipping under `auto`; explicit `on` fails closed. The original body predicate,
generator normalization, torsion choices and coefficient-domain meaning remain
those of the frozen runtime. Extra native sieve options pass through unchanged.

The frozen auto engine uses exact integer checks for a small effective box and
falls back to native tables for larger boxes. A prebuilt certificate lets the
small path run without SymPy or native execution. The native path still needs
the trusted project's SymPy installation.

`--dry-run` verifies assets and prints the final argument plan without creating
an output directory or executing the engine. `--runtime-dir` permits relocation
of the same approved bytes. A new runtime requires a separately reviewed
selector update; changing its manifest label cannot bypass the pinned digest.

## Execution and witness boundary

The shell wrapper retains the existing1GiB resource cap, low priority, CPU0
affinity and shared coordination lock. Python runs in isolated mode. A custom
lazy import loader compiles the verified core source bytes, avoiding unchecked
`.pyc` execution without eagerly importing SymPy. The native fallback retains
access to the trusted venv's site packages.

Both output channels are durably captured. Complete candidate records are
recognized and printed/preserved before a raw-log disk error can lose their
already-received bytes. A candidate is always pending first. The shared
adapter independently checks the seven lengths in Python and then invokes
the explicitly pinned GMP verifier. Missing, failed, timed-out, malformed or
wrong-pin verification remains pending; it is never treated as rejection.

Default GMP dependency:

```text
ROOT/campaigns/20260906T011140Z/code/verify_cuboid_gmp
SHA256 16e597ae9c36454a5a93055b418af939ee1f4bb1ebc34356afe6cdfe0a132d10
```

Use `--verifier PATH --verifier-sha256 SHA` to override both explicitly.
The adapter accepts the direct driver's `integer_lengths` schema and the
paired engine's named fields; inconsistent redundant fields are refused.
It checks all four norms and all supplied roots on the actual primitive
integer edges. Raw candidates remain available even if later verification
or output durability fails.

Exit codes:0 completed stated auxiliary domain;3 invalid/incomplete;
42 independently verified perfect cuboid;43 candidate verification pending;
44 disagreement. Positive records are retained even outside a requested body
bound. There is no external notification, API access or coverage receipt.

`paired_transport.py` and `witness_adapter.py` are exact vendored copies of the
reviewed shared release files, pinned in `VENDOR_PINS.json` and in the launcher.
Unused paired-specific entry-point functions are not invoked by this selector.
Pending records can be rechecked with the paired release's `verify-existing`
operation, which accepts the same geometry seven-length schema.

## Validation and packaging

`RELEASE_REVIEW.json` records six passing groups: eight argument profiles,
explicit overrides, one actual98-point standard-library body profile,
no-body native fallback, custom mismatch auto/on behavior, forged source and
rewritten-manifest refusal, and a real known Euler brick rejected by both
Python and GMP. No perfect-cuboid positive was fabricated. Shared transport
failure controls are in the paired release's separate review.

The tests ran under the shared lock/resource cap; no heavy benchmark or GPU
was run. Frozen-core correctness and direct-map height proofs remain in
`../../geometry_direct/README.md`. A timing claim must include the selector,
certificate verification, process setup and durable outputs when those costs
are part of the intended launch.

`RELEASE_MANIFEST.json` lists project-relative runtime/release files for the
root packager. Add that manifest itself to the archive. Preserve project
layout, the current live-fibre list, the existing resource wrapper and a
compatible venv. The GMP binary/source are explicit dependency rows.
