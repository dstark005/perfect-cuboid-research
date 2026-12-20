import GaussianCoherence
import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Data.Nat.Prime.Factorial

/-!
# Fixed Gaussian prime support

The normalized trace is a six-term unit equation with conjugate pairs.
The theorem below rules out every nonempty vanishing subsum by its real
coordinate. It is the nondegeneracy condition for applying the S-unit
finiteness theorem with a prescribed finite set of body primes.
-/

namespace Cuboid

/-- The three Gaussian rows come directly from the four cuboid equations. -/
theorem perfect_gaussian_rows {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    (⟨b, y⟩ : GaussianInt).norm = D ^ 2 ∧ (⟨a, z⟩ : GaussianInt).norm = D ^ 2 ∧
      (⟨x, c⟩ : GaussianInt).norm = D ^ 2 ∧ y ^ 2 + z ^ 2 = c ^ 2 := by
  obtain ⟨_, _, _, _, _, _, _, hab, hac, hbc, hD⟩ := h
  simp only [Zsqrtd.norm_def]
  exact ⟨by linear_combination hD - hac, by linear_combination hD - hab,
    by linear_combination hD - hbc, hbc⟩

/-- If a split body prime divides the imaginary coordinates of two rows,
the primitive cuboid equations give a contradiction. In particular two
rows cannot both have interior allocations at the same prime. -/
theorem primitive_gaussian_rows_no_two_interiors {x y z a b c D p : ℤ}
    (h : IsPerfect x y z a b c D) (hprim : PrimitiveEdges x y z)
    (hp : Prime p) (hp0 : 0 < p) (hpD : p ∣ D) :
    ¬ (p ∣ y ∧ p ∣ z) ∧ ¬ (p ∣ y ∧ p ∣ c) ∧ ¬ (p ∣ z ∧ p ∣ c) := by
  obtain ⟨_, _, _, _, _, _, _, _, _, hc, hD⟩ := h
  have hsquare {t : ℤ} : p ∣ t ^ 2 ↔ p ∣ t := hp.dvd_pow_iff_dvd (by decide)
  have himpossible (hy : p ∣ y) (hz : p ∣ z) : False := by
    have hd := dvd_sub (hsquare.mpr hpD) (dvd_add (hsquare.mpr hy) (hsquare.mpr hz))
    have hdiff : D ^ 2 - (y ^ 2 + z ^ 2) = x ^ 2 := by linear_combination -hD
    rw [hdiff] at hd
    exact hprim p hp0 hp (hsquare.mp hd) hy hz
  refine ⟨fun h => himpossible h.1 h.2, ?_, ?_⟩
  · rintro ⟨hy, hpc⟩
    have hdiff : c ^ 2 - y ^ 2 = z ^ 2 := by linear_combination -hc
    exact himpossible hy (hsquare.mp (hdiff ▸ dvd_sub (hsquare.mpr hpc) (hsquare.mpr hy)))
  · rintro ⟨hz, hpc⟩
    have hdiff : c ^ 2 - z ^ 2 = y ^ 2 := by linear_combination -hc
    exact himpossible (hsquare.mp (hdiff ▸ dvd_sub (hsquare.mpr hpc) (hsquare.mpr hz))) hz

private theorem trace_coordinate_mod_four {D x : ℤ} (hD : Odd D) (hx : Even x) :
    (4 : ℤ) ∣ D ^ 2 - 2 * x ^ 2 - 1 := by
  obtain ⟨a, ha⟩ := hD
  obtain ⟨b, hb⟩ := hx
  refine ⟨a ^ 2 + a - 2 * b ^ 2, ?_⟩
  rw [ha, hb]
  ring

/-- A nonempty choice from the four positive and two negative Gaussian
squares has a nonzero real part. Each count records the selected terms
from one conjugate pair. -/
theorem trace_no_zero_real_subsum {D x y z i j k : ℤ}
    (hD : Odd D) (hx : Even x) (hy : Even y) (hz : Even z)
    (hx0 : x ≠ 0) (hy0 : y ≠ 0) (hzD : z ^ 2 < D ^ 2)
    (hPyth : x ^ 2 + y ^ 2 = z ^ 2)
    (hi : 0 ≤ i ∧ i ≤ 2) (hj : 0 ≤ j ∧ j ≤ 2) (hk : 0 ≤ k ∧ k ≤ 2)
    (hcount : 0 < i + j + k) :
    i * (D ^ 2 - 2 * x ^ 2) + j * (D ^ 2 - 2 * y ^ 2) - k * (D ^ 2 - 2 * z ^ 2) ≠ 0 := by
  let X := D ^ 2 - 2 * x ^ 2
  let Y := D ^ 2 - 2 * y ^ 2
  let Z := D ^ 2 - 2 * z ^ 2
  change i * X + j * Y - k * Z ≠ 0
  intro h
  obtain ⟨a, ha⟩ := trace_coordinate_mod_four hD hx
  obtain ⟨b, hb⟩ := trace_coordinate_mod_four hD hy
  obtain ⟨c, hc⟩ := trace_coordinate_mod_four hD hz
  change X - 1 = 4 * a at ha
  change Y - 1 = 4 * b at hb
  change Z - 1 = 4 * c at hc
  have hmod : (4 : ℤ) ∣ i + j - k := by
    refine ⟨-i * a - j * b + k * c, ?_⟩
    linear_combination h - i * ha - j * hb + k * hc
  have hX : X ≠ Z := by
    dsimp [X, Z]
    nlinarith [sq_pos_of_ne_zero hy0]
  have hY : Y ≠ Z := by
    dsimp [Y, Z]
    nlinarith [sq_pos_of_ne_zero hx0]
  have hZ : Z ≠ D ^ 2 := by
    dsimp [Z]
    nlinarith [sq_pos_of_ne_zero hx0, sq_nonneg y]
  have htrace : X + Y - Z = D ^ 2 := by dsimp [X, Y, Z]; linarith
  have hsum : X + Y ≠ 0 := by
    dsimp [X, Y]
    nlinarith
  rcases hi with ⟨hi0, hi2⟩
  rcases hj with ⟨hj0, hj2⟩
  rcases hk with ⟨hk0, hk2⟩
  have hcases : (i = 2 ∧ j = 2 ∧ k = 0) ∨ (i = 1 ∧ j = 1 ∧ k = 2) ∨
      (j = 0 ∧ k = i ∧ 0 < i) ∨ (i = 0 ∧ k = j ∧ 0 < j) := by omega
  rcases hcases with ⟨hi, hj, hk⟩ | ⟨hi, hj, hk⟩ | ⟨hj, hk, hip⟩ | ⟨hi, hk, hjp⟩
  · rw [hi, hj, hk] at h
    exact hsum (by omega)
  · rw [hi, hj, hk] at h
    exact hZ (by omega)
  · rw [hj, hk, zero_mul, add_zero] at h
    rw [← mul_sub] at h
    exact hX (sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left hip.ne'))
  · rw [hi, hk, zero_mul, zero_add] at h
    rw [← mul_sub] at h
    exact hY (sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left hjp.ne'))

/-- The four possible coordinates all give the same congruence after a
fourth power. This removes the choice of linear factor from the sieve. -/
theorem coordinate_divisor_forces_fourth_power (u : GaussianInt) (m : ℤ)
    (h : m ∣ u.re ∨ m ∣ u.im ∨ m ∣ u.re - u.im ∨ m ∣ u.re + u.im) :
    (m : GaussianInt) ∣ u ^ 4 - (star u) ^ 4 := by
  rw [Zsqrtd.intCast_dvd]
  have hre : (u ^ 4 - (star u) ^ 4).re = 0 := by
    simp only [show (4 : ℕ) = 2 * 2 by decide, pow_mul, pow_two, Zsqrtd.re_sub,
      Zsqrtd.re_mul, Zsqrtd.im_mul, Zsqrtd.re_star, Zsqrtd.im_star]
    ring
  have him : (u ^ 4 - (star u) ^ 4).im =
      8 * u.re * u.im * (u.re - u.im) * (u.re + u.im) := by
    simp only [show (4 : ℕ) = 2 * 2 by decide, pow_mul, pow_two, Zsqrtd.im_sub,
      Zsqrtd.re_mul, Zsqrtd.im_mul, Zsqrtd.re_star, Zsqrtd.im_star]
    ring
  rw [hre, him]
  refine ⟨dvd_zero _, ?_⟩
  rcases h with h | h | h | h
  · exact (((h.mul_left 8).mul_right u.im).mul_right (u.re - u.im)).mul_right (u.re + u.im)
  · exact ((h.mul_left (8 * u.re)).mul_right (u.re - u.im)).mul_right (u.re + u.im)
  · exact (h.mul_left (8 * u.re * u.im)).mul_right (u.re + u.im)
  · exact h.mul_left (8 * u.re * u.im * (u.re - u.im))

/-- Uniform bounds on the underlying primes and their exponents give a
single integer divisible by every allowed body diagonal. -/
theorem prime_caps_give_body_divisor {D P E : ℕ} (hD : D ≠ 0)
    (hcaps : ∀ p, p.Prime → p ∣ D → p ≤ P ∧ D.factorization p ≤ E) :
    D ∣ P.factorial ^ E := by
  rw [Nat.dvd_iff_prime_pow_dvd_dvd]
  intro p k hp hk
  rcases eq_or_ne k 0 with rfl | hk0
  · simp
  · have hpD := (dvd_pow_self p hk0).trans hk
    obtain ⟨hP, hE⟩ := hcaps p hp hpD
    have hkE := ((hp.pow_dvd_iff_le_factorization hD).mp hk).trans hE
    exact (pow_dvd_pow p hkE).trans (pow_dvd_pow_of_dvd (hp.dvd_factorial.mpr hP) E)

/-- This is a finite search of the original problem if the prime caps have
been proved for every primitive witness and every prime of its body. -/
theorem finite_search_of_uniform_prime_caps (P E : ℕ)
    (hcaps : ∀ x y z a b c D : ℤ, IsPerfect x y z a b c D → PrimitiveEdges x y z →
      ∀ p, p.Prime → p ∣ D.toNat → p ≤ P ∧ D.toNat.factorization p ≤ E) :
    BoundedWitness (P.factorial ^ E) ↔ ExistsPerfect := by
  apply finite_search_of_primitive_body_bound
  intro x y z a b c D h hprim
  have hD : 0 < D := h.2.2.2.2.2.2.1
  have hd : D.toNat ≠ 0 := by omega
  have hdiv := prime_caps_give_body_divisor hd (hcaps x y z a b c D h hprim)
  have hb : D.toNat ≤ P.factorial ^ E := Nat.le_of_dvd (pow_pos (Nat.factorial_pos _) _) hdiv
  omega

/-- Strip the small valuation from an interior allocation. The larger
piece is extreme; the remaining Gaussian labels all have the gap norm. -/
theorem strip_gaussian_gap (p : GaussianInt) {e d : ℕ} (h : d ≤ e) :
    p ^ (2 * e) = p ^ (2 * (e - d)) * p ^ (2 * d) ∧
    p ^ (2 * e - d) * (star p) ^ d = p ^ (2 * (e - d)) * (p * star p) ^ d := by
  constructor
  · rw [← pow_add]
    congr 1
    omega
  · rw [mul_pow, ← mul_assoc, ← pow_add]
    congr 2
    omega

#print axioms trace_no_zero_real_subsum
#print axioms coordinate_divisor_forces_fourth_power
#print axioms perfect_gaussian_rows
#print axioms primitive_gaussian_rows_no_two_interiors
#print axioms finite_search_of_uniform_prime_caps
#print axioms strip_gaussian_gap

end Cuboid
