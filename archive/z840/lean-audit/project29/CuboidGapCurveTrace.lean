import GaussianHeight

namespace Cuboid

theorem cuboid_gap_curve_identity {p q r d Δ t : ℤ}
    (hd : d = q - r) (ht : t = 2 * q - d)
    (hΔ : Δ = q ^ 2 * r ^ 2 + p ^ 2 * r ^ 2 - p ^ 2 * q ^ 2) :
    16 * d * p ^ 2 * t = (t ^ 2 - d ^ 2) ^ 2 - 16 * Δ := by
  subst t d Δ
  ring

/-- Completing the square in the square of the smallest edge gives a second
curve equation. It retains information in the repeated-root case of the quintic. -/
theorem cuboid_gap_discriminant_identity {x p q r Δ : ℤ}
    (hΔ : Δ = q ^ 2 * r ^ 2 + p ^ 2 * r ^ 2 - p ^ 2 * q ^ 2)
    (h : x ^ 4 * Δ = (p * q * r) ^ 2 * (2 * x ^ 2 - p ^ 2 - q ^ 2 + r ^ 2)) :
    (Δ * x ^ 2 - (p * q * r) ^ 2) ^ 2 = (p * q * r) ^ 2 * (q ^ 2 - r ^ 2) * (p ^ 4 - Δ) := by
  subst Δ
  linear_combination (q ^ 2 * r ^ 2 + p ^ 2 * r ^ 2 - p ^ 2 * q ^ 2) * h

/-- After normalizing by `d`, the repeated-root case maps to one fixed
genus-two curve. Its first coordinate is `T²` and its second is `P * J`. -/
theorem cuboid_singular_gap_curve {T P J : ℚ}
    (hP : P ^ 2 = T ^ 3 - 2 * T) (hJ : J ^ 2 = T * (P ^ 4 - 16)) :
    (P * J) ^ 2 = T ^ 2 * (T ^ 2 - 2) * (T ^ 2 - 4) * (T ^ 4 + 4) := by
  calc
    (P * J) ^ 2 = P ^ 2 * J ^ 2 := by ring
    _ = _ := by rw [hJ, show P ^ 4 = (P ^ 2) ^ 2 by ring, hP]; ring


end Cuboid
