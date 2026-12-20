import GaussianCoupling

/-!
# A Gaussian factor shared by all three labels

Orient the rows so that they share a Gaussian factor G coprime to its
conjugate. Write the rows as G times X, Y, Z and put S = X² + Y² - Z².
If D = norm(G) * m, the cuboid trace forces S to be a multiple of
conj(G)². Its quotient has real coordinate m² and absolute value at most
3m². At m = 1, odd-real and even-imaginary factors force this quotient
to be exactly 1. These statements require only the trace and coprimality.
-/

namespace Cuboid

private theorem gaussian_real_trace (z : GaussianInt) :
    z + star z = ((2 * z.re : ℤ) : GaussianInt) := by
  ext <;> simp [Zsqrtd.re_add, Zsqrtd.im_add, Zsqrtd.re_star, Zsqrtd.im_star,
    Zsqrtd.re_intCast, Zsqrtd.im_intCast]; ring

private theorem cast_four_dvd (z : GaussianInt) :
    (4 : GaussianInt) ∣ z ↔ (4 : ℤ) ∣ z.re ∧ (4 : ℤ) ∣ z.im := by
  exact Zsqrtd.intCast_dvd 4 z

/-- A common Gaussian rotation leaves a small integral trace quotient. -/
theorem shared_rotation_quotient (G S : GaussianInt) (m : ℤ)
    (hG : G ≠ 0) (hcop : IsCoprime G (star G))
    (htrace : G ^ 2 * S + (star G) ^ 2 * star S =
      ((2 * m ^ 2 : ℤ) : GaussianInt) * G ^ 2 * (star G) ^ 2)
    (hsize : gaussianAbs S ≤ 3 * (m : ℝ) ^ 2 * gaussianAbs G ^ 2) :
    ∃ q : GaussianInt, S = (star G) ^ 2 * q ∧ q.re = m ^ 2 ∧
      gaussianAbs q ≤ 3 * (m : ℝ) ^ 2 := by
  have hdiv : (star G) ^ 2 ∣ G ^ 2 * S := by
    refine ⟨((2 * m ^ 2 : ℤ) : GaussianInt) * G ^ 2 - star S, ?_⟩
    linear_combination htrace
  obtain ⟨q, hS⟩ := (hcop.symm.pow (m := 2) (n := 2)).dvd_of_dvd_mul_left hdiv
  have hfactor : G ^ 2 * (star G) ^ 2 ≠ 0 :=
    mul_ne_zero (pow_ne_zero _ hG) (pow_ne_zero _ (by simpa using hG))
  have hq : q + star q = ((2 * m ^ 2 : ℤ) : GaussianInt) := by
    apply mul_left_cancel₀ hfactor
    rw [hS, star_mul, star_pow, star_star] at htrace
    linear_combination htrace
  rw [gaussian_real_trace] at hq
  have hre := congrArg Zsqrtd.re hq
  simp only [Zsqrtd.re_intCast] at hre
  have hpos : 0 < gaussianAbs G := norm_pos_iff.mpr (GaussianInt.toComplex_eq_zero.not.mpr hG)
  rw [hS, gaussianAbs_mul, gaussianAbs_pow, gaussianAbs_star] at hsize
  refine ⟨q, hS, ?_, ?_⟩
  · omega
  · exact le_of_mul_le_mul_left (by simpa only [mul_comm (3 * (m : ℝ) ^ 2)] using hsize)
      (pow_pos hpos _)

