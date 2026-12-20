import CuboidLengthLattice

/-! Exact implications used for the optional finite-field intersection test.
The finite residue lists and p-adic congruences are checked separately in Sage. -/
namespace Cuboid.Dense
open Finset

theorem bounded_zero {m Q B H h : ℕ} (a v : ℕ → ℤ)
    (ha : ∀ j < m, (a j).natAbs ≤ B)
    (hv : ∀ j < m, (v j).natAbs ≤ H^h)
    (hc : (Q:ℤ)^m ∣ ∑ j ∈ range m, a j * v j)
    (hs : m*B*H^h < Q^m) :
    (∑ j ∈ range m, a j * v j) = 0 := by
  apply Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hc
  rw [Int.natAbs_pow, Int.natAbs_natCast]
  apply lt_of_le_of_lt (Int.natAbs_sum_le _ _) _
  calc
    _ ≤ ∑ _j ∈ range m, B*H^h := by
      apply sum_le_sum
      intro j hj
      rw [Int.natAbs_mul]
      exact Nat.mul_le_mul (ha j (mem_range.mp hj)) (hv j (mem_range.mp hj))
    _ = m*B*H^h := by simp [mul_assoc]
    _ < _ := hs

section Reduction
variable {K : Type*} [Field K]

/-- Variables are reduced lengths, not their square classes. -/
def onGraph (x y z : K) : Prop :=
  (y^2 - 3*(x^2-z^2))*(z^2)^256 = (x^2)^257

theorem scale (x y z a : K) (h : onGraph x y z) : onGraph (a*x) (a*y) (a*z) := by
  unfold onGraph at *
  rw [mul_pow a y, mul_pow a x, mul_pow a z,
      show a^2*y^2-3*(a^2*x^2-a^2*z^2) = a^2*(y^2-3*(x^2-z^2)) by ring,
      mul_pow (a^2) (z^2), mul_pow (a^2) (x^2),
      show (a^2)^257 = a^2*(a^2)^256 by ring]
  rw [mul_mul_mul_comm, h]

theorem infinity {x y : K} (h : onGraph x y 0) : x = 0 := by
  unfold onGraph at h
  by_contra hx
  have hn : (x^2)^257 ≠ 0 := pow_ne_zero _ (pow_ne_zero _ hx)
  exact hn (by simpa using h.symm)

/-- The normalized tests must include infinity. A predicate for
compatible remaining lengths and zero value may be used for good. -/
theorem reject {good : K → K → K → Prop}
    (invariant : ∀ x y z c, c ≠ 0 → good x y z → good (c*x) (c*y) (c*z))
    (affine : ∀ x y, onGraph x y 1 → ¬good x y 1)
    (boundary : ¬good 0 1 0)
    (x y z : K) (hg : onGraph x y z) (hp : x ≠ 0 ∨ y ≠ 0 ∨ z ≠ 0) :
    ¬good x y z := by
  intro h
  by_cases hz : z = 0
  · subst z
    have hx := infinity hg
    subst x
    have hy : y ≠ 0 := by simpa using hp
    have u := invariant 0 y 0 y⁻¹ (inv_ne_zero hy) h
    exact boundary (by simpa [hy] using u)
  · have u := invariant x y z z⁻¹ (inv_ne_zero hz) h
    have w := scale x y z z⁻¹ hg
    rw [inv_mul_cancel₀ hz] at w u
    exact affine _ _ w u
end Reduction

/-- A local sieve may be used before solving the two resultants. -/
theorem sieve {K : Type*} [Field K] {m Q B H h : ℕ} (a v : ℕ → ℤ)
    (ha : ∀ j < m, (a j).natAbs ≤ B) (hv : ∀ j < m, (v j).natAbs ≤ H^h)
    (hc : (Q:ℤ)^m ∣ ∑ j ∈ range m, a j * v j)
    (hs : m*B*H^h < Q^m)
    (good : K → K → K → Prop)
    (invariant : ∀ x y z c, c ≠ 0 → good x y z → good (c*x) (c*y) (c*z))
    (affine : ∀ x y, onGraph x y 1 → ¬good x y 1)
    (boundary : ¬good 0 1 0)
    (x y z : K) (hg : onGraph x y z) (hp : x ≠ 0 ∨ y ≠ 0 ∨ z ≠ 0)
    (reduce : (∑ j ∈ range m, a j * v j) = 0 → good x y z) : False :=
  reject invariant affine boundary x y z hg hp (reduce (bounded_zero a v ha hv hc hs))

#print axioms bounded_zero
#print axioms scale
#print axioms infinity
#print axioms reject
#print axioms sieve
end Cuboid.Dense
