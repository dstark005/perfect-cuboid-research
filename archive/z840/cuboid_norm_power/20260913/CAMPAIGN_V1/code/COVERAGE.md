# Proposed campaign coverage: exact finite identity domain

2026-09-13. This is a domain and completeness certificate for the proposed
campaign, NOT a statement that every job has completed. Completed coverage
is the union of the immutable manifest entries with valid completed
receipts. A deadline, error, overflow, unverified collision, or interrupted
job leaves that entry unresolved.

## 1. Precisely specified anchors, rows, and targets

The anchor pool consists of the empty set and all sets

\[
 S\subseteq\{0,1,\ldots,10\},\qquad 0\in S,\qquad 1\le|S|\le8.
\]

There are 968 nonempty sets: their counts by cardinality are
1,10,45,120,210,252,210,120. Empty S is a constant-shape chart, not an
unbounded family.

For E=|S| put X0=product_(s in S)(t+s) and X=12X0. Every row uses

\[
 \lambda\in\{1/3,1/2,2/3,1,3/2,2,3\},\qquad k_s\in\{0,1,2\},
\]

\[
 d=\prod_s(t+s)^{k_s},\quad e=\prod_s(t+s)^{2-k_s},\quad
 Y=(6/\lambda)e-6\lambda d,\quad H=(6/\lambda)e+6\lambda d.
\]

The common physical edge polynomial X is the SAME in all three rows.
Since de=X0^2, H^2-Y^2=X^2 exactly. The involution
(k,lambda)->(2-k,1/lambda) changes only the sign of Y. Keep one member
of every such orbit and exclude the identically-zero row
(all k_s=1,lambda=1). These are exactly the squared-polynomial-partner
duplicate classes in the specified multiplier pool.

A candidate triple has three distinct canonical labels. Either physical
leg order is equivalent; the auxiliary target row is distinguished.
Every genuine positive cuboid identity in these rows has three distinct
labels: a repeated target leaves a positive leg square as defect, and
equal physical legs would require a nonzero rational square root of 2.

Write homogeneous parameter coordinates as (P,Q). The 44 quadratic
targets are exactly

\[
 R(P,Q)=aP^2+bPQ+cQ^2,\quad
 1\le a\le3,\quad -3\le b,c\le3,\quad
 \gcd(a,b,c)=1,\quad b^2-4ac>0\text{ nonsquare}.
\]

The 16 linear targets are Q and the forms

\[
 L(P,Q)=aP+bQ,\quad 1\le a\le3,\quad-3\le b\le3,
 \quad\gcd(a,b)=1.
\]

Thus the finite target list contains 60 oriented forms. Equivalent forms
under rational changes of parameter are NOT claimed to be distinct new
mathematical families. Arbitrary rational translations, coefficient
bounds, quadratic fields, and target orientations outside this list are
not covered.

Every nonempty anchor set has degree batches D=E,E+1,...,2E. For a row
K=sum_s k_s and deg H=max(K,2E-K). The degree-D generator includes every
row with deg H<=D. Its count is

\[
 N(E,D)=\frac{7A(E,D)-1}{2},\qquad
 A(E,D)=\sum_{k=2E-D}^D[z^k](1+z+z^2)^E.
\]

The full proposed Cartesian manifest therefore has 395,760 nonempty-
anchor target/degree entries, before any documented theorem exclusions
or run-time truncation. The empty anchor case needs only one entry at
D=0: all projections are equivalent there. This is a manifest count,
not an assertion that all entries will fit the authorized time budget.

## 2. Nonzero identities: the exact canonical domain

For nonzero defect, the certified domain requires both:

1. D is the ACTUAL maximum degree of X,H1,H2,H3, not an inflated degree.
2. No anchor s has k_1s=k_2s=k_3s=1.

The second condition is precisely joint polynomial primitiveness.
Indeed all seven coordinates have a common factor t+s exactly when
that factor occurs centrally in all three rows. Every common factor
must divide X0, and X0 is squarefree. There is no common basepoint at
infinity because at least one coordinate attains D. Common integer
coefficient content is still removed explicitly; numerical
specialization gcds are NOT assumed to be 1.

For every triple in this canonical domain, a completed job decides
whether its same-point homogeneous defect is

\[
 F(P,Q)=\kappa R(P,Q)^D\quad\text{or}\quad
 F(P,Q)=\kappa L(P,Q)^{2D},\qquad\kappa\in\mathbb Q\setminus\{0\},
\]

