import Cuboid
import Mathlib.Analysis.Complex.Basic
import Mathlib.NumberTheory.Zsqrtd.GaussianInt
import Mathlib.RingTheory.Coprime.Lemmas
import Mathlib.Tactic.LinearCombination

/-!
# A cutoff for a fixed Gaussian cofactor

Let D be the body diagonal of a primitive cuboid. In the common-hypotenuse
representation, take Gaussian points with imaginary coordinates y, z, and the
face diagonal c between those two even edges. Each point has norm D², and
y² + z² = c². The other coordinate of the third point is the odd edge.
The body is odd by primitivity and parity of the faces. A prime congruent to
3 modulo 4 dividing D would divide both coordinates of each of the three
representations and hence all physical edges.

For D = m p^e with p not dividing m, write p = π * conj(π), put a = π²,
b = conj(a), and split each Gaussian representation at p by unique
factorization. Its two valuations at π and conj(π) sum to 2e. An interior
allocation has both valuations positive, so p divides its imaginary
coordinate. If two allocations were interior, p would divide all three
imaginary coordinates by the Pythagorean equation and the remaining physical
edge by the body equation. Thus at least two allocations are extreme.

Conjugate each representation if needed; this preserves its squared imaginary
coordinate. After this orientation the extreme factors are a^e and the
possible third factor is p^d a^k with e = k + d. The remaining labels have
ordinary absolute value m. Put L equal to the signed sum of their squares
over the extreme labels, and in the mixed case put C equal to the signed
square of the remaining label. The weights are +1, +1, -1. The identity
z² + conj(z²) = 2 norm(z) - 4 im(z)² gives the equations proved below.

With three extremes the trace term K is 2m² and |L| ≤ 3m². If the third
allocation is balanced (k = 0), its contribution moves into K. The resulting
K is four times the squared imaginary coordinate of its label for a positive
weight, or four times the squared real coordinate for a negative weight.
Both coordinates are nonzero in a positive cuboid. This gives p^e ≤ 3m² in
these cases.

For a strictly mixed allocation, put J = L a^d + C b^d. The signed square
equation is J a^(e+k) + conj(J) b^(e+k) = 2m² (ab)^e. Neither J nor L vanishes.
The trace forces J to be nonzero. If L vanished, the physical middle leg would
be zero (positive weight) or equal to the body (negative weight). The equation
modulo b^d gives b^d | L, and modulo b^e gives b^e | J. As |a| = p,
p^d ≤ 2m² and p^k ≤ 3m², hence D ≤ 6m^5.

The same argument works for a product of whole prime powers when the same
two labels are extreme at every prime in the product and the allocation
directions agree after fixed conjugations of the three labels. Choose π
for each prime in the direction of the first extreme label. Replace a^k
by A = ∏ π^(2k) and a^d by U = ∏ π^(2d), using the individual k and d for
each prime. A U is coprime to its conjugate and its absolute value is the
entire product of the prime powers. The proof only needs that coprimality
and the same signed square equation, so it gives the identical cutoff.

The Lean lemmas check the Gaussian equation and finite-search implications.
The extraction of these allocations from a primitive cuboid is the
unique-factorization argument above.
-/

namespace Cuboid

/-- The ordinary absolute value of a Gaussian integer, the square root of its
integer norm. -/
noncomputable def gaussianAbs (z : GaussianInt) : ℝ := ‖(z : ℂ)‖

theorem gaussianAbs_mul (x y : GaussianInt) :
    gaussianAbs (x * y) = gaussianAbs x * gaussianAbs y := by
  simp [gaussianAbs, GaussianInt.toComplex_mul]

theorem gaussianAbs_pow (x : GaussianInt) (n : ℕ) :
    gaussianAbs (x ^ n) = gaussianAbs x ^ n := by
  change ‖GaussianInt.toComplex (x ^ n)‖ = ‖GaussianInt.toComplex x‖ ^ n
  rw [map_pow, norm_pow]

theorem gaussianAbs_star (x : GaussianInt) : gaussianAbs (star x) = gaussianAbs x := by
  simp [gaussianAbs, GaussianInt.toComplex_star]

theorem gaussianAbs_add_le (x y : GaussianInt) :
    gaussianAbs (x + y) ≤ gaussianAbs x + gaussianAbs y := by
  simpa only [gaussianAbs, GaussianInt.toComplex_add] using norm_add_le (x : ℂ) (y : ℂ)

