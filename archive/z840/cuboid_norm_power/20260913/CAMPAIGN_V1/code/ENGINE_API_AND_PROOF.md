# Exact norm-power engine: API, coverage and certificates

2026-09-13. `norm_power_engine.py` is a library, not a fleet controller.
It does not launch, terminate or modify any production workload. The old
native `family_fp_scan` protocol is reused without changes to its sources.
Python standard library only; no Sympy installation is required remotely.

## Frozen implementation

```
norm_power_engine.py
SHA256 7be4b1358a809d9edc35e6a84f66090cb8fc05283df0055f99c6ba6723f6e815
```

`test_norm_power_engine.py` and `ENGINE_TEST_CERTIFICATE.json` reproduce
the bounded exact checks (the original certificate pins the pre-pilot
version; FINAL_ENGINE_TEST_CERTIFICATE.json pins the campaign version).
The verifier's mathematical target is a pure
linear or irreducible-indefinite-quadratic power, not generic small defect.

## Job schema and API

```
job = {
  "shifts": [0,1,2,3,4,5,6,7],
  "D": 12,
  "target": {"kind": "quadratic", "coefficients": [-2,0,1]}
}
generation = generate_fp(job, path="job.fingerprints.bin", max_seconds=600)
verdict = verify_collision(job, [id_leg1,id_leg2,id_target],
                           candidate_path="job.CANDIDATE.json")
```

All coefficients are ascending: `[constant,linear,quadratic]`. `shifts`
must be sorted distinct integers; E is their number, 0<=E<=10. E<=D<=2E.
Every input shift/target coefficient is explicitly limited to 256 bits.
This is an implementation limit, not a number-theoretic exclusion.

Quadratic targets require primitive coefficients, positive leading
coefficient, and positive nonsquare discriminant. Linear targets use
primitive `[b,a]` with highest nonzero coefficient positive; `[1,0]` is
the infinity linear form after homogenization. Other input sectors are
rejected explicitly, not silently interpreted as covered.

`generate_fp` creates an exclusive immutable native binary and returns
N, expected pair count, evaluation points, source/input hashes and elapsed
generation time. With `path=None` it returns `(fingerprint,id)` records
in memory. It checks a generation wall limit; partial outputs on failure
remain evidence of incomplete work and must not receive coverage credit.

The native file format is a little-endian uint64 N followed by N pairs
of uint64 fingerprint and uint64 globally decodable label id. The controller
must independently verify native completion, exact pair counts, collision
capacity/no-overflow, source pins, and complete verification of every
returned collision. No such conditions are delegated to a final zero-hit
count.

`verify_collision` returns one of:

- `REJECTED`, with a precise reason: duplicate label, lower-degree batch,
  common polynomial factor, failed exact identity, or degree-zero constant
  map (not a new family).
- `FAMILY_DISCOVERY`: a fully reconstructed **nonzero** pure target-power
  identity with all three original polynomial root equations checked,
  coordinate normalization, exact factor-type certificate, and integer
  sample checks. It does not assert a cuboid or a solved Pell lift.
- `CANDIDATE`: an identically-zero defect specialized to primitive positive
  integer edges and independently checked against all four original squares.
  Evidence is written exclusively and durably if a path is provided. A
  storage failure remains attached to a sticky candidate result and must
  cause the caller to stop and retain that result.

Any identically-zero defect is tested before rejecting a noncanonical
degree/common-factor branch: a genuine zero is never thrown away solely
because another branch would represent it more primitively.

## Algebraic family domain

For a fixed shift set S, put

```
X0(t)=product_(s in S) (t+s),
X(t)=12X0(t).
```

For every exponent allocation k_s in {0,1,2}, and multiplier
lambda in {1/3,1/2,2/3,1,3/2,2,3}, define

```
d=product (t+s)^(k_s),
e=product (t+s)^(2-k_s),
Y=(6/lambda)e-(6lambda)d,
H=(6/lambda)e+(6lambda)d.
```

The multiplier coefficients are integers. Since de=X0^2, expansion proves
H^2-Y^2=144de=X^2. Thus all three rows in a candidate refer to precisely
the SAME common-edge polynomial X, not independently selected quotient
points.

Changing `(k,lambda)` to `(2-k,1/lambda)` changes Y to -Y and leaves H
unchanged. Retain the smaller raw id from that pair; discard the unique
self-paired zero partner `(all k=1,lambda=1)`. Because H has positive leading
coefficient, these are exactly the polynomial squared-partner duplicates:
equal Y^2 with the same X forces equal H, and H+Y,H-Y recover the factor
allocation and multiplier uniquely.

The multiplier index uses the displayed increasing pool. The allocation
is its usual most-significant-first base-three code. Raw label id is

```
7*allocation_code + multiplier_index.
```

No other rational multipliers or anchors are included in this chart.
In particular this seven-multiplier pool is not claimed to exhaust all
integer polynomial partners of the same anchor.

## Exact degree and common-factor partition

