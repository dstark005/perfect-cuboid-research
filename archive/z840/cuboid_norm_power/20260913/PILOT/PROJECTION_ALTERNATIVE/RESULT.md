# Bounded projection comparison: remove small-argument coincidences

2026-09-13. Same E8,D16,shifts0..7,target(t^2-2)^16 input as the prior
pilot. No production engine/controller/dashboard was modified. No
distinct search credit is assigned to this comparison.

## Existing small-argument collisions

The full frozen engine (SHA05f53c92...) verified all4,695 candidate triples
from evaluation points1,2 in2.509805seconds locally. All were rejected,
with reason `LOWER_DEGREE_ASSIGNED_TO_ANOTHER_BATCH`. The verifier computes
the full same-point defect before this gate and preserves an identically
zero defect before rejecting a nonzero lower-degree case. Therefore this
check found neither a zero identity nor an accepted nonzero norm-power
family. These candidates were lower-degree projection coincidences, not
previously unverified perfect-cuboid alerts.

Complete per-triple statuses are in `VERIFY/VERIFIED_TRIPLES.jsonl`; the
aggregate and engine pin are in `VERIFY/RESULT.json`.

## Independent larger-argument input

Without changing the engine, an independent direct-integer implementation
rebuilt all22,963 rows at u=1,000,003 and v=1,000,004. Both target values
and every anchor factor are nonzero modulo2^61-1. For each original label
it computes exact d,e,Y,H products before forming

```
fingerprint = (Y(v)^2*Phi(u)-Y(u)^2*Phi(v)) mod(2^61-1).
```

Every exact identity F=c*Phi still forces fingerprint1+fingerprint2=
fingerprint3 at ANY such pair u,v, including c=0. Thus changing these
arguments does not lose a true identity or introduce a probabilistic
rejection rule. Subsequent false-positive rejection remains exact.

All45,926 through-edge integer square checks passed, including647-bit
squared partners. The input had22,963 distinct fingerprints, zero zero
fingerprints, and no duplicate buckets. Full binarySHA256:

`6ae5177294db7a127ebf0106cd67f95c12852b783e254b79ccdc0ae58a7786c9`.

The same audited native scanner, pinned to Z840 CPU0, completed all
263,638,203 pairs in4.122666seconds wall time (4.08242seconds internally),
with zero lookup-hit pairs, zero candidate triples, and no overflow.
The larger arguments therefore eliminated ALL4,695 false projection
candidates for this bounded control.

## Interpretation and limits

This answers the specified question affirmatively for this input: small
evaluation arguments produced avoidable coincidences. The necessary-
projection proof works unchanged with a larger starting argument followed
by the same bounded search for two nonzero anchor/target evaluations.

No claim is made that every other template will have zero collisions, or
that the larger-argument native kernel is faster: its measured single-copy
time was4.123seconds versus3.477seconds for the old input. The clear gain
is avoiding exact reconstruction of spurious candidates; old verification
time was measured on the laptop, not the same Z840 core, so these figures
must not be summed into a supposedly matched end-to-end speedup.

The campaign engine remains unchanged pending the parent agent's decision.
If its evaluation rule changes, pin the new source, revalidate it against
the independent larger-argument byte array, and keep these original
certificates immutable.

Native evidence is in `ALTERNATIVE/NATIVE.json`, `ALTERNATIVE/RECEIPT.json`,
and the independent `ALTERNATIVE/INPUT.json`. The same artifacts remain at
`/home/researcher/cuboid_norm_power/20260913/PILOT/PROJECTION_ALTERNATIVE`.
