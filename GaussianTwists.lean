import GaussianSupport
import Mathlib.Tactic.FieldSimp

/-!
# Cuboid twists and their elliptic quotients

The stereographic coordinate is `t = (y + iz) / (D + x)`. The three
square identities are the twist characters of the modular cover in
Stoll–Testa, §4. The quartic quotient gives a congruent-number curve.
-/

namespace Cuboid

section Field

variable {K : Type*} [Field K]

private theorem minus_face_twist {i x y z b D : K} (hi : i ^ 2 = -1)
    (hs : D + x ≠ 0) (hb : x ^ 2 + z ^ 2 = b ^ 2)
    (hD : x ^ 2 + y ^ 2 + z ^ 2 = D ^ 2) :
    ((D + b) * (x + b)) * (1 - ((y + i * z) / (D + x)) ^ 2) =
      (((D + x) * (D + b) - y ^ 2 - i * y * z) / (D + x)) ^ 2 := by
  let s := D + x
  have htrace : (D + b) * (x + b) = b * s + D * s - y ^ 2 := by
    dsimp [s]
    linear_combination hD - hb
  have hnum : s ^ 2 - (y + i * z) ^ 2 = 2 * (D * s - y ^ 2 - i * y * z) := by
    dsimp [s]
    linear_combination hD - z ^ 2 * hi
  have hnorm : (D * s - y ^ 2 - i * y * z) * (D * s - y ^ 2 + i * y * z) =
      (s * b) ^ 2 := by
    dsimp [s]
    linear_combination y ^ 2 * hD - (D + x) ^ 2 * (hD - hb) - y ^ 2 * z ^ 2 * hi
  change ((D + b) * (x + b)) * (1 - ((y + i * z) / s) ^ 2) =
    ((s * (D + b) - y ^ 2 - i * y * z) / s) ^ 2
  field_simp [show s ≠ 0 from hs]
  rw [hnum, htrace]
  linear_combination hnorm

/-- The two factors whose product defines the quartic quotient. Here
`a` and `b` are the face diagonals of `(x,y)` and `(x,z)`. -/
theorem stereographic_face_twists
    {i x y z a b D : K} (hi : i ^ 2 = -1) (hs : D + x ≠ 0)
    (ha : x ^ 2 + y ^ 2 = a ^ 2) (hb : x ^ 2 + z ^ 2 = b ^ 2)
    (hD : x ^ 2 + y ^ 2 + z ^ 2 = D ^ 2) :
    let t := (y + i * z) / (D + x)
    ((D + b) * (x + b)) * (1 - t ^ 2) =
      (((D + x) * (D + b) - y ^ 2 - i * y * z) / (D + x)) ^ 2 ∧
    ((D + a) * (x + a)) * (1 + t ^ 2) =
      (((D + x) * (D + a) - z ^ 2 + i * y * z) / (D + x)) ^ 2 := by
  refine ⟨minus_face_twist hi hs hb hD, ?_⟩
  have hswap : x ^ 2 + z ^ 2 + y ^ 2 = D ^ 2 := by linear_combination hD
  have hin : (-i) ^ 2 = -1 := by linear_combination hi
  have h := minus_face_twist hin hs ha hswap
  have hnum : ((z + (-i) * y) / (D + x)) ^ 2 = -((y + i * z) / (D + x)) ^ 2 := by
    field_simp [hs]
    linear_combination (y ^ 2 + z ^ 2) * hi
  rw [hnum] at h
  convert h using 2 <;> ring

/-- The twist character for the third face diagonal. -/
theorem stereographic_third_face_twist
    {i x y z c D : K} (hi : i ^ 2 = -1) (hs : D + x ≠ 0)
    (hc : y ^ 2 + z ^ 2 = c ^ 2) :
    ((D + x) * (c + y)) * (2 * ((y + i * z) / (D + x))) =
      (c + y + i * z) ^ 2 := by
  field_simp [hs]
  linear_combination hc - z ^ 2 * hi

