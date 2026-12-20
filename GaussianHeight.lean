import GaussianCutoff
import Mathlib.Data.ZMod.Basic
import Mathlib.RingTheory.Int.Basic
import Mathlib.Tactic.FieldSimp

/-!
# A primitive Gaussian parameter at the exact body height

A rank-one integral Hermitian matrix with primitive coordinates is
the outer product of a coprime Gaussian pair, without a residual scale.
This represents every primitive cuboid with the sum of the two Gaussian
norms equal to its body diagonal.
-/

namespace Cuboid

private theorem norm_pair_bezout {a b : GaussianInt} (h : IsCoprime a b) :
    ∃ r s u v : ℤ, r * a.norm + s * b.norm + u * (a * star b).re + v * (a * star b).im = 1 := by
  obtain ⟨r, s, hrs⟩ := h
  refine ⟨r.norm, s.norm, 2 * (r * star s).re, -2 * (r * star s).im, ?_⟩
  have h := congrArg Zsqrtd.norm hrs
  have h1 : (1 : GaussianInt).norm = 1 := by decide
  rw [h1] at h
  simp only [Zsqrtd.norm_def, Zsqrtd.re_add, Zsqrtd.im_add, Zsqrtd.re_mul,
    Zsqrtd.im_mul, Zsqrtd.re_star, Zsqrtd.im_star] at h ⊢
  linear_combination h

private theorem norm_mul_star (a : GaussianInt) : a * star a = (a.norm : GaussianInt) := by
  ext <;> simp [Zsqrtd.re_mul, Zsqrtd.im_mul, Zsqrtd.re_star, Zsqrtd.im_star, Zsqrtd.norm_def]
  ring

/-- The scaled form of a primitive rank-one factorization. The scale
is an integer by the Bézout identity on the four Hermitian coordinates. -/
theorem gaussian_hermitian_factorization {U V : ℤ} {Z : GaussianInt}
    (hU : 0 < U) (hZ : Z.norm = U * V) :
    ∃ a b : GaussianInt, IsCoprime a b ∧ ∃ m : ℤ, 0 < m ∧
      U = m * b.norm ∧ V = m * a.norm ∧ Z = (m : GaussianInt) * (a * star b) := by
  let G := EuclideanDomain.gcd Z (U : GaussianInt)
  obtain ⟨a, ha⟩ := EuclideanDomain.gcd_dvd_left Z (U : GaussianInt)
  obtain ⟨b, hb⟩ := EuclideanDomain.gcd_dvd_right Z (U : GaussianInt)
  change Z = G * a at ha
  change (U : GaussianInt) = G * b at hb
  have hcast : (U : GaussianInt) ≠ 0 := by exact_mod_cast hU.ne'
  have hG : G ≠ 0 := by
    intro hg
    rw [hg, zero_mul] at hb
    exact hcast hb
  have hgcd := EuclideanDomain.gcd_eq_gcd_ab Z (U : GaussianInt)
  change G = Z * _ + (U : GaussianInt) * _ at hgcd
  have hab : IsCoprime a b := by
    refine ⟨EuclideanDomain.gcdA Z (U : GaussianInt), EuclideanDomain.gcdB Z (U : GaussianInt), ?_⟩
    apply mul_left_cancel₀ hG
    calc
      G * (_ * a + _ * b) = G * a * EuclideanDomain.gcdA Z (U : GaussianInt) +
          G * b * EuclideanDomain.gcdB Z (U : GaussianInt) := by ring
      _ = G * 1 := by rw [← ha, ← hb, ← hgcd, mul_one]
  have hUn := congrArg Zsqrtd.norm hb
  rw [Zsqrtd.norm_intCast, Zsqrtd.norm_mul] at hUn
  have hVn := congrArg Zsqrtd.norm ha
  rw [hZ, Zsqrtd.norm_mul] at hVn
  have hcross : (U : GaussianInt) * Z = (G.norm : GaussianInt) * (a * star b) := by
    have hbc : (U : GaussianInt) = star G * star b := by
      simpa only [star_intCast, star_mul, mul_comm] using congrArg star hb
    calc
      (U : GaussianInt) * Z = (G * star G) * (a * star b) := by rw [hbc, ha]; ring
      _ = _ := by rw [norm_mul_star]
  have hR : U * Z.re = G.norm * (a * star b).re := by
    simpa [Zsqrtd.re_mul] using congrArg Zsqrtd.re hcross
  have hI : U * Z.im = G.norm * (a * star b).im := by
    simpa [Zsqrtd.im_mul] using congrArg Zsqrtd.im hcross
  obtain ⟨r, s, u, v, hcoef⟩ := norm_pair_bezout hab
  let m := r * V + s * U + u * Z.re + v * Z.im
  have hm : U * m = G.norm := by
    dsimp [m]
    linear_combination r * hVn + s * hUn + u * hR + v * hI + G.norm * hcoef
  have hm0 : 0 < m := by
    have hp : 0 < U * m := hm.symm ▸ GaussianInt.norm_pos.mpr hG
    exact pos_of_mul_pos_right hp hU.le
  have hUb : U = m * b.norm := by
    apply mul_left_cancel₀ hU.ne'
    linear_combination hUn - b.norm * hm
  have hVa : V = m * a.norm := by
    apply mul_left_cancel₀ hU.ne'
    linear_combination hVn - a.norm * hm
  have hZa : Z = (m : GaussianInt) * (a * star b) := by
    apply mul_left_cancel₀ hcast
    calc
      (U : GaussianInt) * Z = (G.norm : GaussianInt) * (a * star b) := hcross
      _ = (U : GaussianInt) * ((m : GaussianInt) * (a * star b)) := by
        rw [← hm, Int.cast_mul, mul_assoc]
  exact ⟨a, b, hab, m, hm0, hUb, hVa, hZa⟩

