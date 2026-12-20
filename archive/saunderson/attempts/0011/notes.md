# Attempt 0011 — The 328 E_uV curves are all in distinct isogeny classes (OQ2 closed)

## Hypothesis
Many (m,n) might give isomorphic or isogenous E_uV curves. If so, one exact
L-ratio (one rank-0 certificate) could eliminate several fibers at once, cutting
the 328-fiber run to a handful of distinct curves. This is OPEN_QUESTION OQ2 and
would dramatically reduce the (already memory-bound) computation.

## Reason
Conductor is an **isogeny invariant** over Q: if E and E′ are Q-isogenous then
N(E)=N(E′). So distinct conductors ⇒ non-isogenous ⇒ distinct isogeny classes ⇒
no shared rank-0 certificate. Testing conductor distinctness is therefore a
decisive, cheap way to settle whether dedup is possible, without computing any
j-invariant or isogeny.

## Method
1. Confirm `data/scan_independent/uv328_conductors.tsv` holds the **E_uV**
   conductor (not E_PQ or E_3). Cross-checked against the live 6GB calibration:
   (77,32) in the file = 395935627263330 (15 digits), and the calibration
   computed `E_uV(77,32).conductor() = 395935627263330` — exact match. A second
   fiber (35,24) = 589394200489710 (15 digits) is consistent with the 4GB run
   having overflowed it at the same conductor.
2. Count distinct conductors among the 328.

## Result
All **328 E_uV conductors are distinct**. Hence all 328 E_uV curves lie in
**distinct isogeny classes**. Consequences:
- **OQ2 is impossible**: there is no isogeny-class dedup for the E_uV attack.
  Every fiber needs its own L-ratio; the 328-fiber run cannot be compressed.
- This is consistent with the family: the E_uV quartic
  (V2²u²+4(U2²−V2²))(W2²u²−4V2²) varies genuinely with (m,n) (its coefficients
  are (m²−n², 2mn, m²+n²) polynomials with no obvious quotient), and the
  conductors range over 14–20 digits with no collisions.

## Verification
- The isogeny-invariance of the conductor is standard (isogenous elliptic curves
  over Q have the same conductor).
- The file's conductor provenance is established by exact numerical match to an
  independent live computation (the 6GB calibration of E_uV(77,32)).
- The distinctness count is a direct `sort -u | wc -l` = 328 on 328 rows.

## Classification
USEFUL NEGATIVE RESULT — closes OQ2; the 328-fiber run is irreducible, so the
memory-bound 6GB run is the only way to finish it. No computation wasted.

## Next consequence
The 6GB run must process all 306 remaining fibers individually (no dedup). The
only ways to go faster are more RAM (to raise the stack and speed the L-ratio) or
a different rank-0 certificate that is cheaper than the full modular-symbol
L-ratio (e.g. a 2-descent + root-number + analytic non-vanishing shortcut — but
attempt 0006 showed 3-descent cannot certify rank 0 here, so that is unlikely).
