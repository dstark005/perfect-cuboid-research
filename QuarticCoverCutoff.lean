import GaussianHeight

/-!
# Height calculation for the fourth-root cover

The arithmetic-geometric argument in `research/quartic_cover_cutoff.md`
constructs a field of degree at most 16 and bounds its root discriminant.
These lemmas check the numerical height comparison, with the
discriminant estimate and the conjectural height input as hypotheses.
-/

namespace Cuboid

/-- The odd squareclass and the product of the faces give a bound at
all primes for the fourth-root lift. Here `R` is its root discriminant. -/
theorem quartic_cover_discriminant_budget {D a b c L R C₂ : ℝ}
    (hD : 0 < D) (hL : 0 ≤ L) (h₂ : 0 ≤ C₂)
    (ha : 0 ≤ a ∧ a ≤ D) (hb : 0 ≤ b ∧ b ≤ D) (hc : 0 ≤ c ∧ c ≤ D)
    (hcore : L ^ 2 ≤ D ^ 4)
    (hram : R ^ 4 ≤ C₂ * L * (a * b * c) ^ 2) :
    R ^ 4 ≤ C₂ * D ^ 8 := by
  have hL' : L ≤ D ^ 2 := by
    by_contra! h
    have hp := mul_pos (sub_pos.mpr h) (add_pos_of_nonneg_of_pos hL (sq_pos_of_pos hD))
    nlinarith
  have habc : a * b * c ≤ D ^ 3 := by
    have hab := mul_le_mul ha.2 hb.2 hb.1 hD.le
    calc
      a * b * c ≤ (D * D) * D := mul_le_mul hab hc.2 hc.1 (by positivity)
      _ = D ^ 3 := by ring
  have habc' := pow_le_pow_left₀ (mul_nonneg (mul_nonneg ha.1 hb.1) hc.1) habc 2
  calc
    R ^ 4 ≤ C₂ * L * (a * b * c) ^ 2 := hram
    _ ≤ (C₂ * D ^ 2) * (D ^ 3) ^ 2 := by
      exact mul_le_mul (mul_le_mul_of_nonneg_left hL' h₂) habc' (sq_nonneg _) (by positivity)
    _ = C₂ * D ^ 8 := by ring

/-- A height estimate with exponent nine for the fourth power of the
root discriminant gives a single size cutoff. This is the consequence
of the coefficient-one Vojta inequality with a quarter-height
allowance, outside its exceptional set. -/
theorem quartic_cover_height_cutoff {D a b c L R C₂ C : ℝ}
    (hD : 0 < D) (hL : 0 ≤ L) (h₂ : 0 ≤ C₂) (hC : 0 ≤ C)
    (ha : 0 ≤ a ∧ a ≤ D) (hb : 0 ≤ b ∧ b ≤ D) (hc : 0 ≤ c ∧ c ≤ D)
    (hcore : L ^ 2 ≤ D ^ 4)
    (hram : R ^ 4 ≤ C₂ * L * (a * b * c) ^ 2)
    (hheight : D ^ 9 ≤ C * R ^ 4) :
    D ≤ C * C₂ := by
  have hdisc := quartic_cover_discriminant_budget hD hL h₂ ha hb hc hcore hram
  have h := hheight.trans (mul_le_mul_of_nonneg_left hdisc hC)
  have h' : D * D ^ 8 ≤ (C * C₂) * D ^ 8 := by
    calc
      D * D ^ 8 = D ^ 9 := by ring
      _ ≤ C * (C₂ * D ^ 8) := h
      _ = (C * C₂) * D ^ 8 := by ring
  exact le_of_mul_le_mul_right h' (pow_pos hD 8)

#print axioms quartic_cover_discriminant_budget
#print axioms quartic_cover_height_cutoff

end Cuboid
