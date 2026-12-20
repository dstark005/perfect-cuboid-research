import GaussianHeight

/-!
# Height budget for the double cover of the cuboid surface

The arithmetic-geometric argument in `research/cuboid_double_cover_cutoff.md`
accounts for the cusp and discriminant terms with the same product of edge
and body lengths. These lemmas check the prime-exponent budget and the
numerical cutoff from the stated discriminant and conjectural height inputs.
-/

namespace Cuboid

/-- At a prime dividing at most two core lengths, the square of the
common divisor and the squarefree part fit in the product of the lengths.
A zero valuation covers a prime appearing in only one core length. -/
theorem core_cusp_prime_budget (u v : ℕ) :
    2 * min u v + (u + v) % 2 ≤ u + v := by
  omega

/-- An effective form of the double-cover height inequality gives a
uniform bound for the body diagonal outside the exceptional set. -/
theorem double_cover_height_cutoff {D G n R C : ℝ}
    (hD : 0 < D) (hcore : G ^ 2 * n ≤ D ^ 4)
    (hdisc : R ^ 2 ≤ 8 * n) (hC : 0 ≤ C)
    (hheight : D ^ 5 ≤ C * (G * R) ^ 2) : D ≤ 8 * C := by
  have hbudget : (G * R) ^ 2 ≤ 8 * D ^ 4 := by
    calc
      (G * R) ^ 2 = G ^ 2 * R ^ 2 := by ring
      _ ≤ G ^ 2 * (8 * n) := mul_le_mul_of_nonneg_left hdisc (sq_nonneg G)
      _ = 8 * (G ^ 2 * n) := by ring
      _ ≤ 8 * D ^ 4 := mul_le_mul_of_nonneg_left hcore (by norm_num)
  have h : D * D ^ 4 ≤ (8 * C) * D ^ 4 := by
    calc
      D * D ^ 4 = D ^ 5 := by ring
      _ ≤ C * (G * R) ^ 2 := hheight
      _ ≤ C * (8 * D ^ 4) := mul_le_mul_of_nonneg_left hbudget hC
      _ = (8 * C) * D ^ 4 := by ring
  exact le_of_mul_le_mul_right h (pow_pos hD 4)

#print axioms core_cusp_prime_budget
#print axioms double_cover_height_cutoff

end Cuboid
