import GaussianCutoff
import Mathlib.Tactic.FieldSimp

namespace Cuboid

/-- Removing the opposite gcd factors from the four core lengths
keeps a single equation in their three ratios. -/
theorem core_gcd_body_formula {x y z D u v w U V W x' y' z' D' : ℚ}
    (hU : U ≠ 0) (hV : V ≠ 0) (hW : W ≠ 0)
    (hx : x = U * v * w * x') (hy : y = u * V * w * y')
    (hz : z = u * v * W * z') (hD : D = U * V * W * D')
    (hbody : x ^ 2 + y ^ 2 + z ^ 2 = D ^ 2) :
    ((v / V) * (w / W) * x') ^ 2 +
        ((u / U) * (w / W) * y') ^ 2 +
        ((u / U) * (v / V) * z') ^ 2 = D' ^ 2 := by
  rw [hx, hy, hz, hD] at hbody
  field_simp [hU, hV, hW]
  linear_combination hbody

/-- The two global squareclass invariants share a single budget in
the product of the four core coordinates. -/
theorem core_squareclass_height_bound {x y z D N L q : ℤ}
    (hx : 0 < x ∧ x ≤ D) (hy : 0 < y ∧ y ≤ D) (hz : 0 < z ∧ z ≤ D)
    (hN : 0 < N) (hL : 0 < L) (hq : q ≠ 0)
    (hcore : x * y * z * D = 2 * N * L ^ 2 * q ^ 2) :
    2 * N * L ^ 2 ≤ D ^ 4 := by
  have hD : 0 ≤ D := by omega
  have hbound := mul_le_mul_of_nonneg_right
    (mul_le_mul (mul_le_mul hx.2 hy.2 hy.1.le hD) hz.2 hz.1.le (by positivity)) hD
  have hq1 : 1 ≤ q ^ 2 := by
    have : 0 < q ^ 2 := sq_pos_of_ne_zero hq
    omega
  calc
    2 * N * L ^ 2 = (2 * N * L ^ 2) * 1 := by ring
    _ ≤ (2 * N * L ^ 2) * q ^ 2 := mul_le_mul_of_nonneg_left hq1 (by positivity)
    _ = x * y * z * D := hcore.symm
    _ ≤ D ^ 4 := by simpa [pow_succ] using hbound

end Cuboid