theorem gaussianAbs_le_of_dvd {x y : GaussianInt} (hy : y ≠ 0) (h : x ∣ y) :
    gaussianAbs x ≤ gaussianAbs y := by
  obtain ⟨z, rfl⟩ := h
  have hz : z ≠ 0 := by
    intro hzero
    exact hy (by simp [hzero])
  have hzint : (1 : ℤ) ≤ z.norm := by
    have hp := GaussianInt.norm_pos.mpr hz
    omega
  have hzsq : (1 : ℝ) ≤ gaussianAbs z ^ 2 := by
    rw [gaussianAbs, ← Complex.normSq_eq_norm_sq, ← GaussianInt.intCast_real_norm]
    exact_mod_cast hzint
  have hzabs : 1 ≤ gaussianAbs z := (one_le_sq_iff₀ (norm_nonneg _)).mp hzsq
  rw [gaussianAbs_mul]
  exact le_mul_of_one_le_right (norm_nonneg _) hzabs

/-- The coefficient of the extreme Gaussian allocations controls the full
prime power when all three allocations are extreme or the third is balanced. -/
theorem gaussian_endpoint_cutoff (a L K : GaussianInt) (e : ℕ)
    (ha : a ≠ 0) (hcop : IsCoprime a (star a)) (hK : K ≠ 0)
    (heq : L * a ^ (2 * e) + star L * (star a) ^ (2 * e) =
      K * (a * star a) ^ e) :
    gaussianAbs a ^ e ≤ gaussianAbs L := by
  have hL : L ≠ 0 := by
    intro hzero
    have hb : star a ≠ 0 := by simpa using ha
    have hprod : K * (a * star a) ^ e ≠ 0 :=
      mul_ne_zero hK (pow_ne_zero _ (mul_ne_zero ha hb))
    exact hprod (by simpa [hzero] using heq.symm)
  have hmul : (star a) ^ e ∣ L * a ^ (2 * e) := by
    refine ⟨K * a ^ e - star L * (star a) ^ e, ?_⟩
    rw [mul_pow, two_mul, pow_add, pow_add] at heq
    linear_combination heq
  have hdiv := hcop.symm.pow.dvd_of_dvd_mul_right hmul
  simpa only [gaussianAbs_pow, gaussianAbs_star] using gaussianAbs_le_of_dvd hL hdiv

/-- The mixed equation controls the two parts of the Gaussian rotation.
A and U may involve multiple Gaussian primes. -/
theorem gaussian_mixed_block_gap_dvd (A U L C K : GaussianInt)
    (hcop : IsCoprime (A * U) (star A * star U))
    (heq : (L * U + C * star U) * A ^ 2 * U +
      star (L * U + C * star U) * (star A) ^ 2 * star U =
      K * A * star A * U * star U) :
    star U ∣ L := by
  let B := star A
  let V := star U
  let J := L * U + C * V
  change J * A ^ 2 * U + star J * B ^ 2 * V = K * A * B * U * V at heq
  have hVcop : IsCoprime V (A * U) := hcop.symm.of_mul_left_right
  obtain ⟨hvA, hvU⟩ := IsCoprime.mul_right_iff.mp hVcop
  have hlead : V ∣ L * (A ^ 2 * U ^ 2) := by
    refine ⟨K * A * B * U - C * A ^ 2 * U - star J * B ^ 2, ?_⟩
    calc
      _ = J * A ^ 2 * U - C * V * A ^ 2 * U := by dsimp only [J]; ring
      _ = _ := by linear_combination heq
  exact (hvA.pow_right.mul_right hvU.pow_right).dvd_of_dvd_mul_right hlead