/-- Any factor still common to all three labels pays for its squared
absolute value in the small trace quotient of the coherent rotation. -/
theorem shared_rotation_residual_bound (G S R : GaussianInt) (m : ℤ)
    (hG : G ≠ 0) (hcop : IsCoprime G (star G))
    (hR : IsCoprime R (star G)) (hdiv : R ^ 2 ∣ S) (hm : m ≠ 0)
    (htrace : G ^ 2 * S + (star G) ^ 2 * star S =
      ((2 * m ^ 2 : ℤ) : GaussianInt) * G ^ 2 * (star G) ^ 2)
    (hsize : gaussianAbs S ≤ 3 * (m : ℝ) ^ 2 * gaussianAbs G ^ 2) :
    gaussianAbs R ^ 2 ≤ 3 * (m : ℝ) ^ 2 := by
  obtain ⟨q, hS, hre, hq⟩ := shared_rotation_quotient G S m hG hcop htrace hsize
  have hq0 : q ≠ 0 := by
    intro h
    rw [h, Zsqrtd.re_zero] at hre
    exact (pow_ne_zero 2 hm) hre.symm
  rw [hS] at hdiv
  have hqdiv := (hR.pow (m := 2) (n := 2)).dvd_of_dvd_mul_left hdiv
  simpa only [gaussianAbs_pow] using (gaussianAbs_le_of_dvd hq0 hqdiv).trans hq

/-- With no residual cofactor, a trace quotient congruent to one modulo four
has no room for a nonzero imaginary coordinate. -/
theorem shared_rotation_no_cofactor (G S : GaussianInt)
    (hG : G ≠ 0) (hcop : IsCoprime G (star G))
    (htrace : G ^ 2 * S + (star G) ^ 2 * star S =
      ((2 * (1 : ℤ) ^ 2 : ℤ) : GaussianInt) * G ^ 2 * (star G) ^ 2)
    (hsize : gaussianAbs S ≤ 3 * gaussianAbs G ^ 2)
    (hG4 : (4 : GaussianInt) ∣ (star G) ^ 2 - 1) (hS4 : (4 : GaussianInt) ∣ S - 1) :
    S = (star G) ^ 2 := by
  obtain ⟨q, hS, hre, hsizeq⟩ := shared_rotation_quotient G S 1 hG hcop htrace (by simpa using hsize)
  have hq4 : (4 : GaussianInt) ∣ q - 1 := by
    have hd := dvd_sub hS4 (dvd_mul_of_dvd_left hG4 q)
    convert hd using 1
    rw [hS]
    ring
  have hdivim := (cast_four_dvd _).mp hq4 |>.2
  rw [Zsqrtd.im_sub, Zsqrtd.im_one, sub_zero] at hdivim
  have him : |(q.im : ℝ)| ≤ 3 := by
    rw [GaussianInt.intCast_im]
    exact (Complex.abs_im_le_norm _).trans (by simpa using hsizeq)
  have him' : |q.im| ≤ 3 := by exact_mod_cast him
  have hzero : q.im = 0 := by
    obtain ⟨k, hk⟩ := hdivim
    have hbounds := abs_le.mp him'
    omega
  have hq : q = 1 := by
    ext <;> simp [Zsqrtd.re_one, Zsqrtd.im_one, hre, hzero]
  simpa [hq] using hS

/-- Odd real part and even imaginary part make a square one modulo four. -/
theorem square_mod_four (x : GaussianInt) (hr : Odd x.re) (hi : Even x.im) :
    (4 : GaussianInt) ∣ x ^ 2 - 1 := by
  obtain ⟨a, ha⟩ := hr
  obtain ⟨b, hb⟩ := hi
  rw [cast_four_dvd, pow_two, Zsqrtd.re_sub, Zsqrtd.im_sub, Zsqrtd.re_one,
    Zsqrtd.im_one, Zsqrtd.re_mul, Zsqrtd.im_mul, ha, hb]
  exact ⟨⟨a ^ 2 + a - b ^ 2, by ring⟩, ⟨(2 * a + 1) * b, by ring⟩⟩

/-- A Gaussian square with the usual odd-real parity cannot have zero trace. -/
private theorem square_trace_ne_zero (x : GaussianInt) (hr : Odd x.re) (hi : Even x.im) :
    x ^ 2 + star (x ^ 2) ≠ 0 := by
  have h4 := (cast_four_dvd _).mp (square_mod_four x hr hi) |>.1
  rw [Zsqrtd.re_sub, Zsqrtd.re_one] at h4
  intro hz
  have hre := congrArg Zsqrtd.re hz
  simp only [Zsqrtd.re_add, Zsqrtd.re_star, Zsqrtd.re_zero] at hre
  omega