/-- At a split prime where the second character ramifies, the reduction
of the stereographic coordinate satisfies `t² = 1`. Both other twist
coefficients must be squares after multiplication by 2. -/
theorem split_twist_at_one {i r₁ r₃ t : K} (hi : i ^ 2 = -1) (ht : t ^ 2 = 1)
    (hu : IsSquare (r₁ * (2 * t))) (hv : IsSquare (r₃ * (1 + t ^ 2))) :
    IsSquare (2 * r₁) ∧ IsSquare (2 * r₃) := by
  refine ⟨?_, ?_⟩
  · obtain ⟨a, ha⟩ := hu
    have ht' : t = 1 ∨ t = -1 := sq_eq_one_iff.mp ht
    rcases ht' with h | h
    · exact ⟨a, by rw [h] at ha; linear_combination ha⟩
    · exact ⟨i * a, by rw [h] at ha; linear_combination -ha - a ^ 2 * hi⟩
  · obtain ⟨b, hb⟩ := hv
    exact ⟨b, by rw [ht] at hb; linear_combination hb⟩

/-- At a split prime where the third character ramifies, the reduction
satisfies `t² = -1`. The first coefficient is already a square because
`2t = (1+t)²`. -/
theorem split_twist_at_i {r₁ r₂ t : K} (h2 : (2 : K) ≠ 0) (ht : t ^ 2 = -1)
    (hu : IsSquare (r₁ * (2 * t))) (hv : IsSquare (r₂ * (1 - t ^ 2))) :
    IsSquare r₁ ∧ IsSquare (2 * r₂) := by
  refine ⟨?_, ?_⟩
  · obtain ⟨a, ha⟩ := hu
    have ht₀ : 1 + t ≠ 0 := by
      intro he
      have h := eq_neg_of_add_eq_zero_right he
      rw [h] at ht
      apply h2
      linear_combination ht
    refine ⟨a / (1 + t), ?_⟩
    field_simp [ht₀]
    linear_combination ha + r₁ * ht
  · obtain ⟨b, hb⟩ := hv
    exact ⟨b, by rw [ht] at hb; linear_combination hb⟩

variable [CharZero K]

/-- An explicit map from the quartic twist to the congruent-number
curve with the same parameter. Its second coordinate is nonzero at
every input away from the branch points. -/
theorem quartic_twist_to_congruent_curve
    {i r t w : K} (hi : i ^ 2 = -1) (hr : r ≠ 0) (hw : w ≠ 0)
    (ht : 1 - t ≠ 0) (h : w ^ 2 = r * (1 - t ^ 4)) :
    ∃ X Y : K, Y ≠ 0 ∧ Y ^ 2 = X ^ 3 - r ^ 2 * X := by
  have hi_ne : 1 - i ≠ 0 := by
    intro he
    rw [← sub_eq_zero.mp he] at hi
    norm_num at hi
  refine ⟨i * r * (1 + t) / (1 - t), (1 - i) * r * w / (1 - t) ^ 2,
    div_ne_zero (mul_ne_zero (mul_ne_zero hi_ne hr) hw) (pow_ne_zero _ ht), ?_⟩
  rw [div_pow, mul_pow, mul_pow, h]
  field_simp [ht]
  linear_combination (1 - t ^ 4 - i * (1 + t) ^ 3 * (1 - t)) * hi

/-- Combining the square roots of the two face factors eliminates
each face separately and retains their joint congruent-number condition. -/
theorem face_twists_to_congruent_curve {i r₁ r₂ t u v : K}
    (hi : i ^ 2 = -1) (hr₁ : r₁ ≠ 0) (hr₂ : r₂ ≠ 0) (ht : t ^ 4 ≠ 1)
    (hu : u ^ 2 = r₁ * (1 - t ^ 2)) (hv : v ^ 2 = r₂ * (1 + t ^ 2)) :
    ∃ X Y : K, Y ≠ 0 ∧ Y ^ 2 = X ^ 3 - (r₁ * r₂) ^ 2 * X := by
  have h : (u * v) ^ 2 = (r₁ * r₂) * (1 - t ^ 4) := by
    rw [mul_pow, hu, hv]
    ring
  have hdiff : 1 - t ^ 4 ≠ 0 := sub_ne_zero.mpr ht.symm
  have hw : u * v ≠ 0 := by
    intro he
    rw [he, zero_pow (by decide : 2 ≠ 0)] at h
    exact (mul_ne_zero (mul_ne_zero hr₁ hr₂) hdiff) h.symm
  have ht' : 1 - t ≠ 0 := by
    intro he
    have ht1 := sub_eq_zero.mp he
    exact ht (by rw [← ht1, one_pow])
  exact quartic_twist_to_congruent_curve hi (mul_ne_zero hr₁ hr₂) hw ht' h