/-- The mixed equation controls the magnitude of both rotation factors. -/
theorem gaussian_mixed_block_cutoff (A U L C K : GaussianInt)
    (hA : A ≠ 0) (hU : U ≠ 0) (hcop : IsCoprime (A * U) (star A * star U))
    (hL : L ≠ 0) (hK : K ≠ 0)
    (heq : (L * U + C * star U) * A ^ 2 * U +
      star (L * U + C * star U) * (star A) ^ 2 * star U =
      K * A * star A * U * star U) :
    gaussianAbs U ≤ gaussianAbs L ∧
    gaussianAbs A ≤ gaussianAbs L + gaussianAbs C := by
  have hdivL := gaussian_mixed_block_gap_dvd A U L C K hcop heq
  let B := star A
  let V := star U
  let J := L * U + C * V
  change J * A ^ 2 * U + star J * B ^ 2 * V = K * A * B * U * V at heq
  have hB : B ≠ 0 := by simpa [B] using hA
  have hV : V ≠ 0 := by simpa [V] using hU
  have hJ : J ≠ 0 := by
    intro hzero
    have hprod := mul_ne_zero (mul_ne_zero (mul_ne_zero (mul_ne_zero hK hA) hB) hU) hV
    exact hprod (by simpa [hzero] using heq.symm)
  have hVcop : IsCoprime V (A * U) := hcop.symm.of_mul_left_right
  have hBcop : IsCoprime B (A * U) := hcop.symm.of_mul_left_left
  obtain ⟨hvA, hvU⟩ := IsCoprime.mul_right_iff.mp hVcop
  obtain ⟨hbA, hbU⟩ := IsCoprime.mul_right_iff.mp hBcop
  have htail : B * V ∣ J * (A ^ 2 * U) := by
    refine ⟨K * A * U - star J * B, ?_⟩
    linear_combination heq
  have hdivJ := ((hbA.pow_right.mul_right hbU).mul_left
    (hvA.pow_right.mul_right hvU)).dvd_of_dvd_mul_right htail
  have hgap : gaussianAbs U ≤ gaussianAbs L := by
    simpa only [gaussianAbs_star] using gaussianAbs_le_of_dvd hL hdivL
  have hJlower := gaussianAbs_le_of_dvd hJ hdivJ
  simp only [B, V, gaussianAbs_mul, gaussianAbs_star] at hJlower
  have hJupper := gaussianAbs_add_le (L * U) (C * V)
  simp only [V, gaussianAbs_mul, gaussianAbs_star] at hJupper
  have hpos : 0 < gaussianAbs U := norm_pos_iff.mpr (GaussianInt.toComplex_eq_zero.not.mpr hU)
  refine ⟨hgap, le_of_mul_le_mul_right ?_ hpos⟩
  rw [add_mul]
  exact hJlower.trans hJupper

/-- The mixed bound applies to the entire synchronized block. -/
theorem gaussian_mixed_block_le (A U L C K : GaussianInt) (m : ℝ)
    (hA : A ≠ 0) (hU : U ≠ 0) (hcop : IsCoprime (A * U) (star A * star U))
    (hL : L ≠ 0) (hK : K ≠ 0)
    (hLnorm : gaussianAbs L ≤ 2 * m ^ 2) (hCnorm : gaussianAbs C ≤ m ^ 2)
    (heq : (L * U + C * star U) * A ^ 2 * U +
      star (L * U + C * star U) * (star A) ^ 2 * star U =
      K * A * star A * U * star U) :
    gaussianAbs (A * U) ≤ 6 * m ^ 4 := by
  obtain ⟨hd, hk⟩ := gaussian_mixed_block_cutoff A U L C K hA hU hcop hL hK heq
  have hd' : gaussianAbs U ≤ 2 * m ^ 2 := hd.trans hLnorm
  have hk' : gaussianAbs A ≤ 3 * m ^ 2 := by linarith
  rw [gaussianAbs_mul]
  calc
    _ ≤ (3 * m ^ 2) * (2 * m ^ 2) :=
      mul_le_mul hk' hd' (norm_nonneg _) (by positivity)
    _ = _ := by ring

/-- A single prime to arbitrary exponent is a special case. -/
theorem gaussian_mixed_prime_power_le (a L C K : GaussianInt) (k d : ℕ) (m : ℝ)
    (ha : a ≠ 0) (hcop : IsCoprime a (star a)) (hL : L ≠ 0) (hK : K ≠ 0)
    (hLnorm : gaussianAbs L ≤ 2 * m ^ 2) (hCnorm : gaussianAbs C ≤ m ^ 2)
    (heq : (L * a ^ d + C * (star a) ^ d) * (a ^ k) ^ 2 * a ^ d +
      star (L * a ^ d + C * (star a) ^ d) * ((star a) ^ k) ^ 2 * (star a) ^ d =
      K * a ^ k * (star a) ^ k * a ^ d * (star a) ^ d) :
    gaussianAbs a ^ (k + d) ≤ 6 * m ^ 4 := by
  have hcop' : IsCoprime (a ^ k * a ^ d) (star (a ^ k) * star (a ^ d)) := by
    simp only [star_pow, ← pow_add]
    exact hcop.pow
  simpa only [← pow_add, gaussianAbs_pow] using
    gaussian_mixed_block_le (a ^ k) (a ^ d) L C K m (pow_ne_zero _ ha) (pow_ne_zero _ ha)
      hcop' hL hK hLnorm hCnorm (by simpa only [star_pow] using heq)