for that job's selected target. Following primitive integer coefficient
normalization, the target's primitivity makes the resulting coefficient
an integer. A match is a full polynomial identity, not just two matching
evaluations or separately soluble square equations.

This finite search does NOT claim all nonzero identities from
nonprimitive anchor triples. Removing their common factors can remove
the anchor 0. Translating remaining anchors to restore 0 can then move
the target coefficients outside the bound-three target list. Therefore
the selected anchor/target pool is not automatically closed under that
normalization-plus-translation. Rejected nonprimitive nonzero triples
are explicitly outside this canonical coverage claim, not proved
impossible or silently counted elsewhere.

## 3. Zero identities and actual cuboid points

Identically-zero defects in the specified raw row pool are retained
REGARDLESS of common polynomial factors or an inflated degree batch.
They must be tested before those nonzero-family canonicality gates.
Every such triple has an actual degree D0 in [E,2E], so it occurs in
at least one batch. It satisfies every valid target projection, and a
completed target/degree job can detect it even if a different target
would provide a more canonical representation.

Every row Y is a nonzero polynomial. There are at most E+3D distinct
zeros of X,Y1,Y2,Y3 combined. Testing E+3D+1 distinct integer parameter
values therefore produces a nondegenerate specialization of a zero
identity. Absolute values make all coordinates positive. Divide the
physical edges by their gcd and independently verify the four original
integer square identities. Only that exact witness is a cuboid alert.

The E=0 chart has X=12 and canonical partners 16,9,5, with through-roots
20,15,13. Its three target orientations have defects 312,200,-150,
respectively, so it contains no cuboid. It is retained as an independent
constant-shape boundary check, not mislabeled as a nonconstant family.

A nonzero linear-power identity has one rational projective zero:
(-b:a) for L=aP+bQ, or (1:0) for L=Q. The engine evaluates all seven
NORMALIZED homogeneous coordinates at that same point and checks a
nondegenerate point against the original cuboid equations. A zero edge
or partner there is a genuine degenerate boundary point, not a cuboid.
A nonzero irreducible quadratic-power identity has no rational zero.

An isolated zero of a defect that is NOT identically proportional to a
chosen target is outside this search. Increasing the number of
templates does not turn this identity search into an isolated-cuboid
sweep.

## 4. Why the modular join is complete inside one job

Let phi(t)=R(t,1)^D or L(t,1)^(2D), and choose two distinct integer
arguments u,v where every anchor and phi is nonzero modulo the fixed
modulus. Set

\[
 a(Y)=Y(v)^2\phi(u)-Y(u)^2\phi(v)\pmod M.
\]

If Y1^2+Y2^2-Y3^2=kappa*phi identically, including kappa=0, then
a(Y1)+a(Y2)=a(Y3) modulo M. Every row is generated with its globally
decodable label. The exact native join visits all unordered distinct
physical-leg pairs and every matching distinct target label, including
hash duplicates. Consequently no genuine identity can be missed by
this projection.

The converse is deliberately not asserted. Every collision is fully
reconstructed using integer polynomial arithmetic, the three original
through-X square identities are checked, and proportionality is tested
coefficient by coefficient. Common factors, content, degrees, and the
zero-identity specialization path are handled at that same triple.

## 5. Conditions for coverage credit

A job receives completed coverage only if its stored evidence establishes
all of the following:

* immutable parameters and source/binary hashes match the manifest;
* generated rows equal the independently computed N(E,D), with a
  complete hashed binary input;
* the native join reports completion and exact pair count N(N-1)/2;
* no collision overflow or truncation occurred, and every returned
  collision was verified exactly;
* all discoveries/rejections were retained, any candidate was preserved
  before normal continuation, and no error or time limit interrupted
  the remaining verification.

Incomplete jobs and unfinished portions of the manifest are OPEN.
Repeated target projections, row representations, and overlapping
parameterized curves are not distinct odd edges resolved. There is no
claimed largest complete odd-edge interval, no probability improvement
estimate, and no comparison based on the sizes of integer coordinates
that a parametric formula might eventually produce.

## 6. Interpretation of a nonzero discovery

A verified exceptional-form identity is precisely the sort of fixed
rational curve that survives the bounded-defect classification. The
separate orbit lemma can then construct bounded nonzero JOINT-primitive
defects, subject to its nonzero-coordinate and same-map hypotheses.
Physical-edge primitiveness requires additional gcd/seed certification;
it is not automatic. A fixed nonzero defect does not approach zero and
is never a perfect cuboid. Such a discovery merits exact follow-up, not
promotion to a solved existence claim.
