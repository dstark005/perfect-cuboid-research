import GaussianCoherence
import Mathlib.FieldTheory.Finite.Basic

namespace Cuboid

/-- Multiplying the real-coordinate equations gives the sum of the two real
rows. Multiplying the signed sum-coordinate equations gives the other row
forms. These identities hold before imposing any divisibilities. -/
theorem critical_coordinate_products (v w : GaussianInt) (s t : ℤ)
    (hs : s ^ 2 = 1) (ht : t ^ 2 = 1) :
    2 * v.re * w.re = (v * w).re + (v * star w).re ∧
    (s = t → (v.re + s * v.im) * (w.re + t * w.im) =
      (v * star w).re + s * (v * w).im) ∧
    (s = -t → (v.re + s * v.im) * (w.re + t * w.im) =
      (v * w).re + s * (v * star w).im) := by
  simp only [Zsqrtd.re_mul, Zsqrtd.im_mul, Zsqrtd.re_star, Zsqrtd.im_star]
  refine ⟨by ring, ?_, ?_⟩
  · rintro rfl
    linear_combination v.im * w.im * hs
  · rintro rfl
    linear_combination -v.im * w.im * ht

/-- The same-sign branch gives a quartic and a fourth-root-of-minus-one
constraint at each prime of the other pair. -/
theorem critical_same_sign_relation {M N u H E : ℤ}
    (hE : E = N ^ 2 - M * H) (hrow : H ^ 2 + 4 * u ^ 2 = N ^ 2)
    (hbody : (M ^ 2 + u ^ 2) ^ 2 + E ^ 2 = (M * N) ^ 2) :
    (M ^ 2 - u ^ 2) ^ 2 = N ^ 2 * (2 * M * H - N ^ 2) := by
  rw [hE] at hbody
  linear_combination hbody - M ^ 2 * hrow

/-- A prime supporting the fourth-root condition in the surviving branch
must be one modulo eight. -/
theorem critical_prime_mod_eight (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) (r : ZMod p)
    (hpow : r ^ 4 = -1) : p % 8 = 1 := by
  have hnot : (-1 : ZMod p) ≠ 1 := by
    intro h
    have htwo : (2 : ZMod p) = 0 := by linear_combination -h
    have hd : p ∣ 2 := (ZMod.natCast_eq_zero_iff 2 p).mp (by exact htwo)
    exact hp ((Nat.dvd_prime Nat.prime_two).mp hd |>.resolve_left (Fact.out : p.Prime).ne_one)
  have horder8 : orderOf r ∣ 8 := by
    apply orderOf_dvd_of_pow_eq_one
    rw [show (8 : ℕ) = 4 * 2 by decide, pow_mul, hpow]
    ring
  have horder4 : ¬ orderOf r ∣ 4 := by
    intro h
    exact hnot (hpow.symm.trans ((orderOf_dvd_iff_pow_eq_one).mp h))
  have heq : orderOf r = 8 := by
    have hle := Nat.le_of_dvd (by decide : 0 < 8) horder8
    interval_cases orderOf r <;> simp_all
  have hne : r ≠ 0 := by
    intro h
    exact (neg_ne_zero.mpr (one_ne_zero : (1 : ZMod p) ≠ 0)) (by simpa [h] using hpow.symm)
  have hd := orderOf_dvd_of_pow_eq_one (ZMod.pow_card_sub_one_eq_one hne)
  rw [heq] at hd
  have hpos := (Fact.out : p.Prime).pos
  omega

/-- The opposite-sign branch gives two square identities after replacing
the positive difference between the body factors by `u`. -/
theorem critical_opposite_sign_relations {M N u H E : ℤ}
    (hN : N = M + u) (hrow : H ^ 2 + 4 * u ^ 2 = N ^ 2)
    (hbody : (M ^ 2 + u ^ 2) ^ 2 + E ^ 2 = (M * N) ^ 2) :
    H ^ 2 = (M - u) * (M + 3 * u) ∧
    E ^ 2 = u * (M - u) * (2 * M ^ 2 + M * u + u ^ 2) := by
  rw [hN] at hrow hbody
  exact ⟨by linear_combination hrow, by linear_combination hbody⟩