/-- The extreme coefficient of a mixed configuration cannot vanish.
If it vanished, the middle leg would be zero or its hypotenuse. -/
theorem gaussian_mixed_leading_ne_zero (a L : GaussianInt) (e : ℕ) (D y sign : ℤ)
    (htrace : (L * a ^ (2 * e)).re = D ^ 2 - sign * (D ^ 2 - 2 * y ^ 2))
    (hy : 0 < y) (hshort : y ^ 2 < D ^ 2) (hsign : sign = 1 ∨ sign = -1) :
    L ≠ 0 := by
  intro hL
  have hy_sq : 0 < y ^ 2 := by positivity
  rcases hsign with rfl | rfl <;> simp [hL] at htrace <;> nlinarith

/-- Once a qualifying cofactor of size at most M exists for each primitive
candidate, the prime-power estimate gives a single body-diagonal bound. -/
theorem body_cutoff_of_bounded_cofactor {D : ℤ} {M : ℕ}
    (h : ∃ m q : ℤ, 0 < m ∧ m ≤ (M : ℤ) ∧ D = m * q ∧ q ≤ 6 * m ^ 4) :
    D ≤ (6 * M ^ 5 : ℕ) := by
  obtain ⟨m, q, hpos, hm, rfl, hq⟩ := h
  push_cast
  calc
    m * q ≤ m * (6 * m ^ 4) := mul_le_mul_of_nonneg_left hq hpos.le
    _ = 6 * m ^ 5 := by ring
    _ ≤ 6 * (M : ℤ) ^ 5 := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hpos.le hm 5) (by decide)

/-- The executable description of a finite box of seven lengths. -/
def BoundedWitness (B : ℕ) : Prop :=
  ∃ x y z a b c d : Fin (B + 1),
    IsPerfect (x.val : ℤ) (y.val : ℤ) (z.val : ℤ)
      (a.val : ℤ) (b.val : ℤ) (c.val : ℤ) (d.val : ℤ)

private theorem finite_coordinate {x : ℤ} {B : ℕ} (hx : 0 < x) (hB : x ≤ (B : ℤ)) :
    ∃ i : Fin (B + 1), (i.val : ℤ) = x := by
  have hcast := Int.toNat_of_nonneg hx.le
  refine ⟨⟨x.toNat, ?_⟩, hcast⟩
  omega

private theorem bounded_witness_of_perfect {B : ℕ} {x y z a b c d : ℤ}
    (h : IsPerfect x y z a b c d) (hdB : d ≤ (B : ℤ)) : BoundedWitness B := by
  have hcopy := h
  obtain ⟨hx, hy, hz, ha, hb, hc, hd, hxy, hxz, hyz, hbody⟩ := h
  have hxs : 0 < x ^ 2 := by positivity
  have hys : 0 < y ^ 2 := by positivity
  have hzs : 0 < z ^ 2 := by positivity
  have hsmall (v : ℤ) (hv : 0 < v) (hsq : v ^ 2 ≤ d ^ 2) : v ≤ (B : ℤ) := by
    apply le_trans _ hdB
    by_contra! hlt
    have hprod := mul_pos (sub_pos.mpr hlt) (show 0 < v + d by omega)
    nlinarith
  obtain ⟨X, hX⟩ := finite_coordinate hx (hsmall x hx (by nlinarith))
  obtain ⟨Y, hY⟩ := finite_coordinate hy (hsmall y hy (by nlinarith))
  obtain ⟨Z, hZ⟩ := finite_coordinate hz (hsmall z hz (by nlinarith))
  obtain ⟨A, hA⟩ := finite_coordinate ha (hsmall a ha (by nlinarith))
  obtain ⟨B', hB'⟩ := finite_coordinate hb (hsmall b hb (by nlinarith))
  obtain ⟨C, hC⟩ := finite_coordinate hc (hsmall c hc (by nlinarith))
  obtain ⟨D, hD⟩ := finite_coordinate hd hdB
  exact ⟨X, Y, Z, A, B', C, D, by simpa only [hX, hY, hZ, hA, hB', hC, hD] using hcopy⟩