/-- Two of the three grouped squares must be real when the shared quotient
is one. Keeping the conjugates in the ring avoids dividing by a Gaussian
integer in the proof. -/
theorem balanced_coherent_two_real (a b c : GaussianInt) (hc : c ≠ 0)
    (haTrace : a + star a ≠ 0) (hbTrace : b + star b ≠ 0)
    (h : c * (star a * b + a * star b) = star c * (star a * star b + a * b)) :
    (a = star a ∧ b = star b) ∨ (a = star a ∧ c = star c) ∨
      (b = star b ∧ c = star c) := by
  have hconj := congrArg star h
  simp only [star_mul, star_add, star_star] at hconj
  have hcross : c * ((a - star a) * (a + star a) * ((b - star b) * (b + star b))) = 0 := by
    linear_combination -(star a * b + a * star b) * h - (star a * star b + a * b) * hconj
  have hab := (mul_eq_zero.mp hcross).resolve_left hc
  have hreal : a = star a ∨ b = star b := by
    rcases mul_eq_zero.mp hab with ha | hb
    · exact Or.inl (sub_eq_zero.mp ((mul_eq_zero.mp ha).resolve_right haTrace))
    · exact Or.inr (sub_eq_zero.mp ((mul_eq_zero.mp hb).resolve_right hbTrace))
  rcases hreal with ha | hb
  · by_cases hb : b = star b
    · exact Or.inl ⟨ha, hb⟩
    · have hprod : (c - star c) * (a * (b + star b)) = 0 := by
        rw [← ha] at h
        linear_combination h
      have hane : a ≠ 0 := by
        intro hzero
        exact haTrace (by simp [hzero])
      exact Or.inr (Or.inl ⟨ha, sub_eq_zero.mp ((mul_eq_zero.mp hprod).resolve_right
        (mul_ne_zero hane hbTrace))⟩)
  · have hprod : (c - star c) * (b * (a + star a)) = 0 := by
      rw [← hb] at h
      linear_combination h
    have hbne : b ≠ 0 := by
      intro hzero
      exact hbTrace (by simp [hzero])
    exact Or.inr (Or.inr ⟨hb, sub_eq_zero.mp ((mul_eq_zero.mp hprod).resolve_right
      (mul_ne_zero hbne haTrace))⟩)