/-- The binary quartic of the opposite-sign branch maps to the rank-zero
elliptic curve used in the arithmetic check. -/
theorem critical_quartic_to_elliptic {s v w : ℚ} (hv : v ≠ 0)
    (h : w ^ 2 = s ^ 4 + 5 * s ^ 2 * v ^ 2 + 8 * v ^ 4) :
    (s * w / v ^ 3) ^ 2 = (s ^ 2 / v ^ 2) ^ 3 +
      5 * (s ^ 2 / v ^ 2) ^ 2 + 8 * (s ^ 2 / v ^ 2) := by
  field_simp
  linear_combination s ^ 2 * h

/-- The ratios remaining in the same-sign branch lie on this plane
quartic. The normalization uses the nonzero product of the positive pair. -/
theorem critical_same_sign_quartic {M N u H : ℚ} (hM : M ≠ 0)
    (hrow : H ^ 2 + 4 * u ^ 2 = N ^ 2)
    (hbranch : (M ^ 2 - u ^ 2) ^ 2 = N ^ 2 * (2 * M * H - N ^ 2)) :
    let s := H / M
    let x := u / M
    (s ^ 2 + 4 * x ^ 2) ^ 2 - 2 * s * (s ^ 2 + 4 * x ^ 2) + (1 - x ^ 2) ^ 2 = 0 := by
  dsimp only
  have h : (H ^ 2 + 4 * u ^ 2) ^ 2 - 2 * M * H * (H ^ 2 + 4 * u ^ 2) +
      (M ^ 2 - u ^ 2) ^ 2 = 0 := by
    rw [hrow, hbranch]
    ring
  field_simp
  linear_combination h

/-- The affine quartic and its two partial derivatives have no common zero
in characteristic zero. -/
theorem critical_quartic_affine_smooth {K : Type*} [Field K] [CharZero K] (s x : K)
    (hf : (s ^ 2 + 4 * x ^ 2) ^ 2 - 2 * s * (s ^ 2 + 4 * x ^ 2) + (1 - x ^ 2) ^ 2 = 0)
    (hs : 4 * s * (s ^ 2 + 4 * x ^ 2) - 2 * (s ^ 2 + 4 * x ^ 2) - 4 * s ^ 2 = 0)
    (hx : 4 * x * (4 * s ^ 2 + 17 * x ^ 2 - 4 * s - 1) = 0) : False := by
  by_cases hx0 : x = 0
  · subst x
    have hfactor : (2 * s ^ 2) * (2 * s - 3) = 0 := by linear_combination hs
    rcases mul_eq_zero.mp hfactor with hzero | hthree
    · have hz : s = 0 := eq_zero_of_pow_eq_zero ((mul_eq_zero.mp hzero).resolve_left (by norm_num))
      norm_num [hz] at hf
    · have hz : s = 3 / 2 := by linear_combination hthree / 2
      norm_num [hz] at hf
  · have hk : 4 * s ^ 2 + 17 * x ^ 2 - 4 * s - 1 = 0 :=
      (mul_eq_zero.mp hx).resolve_left (mul_ne_zero (by norm_num) hx0)
    have hg : s ^ 4 - 2 * s ^ 3 - 8 * s ^ 2 - 8 * s + 16 = 0 := by
      linear_combination 17 * hf - (4 * s ^ 2 + 17 * x ^ 2 - 4 * s - 1) * hk
    have hd : 4 * s ^ 3 - 6 * s ^ 2 - 16 * s - 8 = 0 := by
      linear_combination 17 * hs - (16 * s - 8) * hk
    have he : (2176 : K) = 0 := by
      linear_combination (-12 * s ^ 2 - 14 * s + 112) * hg +
        (3 * s ^ 3 + 2 * s ^ 2 - 44 * s - 48) * hd
    exact (by norm_num : (2176 : K) ≠ 0) he

