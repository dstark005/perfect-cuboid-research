import GaussianHeight

namespace Cuboid

private theorem triangle_gap {leg base hyp : ℤ}
    (hl : 0 < leg) (hb : 0 < base) (hh : 0 < hyp)
    (h : leg ^ 2 + base ^ 2 = hyp ^ 2) :
    0 < hyp - base ∧ hyp - base < leg ∧
    2 * base * (hyp - base) < leg ^ 2 := by
  have hfact : (hyp - base) * (hyp + base) = leg ^ 2 := by nlinarith
  have hp : 0 < hyp - base :=
    pos_of_mul_pos_left (hfact ▸ sq_pos_of_pos hl) (by positivity)
  have hlt : hyp - base < leg := by
    by_contra! hle
    have := pow_le_pow_left₀ hl.le hle 2
    nlinarith [mul_pos hb hp]
  exact ⟨hp, hlt, by nlinarith [sq_pos_of_pos hp]⟩

/-- The positive difference between the gaps with bases `z` and `c`
forces a lower bound on the product of the two other edges. -/
theorem cuboid_long_edge_gap {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    let d := b + c - z - D
    0 < d ∧ 4 * d * z ^ 3 < x ^ 2 * y ^ 2 := by
  obtain ⟨hx, hy, hz, _, hb, hc, hD, _, hxy, hyz, hbody⟩ := h
  dsimp
  let u := b - z
  let v := c - z
  let d := b + c - z - D
  obtain ⟨hu, _, hub⟩ := triangle_gap hx hz hb hxy
  obtain ⟨hv, _, hvb⟩ := triangle_gap hy hz hc hyz
  have heq : d * (b + c - z + D) = 2 * u * v := by
    dsimp [d, u, v]
    linear_combination hbody - hxy - hyz
  have hd : 0 < d :=
    pos_of_mul_pos_left (heq ▸ (show 0 < 2 * u * v by positivity)) (by omega)
  refine ⟨hd, ?_⟩
  have hzD : z < D := by
    by_contra! hle
    nlinarith [pow_le_pow_left₀ hD.le hle 2, sq_pos_of_pos hx, sq_nonneg y]
  have hsum : 2 * z < b + c - z + D := by omega
  have hp : d * z < u * v := by
    have := mul_lt_mul_of_pos_left hsum hd
    rw [heq] at this
    nlinarith
  have hprod : (2 * z * u) * (2 * z * v) < x ^ 2 * y ^ 2 :=
    mul_lt_mul_of_pos hub hvb (by positivity) (by positivity)
  calc
    4 * d * z ^ 3 = 4 * z ^ 2 * (d * z) := by ring
    _ < 4 * z ^ 2 * (u * v) := mul_lt_mul_of_pos_left hp (by positivity)
    _ = (2 * z * u) * (2 * z * v) := by ring
    _ < x ^ 2 * y ^ 2 := hprod

/-- Combining the three triangles with leg `x` gives a positive integral
numerator when their reciprocal squared gaps are put over a common denominator. -/
theorem cuboid_short_edge_gap {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    let p := a - y
    let q := b - z
    let r := D - c
    let Δ := q ^ 2 * r ^ 2 + p ^ 2 * r ^ 2 - p ^ 2 * q ^ 2
    0 < Δ ∧ 32 * Δ * y ^ 2 * z ^ 4 < x ^ 10 := by
  obtain ⟨hx, hy, hz, ha, hb, hc, hD, hxy, hxz, hyz, hbody⟩ := h
  have hxc : x ^ 2 + c ^ 2 = D ^ 2 := by linear_combination hbody - hyz
  let p := a - y
  let q := b - z
  let r := D - c
  let Δ := q ^ 2 * r ^ 2 + p ^ 2 * r ^ 2 - p ^ 2 * q ^ 2
  change 0 < Δ ∧ 32 * Δ * y ^ 2 * z ^ 4 < x ^ 10
  obtain ⟨hp, hp', hpb⟩ := triangle_gap hx hy ha hxy
  obtain ⟨hq, hq', hqb⟩ := triangle_gap hx hz hb hxz
  obtain ⟨hr, _, hrb⟩ := triangle_gap hx hc hD hxc
  have heqp : x ^ 2 - p ^ 2 = 2 * y * p := by dsimp [p]; linear_combination hxy
  have heqq : x ^ 2 - q ^ 2 = 2 * z * q := by dsimp [q]; linear_combination hxz
  have heqr : x ^ 2 - r ^ 2 = 2 * c * r := by dsimp [r]; linear_combination hxc
  have hcz : z < c := by
    by_contra! hle
    nlinarith [pow_le_pow_left₀ hc.le hle 2, sq_pos_of_pos hy]
  have hrq : r < q := by
    by_contra! hle
    have hsum : 2 * z + q < 2 * c + r := by omega
    have hmul := mul_lt_mul_of_pos_left hsum (show 0 < q from hq)
    have hh := hmul.trans_le (mul_le_mul_of_nonneg_right hle (show 0 ≤ 2 * c + r by positivity))
    nlinarith
  have hdiff : 0 < 2 * x ^ 2 - p ^ 2 - q ^ 2 + r ^ 2 := by
    have hp2 : p ^ 2 < x ^ 2 := pow_lt_pow_left₀ hp' hp.le (by decide)
    have hq2 : q ^ 2 < x ^ 2 := pow_lt_pow_left₀ hq' hq.le (by decide)
    nlinarith [sq_nonneg r]
  have hdiff' : 2 * x ^ 2 - p ^ 2 - q ^ 2 + r ^ 2 < 2 * x ^ 2 := by
    have hr2 : r ^ 2 < q ^ 2 := pow_lt_pow_left₀ hrq hr.le (by decide)
    nlinarith [sq_nonneg p]
  have hid : x ^ 4 * Δ = p ^ 2 * q ^ 2 * r ^ 2 * (2 * x ^ 2 - p ^ 2 - q ^ 2 + r ^ 2) := by
    have hps := congrArg (fun z : ℤ => z ^ 2) heqp
    have hqs := congrArg (fun z : ℤ => z ^ 2) heqq
    have hrs := congrArg (fun z : ℤ => z ^ 2) heqr
    dsimp only at hps hqs hrs
    dsimp [Δ]
    linear_combination q ^ 2 * r ^ 2 * hps + p ^ 2 * r ^ 2 * hqs - p ^ 2 * q ^ 2 * hrs +
      4 * p ^ 2 * q ^ 2 * r ^ 2 * hyz
  have hΔ : 0 < Δ := by
    have hmul : 0 < x ^ 4 * Δ := by rw [hid]; positivity
    exact pos_of_mul_pos_right hmul (by positivity)
  have hlo : Δ * x ^ 2 < 2 * (p * q * r) ^ 2 := by
    have hh := mul_lt_mul_of_pos_left hdiff' (show 0 < p ^ 2 * q ^ 2 * r ^ 2 by positivity)
    rw [← hid] at hh
    apply lt_of_mul_lt_mul_right _ (sq_nonneg x)
    convert hh using 1 <;> ring
  have hrz : 2 * z * r < x ^ 2 := by
    exact (mul_le_mul_of_nonneg_right (show 2 * z ≤ 2 * c by omega) hr.le).trans_lt hrb
  have hup : 8 * y * z ^ 2 * (p * q * r) < x ^ 6 := by
    have hh := mul_lt_mul_of_pos hpb hqb (by positivity) (by positivity)
    have hhh := mul_lt_mul_of_pos hh hrz (by positivity) (by positivity)
    convert hhh using 1 <;> ring
  have hup2 : (8 * y * z ^ 2 * (p * q * r)) ^ 2 < (x ^ 6) ^ 2 :=
    pow_lt_pow_left₀ hup (by positivity) (by decide)
  refine ⟨hΔ, lt_of_mul_lt_mul_right ?_ (sq_nonneg x)⟩
  calc
    (32 * Δ * y ^ 2 * z ^ 4) * x ^ 2 = (32 * y ^ 2 * z ^ 4) * (Δ * x ^ 2) := by ring
    _ < (32 * y ^ 2 * z ^ 4) * (2 * (p * q * r) ^ 2) :=
      mul_lt_mul_of_pos_left hlo (by positivity)
    _ = (8 * y * z ^ 2 * (p * q * r)) ^ 2 := by ring
    _ < (x ^ 6) ^ 2 := hup2
    _ = x ^ 10 * x ^ 2 := by ring

/-- The two gap estimates leave only finitely many values of `d` and `Δ`
when the twelfth power of the short edge is at most a fixed multiple of
the seventh power of the long edge. -/
theorem cuboid_two_gap_budget {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    let d := b + c - z - D
    let p := a - y
    let q := b - z
    let r := D - c
    let Δ := q ^ 2 * r ^ 2 + p ^ 2 * r ^ 2 - p ^ 2 * q ^ 2
    0 < d ∧ 0 < Δ ∧ 128 * d * Δ * z ^ 7 < x ^ 12 := by
  have ⟨hd, hl⟩ := cuboid_long_edge_gap h
  have ⟨hΔ, hs⟩ := cuboid_short_edge_gap h
  dsimp only at hd hl hΔ hs ⊢
  refine ⟨hd, hΔ, ?_⟩
  let d := b + c - z - D
  let Δ := (b - z) ^ 2 * (D - c) ^ 2 + (a - y) ^ 2 * (D - c) ^ 2 - (a - y) ^ 2 * (b - z) ^ 2
  change 128 * d * Δ * z ^ 7 < x ^ 12
  have hz : 0 < z := h.2.2.1
  have hx := h.1
  calc
    128 * d * Δ * z ^ 7 = (32 * Δ * z ^ 4) * (4 * d * z ^ 3) := by ring
    _ < (32 * Δ * z ^ 4) * (x ^ 2 * y ^ 2) := mul_lt_mul_of_pos_left hl (by positivity)
    _ = x ^ 2 * (32 * Δ * y ^ 2 * z ^ 4) := by ring
    _ < x ^ 2 * x ^ 10 := mul_lt_mul_of_pos_left hs (by positivity)
    _ = x ^ 12 := by ring

/-- This is the integral curve equation used after bounding the two gaps.
The change of variable `t = 2q - d` is useful even when the quintic has a multiple root. -/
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

#print axioms cuboid_two_gap_budget
#print axioms cuboid_gap_curve_identity
#print axioms cuboid_gap_discriminant_identity
#print axioms cuboid_singular_gap_curve

end Cuboid
