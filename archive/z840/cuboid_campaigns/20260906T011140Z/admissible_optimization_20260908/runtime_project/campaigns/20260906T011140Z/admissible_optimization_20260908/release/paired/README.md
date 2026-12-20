# Pinned paired auxiliary launcher and GMP witness boundary

This release adds a production-facing wrapper around the frozen paired runtime;
it does not modify that runtime. The recommended profile is `paired` with
`required` certified body-height clipping. Alternative methods and explicit
boxes remain available. The profile searches the two supplied cyclic groups and
their declared torsion offsets, not all fixed faces or an odd-edge interval.

The root's matched body-domain measurements selected this profile. Those were
runtime measurements, not measurements of the added launch/verification wrapper.
No additional speed multiplier is claimed here. The wrapper's source checks,
optional automatic-bound calculation and durable logging have a real cost.

## Run

Preserve the project-relative layout under any trusted project root. The
launcher defaults to the sibling frozen `paired/` directory; `--runtime-dir`
can point to that directory in another project tree. Its original live-fibre
guard still reads that project's current `data/trackB/live_fibers.txt`.

From the project root:

```sh
RELEASE=campaigns/20260906T011140Z/admissible_optimization_20260908/release/paired
"$RELEASE/paired_job.sh" --output-dir NEW_PRIVATE_RUN_DIRECTORY \
  --body-max 5000000000000000000000000000
```

This convenience command supplies the packaged trusted GMP path and its approved
SHA256, and applies the shared lock,1GiB cap, nice19 and core0. Explicit later
`--verifier` and `--verifier-sha256` options override those defaults. The underlying
relocatable CLI is also available:

```sh
flock -s /tmp/cuboid-admissible-20260908-cpu.lock \
  code/kroute/capped.sh 1 nice -n 19 taskset -c 0 \
  python3 "$RELEASE/launch.py" run --output-dir NEW_PRIVATE_RUN_DIRECTORY \
  --body-max 5000000000000000000000000000 \
  --verifier /TRUSTED/PATH/verify_cuboid_gmp \
  --verifier-sha256 REPLACE_WITH_APPROVED_64_CHARACTER_HASH
```

Use the approved hash supplied by the trusted-host deployment record. The
release package includes the existing independent generic verifier and source;
the adapter still accepts an explicit per-host approved executable. There are no credentials in
the launcher or its arguments.

When `--bound` is omitted, the launcher verifies the actual subgroup seeds,
models, offsets and certificates, then derives sufficient coefficient bounds
from the supplied body limit. For the example above these are5 and3. The
runtime independently verifies the certificates again. With an explicit bound,
the result may cover only the intersection of that box and the physical domain;
it never claims omitted coefficients were searched.

To compare a different algorithm or turn clipping off, specify
`--method independent|exact|paired`, `--height-cap off|auto|required`, and an
explicit `--bound` when clipping is not required. The frozen runtime's direct
CLI remains available for additional low-level capacity options.

## What is verified before execution

The launcher accepts only runtime bundle
`e720656d2ef6ab9d39619f5dce060f2f31ceb6709c66f4563805262d1b0d12b3`.
It checks the exact13 asset names, byte sizes, every SHA256 and the bundle
digest before execution. The child rechecks executed source hashes and compiles
those verified source bytes under Python `-I -S -B`; it does not execute an
unchecked cached `.pyc`. Supplied prebuilt certificates need only Python3.11+
stdlib (tested3.12). Creating new certificates is a separate geometry task.

The output directory must be new. Existing output trees are never reused or
overwritten. Engine stdout and stderr are separately retained and synchronized.
Complete candidate records are parsed and copied to stdout plus a durable
pending journal **before** raw-log writes can fail. Only the launcher's own
engine process group is terminated on interruption or timeout.

## Independent witness handling

Any complete candidate seen on either stream is retained. After the engine
exits, the launcher also examines `VERIFIED_CANDIDATES.jsonl`, even after an
error other than exit42. A truncated native file does not hide a complete
record already received from a stream. An exit42 without parseable lengths
is explicitly unresolved and preserves the raw evidence.

The adapter first saves and prints the full candidate as `CANDIDATE_PENDING`.
It then performs fresh Python integer-square checks, verifies the approved GMP
executable hash, and invokes the separate verifier on the three exact edges.
Acceptance requires agreement on all seven lengths, four square flags and
primitive gcd. A missing, changed, timed-out, failed or malformed GMP verifier
leaves the candidate pending; it is never turned into an empty result.

The source emits no email, network notification, service action or campaign
receipt. The outer coordinator/operator owns any notification and deployment.

| Launcher exit | Meaning |
|---:|---|
|0|Complete stated auxiliary subgroup domain, no found cuboid|
|3|Invalid or incomplete run; no coverage credit|
|42|Full candidate verified by independent Python and GMP; stop|
|43|Candidate evidence exists but independent verification is pending; stop|
|44|Candidate/verification disagreement; stop and inspect preserved records|

Each run has a durable `status.json`. Candidate verification directories retain
the original pending record, normalized schema, GMP stdout/stderr and final
verification result. `CANDIDATES_PENDING.jsonl` retains online stream receipts.
The native runtime retains its own exact checks and pending coefficient tuples.
No marker is an odd-edge campaign lease or receipt.

If a verifier was unavailable, recheck the preserved record into a NEW output:

```sh
python3 "$RELEASE/launch.py" verify-existing \
  --candidate-file OLD_RUN/CANDIDATES_PENDING.jsonl \
  --output-dir NEW_VERIFICATION_DIRECTORY \
  --verifier /TRUSTED/PATH/verify_cuboid_gmp \
  --verifier-sha256 REPLACE_WITH_APPROVED_64_CHARACTER_HASH
```

Use the same resource wrapper for this recovery command. Operating-system
argument-size limits or other unsupported giant inputs remain pending with
their full records; the adapter makes no unlimited-height execution promise.

## Reusable geometry API

`witness_adapter.normalize_candidate(record)` accepts either paired fields
`edges`, `face_diagonals`, `body_diagonal`, or geometry's seven-entry
`integer_lengths=[x,y,z,dxy,dxz,dyz,D]`. It preserves the original source data and
rejects inconsistent redundant fields. A durable event wrapping the record in
`candidate` is also supported for recovery.

`verify(record, verifier, verifier_sha256, NEW_output_dir,
claimed_perfect=True, timeout=30)` implements the preservation and independent
verification boundary. `launch.stream_engine(command,outdir,timeout)` provides
the shared raw-stream handling; the geometry launcher may vendor the exact
reviewed files with their hashes. There is no requirement to launch the paired
runtime when using this adapter.

## Controls and limits

Sixteen bounded groups passed: actual GMP square selftest (success exit10,
explicitly not a cuboid), real Euler-brick and >200-bit negative inputs,
malformed/contradictory schemas, missing/wrong-pin/failing/timed-out verifier,
dual-channel transport, injected raw-fsync failure, source tampering, relocation,
existing-output preservation and the public recovery path.

The transport fixture says `TEST_ONLY_NOT_A_CUBOID`. No fictitious perfect
cuboid was supplied. Known nonboundary paired-map positives are covered by the
separate runtime same-quartic tests, which do not claim a cuboid.

Run `review.py --verifier APPROVED_GMP_PATH` under the shared CPU lock and1GiB
wrapper to replay these small controls. No GPU or remote job is used. Root owns
archive creation, trusted-host deployment and any registry update.