/-- The leading homogeneous form has no projective singularity. -/
theorem critical_quartic_smooth_at_infinity {K : Type*} [Field K] [CharZero K] (s x : K)
    (hf : (s ^ 2 + 4 * x ^ 2) ^ 2 + x ^ 4 = 0)
    (hs : 4 * s * (s ^ 2 + 4 * x ^ 2) = 0) : s = 0 ∧ x = 0 := by
  rcases mul_eq_zero.mp hs with hzero | hsum
  · have hz := (mul_eq_zero.mp hzero).resolve_left (by norm_num)
    have hx : (17 : K) * x ^ 4 = 0 := by linear_combination hf - s * (s ^ 2 + 8 * x ^ 2) * hz
    exact ⟨hz, eq_zero_of_pow_eq_zero ((mul_eq_zero.mp hx).resolve_left (by norm_num))⟩
  · have hx : x ^ 4 = 0 := by linear_combination hf - (s ^ 2 + 4 * x ^ 2) * hsum
    have hx0 := eq_zero_of_pow_eq_zero hx
    exact ⟨by simpa [hx0] using hsum, hx0⟩

/-- A cuboid in the same-sign branch supplies the two square roots on the
Prym cover, in addition to a point on the plane quartic. -/
theorem critical_prym_cover_equations {M N u H : ℚ} (hM : M ≠ 0) (hN : N ≠ 0)
    (hrow : H ^ 2 + 4 * u ^ 2 = N ^ 2)
    (hbranch : (M ^ 2 - u ^ 2) ^ 2 = N ^ 2 * (2 * M * H - N ^ 2)) :
    let s := H / M
    let x := u / M
    let r := N / M
    let w := (M ^ 2 - u ^ 2) / (M * N)
    s ^ 2 + 4 * x ^ 2 = r ^ 2 ∧ 1 - x ^ 2 = r * w ∧
      2 * s - (s ^ 2 + 4 * x ^ 2) = w ^ 2 := by
  dsimp only
  refine ⟨?_, ?_, ?_⟩
  · field_simp
    linear_combination hrow
  · field_simp
  · field_simp
    linear_combination -hbranch - N ^ 2 * hrow

/-- The cover is locally a square root of a unit on the projective quartic
because the three quadratic forms have no common projective zero. -/
theorem critical_prym_no_common_zero {K : Type*} [Field K] [CharZero K] (s x z : K)
    (h₁ : s ^ 2 + 4 * x ^ 2 = 0) (h₂ : z ^ 2 - x ^ 2 = 0)
    (h₃ : 2 * s * z - (s ^ 2 + 4 * x ^ 2) = 0) : s = 0 ∧ x = 0 ∧ z = 0 := by
  have hsz : s * z = 0 := by linear_combination (h₁ + h₃) / 2
  rcases mul_eq_zero.mp hsz with hs | hz
  · have hx : x ^ 2 = 0 := by linear_combination (h₁ - s * hs) / 4
    have hx0 := eq_zero_of_pow_eq_zero hx
    exact ⟨hs, hx0, by simpa [hx0] using h₂⟩
  · have hx : x ^ 2 = 0 := by linear_combination z * hz - h₂
    have hx0 := eq_zero_of_pow_eq_zero hx
    exact ⟨by simpa [hx0] using h₁, hx0, hz⟩

#print axioms critical_coordinate_products
#print axioms critical_same_sign_relation
#print axioms critical_prime_mod_eight
#print axioms critical_opposite_sign_relations
#print axioms critical_quartic_to_elliptic
#print axioms critical_same_sign_quartic
#print axioms critical_quartic_affine_smooth
#print axioms critical_quartic_smooth_at_infinity
#print axioms critical_prym_cover_equations
#print axioms critical_prym_no_common_zero

end Cuboid
