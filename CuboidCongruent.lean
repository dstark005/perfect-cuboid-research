import GaussianHeight

/-!
# The positive congruent-number model

This is the coordinate construction of Paulsen and West. It applies to
every positive perfect cuboid and places the three associated rational
points on one common congruent-number curve, with a compatibility
equation independent of the integer parameter.
-/

namespace Cuboid

private theorem positive_half_angle {A B H : ℚ} (hA : 0 < A) (hB : 0 < B) (hH : 0 < H)
    (htri : A ^ 2 + B ^ 2 = H ^ 2) :
    let t := A / (H + B)
    (0 < t ∧ t < 1) ∧ 1 - t ^ 2 = 2 * B / (H + B) := by
  have hs : 0 < H + B := by positivity
  have hAH : A < H := by nlinarith [sq_pos_of_pos hB]
  refine ⟨⟨div_pos hA hs, (div_lt_one hs).mpr (by linarith)⟩, ?_⟩
  dsimp only
  field_simp [hs.ne']
  linear_combination -htri

private theorem half_angle_twist {A B H N s : ℚ} (hH : 0 < H + B)
    (htri : A ^ 2 + B ^ 2 = H ^ 2) (harea : A * B = 2 * N * s ^ 2) :
    let t := A / (H + B)
    N * (2 * s / (H + B)) ^ 2 = t - t ^ 3 := by
  have hdiff : (H + B) ^ 2 - A ^ 2 = 2 * B * (H + B) := by
    linear_combination -htri
  dsimp only
  calc
    N * (2 * s / (H + B)) ^ 2 =
        (A / (H + B)) * (2 * B / (H + B)) := by
      field_simp [hH.ne']
      linear_combination -harea
    _ = A / (H + B) - (A / (H + B)) ^ 3 := by
      field_simp [hH.ne']
      linear_combination -A * hdiff

private theorem half_angle_compatibility {A₁ B₁ H₁ A₂ B₂ H₂ A₃ B₃ H₃ : ℚ}
    (hp₁ : 0 < A₁ ∧ 0 < B₁ ∧ 0 < H₁) (hp₂ : 0 < A₂ ∧ 0 < B₂ ∧ 0 < H₂)
    (hp₃ : 0 < A₃ ∧ 0 < B₃ ∧ 0 < H₃)
    (h₁ : A₁ ^ 2 + B₁ ^ 2 = H₁ ^ 2) (h₂ : A₂ ^ 2 + B₂ ^ 2 = H₂ ^ 2)
    (h₃ : A₃ ^ 2 + B₃ ^ 2 = H₃ ^ 2)
    (hsum : B₁ * B₂ * A₃ + B₁ * A₂ * B₃ + A₁ * B₂ * B₃ - A₁ * A₂ * A₃ = 0) :
    let t₁ := A₁ / (H₁ + B₁)
    let t₂ := A₂ / (H₂ + B₂)
    let t₃ := A₃ / (H₃ + B₃)
    t₁ * t₂ + t₁ * t₃ + t₂ * t₃ = 1 := by
  let t₁ := A₁ / (H₁ + B₁)
  let t₂ := A₂ / (H₂ + B₂)
  let t₃ := A₃ / (H₃ + B₃)
  obtain ⟨⟨ht₁, _⟩, hr₁⟩ := positive_half_angle hp₁.1 hp₁.2.1 hp₁.2.2 h₁
  obtain ⟨⟨ht₂, ht₂'⟩, hr₂⟩ := positive_half_angle hp₂.1 hp₂.2.1 hp₂.2.2 h₂
  obtain ⟨⟨ht₃, ht₃'⟩, hr₃⟩ := positive_half_angle hp₃.1 hp₃.2.1 hp₃.2.2 h₃
  change 1 - t₁ ^ 2 = _ at hr₁
  change 1 - t₂ ^ 2 = _ at hr₂
  change 1 - t₃ ^ 2 = _ at hr₃
  have hb₁ : H₁ + B₁ ≠ 0 := (add_pos hp₁.2.2 hp₁.2.1).ne'
  have hb₂ : H₂ + B₂ ≠ 0 := (add_pos hp₂.2.2 hp₂.2.1).ne'
  have hb₃ : H₃ + B₃ ≠ 0 := (add_pos hp₃.2.2 hp₃.2.1).ne'
  have himag :
      (1 - t₁ ^ 2) * (1 - t₂ ^ 2) * (2 * t₃) +
        (1 - t₁ ^ 2) * (2 * t₂) * (1 - t₃ ^ 2) +
        (2 * t₁) * (1 - t₂ ^ 2) * (1 - t₃ ^ 2) - (2 * t₁) * (2 * t₂) * (2 * t₃) = 0 := by
    rw [hr₁, hr₂, hr₃]
    dsimp [t₁, t₂, t₃]
    field_simp [hb₁, hb₂, hb₃]
    linear_combination 8 * hsum
  have hp : 0 < t₁ + t₂ + t₃ - t₁ * t₂ * t₃ := by
    change 0 < t₁ at ht₁
    change 0 < t₂ at ht₂
    change 0 < t₃ at ht₃
    change t₂ < 1 at ht₂'
    change t₃ < 1 at ht₃'
    have hlt : t₂ * t₃ < 1 := calc
      t₂ * t₃ < 1 * t₃ := mul_lt_mul_of_pos_right ht₂' ht₃
      _ < 1 := by simpa using ht₃'
    have hlt' := mul_lt_mul_of_pos_left hlt ht₁
    linarith
  have hprod : (1 - (t₁ * t₂ + t₁ * t₃ + t₂ * t₃)) * (t₁ + t₂ + t₃ - t₁ * t₂ * t₃) = 0 := by
    linear_combination himag / 2
  change t₁ * t₂ + t₁ * t₃ + t₂ * t₃ = 1
  exact (sub_eq_zero.mp ((mul_eq_zero.mp hprod).resolve_right hp.ne')).symm

/-- If (xyzD/2=N s^2), all three half-angle points are on the
same congruent-number curve. Strict edge positivity is used in the
compatibility equation through the positive half-angle coordinates. -/
theorem perfect_cuboid_congruent_model {x y z a b c D N s : ℚ}
    (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hD : 0 < D)
    (hxy : x ^ 2 + y ^ 2 = a ^ 2) (hxz : x ^ 2 + z ^ 2 = b ^ 2)
    (hyz : y ^ 2 + z ^ 2 = c ^ 2) (hbody : x ^ 2 + y ^ 2 + z ^ 2 = D ^ 2)
    (harea : x * y * z * D = 2 * N * s ^ 2) :
    let t₁ := x * D / (a * b + y * z)
    let t₂ := y * D / (a * c + x * z)
    let t₃ := z * D / (b * c + x * y)
    (0 < t₁ ∧ t₁ < 1) ∧ (0 < t₂ ∧ t₂ < 1) ∧ (0 < t₃ ∧ t₃ < 1) ∧
    N * (2 * s / (a * b + y * z)) ^ 2 = t₁ - t₁ ^ 3 ∧
    N * (2 * s / (a * c + x * z)) ^ 2 = t₂ - t₂ ^ 3 ∧
    N * (2 * s / (b * c + x * y)) ^ 2 = t₃ - t₃ ^ 3 ∧
    t₁ * t₂ + t₁ * t₃ + t₂ * t₃ = 1 := by
  have h₁ : (x * D) ^ 2 + (y * z) ^ 2 = (a * b) ^ 2 := by
    rw [mul_pow a b, ← hxy, ← hxz]
    linear_combination -x ^ 2 * hbody
  have h₂ : (y * D) ^ 2 + (x * z) ^ 2 = (a * c) ^ 2 := by
    rw [mul_pow a c, ← hxy, ← hyz]
    linear_combination -y ^ 2 * hbody
  have h₃ : (z * D) ^ 2 + (x * y) ^ 2 = (b * c) ^ 2 := by
    rw [mul_pow b c, ← hxz, ← hyz]
    linear_combination -z ^ 2 * hbody
  refine ⟨(positive_half_angle (by positivity) (by positivity) (by positivity) h₁).1,
    (positive_half_angle (by positivity) (by positivity) (by positivity) h₂).1,
    (positive_half_angle (by positivity) (by positivity) (by positivity) h₃).1,
    half_angle_twist (by positivity) h₁ (by linear_combination harea),
    half_angle_twist (by positivity) h₂ (by linear_combination harea),
    half_angle_twist (by positivity) h₃ (by linear_combination harea), ?_⟩
  exact half_angle_compatibility
    ⟨by positivity, by positivity, by positivity⟩
    ⟨by positivity, by positivity, by positivity⟩
    ⟨by positivity, by positivity, by positivity⟩
    h₁ h₂ h₃ (by linear_combination x * y * z * D * hbody)

#print axioms perfect_cuboid_congruent_model

end Cuboid
