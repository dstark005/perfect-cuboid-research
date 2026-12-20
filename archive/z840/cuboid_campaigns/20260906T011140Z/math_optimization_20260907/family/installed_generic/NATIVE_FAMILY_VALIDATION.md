# Native family engine: final validation

2026-09-07. Native CPU sources and binaries are frozen; no GPU or live
worker actions were performed by this implementation lane.

* Source bundle: `12859be1c75e26605f1c9a9faf8eb4b07114bd16946e07293674f12f187dc5a5`.
* Deployable generic executable SHA256:
  `704d1fa29e4cd752a3a9359a3f30b56d732e44982c3d364ae7b0e6e24c355110`.
* ASan/UBSan executable SHA256:
  `4181bfaad7cf77b1c05ba5614c4852687411e9175332991fb8b95e541a4338b3`.

**Both** binaries passed49 independent-oracle/input/budget groups and
the boundary suite. The latter includes10001 trial-division primality
comparisons, wide exact-square controls, an actual eligible fixed-x
annulus dispatch, single-use/callback guards, explicitly labelled
TEST_RECORD append/fsync tests, invalid-candidate rejection, symlink and
missing-path failures, and closed stdout pipes. ASan/UBSan reported no
errors. No fake perfect cuboid was used.

The independent Python oracle compares full exact rational-parameter
diagnostic sets, including nonempty degenerate controls, across baseline,
annulus-only, sieve-only and combined modes. It repeats the body cases
at0 and2^53. Actual-range tests exercise R4930695 with and without the
current body threshold. The sole `(25,49,55)` annulus target is below
the current2^53 body cutoff; historical all-body speed claims therefore
must not be carried into current-campaign comparisons.

Qualified evidence is unambiguous:

* `review_result_generic.json` and `boundary_result_generic.json`: generic.
* `review_result_generic_asan.json` and `boundary_result_generic_asan.json`: sanitizer.
* `FINAL_VALIDATION.json`: source pins and links to both suites.
* `build_manifest_generic.json`: actual release flags/compiler/binary pins.

The convenience `review_result.json` now always names the **generic**
binary. An earlier convenience copy named the last-run sanitizer build;
the qualified reports always contained the correct matching hashes.

The sibling's bounded read-only review found no mathematical, target-role,
bitset, or persistence blocker. Its body-scope qualification is incorporated
in README: with body_min>0, completeness applies to the stated odd integer
prime-P family, not every rational/even bonus parameter after normalization.

`compare_modes.py` is ready for the parent's clean benchmark. It defaults
to body2^53 and three actual33.5T–50T cofactor families, includes mixed
branches where applicable, and charges preparation. It checks identical
result signatures and records thread CPU, native wall, and process wall
separately. This validation report makes no performance claim and credits
no physical interval coverage.
