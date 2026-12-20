# Proof, completeness, and limits

## Domain and unchanged fallback

The caller supplies a proved odd factorization of `R`; the family consists of odd primes `P` outside `R`, each with exponent one in `x=R*P`, within the declared half-open odd-edge interval. Both interval endpoints and `R` are below `2^50`. This is a family solver, not an enumeration of every odd edge in that interval. Existing whole-family bounds, support conditions, annulus join, mixed forms, exact rational quadratic solver, seven-length verification, and immediate witness persistence remain in place.

The new condition is applied only when all three labels are endpoint forms and `P<R`. The `R≤P<sqrt(2)R` annulus uses the existing exact alpha-one target join. Cases containing a middle form retain their original search. No mixed/interior extension is claimed. For `body_min>0`, completeness refers to the declared odd-prime family above that physical body threshold; incidental rational/even parameter roots are extra opportunities, not an enlarged certified domain. The body-zero controls also compare those diagnostic roots.

## Necessary odd-valuation witnesses

Put `M=R²`. An endpoint form has doubled leg `B*P²-A`, where `A*B=M`. For three endpoint labels `Bi,Bj,Bk`, the quadratic in `T=P²` expressing the remaining face equation has discriminant

\[
\Delta=\left(\frac{2M}{B_iB_jB_k}\right)^2
(B_i^2+B_j^2)(B_k^2-B_i^2)(B_k^2-B_j^2).
\]

Let `p` be an odd prime outside `R` with odd valuation in `Bi²+Bj²`. All endpoint labels are units at `p`, and the prefactor is a rational square. If neither difference factor vanishes modulo `p`, the nonzero discriminant has odd `p`-valuation and cannot be a rational square. Thus every viable target satisfies

\[
B_k\equiv B_i,-B_i,B_j,\text{ or }-B_j\pmod p.
\]

The four roots are distinct: equality between the two sign pairs would imply `Bi²=Bj²`, whereas the witnessed norm implies `Bi²=-Bj²`; together they contradict `p` odd and `Bi` a unit. If the discriminant is zero, a vanishing difference already satisfies the condition. The condition is necessary, never sufficient.

Witness discovery divides `Bi,Bj` by their integer gcd before squaring. This removes a square factor and preserves all odd valuations outside `R`. The normalized sum has no odd prime congruent to 3 modulo 4. Powers of 2 are stripped; the implementation trials proved primes congruent to 1 modulo 4 up to the selected bound and records exact odd valuations only. Any additional residual is used only if it fits 64 bits, is outside `R`, and passes the deterministic seven-base Miller–Rabin test. A prime residual after complete division by the trial primes has exponent one in the remaining norm. A composite, unknown, or wider residual is retained without exclusion.

## Exact generation of the same target label

Select a bounded subset of distinct witnessed primes and form their product `S`. CRT constructs every combination of the four permitted residues, at most 64 classes under the default three-prime limit. These constraints concern the same actual target `Bk`, rather than different existential labels for different primes.

The known factor axes of `R²` split into two disjoint groups. Their complete exponent lists generate `L` and `H`, so each actual divisor `Bk=L*H` has one representation. Original prime-support bit positions are retained when the axes move. Since every prime in `S` lies outside `R`, `L` is invertible modulo `S`. For each CRT class `r` and each compatible `L`, the sorted residue index returns **every** `H` satisfying `H=r/L mod S`, including residue collisions. Multiplication recovers the actual divisor and its original label index. The result is intersected with the caller's unchanged support/order/body candidate set, then tested against **all** discovered witnesses, including witnesses not included in `S`.

When bounded progression enumeration is cheaper, the code instead visits each positive `r+tS≤M` and retains it only if it occurs in the complete actual-divisor index. These two methods return the same constrained target set. An ideal arithmetic progression sparsity bound is not itself a claimed runtime bound; factorization shape, cache construction, candidate sparsity, and the unchanged mixed search still cost work.

`lenstra_threshold` is telemetry for `S³>M`; no implementation or complexity claim for Lenstra's general polynomial divisor algorithm is made.

## Resource and arithmetic safety

GMP stores `R²`, normalized norms, CRT moduli, half-products, and progression coordinates. Modular multiplication for proved 64-bit primes uses unsigned 128-bit products. The Linux GMP interface requires a 64-bit `unsigned long`, checked at compile time. The constructor verifies the complete ordered divisor list, distinct proved factors, positive bounded exponents, `R<2^50`, and at most 8,192 divisors.

CRT and cache capacities are explicit. No usable witness leaves the candidate set unchanged. No usable CRT class selection falls back to the same-witness bitset filter. The adaptive route may scan the original surviving labels. If a generation allocation fails, uncommitted generated output is discarded, caches are cleared, and the remaining candidate set is checked by exact scan. Necessary filters already applied before an allocation failure remain safe; the fallback does not assume every allocation failed before modifying a candidate bit. Other invalid-input or resource exceptions propagate to the family's incomplete/nonzero path. A timeout never establishes an empty family.

The new library has no GPU execution, global shared cache, production dispatcher registration, or campaign credit path. Integrating it into a broader engine would require preserving this family-domain dispatch and ordinary complete fallback, plus a new whole-program benchmark.
