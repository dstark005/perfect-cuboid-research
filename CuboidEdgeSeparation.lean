import GaussianHeight

namespace Cuboid

private theorem positive_of_sq_lt {a b : ℤ} (_ha : 0 ≤ a) (hb : 0 ≤ b)
    (h : a ^ 2 < b ^ 2) : a < b := by
  by_contra! hle
  exact (not_le_of_gt h) (pow_le_pow_left₀ hb hle 2)

/-- Two edges and the difference of the faces through the third edge
determine three quadratic polynomials for the remaining lengths. -/
theorem cuboid_edge_difference_equations {x y z a b c D : ℤ}
    (h : IsPerfect x y z a b c D) (hxy : x < y) :
    let k := y - x
    let j := c - b
    let U := x + y
    (0 < j ∧ j < k) ∧
    (2 * a) ^ 2 = 2 * (U ^ 2 + k ^ 2) ∧
    (2 * j * z) ^ 2 = (k ^ 2 - j ^ 2) * (U ^ 2 - j ^ 2) ∧
    (2 * j * D) ^ 2 = (k ^ 2 + j ^ 2) * (U ^ 2 + j ^ 2) := by
  obtain ⟨hx, hy, hz, _, hb, hc, _, ha, hb2, hc2, hD⟩ := h
  let k := y - x
  let j := c - b
  let U := x + y
  change (0 < j ∧ j < k) ∧ _
  have hk : 0 < k := sub_pos.mpr hxy
  have hbc : b < c := positive_of_sq_lt hb.le hc.le (by
    have := mul_pos (sub_pos.mpr hxy) (show 0 < x + y by positivity)
    nlinarith)
  have hj : 0 < j := sub_pos.mpr hbc
  have hbx : x < b := positive_of_sq_lt hx.le hb.le (by nlinarith [sq_pos_of_pos hz])
  have hcy : y < c := positive_of_sq_lt hy.le hc.le (by nlinarith [sq_pos_of_pos hz])
  have hprod : j * (b + c) = k * U := by
    dsimp [j, k, U]
    linear_combination hb2 - hc2
  have hjk : j < k := by
    have hsum : U < b + c := by dsimp [U]; omega
    have hh := mul_lt_mul_of_pos_left hsum hj
    rw [hprod] at hh
    exact lt_of_mul_lt_mul_right hh (by positivity)
  have hlinear : 2 * j * b = k * U - j ^ 2 := by
    calc
      2 * j * b = j * (b + c) - j ^ 2 := by dsimp [j]; ring
      _ = k * U - j ^ 2 := by rw [hprod]
  have hD' : D ^ 2 - y ^ 2 - b ^ 2 = 0 := by linear_combination hb2 - hD
  refine ⟨⟨hj, hjk⟩, ?_, ?_, ?_⟩
  · dsimp [U, k]
    linear_combination -4 * ha
  · have hsq : (2 * j * b) ^ 2 = (k * U - j ^ 2) ^ 2 := congrArg (fun n : ℤ => n ^ 2) hlinear
    dsimp [k, U] at hsq ⊢
    linear_combination 4 * j ^ 2 * hb2 + hsq
  · have hsq : (2 * j * b) ^ 2 = (k * U - j ^ 2) ^ 2 := congrArg (fun n : ℤ => n ^ 2) hlinear
    dsimp [k, U] at hsq ⊢
    linear_combination 4 * j ^ 2 * hD' + hsq

