# Direct Euler geometry with a certified height cap

2026-09-08. This is an isolated copy of the registered `constructive_geometry`
auxiliary. Original sources, registries, workers, and the live campaign were
not changed. The native executable remains byte-identical, SHA256
`77637b11a52206b74fc9ab4d0af4fc43dfff07fe9f9ab8568ef9ebed448fbe79`.
No GPU or heavy benchmark was run while developing this copy.

## Three separate switches

- `--body-max H` imposes the exact primitive-body predicate; zero disables it.
- `--height-cap off|on|auto` controls certified coefficient clipping. `on`
  requires a valid certificate; `auto` retains the requested box if a
  certificate is unavailable or incompatible. The default is off.
- `--engine native|exact|auto` selects the old native sieve or a direct
  exact-integer path. The default remains native. `auto` selects exact only
  when the effective box has at most `--exact-threshold` points (default256)
  and fits the declared reconstruction count budget; otherwise it uses native.

The requested coefficient box is retained in the plan and result. Clipping
uses a separately recorded effective bound. The original/doubled generator
modes, original positive-component normalization, and identity/order-four
torsion representatives are preserved exactly.

## The actual direct map determines the height inequality

This driver uses the existing direct Euler map

```text
z(P)=(X²−a²b²)/(2Y),    z(P)²=x(2P).
```

It does **not** use the C_P master-map Kmap bound. Those maps produce
reciprocal third edges, so copying that bound for unchanged coefficients
would be unjustified. The known Euler control with face(11,60,61) and
P=(75,7350) has direct primitive edges(44,240,117), body²73225; the same
elliptic point's C_P parameter gives a different reciprocal brick.

Write `hhat(P)=1/2 lim 4^(−j) h_x(2^j P)` and
`q(P)=2hhat(P)/log2`. The exact duplication certificate supplies

```text
|hhat(P)−h_x(P)/2| ≤ log(C)/6.
```

If z=u/v is reduced, primitive edges are `(av,bv,|u|)` and their body norm
is `c²v²+u²`. A cuboid with body at most H therefore satisfies

```text
q(P) ≤ (6 ceil(log2 H)+ceil(log2 C))/12.
```

The verified Gram lower bound has denominator `6*4^s` and numerator λ.
Consequently

```text
2λ * sum(n_i²) ≤ 4^s * [6 ceil(log2 H)+ceil(log2 C)].
```

All quantities are exact integers; logarithmic ceilings use bit lengths.
`direct_height.py` validates the Gram certificate against the **actual
normalized seeds**, not the input generators before doubling or torsion
translation. Every actual offset is checked to be killed by24. Nontorsion
offsets require an affine certificate and cannot reuse this bound.

For the default face(483,44,485), `H=5e27` gives:

| Generator mode | Certified sum-of-squares bound | Safe square-box bound |
|---|---:|---:|
| original | 15 | ±3 |
| doubled | 3 | ±1 |

The native path uses the containing square box, so it need not modify the
native lattice algorithm. The prebuilt certificates are
`direct_height_original.json` and `direct_height_doubled.json`; their exact
normalized points and hashes are in `certificate_manifest.json`.

This is complete within the supplied subgroup/torsion domain and body bound
when the requested box contains the certified coefficient bound. It is not a
full Mordell–Weil basis certificate or a proof about every face. Any requested
box smaller than the certified bound remains a smaller stated search.

For interpreting an odd-edge upper bound of100trillion, the safe body bound
is `(L²+1)//2=5e27`, derived from `(D−opposite_face)(D+opposite_face)=x²`.
It is not H=100trillion, and selected-face work earns no interval credit.

## Native and exact paths cover the same perfect-cuboid condition

The native route retains all existing finite-image, common-squareclass,
one-block, lattice, pole and optional p² logic. Only its supplied box bound
changes. Its reconstruction still evaluates the original Euler map and
checks all four equations. The body predicate is applied after that exact
reconstruction. A verified cuboid is saved even if its body is outside H.

The exact route checks the complete integer four-square condition at every
point of the small effective box. Thus it needs no modular tables and no
SymPy import when a prebuilt certificate is supplied. Adjacent group walks
cache each direction, then the same two directions and requested offsets
are combined. It preserves the exact original normalization and candidate
map. Its output set includes ordinary Euler points which the native
necessary sieve would reject; equality of these intermediate sets is not
claimed. The perfect-cuboid search domain is the same.

Negative/boundary audit records are buffered, then flushed and fsynced before
COMPLETE is committed. Failures remain INCOMPLETE and retain partial records.
A positive cuboid is immediately printed in full to stderr, appended/fsynced
to `VERIFIED_CANDIDATES.jsonl`, and saved in the result before exit42. It never
waits for negative-journal completion to be durably preserved. A final
negative-log durability failure cannot publish a successful coverage result.

## Bounded controls

`DIRECT_REVIEW.json` and its preserved `TEST_ONLY_DIRECT_...` directory record:

- 324 exact point-by-point comparisons with the original reconstruction;
- actual old-driver versus copied-native equality with body bound disabled;
- original and doubled modes, both torsion representatives, native/exact,
  and height on/off comparisons with the identical body predicate;
- every point removed by the certified bound independently classified
  outside the requested body limit;
- cold exact runs confirming no SymPy import and no native execution;
- wrong normalized-seed certificates, automatic conservative fallback,
  exact count/bit failures, and an injected final-negative-fsync failure;
- the known Euler direct/reciprocal-map discriminator.

Within-body record counts match on/off: original native12, exact46; doubled
native4, exact10. Those are validation counts, not runtime measurements.
The previous passing pre-buffer source/result are preserved separately.

## Root-run comparison

Use a new output directory for each run. For a fixed requested box and
body predicate, compare `native/off`, `native/on`, and `exact/on` (orauto).
Charge full process time, certificate verification, output durability and
table preparation; prebuild certificates identically before measured runs.

```bash
direct_dir=campaigns/20260906T011140Z/admissible_optimization_20260908/geometry_direct
"$direct_dir/geometry_job.sh" \
  --output-dir "$direct_dir/NEW_EXACT_RUN" \
  --generator-mode original --torsion both \
  --images full --prime-policy fixed --prime-count 32 --one-block 1 \
  --bound 1000000 --body-max 5000000000000000000000000000 \
  --height-cap on --height-certificate "$direct_dir/direct_height_original.json" \
  --engine auto
```

The wrapper retains the current shared CPU coordination lock, CPU0 affinity,
low priority and1GiB cgroup. No search starts automatically. Python3.11+
standard library suffices for exact execution with supplied certificates;
native tables and certificate construction retain the existing SymPy
dependency. Native source/binary pins and every changed helper are verified
by the driver; certificate construction and verification are reproducible
with `build_direct_certificates.py` and `review_direct.py` under the same cap.
