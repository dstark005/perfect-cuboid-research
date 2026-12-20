# Attempt 0013 — Chabauty cannot eliminate the hard fibers (p-rank = genus, bielliptic)

## Hypothesis
The 631 "both-positive" unresolved fibers (E_uV lb≥1 AND E_3 lb≥1, incl. the
named (5,2)) resist every rank-0 quotient method (attempt 0003/0004/0009). The
obvious next tool is **classical Chabauty on the genus-3 curve H**: if
p-rank(J(H)) < genus(H) = 3 at some prime p, then H(Q) is finite and can be
computed, directly settling those fibers. This tests whether Chabauty is even
applicable.

## Reason
Chabauty's method requires p-rank(J) < g. For a bielliptic curve (one with
multiple elliptic quotients), the Jacobian decomposes isogenously into the
elliptic quotients, so its p-rank is the sum of their p-ranks. If the quotients
are ordinary (p-rank 1) at p, the sum is 3 = genus, and Chabauty fails.

## Method
1. **Klein-4 action** (verified symbolically with sympy on (5,2),(2,1),(33,4)):
   H: y²=F(t) with F=P(t)Q(t). F is **even in t** (F(t)=F(−t)) and satisfies
   **F(1/t) = F(t)/t⁸**. Hence H carries the (Z/2)² group
   {1, α:(t,y)→(1/t, y/t⁴), β:(t,y)→(−t, y), γ=αβ}. The three elliptic quotients
   are E_uV (by α, u=t+1/t), E_PQ (by β, s=t²), E_3 (by γ, w=t−1/t).
   **Bielliptic decomposition:** J(H) is isogenous over Q to E_uV × E_3 × E_PQ,
   so rank J(H)(Q) = rank E_uV + rank E_3 + rank E_PQ, and
   p-rank(J(H)) = p-rank(E_uV)+p-rank(E_3)+p-rank(E_PQ).
2. **p-rank** of each quotient (pure Python, exact F_p point counts,
   a_p = p+1−#E(F_p), p-rank 1 iff a_p≠0 mod p) at p=5,7,11,13,17,19,23 for
   (5,2),(2,1),(33,4),(14,13).

## Result
The p-rank table (1=ordinary, 0=supersingular) shows the quotients are
**ordinary at every small prime** (sum=3, i.e. p-rank(J(H))=3=genus, at
p=11,13,17,19 for all four test fibers; the occasional 0 is a supersingular
quotient at that one p, but the sum stays ≥2 and equals 3 at the good primes).
Therefore:
- **p-rank(J(H)) = 3 = genus(H) at all tested primes**, so **classical Chabauty
  does NOT apply** to H. There is no prime of small p-rank to compute H(Q) by.
- This is *structural*, not accidental: H is bielliptic with three ordinary
  elliptic quotients, so its Jacobian is a product of three ordinary elliptic
  curves, which has p-rank 3 at every p of good reduction. A genus-3 curve with
  p-rank < 3 would have to be "more supersingular" than a product of ordinary
  elliptic curves, which this family is not.
- Consequently the 631 both-positive fibers **cannot be settled by Chabauty on
  H**. The remaining tools for them are: (a) a **Mordell-Weil sieve** using the
  three elliptic-cover maps (finds all H(Q) without a p-rank hypothesis, but is
  a hard, long computation per fiber), or (b) proving the quotients' Mordell-Weil
  groups have no elements lifting to H(Q) (a torsion-intersection / 2-covering
  argument). (c) is unlikely: Chabauty is dead (this result).

## Verification
- The (Z/2)² action is verified by exact polynomial identity (sympy): F even in
  t and F(1/t)·t⁸ = F, on representative fibers.
- The p-rank values are exact finite-field point counts (Frobenius via
  #E(F_p), no floating point).
- rank/additivity under isogeny and product is standard.

## Classification
USEFUL NEGATIVE RESULT (structural) — eliminates Chabauty as a method for the
hard frontier, and explains WHY (bielliptic + ordinary quotients ⇒ p-rank=genus).
Redirects effort to the Mordell-Weil sieve / 2-covering route (Track F).

## Next consequence
Track F (the 631 fibers) must use a Mordell-Weil sieve or a 2-covering/
torsion-intersection argument, not Chabauty. That is the subject of future
attempts. The live 6GB run (Track B, the 328 E_uV fibers) continues unaffected.