/-- The ordered edges of a perfect cuboid cannot all be close together.
This uses a positive even determinant formed by two adjacent differences
of edges and their corresponding face differences. -/
theorem cuboid_edge_spread_bound {x y z a b c D : ℤ}
    (h : IsPerfect x y z a b c D) (hxy : x < y) (hyz : y < z) :
    D < (y - x) * (z - y) * (z - x) ∧ 4 * D < (z - x) ^ 3 := by
  obtain ⟨hx, hy, hz, ha, hb, hc, hD, h₁, h₂, h₃, hbody⟩ := h
  let u := y - x
  let v := z - y
  let j := c - b
  let l := b - a
  let det := u * l - v * j
  have hu : 0 < u := sub_pos.mpr hxy
  have hv : 0 < v := sub_pos.mpr hyz
  have hz' : 0 < z - x := sub_pos.mpr (hxy.trans hyz)
  have hca : a < c := positive_of_sq_lt ha.le hc.le (by
    have := mul_pos hz' (show 0 < z + x by positivity)
    nlinarith)
  have hcz : z < c := positive_of_sq_lt hz.le hc.le (by nlinarith [sq_pos_of_pos hy])
  have hax : x < a := positive_of_sq_lt hx.le ha.le (by nlinarith [sq_pos_of_pos hy])
  have hbx : x < b := positive_of_sq_lt hx.le hb.le (by nlinarith [sq_pos_of_pos hz])
  have hcy : y < c := positive_of_sq_lt hy.le hc.le (by nlinarith [sq_pos_of_pos hz])
  have hsmall : c - a < z - x := by
    have heq : (c - a) * (c + a) = (z - x) * (z + x) := by nlinarith
    have hsum : z + x < c + a := by omega
    have hh := mul_lt_mul_of_pos_left hsum (sub_pos.mpr hca)
    rw [heq] at hh
    exact lt_of_mul_lt_mul_right hh (by positivity)
  have hl : l * (a + b) = v * (y + z) := by
    dsimp [l, v]
    linear_combination h₁ - h₂
  have hj : j * (b + c) = u * (x + y) := by
    dsimp [j, u]
    linear_combination h₂ - h₃
  have heq : det * ((a + b) * (b + c)) =
      u * v * ((z - x) * (b + c) + (x + y) * (c - a)) := by
    dsimp [det]
    have hd : z - x = (y + z) - (x + y) := by ring
    rw [hd]
    linear_combination u * (b + c) * hl - v * (a + b) * hj
  have hdet : 0 < det := by
    have hh : 0 < det * ((a + b) * (b + c)) := by
      rw [heq]
      exact mul_pos (mul_pos hu hv) (add_pos (mul_pos hz' (add_pos hb hc))
        (mul_pos (add_pos hx hy) (sub_pos.mpr hca)))
    exact pos_of_mul_pos_left hh (by positivity)
  have hparity : ∀ A B Y Z : ZMod 2, A ^ 2 - B ^ 2 = Y ^ 2 - Z ^ 2 → A - B = Y - Z := by decide
  have hj2 : (j : ZMod 2) = (u : ZMod 2) := by
    have hh : c ^ 2 - b ^ 2 = y ^ 2 - x ^ 2 := by linear_combination h₂ - h₃
    have hh' := congrArg (fun n : ℤ => (n : ZMod 2)) hh
    change ((c - b : ℤ) : ZMod 2) = ((y - x : ℤ) : ZMod 2)
    rw [Int.cast_sub, Int.cast_sub]
    exact hparity (c : ZMod 2) (b : ZMod 2) (y : ZMod 2) (x : ZMod 2)
      (by simpa only [Int.cast_sub, Int.cast_pow] using hh')
  have hl2 : (l : ZMod 2) = (v : ZMod 2) := by
    have hh : b ^ 2 - a ^ 2 = z ^ 2 - y ^ 2 := by linear_combination h₁ - h₂
    have hh' := congrArg (fun n : ℤ => (n : ZMod 2)) hh
    change ((b - a : ℤ) : ZMod 2) = ((z - y : ℤ) : ZMod 2)
    rw [Int.cast_sub, Int.cast_sub]
    exact hparity (b : ZMod 2) (a : ZMod 2) (z : ZMod 2) (y : ZMod 2)
      (by simpa only [Int.cast_sub, Int.cast_pow] using hh')
  have h2 : 2 ≤ det := by
    have hh : (det : ZMod 2) = 0 := by
      change ((u * l - v * j : ℤ) : ZMod 2) = 0
      rw [Int.cast_sub, Int.cast_mul, Int.cast_mul, hj2, hl2, mul_comm (v : ZMod 2), sub_self]
    obtain ⟨w, hw⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd det 2).1 hh
    omega
  have hnum : (z - x) * (b + c) + (x + y) * (c - a) < 2 * ((z - x) * (b + c)) := by
    have hsmall' := mul_lt_mul_of_pos_left hsmall (show 0 < x + y by positivity)
    have hsum : x + y < b + c := by omega
    have hsum' := mul_lt_mul_of_pos_left hsum hz'
    nlinarith
  have hdetBound : a + b < u * v * (z - x) := by
    have hlow := mul_le_mul_of_nonneg_right h2 (show 0 ≤ (a + b) * (b + c) by positivity)
    rw [heq] at hlow
    have hup := mul_lt_mul_of_pos_left hnum (mul_pos hu hv)
    have hh := hlow.trans_lt hup
    apply lt_of_mul_lt_mul_right _ (show 0 ≤ 2 * (b + c) by positivity)
    convert hh using 1 <;> ring
  have hDlt : D < a + b := positive_of_sq_lt hD.le (by positivity) (by
    nlinarith only [h₁, h₂, hbody, mul_pos ha hb, sq_nonneg x])
  have hbnd : D < u * v * (z - x) := hDlt.trans hdetBound
  refine ⟨hbnd, ?_⟩
  have hprod : 4 * (u * v) ≤ (z - x) ^ 2 := by
    dsimp [u, v]
    nlinarith only [sq_nonneg ((y - x) - (z - y))]
  calc
    4 * D < 4 * (u * v * (z - x)) := mul_lt_mul_of_pos_left hbnd (by decide)
    _ = (4 * (u * v)) * (z - x) := by ring
    _ ≤ (z - x) ^ 2 * (z - x) := mul_le_mul_of_nonneg_right hprod hz'.le
    _ = (z - x) ^ 3 := by ring

/-- Arithmetic progression edges give a right triangle with square area,
using only the two face diagonals through the middle edge. -/
theorem progression_edges_square_area {s w a c : ℤ}
    (h₁ : (s - w) ^ 2 + s ^ 2 = a ^ 2)
    (h₂ : s ^ 2 + (s + w) ^ 2 = c ^ 2) :
    (2 * s ^ 2) ^ 2 + (w ^ 2) ^ 2 = (a * c) ^ 2 := by
  linear_combination (s ^ 2 + (s + w) ^ 2) * h₁ + a ^ 2 * h₂

/-- The face difference equations put the two normalized edge sums on
the same quartic Pell equation when both are integral. -/
theorem cuboid_edge_difference_quartic {x y z a b c D : ℤ}
    (h : IsPerfect x y z a b c D) (hxy : x < y) :
    let j := c - b
    (4 * j ^ 2 * z * D) ^ 2 = ((y - x) ^ 4 - j ^ 4) * ((x + y) ^ 4 - j ^ 4) := by
  obtain ⟨_, _, hz, hD⟩ := cuboid_edge_difference_equations h hxy
  let j := c - b
  change (4 * j ^ 2 * z * D) ^ 2 = _
  calc
    (4 * j ^ 2 * z * D) ^ 2 = (2 * j * z) ^ 2 * (2 * j * D) ^ 2 := by ring
    _ = _ := by rw [hz, hD]; ring

theorem quartic_pell_exception_face_not_square (a : ℤ) : a ^ 2 ≠ 28645 := by
  intro h
  have hh := congrArg (fun n : ℤ => (n : ZMod 25)) h
  have hval : ((28645 : ℤ) : ZMod 25) = 20 := by decide
  have hnot : ∀ r : ZMod 25, r ^ 2 ≠ 20 := by decide
  change ((a ^ 2 : ℤ) : ZMod 25) = ((28645 : ℤ) : ZMod 25) at hh
  rw [Int.cast_pow, hval] at hh
  exact hnot (a : ZMod 25) hh

/-- If two face diagonals coincide up to sign in a field where two is
a nonsquare, both of their distinct edges vanish in that field. -/
theorem face_difference_prime_edge_constraint {F : Type*} [Field F]
    {x y z a b c : F} (h₂ : ¬IsSquare (2 : F))
    (ha : x ^ 2 + y ^ 2 = a ^ 2) (hb : x ^ 2 + z ^ 2 = b ^ 2)
    (hc : y ^ 2 + z ^ 2 = c ^ 2) (hfaces : b ^ 2 = c ^ 2) : x = 0 ∧ y = 0 := by
  have hxy : x ^ 2 = y ^ 2 := by linear_combination hb - hc + hfaces
  have hx : x = 0 := by
    by_contra hn
    apply h₂
    refine ⟨a / x, ?_⟩
    rw [← pow_two]
    field_simp [hn]
    linear_combination ha + hxy
  have hy : y ^ 2 = 0 := by rw [hx, zero_pow (by decide : (2 : ℕ) ≠ 0)] at hxy; exact hxy.symm
  exact ⟨hx, eq_zero_of_pow_eq_zero hy⟩

/-- Two coincident face differences force both two and three to be squares
at a prime where the three edge coordinates do not all vanish. -/
theorem common_face_difference_quadratic_residues {F : Type*} [Field F]
    {x y z a b c D : F} (hprim : x ≠ 0 ∨ y ≠ 0 ∨ z ≠ 0)
    (ha : x ^ 2 + y ^ 2 = a ^ 2) (hb : x ^ 2 + z ^ 2 = b ^ 2)
    (hc : y ^ 2 + z ^ 2 = c ^ 2) (hD : x ^ 2 + y ^ 2 + z ^ 2 = D ^ 2)
    (hab : a ^ 2 = b ^ 2) (hbc : b ^ 2 = c ^ 2) : IsSquare (2 : F) ∧ IsSquare (3 : F) := by
  have hxy : x ^ 2 = y ^ 2 := by linear_combination hb - hc + hbc
  have hyz : y ^ 2 = z ^ 2 := by linear_combination ha - hb + hab
  have hx : x ≠ 0 := by
    intro h
    have hy : y ^ 2 = 0 := by rw [← hxy, h, zero_pow (by decide : (2 : ℕ) ≠ 0)]
    have hz : z ^ 2 = 0 := hyz.symm.trans hy
    rcases hprim with h' | h' | h'
    · exact h' h
    · exact h' (eq_zero_of_pow_eq_zero hy)
    · exact h' (eq_zero_of_pow_eq_zero hz)
  refine ⟨⟨a / x, ?_⟩, ⟨D / x, ?_⟩⟩
  · rw [← pow_two]
    field_simp [hx]
    linear_combination ha + hxy
  · rw [← pow_two]
    field_simp [hx]
    linear_combination hD + 2 * hxy + hyz

/-- Two sums of squares with different coefficients represent the same
body-and-edge quantity. -/
theorem cuboid_body_edge_double_norm {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    D ^ 2 + x ^ 2 = a ^ 2 + b ^ 2 ∧ D ^ 2 + x ^ 2 = c ^ 2 + 2 * x ^ 2 := by
  obtain ⟨_, _, _, _, _, _, _, h₁, h₂, h₃, hbody⟩ := h
  exact ⟨by linear_combination h₁ + h₂ - hbody, by linear_combination h₃ - hbody⟩

/-- The homogeneous identities put the face ratio `(a+c)/b` on an
elliptic curve and specify the squareclass of the resulting point. -/
theorem cuboid_face_ratio_curves {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    b ^ 4 - (2 * x * z) ^ 2 = (a + c) ^ 2 * (c - a) ^ 2 ∧
    ((a + c) ^ 2 - b ^ 2) ^ 2 - (2 * x * z) ^ 2 = (2 * (a + c) * y) ^ 2 ∧
    ((a + c) ^ 2 + b ^ 2) ^ 2 - (2 * x * z) ^ 2 = (2 * (a + c) * D) ^ 2 := by
  obtain ⟨_, _, _, _, _, _, _, h₁, h₂, h₃, hbody⟩ := h
  have hdiff : z ^ 2 - x ^ 2 = (a + c) * (c - a) := by linear_combination h₃ - h₁
  have hsum := congrArg (fun n : ℤ => n ^ 2) h₂
  have hdif := congrArg (fun n : ℤ => n ^ 2) hdiff
  dsimp only at hsum hdif
  have hfirst : b ^ 4 - (2 * x * z) ^ 2 = (a + c) ^ 2 * (c - a) ^ 2 := by
    linear_combination hdif - hsum
  refine ⟨hfirst, ?_, ?_⟩
  · linear_combination hfirst - 2 * (a + c) ^ 2 * (h₁ + h₃ - h₂)
  · linear_combination hfirst + 2 * (a + c) ^ 2 * (2 * hbody - h₁ - h₂ - h₃)

#print axioms cuboid_edge_difference_equations
#print axioms cuboid_edge_spread_bound
#print axioms progression_edges_square_area
#print axioms cuboid_edge_difference_quartic
#print axioms quartic_pell_exception_face_not_square
#print axioms face_difference_prime_edge_constraint
#print axioms common_face_difference_quadratic_residues
#print axioms cuboid_body_edge_double_norm
#print axioms cuboid_face_ratio_curves

end Cuboid