omit [CharZero K] in
/-- The second Kummer coordinates of the three elliptic images
share the branch factors `1-t` and `t-i`. -/
theorem elliptic_twist_kummer_coordinates {i t a b c : K} (hi : i ^ 2 = -1)
    (ht : 1 - t ≠ 0) :
    -a * t + a = a * (1 - t) ∧
    -i * b * t + b = -i * b * (t + i) ∧
    (i * c * (1 + t) / (1 - t) + c) * (1 - t) = c * (i - 1) * (t - i) := by
  refine ⟨by ring, by linear_combination b * hi, ?_⟩
  rw [add_mul, div_mul_cancel₀ _ ht]
  linear_combination c * hi

/-- Ordinary right triangles give real points of the same modular
cover as cuboids. The parameter (p) can be an arbitrary odd prime. -/
theorem real_twist_family {p : ℚ} (hp : p ≠ 0) :
    let t := 1 / (2 * p)
    p * (2 * t) = 1 ∧
    (4 * p ^ 2 - 1) * (1 - t ^ 2) = ((4 * p ^ 2 - 1) / (2 * p)) ^ 2 ∧
    (4 * p ^ 2 + 1) * (1 + t ^ 2) = ((4 * p ^ 2 + 1) / (2 * p)) ^ 2 := by
  have h2p : (2 : ℚ) * p ≠ 0 := mul_ne_zero (by norm_num) hp
  dsimp only
  refine ⟨?_, ?_, ?_⟩ <;> field_simp [h2p] <;> ring

/-- The odd prime chosen for the real family survives in the product
of the square classes, since the product is divisible by it exactly once. -/
theorem real_twist_parameter_dvd_once {p : ℤ} (hp : 1 < p) :
    p ∣ p * (4 * p ^ 2 - 1) * (4 * p ^ 2 + 1) ∧
    ¬ p ^ 2 ∣ p * (4 * p ^ 2 - 1) * (4 * p ^ 2 + 1) := by
  refine ⟨⟨(4 * p ^ 2 - 1) * (4 * p ^ 2 + 1), by ring⟩, ?_⟩
  intro h
  have hprod : p * (4 * p ^ 2 - 1) * (4 * p ^ 2 + 1) = p ^ 2 * (16 * p ^ 3) - p := by ring
  rw [hprod] at h
  have hmultiple : p ^ 2 ∣ p ^ 2 * (16 * p ^ 3) := dvd_mul_right _ _
  have hdiff := dvd_sub hmultiple h
  have hsmall : p ^ 2 ∣ p := by
    convert hdiff using 1
    ring
  have hle := Int.le_of_dvd (by omega : 0 < p) hsmall
  nlinarith

/-- A stereographic coordinate recovers the normalized edges. This
gives an injection from primitive cuboids into the points on the finite
list of twists when their square classes can be bounded. -/
theorem stereographic_recover {x y z D u v : ℚ} (hD0 : D ≠ 0) (hs : D + x ≠ 0)
    (hD : x ^ 2 + y ^ 2 + z ^ 2 = D ^ 2)
    (hu : u = y / (D + x)) (hv : v = z / (D + x)) :
    x / D = (1 - u ^ 2 - v ^ 2) / (1 + u ^ 2 + v ^ 2) ∧
    y / D = 2 * u / (1 + u ^ 2 + v ^ 2) ∧
    z / D = 2 * v / (1 + u ^ 2 + v ^ 2) := by
  have hs' : 1 + u ^ 2 + v ^ 2 = 2 * D / (D + x) := by
    rw [hu, hv]
    field_simp [hs]
    linear_combination hD
  rw [hs', hu, hv]
  constructor
  · field_simp [hD0, hs]
    linear_combination hD
  constructor <;> field_simp [hD0, hs]

end Field

#print axioms stereographic_face_twists
#print axioms stereographic_third_face_twist
#print axioms split_twist_at_one
#print axioms split_twist_at_i
#print axioms quartic_twist_to_congruent_curve
#print axioms face_twists_to_congruent_curve
#print axioms elliptic_twist_kummer_coordinates
#print axioms real_twist_family
#print axioms real_twist_parameter_dvd_once
#print axioms stereographic_recover

end Cuboid