If K=sum k_s, H has degree max(K,2E-K); its positive leading terms cannot
cancel when K=E. A degree-D batch generates rows of degree at most D and
accepts nonzero families only when at least one of the three rows has
degree exactly D. Thus a family is assigned its actual homogeneous degree,
not inflated by unnecessary powers of the homogenizing coordinate.

Mark shift s in a row's mask exactly when k_s=1. At t=-s both Y and H vanish
iff that mask bit is present: for k_s=0 or 2, precisely one of d,e is nonzero
there. Because every polynomial common factor must divide X, the seven
coordinates have a nonconstant common polynomial factor iff all three
masks intersect. Accepted nonzero families require empty intersection.
The verifier independently computes the rational polynomial gcd to check
this mask argument. At infinity at least one H has degree D, so there is
no common projective basepoint there either. It then removes the common
integer coefficient content explicitly.

The number of generated rows is computed independently from the coefficient
distribution of (1+x+x^2)^E. If

```
A(E,D)=sum_(k=2E-D..D) [x^k](1+x+x^2)^E,
```

then N=(7A(E,D)-1)/2. The native join has N(N-1)/2 unordered leg-pair slots
and considers every distinct possible target with matching fingerprint.
It does not explicitly form the N^3 triple product.

## Target projection and full exact reconstruction

Let Phi(t)=R(t)^D for a quadratic target, or Phi(t)=L(t)^(2D) for a linear
target. After homogenization its intended degree is 2D, including the
constant affine target Phi=1, which becomes Q^(2D).

Choose distinct deterministic integer arguments u,v starting at 1,000,003
(or higher to keep all anchor factors positive) where both anchor
and target are nonzero modulo M=2^61-1. For each row compute

```
fp(Y)=Y(v)^2 Phi(u)-Y(u)^2 Phi(v) mod M.
```

Every exact identity

```
Y1(t)^2+Y2(t)^2-Y3(t)^2 = c Phi(t)
```

necessarily gives fp(Y1)+fp(Y2)=fp(Y3). This includes c=0. This is an exact
linear projection, not a probabilistic assertion of equality. Every native
collision is reconstructed as integer coefficient polynomials, all three
through-edge identities are rechecked, and proportionality is checked
coefficient by coefficient. Nonzero quadratic matches carry the exact
positive nonsquare discriminant proving irreducibility over Q; linear
matches include the exact homogeneous linear form and exponent.

The output is independently suitable for the previous rational-curve
classifier; no classifier assumption substitutes for exact coefficient
equality.

## Exact zero specialization bound

Each generated Y is a nonzero polynomial. X has degree E and each Y has
degree at most D. Consequently the union of zeros of X,Y1,Y2,Y3 contains
at most E+3D distinct real points. Evaluating at E+3D+1 distinct integers
therefore produces a specialization with every required edge/partner
nonzero. Taking absolute values preserves the square equations.

For an exact zero identity, the verifier divides the physical edges by
gcd(X,Y1,Y2) and uses exact integer square roots to recheck

```
x^2+y^2, x^2+z^2, y^2+z^2, x^2+y^2+z^2.
```

No nonzero-defect identity, root on another curve, or near miss enters
the identically-zero candidate path. A nonzero **linear-power** identity
also has one exact rational zero: for L(t)=a*t+b it is the projective pair
(P,Q)=(-b,a), or (1,0) for the affine constant L=1. The engine evaluates
all seven normalized homogeneous coordinates at this SAME rational point
and performs the original four integer square checks if nondegenerate.
It must not overlook a cuboid at that rational zero merely because the
polynomial identity itself has nonzero coefficient. A nonzero irreducible
quadratic-power target has no rational zero.

The E=0 constant map is still tested for an actual zero but is not credited
as a nonzero family discovery.

## Measured local generator cost (not native join throughput)

These preliminary measurements were taken locally with results held in
memory. They are illustrative operation measurements, not campaign forecasts.

| E | D | Rows | Pair slots | Generation seconds |
|---|---|---|---|---|
| 6 | 12 | 2,551 | 3,252,525 | 0.0092 |
| 8 | 8 | 3,874 | 7,502,001 | 0.0278 |
| 8 | 16 | 22,963 | 263,638,203 | 0.0980 |
| 10 | 10 | 31,335 | 490,925,445 | 0.1953 |
| 10 | 20 | 206,671 | 21,356,347,785 | 0.9821 |

Generation uses modular evaluations rather than full polynomial expansion
for every row. Only collision triples incur large-integer polynomial and
gcd work. Generation is O(E*3^E) basic modular operations; the current native
join still has O(N^2) pair visits. Binary memory/storage is 8+16N bytes;
exact verifier degree is at most 40 for squared coordinate polynomials.

This is structural identity coverage, not coverage of odd edges through a
coordinate bound, and not a forecast of cuboid-finding probability. The
open complement includes other anchors, rational shifts, other multipliers,
larger degrees, other target forms, and isolated zeros of defects not
identically proportional to the chosen target.