/-- A primitive triple has no positive common prime divisor. -/
def PrimitiveEdges (x y z : ℤ) : Prop :=
  ∀ p : ℤ, 0 < p → Prime p → p ∣ x → p ∣ y → ¬ p ∣ z

private theorem remove_common_prime {x y z a b c d p : ℤ} (h : IsPerfect x y z a b c d)
    (hp : Prime p) (hp0 : 0 < p) (hpx : p ∣ x) (hpy : p ∣ y) (hpz : p ∣ z) :
    ∃ x' y' z' a' b' c' d' : ℤ, IsPerfect x' y' z' a' b' c' d' ∧ d' < d := by
  obtain ⟨hx, hy, hz, ha, hb, hc, hd, hxy, hxz, hyz, hbody⟩ := h
  have hp2 : 2 ≤ p := by
    have hp1 : p ≠ 1 := fun heq => hp.not_unit (heq ▸ isUnit_one)
    omega
  have edge_sq (t : ℤ) (ht : p ∣ t) : p ∣ t ^ 2 := by
    obtain ⟨u, rfl⟩ := ht
    exact ⟨p * u ^ 2, by ring⟩
  have hpx2 := edge_sq x hpx
  have hpy2 := edge_sq y hpy
  have hpz2 := edge_sq z hpz
  have pyth_dvd (v : ℤ) (hv : p ∣ v ^ 2) : p ∣ v :=
    (hp.dvd_pow_iff_dvd (by decide : (2 : ℕ) ≠ 0)).mp hv
  have hpa := pyth_dvd a (hxy ▸ dvd_add hpx2 hpy2)
  have hpb := pyth_dvd b (hxz ▸ dvd_add hpx2 hpz2)
  have hpc := pyth_dvd c (hyz ▸ dvd_add hpy2 hpz2)
  have hpd := pyth_dvd d (hbody ▸ dvd_add (dvd_add hpx2 hpy2) hpz2)
  obtain ⟨x', rfl⟩ := hpx
  obtain ⟨y', rfl⟩ := hpy
  obtain ⟨z', rfl⟩ := hpz
  obtain ⟨a', rfl⟩ := hpa
  obtain ⟨b', rfl⟩ := hpb
  obtain ⟨c', rfl⟩ := hpc
  obtain ⟨d', rfl⟩ := hpd
  have positive (t : ℤ) (ht : 0 < p * t) : 0 < t :=
    pos_of_mul_pos_right ht hp0.le
  have cancel {u v : ℤ} (heq : p ^ 2 * u = p ^ 2 * v) : u = v :=
    mul_left_cancel₀ (pow_ne_zero _ hp0.ne') heq
  refine ⟨x', y', z', a', b', c', d',
    ⟨positive _ hx, positive _ hy, positive _ hz, positive _ ha, positive _ hb,
      positive _ hc, positive _ hd, cancel ?_, cancel ?_, cancel ?_, cancel ?_⟩, ?_⟩
  · linear_combination hxy
  · linear_combination hxz
  · linear_combination hyz
  · linear_combination hbody
  · have hprod := mul_pos (show 0 < p - 1 by omega) (positive _ hd)
    linarith

/-- A witness of least body diagonal is primitive. -/
theorem exists_primitive_witness (h : ExistsPerfect) :
    ∃ x y z a b c d : ℤ, IsPerfect x y z a b c d ∧ PrimitiveEdges x y z := by
  classical
  let P (n : ℕ) := ∃ x y z a b c d : ℤ, IsPerfect x y z a b c d ∧ d = (n : ℤ)
  have hex : ∃ n, P n := by
    obtain ⟨x, y, z, a, b, c, d, hc⟩ := h
    refine ⟨d.toNat, x, y, z, a, b, c, d, hc, ?_⟩
    exact (Int.toNat_of_nonneg hc.2.2.2.2.2.2.1.le).symm
  obtain ⟨x, y, z, a, b, c, d, hd, hdindex⟩ := Nat.find_spec hex
  refine ⟨x, y, z, a, b, c, d, hd, ?_⟩
  intro p hp0 hp hpx hpy hpz
  obtain ⟨x', y', z', a', b', c', d', hd', hless⟩ :=
    remove_common_prime hd hp hp0 hpx hpy hpz
  have hcast := Int.toNat_of_nonneg hd'.2.2.2.2.2.2.1.le
  have hindex : d'.toNat < Nat.find hex := by omega
  exact Nat.find_min hex hindex ⟨x', y', z', a', b', c', d', hd', hcast.symm⟩

/-- A uniform bound on primitive body diagonals suffices for a finite search
of the original problem. -/
theorem finite_search_of_primitive_body_bound (B : ℕ)
    (hbound : ∀ x y z a b c d : ℤ, IsPerfect x y z a b c d → PrimitiveEdges x y z →
      d ≤ (B : ℤ)) : BoundedWitness B ↔ ExistsPerfect := by
  constructor
  · rintro ⟨x, y, z, a, b, c, d, h⟩
    exact ⟨x.val, y.val, z.val, a.val, b.val, c.val, d.val, h⟩
  · intro h
    obtain ⟨x, y, z, a, b, c, d, hd, hprim⟩ := exists_primitive_witness h
    exact bounded_witness_of_perfect hd (hbound x y z a b c d hd hprim)

/-- A uniform bound on the cofactor in the single-block cutoff supplies a
uniform body bound. -/
theorem finite_search_of_bounded_primitive_cofactor (M : ℕ)
    (hcofactor : ∀ x y z a b c d : ℤ, IsPerfect x y z a b c d → PrimitiveEdges x y z →
      ∃ m q : ℤ, 0 < m ∧ m ≤ (M : ℤ) ∧ d = m * q ∧ q ≤ 6 * m ^ 4) :
    BoundedWitness (6 * M ^ 5) ↔ ExistsPerfect := by
  exact finite_search_of_primitive_body_bound _ fun x y z a b c d hd hprim =>
    body_cutoff_of_bounded_cofactor (hcofactor x y z a b c d hd hprim)

/-- The prime-power size inequalities alone leave unbounded products. Each
prime power below is even smaller than its complementary cofactor. -/
theorem unbounded_products_with_small_prime_powers (B : ℕ) :
    ∃ n : ℕ, 2 ≤ n ∧ B < 5 ^ n * 13 ^ n * 17 ^ n ∧
      5 ^ n ≤ 13 ^ n * 17 ^ n ∧ 13 ^ n ≤ 5 ^ n * 17 ^ n ∧
      17 ^ n ≤ 5 ^ n * 13 ^ n := by
  have hgrow (n : ℕ) : n + 1 ≤ 5 ^ n := by
    induction n with
    | zero => decide
    | succ n ih =>
      rw [pow_succ]
      omega
  let n := B + 2
  have h13 : 1 ≤ 13 ^ n := Nat.succ_le_of_lt (pow_pos (by decide) n)
  have h17 : 1 ≤ 17 ^ n := Nat.succ_le_of_lt (pow_pos (by decide) n)
  refine ⟨n, by omega, ?_, ?_, ?_, ?_⟩
  · calc
      B < 5 ^ n := by have hg := hgrow n; omega
      _ ≤ 5 ^ n * 13 ^ n := le_mul_of_one_le_right (Nat.zero_le _) h13
      _ ≤ 5 ^ n * 13 ^ n * 17 ^ n := le_mul_of_one_le_right (Nat.zero_le _) h17
  · rw [← mul_pow]
    exact pow_le_pow_left' (by decide) n
  · rw [← mul_pow]
    exact pow_le_pow_left' (by decide) n
  · rw [← mul_pow]
    exact pow_le_pow_left' (by decide) n

#print axioms gaussian_endpoint_cutoff
#print axioms gaussian_mixed_block_le
#print axioms gaussian_mixed_prime_power_le
#print axioms gaussian_mixed_leading_ne_zero
#print axioms body_cutoff_of_bounded_cofactor
#print axioms finite_search_of_bounded_primitive_cofactor
#print axioms unbounded_products_with_small_prime_powers

end Cuboid