/-- A multiplicative relation between three points of common norm forces a
zero leg if their imaginary coordinates also satisfy the cuboid relation.
Conjugating rows allows the multiplicative relation to use either direction. -/
theorem multiplicative_rows_impossible (x y z : GaussianInt) (D : ℤ)
    (hx : x.norm = D ^ 2) (hy : y.norm = D ^ 2) (hD : D ≠ 0)
    (hPyth : x.im ^ 2 + y.im ^ 2 = z.im ^ 2)
    (hmul : x * y = (D : GaussianInt) * z) :
    x.im = 0 ∨ y.im = 0 ∨ z.re = 0 := by
  have hre := congrArg Zsqrtd.re hmul
  rw [Zsqrtd.re_mul, Zsqrtd.re_smul] at hre
  have him := congrArg Zsqrtd.im hmul
  rw [Zsqrtd.im_mul, Zsqrtd.im_smul] at him
  rw [Zsqrtd.norm_def] at hx hy
  norm_num at hre hx hy
  have hgeom : 2 * x.im * y.im * (D * z.re) = 0 := by
    linear_combination
      (D * z.im + (x.re * y.im + x.im * y.re)) * him -
      D ^ 2 * hPyth - y.im ^ 2 * hx - x.im ^ 2 * hy - 2 * x.im * y.im * hre
  rcases mul_eq_zero.mp hgeom with hxy | hDz
  · rcases mul_eq_zero.mp hxy with hx' | hy'
    · exact Or.inl ((mul_eq_zero.mp hx').resolve_left (by norm_num))
    · exact Or.inr (Or.inl hy')
  · exact Or.inr (Or.inr ((mul_eq_zero.mp hDz).resolve_left hD))

/-- All three Gaussian labels share one norm. The cuboid equation on their
imaginary parts fixes the square class of the real parts of the product
and of the conjugate product of the two positive rows. -/
theorem coupled_real_product (x y z : GaussianInt) (D : ℤ)
    (hx : x.norm = D ^ 2) (hy : y.norm = D ^ 2) (hz : z.norm = D ^ 2)
    (hPyth : x.im ^ 2 + y.im ^ 2 = z.im ^ 2) :
    (x * y).re * (x * star y).re = (D * z.re) ^ 2 := by
  simp only [Zsqrtd.re_mul, Zsqrtd.re_star, Zsqrtd.im_star]
  rw [Zsqrtd.norm_def] at hx hy hz
  linear_combination (y.re ^ 2) * hx + (D ^ 2 - x.im ^ 2) * hy - D ^ 2 * hz - D ^ 2 * hPyth

/-- The rational contents of the two products cancel exactly when their
product is the square of the body. The remaining real parts multiply to
the square of the odd physical edge. -/
theorem cancelled_real_product (x y z : GaussianInt) (D c₁ c₂ r₁ r₂ : ℤ)
    (hD : D ≠ 0) (hx : x.norm = D ^ 2) (hy : y.norm = D ^ 2) (hz : z.norm = D ^ 2)
    (hPyth : x.im ^ 2 + y.im ^ 2 = z.im ^ 2)
    (hcontent : c₁ * c₂ = D ^ 2)
    (hleft : (x * y).re = c₁ * r₁) (hright : (x * star y).re = c₂ * r₂) :
    r₁ * r₂ = z.re ^ 2 := by
  have h := coupled_real_product x y z D hx hy hz hPyth
  rw [hleft, hright] at h
  apply mul_left_cancel₀ (pow_ne_zero 2 hD)
  linear_combination h - r₁ * r₂ * hcontent

/-- When the agreeing pair contains the negative row, use imaginary parts
of the two products. The remaining positive row supplies the square. -/
theorem coupled_imaginary_product (x y z : GaussianInt) (D : ℤ)
    (hx : x.norm = D ^ 2) (hy : y.norm = D ^ 2)
    (hPyth : x.im ^ 2 - y.im ^ 2 = z.im ^ 2) :
    (x * y).im * (x * star y).im = (D * z.im) ^ 2 := by
  simp only [Zsqrtd.im_mul, Zsqrtd.re_star, Zsqrtd.im_star]
  rw [Zsqrtd.norm_def] at hx hy
  linear_combination -(y.im ^ 2) * hx + x.im ^ 2 * hy + D ^ 2 * hPyth

/-- The two opposed rotations leave a binary octic in the second Gaussian
factor. Its coefficients depend only on the fixed cofactor labels. -/
theorem opposing_rotation_octic (b L C : GaussianInt) :
    (L * b ^ 4 + C * (star b) ^ 4).norm =
      (L.norm + C.norm) * b.norm ^ 4 + 2 * (L * star C * b ^ 8).re := by
  have hadd (x y : GaussianInt) : (x + y).norm = x.norm + y.norm + 2 * (x * star y).re := by
    simp only [Zsqrtd.norm_def, Zsqrtd.re_add, Zsqrtd.im_add, Zsqrtd.re_mul,
      Zsqrtd.re_star, Zsqrtd.im_star]
    ring
  have hcross : (L * b ^ 4) * star (C * (star b) ^ 4) = L * star C * b ^ 8 := by
    rw [star_mul, star_pow, star_star, show (8 : ℕ) = 4 + 4 by decide, pow_add]
    ring
  have hpow (x : GaussianInt) (n : ℕ) : (x ^ n).norm = x.norm ^ n :=
    (map_pow Zsqrtd.normMonoidHom x n)
  rw [hadd, hcross, Zsqrtd.norm_mul, Zsqrtd.norm_mul, hpow, hpow, Zsqrtd.norm_conj]
  ring

/-- The two squared cofactor labels have equal norms, so either signed sum
has even norm. An odd-norm third label therefore cannot match its norm. -/
theorem even_norm_signed_cofactor_pairs (x y : GaussianInt) (hxy : x.norm = y.norm) :
    Even (x ^ 2 + y ^ 2).norm ∧ Even (x ^ 2 - y ^ 2).norm := by
  have hn : (x ^ 2).norm = (y ^ 2).norm := by
    change Zsqrtd.normMonoidHom (x ^ 2) = Zsqrtd.normMonoidHom (y ^ 2)
    rw [map_pow, map_pow]
    change x.norm ^ 2 = y.norm ^ 2
    rw [hxy]
  have hsum (c : GaussianInt) (hc : c.norm = (x ^ 2).norm) : Even (x ^ 2 + c).norm := by
    have h := opposing_rotation_octic 1 (x ^ 2) c
    simp only [one_pow, star_one, mul_one, Zsqrtd.norm_one] at h
    rw [hc] at h
    exact ⟨(x ^ 2).norm + (x ^ 2 * star c).re, by linarith⟩
  exact ⟨hsum (y ^ 2) hn.symm, by
    rw [sub_eq_add_neg]
    exact hsum (-(y ^ 2)) (by rwa [Zsqrtd.norm_neg, eq_comm])⟩

/-- Each of two opposing rotations supplies a prime-power divisibility
condition on the other rotation and the fixed cofactor labels. -/
theorem opposing_rotation_leading_divisibilities (a b L C K : GaussianInt)
    (ha : IsCoprime a (star a)) (hb : IsCoprime b (star b))
    (htrace : a ^ 4 * (L * b ^ 4 + C * (star b) ^ 4) +
      (star a) ^ 4 * (star L * (star b) ^ 4 + star C * b ^ 4) =
      K * a ^ 2 * (star a) ^ 2 * b ^ 2 * (star b) ^ 2) :
    (star a) ^ 2 ∣ L * b ^ 4 + C * (star b) ^ 4 ∧
      (star b) ^ 2 ∣ L * a ^ 4 + star C * (star a) ^ 4 := by
  constructor
  · apply (ha.symm.pow (m := 2) (n := 4)).dvd_of_dvd_mul_left
    refine ⟨K * a ^ 2 * b ^ 2 * (star b) ^ 2 -
      (star a) ^ 2 * (star L * (star b) ^ 4 + star C * b ^ 4), ?_⟩
    linear_combination htrace
  · apply (hb.symm.pow (m := 2) (n := 4)).dvd_of_dvd_mul_left
    refine ⟨K * a ^ 2 * (star a) ^ 2 * b ^ 2 -
      (star b) ^ 2 * (C * a ^ 4 + star L * (star a) ^ 4), ?_⟩
    linear_combination htrace

/-- The real trace at the first rotation makes the fixed-cofactor octic an
integer square. The first Gaussian factor is eliminated. -/
theorem opposing_rotation_integer_square (a b L C : GaussianInt) (m : ℤ)
    (ha : a ≠ 0) (hC : C.norm = m ^ 4)
    (hreal : (a ^ 4 * (L * b ^ 4 + C * (star b) ^ 4)).re =
      m ^ 2 * a.norm ^ 2 * b.norm ^ 2) :
    ∃ j : ℤ, j ^ 2 = L.norm * b.norm ^ 4 + 2 * (L * star C * b ^ 8).re := by
  let W := a ^ 4 * (L * b ^ 4 + C * (star b) ^ 4)
  have hn : W.norm = a.norm ^ 4 * ((L.norm + m ^ 4) * b.norm ^ 4 +
      2 * (L * star C * b ^ 8).re) := by
    dsimp only [W]
    rw [Zsqrtd.norm_mul, opposing_rotation_octic, hC]
    rw [show (a ^ 4).norm = a.norm ^ 4 from map_pow Zsqrtd.normMonoidHom a 4]
  change W.re = m ^ 2 * a.norm ^ 2 * b.norm ^ 2 at hreal
  rw [Zsqrtd.norm_def, hreal] at hn
  have hval : W.im ^ 2 = a.norm ^ 4 * (L.norm * b.norm ^ 4 + 2 * (L * star C * b ^ 8).re) := by
    linear_combination hn
  have ha' : (a.norm : ℚ) ≠ 0 := by exact_mod_cast (ne_of_gt (GaussianInt.norm_pos.mpr ha))
  let j := (W.im : ℚ) / (a.norm : ℚ) ^ 2
  have hj : j ^ 2 = (L.norm * b.norm ^ 4 + 2 * (L * star C * b ^ 8).re : ℤ) := by
    dsimp only [j]
    rw [div_pow, ← pow_mul, div_eq_iff (pow_ne_zero _ ha')]
    norm_cast
    rw [hval, mul_comm]
  have hden : j.den ^ 2 = 1 := by
    simpa only [Rat.den_pow, Rat.den_intCast] using congrArg Rat.den hj
  have hunit : j.den = 1 := (pow_eq_one_iff.mp hden).resolve_right (by decide)
  rw [← (Rat.den_eq_one_iff j).mp hunit] at hj
  exact ⟨j.num, by exact_mod_cast hj⟩

/-- For two positive aligned rows, the octic already factors through the
two signed ratios of the cofactor labels. -/
theorem opposing_rotation_positive_factors (x y z t : GaussianInt)
    (hx : x * star x = z * star z) (hy : y * star y = z * star z) :
    let L := x ^ 2 + y ^ 2
    (star z) ^ 2 * (-L * (star z) ^ 2 * t ^ 8 + L * star L * t ^ 4 - star L * z ^ 2) =
      -L * ((star z) ^ 2 * t ^ 4 - (star x) ^ 2) * ((star z) ^ 2 * t ^ 4 - (star y) ^ 2) := by
  dsimp only
  simp only [star_add, star_pow]
  have hx' := congrArg (· ^ 2) hx
  have hy' := congrArg (· ^ 2) hy
  have hconstant : (x ^ 2 + y ^ 2) * (star x) ^ 2 * (star y) ^ 2 =
      ((star x) ^ 2 + (star y) ^ 2) * z ^ 2 * (star z) ^ 2 := by
    linear_combination (star y) ^ 2 * hx' + (star x) ^ 2 * hy'
  linear_combination hconstant

/-- The mixed-sign pair has the corresponding factorization with one
cofactor square carrying a plus sign. -/
theorem opposing_rotation_mixed_factors (x y z t : GaussianInt)
    (hx : x * star x = z * star z) (hy : y * star y = z * star z) :
    let L := x ^ 2 - y ^ 2
    (star z) ^ 2 * (L * (star z) ^ 2 * t ^ 8 + L * star L * t ^ 4 + star L * z ^ 2) =
      L * ((star z) ^ 2 * t ^ 4 + (star x) ^ 2) * ((star z) ^ 2 * t ^ 4 - (star y) ^ 2) := by
  dsimp only
  simp only [star_sub, star_pow]
  have hx' := congrArg (· ^ 2) hx
  have hy' := congrArg (· ^ 2) hy
  have hconstant : (x ^ 2 - y ^ 2) * (star x) ^ 2 * (star y) ^ 2 =
      -((star x) ^ 2 - (star y) ^ 2) * z ^ 2 * (star z) ^ 2 := by
    linear_combination (star y) ^ 2 * hx' - (star x) ^ 2 * hy'
  linear_combination hconstant

#print axioms shared_rotation_quotient
#print axioms shared_rotation_residual_bound
#print axioms shared_rotation_no_cofactor
#print axioms square_mod_four
#print axioms balanced_coherent_two_real
#print axioms multiplicative_rows_impossible
#print axioms coupled_real_product
#print axioms cancelled_real_product
#print axioms coupled_imaginary_product
#print axioms opposing_rotation_octic
#print axioms even_norm_signed_cofactor_pairs
#print axioms opposing_rotation_leading_divisibilities
#print axioms opposing_rotation_integer_square
#print axioms opposing_rotation_positive_factors
#print axioms opposing_rotation_mixed_factors

end Cuboid