/-- Every primitive cuboid sphere point has coprime Gaussian parameters
of exact total norm `D`. The three other diagonal conditions can be
imposed afterwards, with no list of primes fixed in advance. -/
theorem exact_gaussian_body_height {x y z D : ℤ} (hDx : x < D)
    (hx : 0 < x) (hy : Even y) (hz : Even z) (hparity : Even (D + x))
    (hbody : x ^ 2 + y ^ 2 + z ^ 2 = D ^ 2) (hprim : PrimitiveEdges x y z) :
    ∃ a b : GaussianInt, IsCoprime a b ∧
      D = a.norm + b.norm ∧ x = b.norm - a.norm ∧
      y = 2 * (a * star b).re ∧ z = 2 * (a * star b).im := by
  obtain ⟨u, hu⟩ : Even (D + x) := by omega
  obtain ⟨v, hv⟩ : Even (D - x) := ⟨u - x, by omega⟩
  obtain ⟨y', hy'⟩ := hy
  obtain ⟨z', hz'⟩ := hz
  let Z : GaussianInt := ⟨y', z'⟩
  have hU : 0 < u := by omega
  have hZ : Z.norm = u * v := by
    change y' * y' - (-1) * z' * z' = u * v
    have hbody' : (y' + y') ^ 2 + (z' + z') ^ 2 = (u + u) * (v + v) := by
      rw [← hy', ← hz', ← hu, ← hv]
      linear_combination hbody
    apply mul_left_cancel₀ (by decide : (4 : ℤ) ≠ 0)
    linear_combination hbody'
  obtain ⟨a, b, hab, m, hm0, hUb, hVa, hZa⟩ := gaussian_hermitian_factorization hU hZ
  have hY := congrArg Zsqrtd.re hZa
  have hZ' := congrArg Zsqrtd.im hZa
  have hre : y' = m * (a * star b).re := by simpa [Z, Zsqrtd.re_mul] using hY
  have him : z' = m * (a * star b).im := by simpa [Z, Zsqrtd.im_mul] using hZ'
  have hm1 : m = 1 := by
    by_contra hn
    have hmabs : (m.natAbs : ℤ) = m := Int.natAbs_of_nonneg hm0.le
    have hmnat : m.natAbs ≠ 1 := by omega
    obtain ⟨p, hp, hpd⟩ := Nat.exists_prime_and_dvd hmnat
    have hp' : Prime (p : ℤ) := Int.prime_iff_natAbs_prime.mpr (by simpa using hp)
    have hpd' : (p : ℤ) ∣ m := hmabs ▸ Int.natCast_dvd_natCast.mpr hpd
    have hpx : x = m * (b.norm - a.norm) := by linarith [hUb, hVa]
    have hpy : y = m * (2 * (a * star b).re) := by rw [hy', hre]; ring
    have hpz : z = m * (2 * (a * star b).im) := by rw [hz', him]; ring
    exact hprim (p : ℤ) (by exact_mod_cast hp.pos) hp'
      (hpx ▸ hpd'.mul_right _) (hpy ▸ hpd'.mul_right _) (hpz ▸ hpd'.mul_right _)
  refine ⟨a, b, hab, ?_, ?_, ?_, ?_⟩ <;>
    rw [hm1, one_mul] at hUb hVa hre him <;> omega

/-- The complete cuboid conditions in these coordinates are the three
norm-square conditions. The body identity holds for every Gaussian pair. -/
theorem gaussian_body_and_face_norms (a b : GaussianInt) :
    let x := b.norm - a.norm
    let y := 2 * (a * star b).re
    let z := 2 * (a * star b).im
    x ^ 2 + y ^ 2 + z ^ 2 = (a.norm + b.norm) ^ 2 ∧
    x ^ 2 + y ^ 2 = (b ^ 2 + a ^ 2).norm ∧
    x ^ 2 + z ^ 2 = (b ^ 2 - a ^ 2).norm ∧
    y ^ 2 + z ^ 2 = 4 * (a * b).norm := by
  dsimp only
  simp only [Zsqrtd.norm_def, pow_two, Zsqrtd.re_add, Zsqrtd.im_add,
    Zsqrtd.re_sub, Zsqrtd.im_sub, Zsqrtd.re_mul, Zsqrtd.im_mul,
    Zsqrtd.re_star, Zsqrtd.im_star]
  exact ⟨by ring, by ring, by ring, by ring⟩

/-- In a right triangle with an odd leg, the other leg is divisible by 4. -/
theorem odd_face_leg_four_dvd {x y a : ℤ} (hx : x % 2 = 1)
    (h : x ^ 2 + y ^ 2 = a ^ 2) : 4 ∣ y := by
  have htable : ∀ X Y A : ZMod 8, X.val % 2 = 1 → X ^ 2 + Y ^ 2 = A ^ 2 → Y.val % 4 = 0 := by
    decide
  have hxval := ZMod.val_intCast (n := 8) x
  have hyval := ZMod.val_intCast (n := 8) y
  have hX : (x : ZMod 8).val % 2 = 1 := by omega
  have heq : (x : ZMod 8) ^ 2 + (y : ZMod 8) ^ 2 = (a : ZMod 8) ^ 2 := by
    simpa only [Int.cast_add, Int.cast_pow] using congrArg (fun n : ℤ => (n : ZMod 8)) h
  have hy4 := htable (x : ZMod 8) (y : ZMod 8) (a : ZMod 8) hX heq
  exact Int.dvd_iff_emod_eq_zero.mpr (by omega)

/-- The parity hypotheses of the exact height theorem hold when the
first edge is chosen to be odd. -/
theorem perfect_gaussian_height_at_odd_edge {x y z a b c D : ℤ}
    (h : IsPerfect x y z a b c D) (hprim : PrimitiveEdges x y z) (hxodd : x % 2 = 1) :
    ∃ A B : GaussianInt, IsCoprime A B ∧
      D = A.norm + B.norm ∧ x = B.norm - A.norm ∧
      y = 2 * (A * star B).re ∧ z = 2 * (A * star B).im := by
  obtain ⟨hx, hy, hz, _, _, _, hD, hxy, hxz, _, hbody⟩ := h
  have hDx : x < D := by nlinarith [sq_pos_of_pos hy, sq_nonneg z]
  have hyv : Even y := even_iff_two_dvd.mpr (dvd_trans (by decide : (2 : ℤ) ∣ 4)
    (odd_face_leg_four_dvd hxodd hxy))
  have hzv : Even z := even_iff_two_dvd.mpr (dvd_trans (by decide : (2 : ℤ) ∣ 4)
    (odd_face_leg_four_dvd hxodd hxz))
  have hDodd : D % 2 = 1 := by
    by_contra hDo
    have hDe : (D : ZMod 2) = 0 :=
      (ZMod.intCast_zmod_eq_zero_iff_dvd D 2).mpr (by omega)
    have hy0 : (y : ZMod 2) = 0 := (ZMod.intCast_zmod_eq_zero_iff_dvd y 2).mpr hyv.two_dvd
    have hz0 : (z : ZMod 2) = 0 := (ZMod.intCast_zmod_eq_zero_iff_dvd z 2).mpr hzv.two_dvd
    have hx0 : (x : ZMod 2) ≠ 0 := by
      intro h0
      have hdiv := (ZMod.intCast_zmod_eq_zero_iff_dvd x 2).mp h0
      omega
    have heq : (x : ZMod 2) ^ 2 + (y : ZMod 2) ^ 2 + (z : ZMod 2) ^ 2 = (D : ZMod 2) ^ 2 := by
      simpa only [Int.cast_add, Int.cast_pow] using congrArg (fun n : ℤ => (n : ZMod 2)) hbody
    simp [hy0, hz0, hDe] at heq
    have htable : ∀ X : ZMod 2, X ^ 2 = 0 → X = 0 := by decide
    exact hx0 (htable _ heq)
  have hparity : Even (D + x) := even_iff_two_dvd.mpr (Int.dvd_iff_emod_eq_zero.mpr (by omega))
  exact exact_gaussian_body_height hDx hx hyv hzv hparity hbody hprim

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

/-- A uniform quadratic lower bound on the Gaussian twist parameter
would bound the other invariant by a constant. -/
theorem bound_congruent_parameter_of_twist_height {D N L C : ℤ}
    (hL : 0 < L) (hheight : D ^ 2 ≤ C * L) (hcore : 2 * N * L ^ 2 ≤ D ^ 4) :
    2 * N ≤ C ^ 2 := by
  have hsq : (D ^ 2) ^ 2 ≤ (C * L) ^ 2 :=
    pow_le_pow_left₀ (sq_nonneg D) hheight _
  have hD4 : D ^ 4 ≤ C ^ 2 * L ^ 2 := by
    rw [← mul_pow]
    rw [show (D ^ 2) ^ 2 = D ^ 4 by ring] at hsq
    exact hsq
  by_contra! h
  exact (not_lt_of_ge (hcore.trans hD4)) (mul_lt_mul_of_pos_right h (sq_pos_of_pos hL))

/-- The positive face conditions give a uniform gap between the body
diagonal and any edge. It is quadratic in that difference and holds
before the face diagonal of the other two edges is used. -/
theorem body_gap_from_two_faces {x y z a b D : ℤ}
    (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) (ha : 0 < a) (hb : 0 < b) (hD : 0 < D)
    (hxy : x ^ 2 + y ^ 2 = a ^ 2) (hxz : x ^ 2 + z ^ 2 = b ^ 2)
    (hbody : x ^ 2 + y ^ 2 + z ^ 2 = D ^ 2) :
    4 * (D + x + 1) ≤ (D - x) ^ 2 := by
  have hab : (a * b) ^ 2 = (x * D) ^ 2 + (y * z) ^ 2 := by
    rw [mul_pow a b, ← hxy, ← hxz]
    linear_combination x ^ 2 * hbody
  have hablt : x * D < a * b := by
    have hsq : (x * D) ^ 2 < (a * b) ^ 2 := by
      rw [hab]
      linarith [sq_pos_of_pos (mul_pos hy hz)]
    by_contra! h
    exact (not_le_of_gt hsq) (pow_le_pow_left₀ (mul_pos ha hb).le h _)
  have hsum : a ^ 2 + b ^ 2 = D ^ 2 + x ^ 2 := by linear_combination -hxy - hxz + hbody
  have hlt : D + x < a + b := by
    have hsq : (D + x) ^ 2 < (a + b) ^ 2 := by nlinarith
    by_contra! h
    exact (not_le_of_gt hsq) (pow_le_pow_left₀ (add_pos ha hb).le h _)
  have hmod : (a : ZMod 2) + (b : ZMod 2) = (D : ZMod 2) + (x : ZMod 2) := by
    have hcast := congrArg (fun n : ℤ => (n : ZMod 2)) hsum
    have hz2 : ∀ a b D x : ZMod 2, a ^ 2 + b ^ 2 = D ^ 2 + x ^ 2 → a + b = D + x := by decide
    exact hz2 _ _ _ _ (by simpa only [Int.cast_add, Int.cast_pow] using hcast)
  have heven : (2 : ℤ) ∣ (a + b) - (D + x) := by
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).mp
    simpa only [Int.cast_sub, Int.cast_add, sub_eq_zero] using hmod
  have hstep : D + x + 2 ≤ a + b := by
    obtain ⟨q, hq⟩ := heven
    omega
  have hstep' := pow_le_pow_left₀ (show 0 ≤ D + x + 2 by positivity) hstep 2
  nlinarith [sq_nonneg (a - b)]

/-- A bound on any face diagonal gives a body bound with exponent
four-thirds, uniformly in the prime support. -/
theorem body_lt_face_power {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    4 * D ^ 3 < c ^ 4 := by
  obtain ⟨hx, hy, hz, ha, hb, _, hD, hxy, hxz, hyz, hbody⟩ := h
  have hgap := body_gap_from_two_faces hx hy hz ha hb hD hxy hxz hbody
  have hfactor : c ^ 2 = (D - x) * (D + x) := by linear_combination hbody - hyz
  calc
    4 * D ^ 3 < 4 * (D + x) ^ 3 := by
      have hdiff := mul_pos hx (show 0 < 3 * D ^ 2 + 3 * D * x + x ^ 2 by positivity)
      nlinarith
    _ ≤ (4 * (D + x + 1)) * (D + x) ^ 2 := by nlinarith [sq_nonneg (D + x)]
    _ ≤ (D - x) ^ 2 * (D + x) ^ 2 := mul_le_mul_of_nonneg_right hgap (sq_nonneg (D + x))
    _ = c ^ 4 := by rw [← mul_pow, ← hfactor]; ring

/-- The three face norm-square conditions on the primitive Gaussian
parameter, with the edge positivity conditions kept explicit. -/
def IsGaussianPerfect (A B : GaussianInt) : Prop :=
  IsCoprime A B ∧ 0 < B.norm - A.norm ∧ 0 < (A * star B).re ∧ 0 < (A * star B).im ∧
    ∃ a b c : ℤ, 0 < a ∧ 0 < b ∧ 0 < c ∧
      (B ^ 2 + A ^ 2).norm = a ^ 2 ∧ (B ^ 2 - A ^ 2).norm = b ^ 2 ∧
      4 * (A * B).norm = c ^ 2

private theorem exists_primitive_at_odd_edge (h : ExistsPerfect) :
    ∃ x y z a b c D : ℤ, IsPerfect x y z a b c D ∧ PrimitiveEdges x y z ∧ x % 2 = 1 := by
  obtain ⟨x, y, z, a, b, c, D, h, hprim⟩ := exists_primitive_witness h
  by_cases hxodd : x % 2 = 1
  · exact ⟨x, y, z, a, b, c, D, h, hprim, hxodd⟩
  obtain ⟨hx, hy, hz, ha, hb, hc, hD, hxy, hxz, hyz, hbody⟩ := h
  by_cases hyodd : y % 2 = 1
  · refine ⟨y, x, z, a, c, b, D, ?_, ?_, hyodd⟩
    · exact ⟨hy, hx, hz, ha, hc, hb, hD, by linear_combination hxy, hyz, hxz,
        by linear_combination hbody⟩
    · intro p hp0 hp hpy hpx
      exact hprim p hp0 hp hpx hpy
  · have hzodd : z % 2 = 1 := by
      by_contra hznot
      have hp : Prime (2 : ℤ) := Int.prime_iff_natAbs_prime.mpr (by decide)
      exact hprim 2 (by decide) hp (by omega) (by omega) (by omega)
    refine ⟨z, x, y, b, c, a, D, ?_, ?_, hzodd⟩
    · exact ⟨hz, hx, hy, hb, hc, ha, hD, by linear_combination hxz, by linear_combination hyz,
        hxy, by linear_combination hbody⟩
    · intro p hp0 hp hpz hpx hpy
      exact hprim p hp0 hp hpx hpy hpz

/-- The Gaussian norm formulation is equivalent to the original
existence question, with no prescribed prime supports or allocations. -/
theorem exists_perfect_iff_gaussian : ExistsPerfect ↔ ∃ A B, IsGaussianPerfect A B := by
  constructor
  · intro h
    obtain ⟨x, y, z, a, b, c, D, h, hprim, hxodd⟩ := exists_primitive_at_odd_edge h
    obtain ⟨A, B, hcop, hD, hx, hy, hz⟩ := perfect_gaussian_height_at_odd_edge h hprim hxodd
    obtain ⟨hxp, hyp, hzp, ha, hb, hc, _, hxy, hxz, hyz, _⟩ := h
    obtain ⟨_, hnxy, hnxz, hnyz⟩ := gaussian_body_and_face_norms A B
    refine ⟨A, B, hcop, hx ▸ hxp, ?_, ?_, a, b, c, ha, hb, hc, ?_, ?_, ?_⟩
    · omega
    · omega
    · exact hnxy.symm.trans (by simpa only [hx, hy] using hxy)
    · exact hnxz.symm.trans (by simpa only [hx, hz] using hxz)
    · exact hnyz.symm.trans (by simpa only [hy, hz] using hyz)
  · rintro ⟨A, B, _, hx, hy, hz, a, b, c, ha, hb, hc, hxy, hxz, hyz⟩
    obtain ⟨hbody, hnxy, hnxz, hnyz⟩ := gaussian_body_and_face_norms A B
    have hD : 0 < A.norm + B.norm := by linarith [GaussianInt.norm_nonneg A]
    exact ⟨_, _, _, a, b, c, _, hx, by positivity, by positivity, ha, hb, hc, hD,
      hnxy.trans hxy, hnxz.trans hxz, hnyz.trans hyz, hbody⟩

#print axioms gaussian_hermitian_factorization
#print axioms exact_gaussian_body_height
#print axioms gaussian_body_and_face_norms
#print axioms perfect_gaussian_height_at_odd_edge
#print axioms core_gcd_body_formula
#print axioms core_squareclass_height_bound
#print axioms bound_congruent_parameter_of_twist_height
#print axioms body_gap_from_two_faces
#print axioms body_lt_face_power
#print axioms exists_perfect_iff_gaussian

end Cuboid
