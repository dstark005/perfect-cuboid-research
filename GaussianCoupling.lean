import GaussianCutoff
import Mathlib.Algebra.Prime.Lemmas

/-!
# Coupling two or three Gaussian blocks

In a mixed allocation at a split prime p, the earlier cutoff gives
conj(π)^(2d) ∣ L, where L is the signed sum of the squares of two
extreme cofactor labels of absolute value m. A common Gaussian divisor G of
these labels is coprime to p. After dividing by G, the signed sum factors
as (x - y)(x + y), where x and y have equal norm. For a sum of squares,
incorporate a unit i in y. The prime over p cannot divide both linear
factors, since their sum is 2x and p divides neither 2 nor the label norm.

The entire conjugate prime power therefore divides one linear factor.
The equal-norm identity x * conj(x-y) = -conj(y) * (x-y) forces the other
Gaussian prime power to divide the same factor. Its absolute value is at
most 2m / |G|, which proves p^(2d) |G| ≤ 2m.

For D = T P Q, if P and Q have different labels occupied by their interior
allocations, let g and h be their respective gap powers. The two extreme
labels at P share at least the Gaussian factor of absolute value √h at Q,
and vice versa. The two bounds squared give
  g^4 h ≤ 4 (T Q)^2,  h^4 g ≤ 4 (T P)^2.
If both allocations are balanced, g = P and h = Q, and multiplication
cancels enough powers to give (P Q)^3 ≤ 16 T^4.

For D = T P Q R with three balanced allocations in different labels, the
same pairing gives P^4 ≤ 4 T² Q R and the two cyclic inequalities. Their
product gives P Q R ≤ 8 T³, hence D ≤ 8 T⁴. None of these arguments places a
global bound on T or forces every candidate into the balanced branches.
-/

namespace Cuboid

private theorem star_dvd_star_of_dvd {a b : GaussianInt} (h : a ∣ b) :
    star a ∣ star b := by
  obtain ⟨c, rfl⟩ := h
  exact ⟨star c, by simp [star_mul, mul_comm]⟩

private theorem gaussianAbs_sub_le (x y : GaussianInt) :
    gaussianAbs (x - y) ≤ gaussianAbs x + gaussianAbs y := by
  simpa only [gaussianAbs, GaussianInt.toComplex_sub] using norm_sub_le (x : ℂ) (y : ℂ)

/-- Dividing an equal-norm pair by its full Gaussian gcd leaves conjugate
labels up to sign in the odd-real and even-imaginary convention. -/
theorem coprime_equal_norm_are_conjugate (x y : GaussianInt) (hx : x ≠ 0)
    (hcop : IsCoprime x y) (heq : x * star x = y * star y)
    (hxre : Odd x.re) (hxim : Even x.im) (hyim : Even y.im) :
    star y = x ∨ star y = -x := by
  have hdiv : x ∣ y * star y := ⟨star x, heq.symm⟩
  obtain ⟨u, hu⟩ := hcop.dvd_of_dvd_mul_left hdiv
  have hn := congrArg Zsqrtd.norm heq
  simp only [Zsqrtd.norm_mul, Zsqrtd.norm_conj] at hn
  have hnxy : x.norm = y.norm := by
    nlinarith [GaussianInt.norm_nonneg x, GaussianInt.norm_nonneg y]
  have hnu := congrArg Zsqrtd.norm hu
  rw [Zsqrtd.norm_conj, Zsqrtd.norm_mul, ← hnxy] at hnu
  have huone : u.norm = 1 :=
    mul_left_cancel₀ (ne_of_gt (GaussianInt.norm_pos.mpr hx)) (by simpa using hnu.symm)
  have hcoord : u.re ^ 2 + u.im ^ 2 = 1 := by
    rw [Zsqrtd.norm_def] at huone
    linear_combination huone
  obtain ⟨a, ha⟩ := hxre
  obtain ⟨b, hb⟩ := hxim
  obtain ⟨c, hc⟩ := hyim
  have hi := congrArg Zsqrtd.im hu
  rw [Zsqrtd.im_star, Zsqrtd.im_mul, ha, hb, hc] at hi
  have huidiv : 2 ∣ u.im := by
    refine ⟨-c - a * u.im - b * u.re, ?_⟩
    linear_combination -hi
  have hilow : -1 ≤ u.im := by
    by_contra h
    have hn : u.im ≤ -2 := by omega
    nlinarith [sq_nonneg u.re, mul_nonneg (show 0 ≤ -2 - u.im by omega) (show 0 ≤ -u.im by omega)]
  have hihigh : u.im ≤ 1 := by
    by_contra h
    have hn : 2 ≤ u.im := by omega
    nlinarith [sq_nonneg u.re, mul_nonneg (show 0 ≤ u.im - 2 by omega) (show 0 ≤ u.im by omega)]
  have hi0 : u.im = 0 := by omega
  have hsq : (u.re - 1) * (u.re + 1) = 0 := by
    rw [hi0] at hcoord
    linear_combination hcoord
  rcases mul_eq_zero.mp hsq with h | h
  · have hu' : u = 1 := by
      ext <;> simp [Zsqrtd.re_one, Zsqrtd.im_one, sub_eq_zero.mp h, hi0]
    exact Or.inl (by simpa [hu'] using hu)
  · have hu' : u = -1 := by
      have hr : u.re = -1 := by omega
      ext <;> simp [Zsqrtd.re_neg, Zsqrtd.im_neg, Zsqrtd.re_one, Zsqrtd.im_one, hr, hi0]
    exact Or.inr (by simpa [hu'] using hu)

/-- Once the full gcd is removed, the two possible signed sums of squares
factor through ordinary integer coordinates. -/
theorem conjugate_square_coordinates (x : GaussianInt) :
    (x ^ 2 - (star x) ^ 2).re = 0 ∧ (x ^ 2 - (star x) ^ 2).im = 4 * x.re * x.im ∧
    (x ^ 2 + (star x) ^ 2).re = 2 * (x.re - x.im) * (x.re + x.im) ∧
    (x ^ 2 + (star x) ^ 2).im = 0 := by
  simp only [pow_two, Zsqrtd.re_add, Zsqrtd.im_add, Zsqrtd.re_sub, Zsqrtd.im_sub,
    Zsqrtd.re_mul, Zsqrtd.im_mul, Zsqrtd.re_star, Zsqrtd.im_star]
  exact ⟨by ring, by ring, by ring, by ring⟩

/-- A prime-power divisor of an equal-norm difference forces its conjugate
prime power to divide the same linear factor. -/
theorem equal_norm_difference_dvd (p x y : GaussianInt) (n : ℕ)
    (hp : Prime p) (hcop : IsCoprime p (star p)) (hpy : ¬ p ∣ star y)
    (heq : x * star x = y * star y) (hd : (star p) ^ n ∣ x - y) :
    (p * star p) ^ n ∣ x - y := by
  have hstar : p ^ n ∣ star (x - y) := by
    simpa only [star_pow, star_star] using star_dvd_star_of_dvd hd
  have hproduct : p ^ n ∣ x * star (x - y) := by
    exact hstar.mul_left x
  have hline : x * star (x - y) = -(star y) * (x - y) := by
    rw [star_sub]
    linear_combination heq
  rw [hline] at hproduct
  have hneg : ¬ p ∣ -(star y) := fun h => hpy (dvd_neg.mp h)
  have hother := hp.pow_dvd_of_dvd_mul_left n hneg hproduct
  rw [mul_pow]
  exact (hcop.pow (m := n) (n := n)).mul_dvd hother hd

/-- The two linear factors cannot both carry the same odd Gaussian prime.
Consequently a divisor of the square difference incurs the cost of both
conjugates in a single nonzero linear factor. -/
theorem equal_norm_square_difference_bound (p x y : GaussianInt) (n : ℕ)
    (hp : Prime p) (hq : Prime (star p)) (hcop : IsCoprime p (star p))
    (hodd : ¬ star p ∣ (2 : GaussianInt)) (hqx : ¬ star p ∣ x) (hpy : ¬ p ∣ star y)
    (heq : x * star x = y * star y) (hne : x ^ 2 - y ^ 2 ≠ 0)
    (hd : (star p) ^ n ∣ x ^ 2 - y ^ 2) :
    gaussianAbs ((p * star p) ^ n) ≤ gaussianAbs x + gaussianAbs y := by
  rw [sq_sub_sq] at hd hne
  by_cases hplus : star p ∣ x + y
  · have hminus : ¬ star p ∣ x - y := by
      intro h
      have hadd := dvd_add hplus h
      have he : (x + y) + (x - y) = 2 * x := by ring
      rw [he] at hadd
      exact hqx ((hq.dvd_or_dvd hadd).resolve_left hodd)
    have hpow := hq.pow_dvd_of_dvd_mul_right n hminus hd
    have hyflip : ¬ p ∣ star (-y) := by simpa only [star_neg, dvd_neg] using hpy
    have heqflip : x * star x = (-y) * star (-y) := by simpa only [star_neg, neg_mul_neg] using heq
    have hplus' : (star p) ^ n ∣ x - (-y) := by simpa only [sub_neg_eq_add] using hpow
    have hboth := equal_norm_difference_dvd p x (-y) n hp hcop hyflip heqflip hplus'
    rw [sub_neg_eq_add] at hboth
    exact (gaussianAbs_le_of_dvd (left_ne_zero_of_mul hne) hboth).trans (gaussianAbs_add_le x y)
  · have hpow := hq.pow_dvd_of_dvd_mul_left n hplus hd
    have hboth := equal_norm_difference_dvd p x y n hp hcop hpy heq hpow
    exact (gaussianAbs_le_of_dvd (right_ne_zero_of_mul hne) hboth).trans (gaussianAbs_sub_le x y)

/-- Factoring out a common label divisor makes the doubled gap pay for
that divisor as well as both Gaussian primes. -/
theorem doubled_gap_with_common_divisor (p G x y : GaussianInt) (n : ℕ) (m : ℝ)
    (hp : Prime p) (hq : Prime (star p)) (hcop : IsCoprime p (star p))
    (hodd : ¬ star p ∣ (2 : GaussianInt)) (hqx : ¬ star p ∣ x) (hpy : ¬ p ∣ star y)
    (hqG : ¬ star p ∣ G) (heq : x * star x = y * star y)
    (hne : x ^ 2 - y ^ 2 ≠ 0)
    (hnormX : gaussianAbs x * gaussianAbs G = m)
    (hnormY : gaussianAbs y * gaussianAbs G = m)
    (hd : (star p) ^ n ∣ G ^ 2 * (x ^ 2 - y ^ 2)) :
    gaussianAbs ((p * star p) ^ n) * gaussianAbs G ≤ 2 * m := by
  have hg2 : ¬ star p ∣ G ^ 2 := fun h => hqG (hq.dvd_of_dvd_pow h)
  have hfactor := hq.pow_dvd_of_dvd_mul_left n hg2 hd
  have habs := equal_norm_square_difference_bound p x y n hp hq hcop hodd hqx hpy heq hne hfactor
  calc
    _ ≤ (gaussianAbs x + gaussianAbs y) * gaussianAbs G :=
      mul_le_mul_of_nonneg_right habs (norm_nonneg _)
    _ = _ := by rw [add_mul, hnormX, hnormY]; ring

/-- The shared divisor between two different labels contains part of the
other block's allocation gap. Squaring keeps the coupled bound integral. -/
theorem other_block_gap_inequality {g h v m : ℝ}
    (hg : 0 ≤ g) (hv : 0 ≤ v)
    (hshared : h ≤ v ^ 2) (hgap : g ^ 2 * v ≤ 2 * m) :
    g ^ 4 * h ≤ 4 * m ^ 2 := by
  calc
    _ ≤ g ^ 4 * v ^ 2 := mul_le_mul_of_nonneg_left hshared (pow_nonneg hg _)
    _ = (g ^ 2 * v) ^ 2 := by ring
    _ ≤ (2 * m) ^ 2 := pow_le_pow_left₀ (mul_nonneg (pow_nonneg hg _) hv) hgap _
    _ = _ := by ring

/-- With gaps g,h, the two local divisibilities combine. If both gap powers
are at least P^(a/b) and Q^(a/b), the exponent 5a - 2b gives a cutoff whenever
it is positive. -/
theorem two_block_gap_bound {P Q T g h : ℝ} {a b : ℕ}
    (hP : 0 < P) (hQ : 0 < Q) (hg : 0 ≤ g) (hh : 0 ≤ h)
    (hab : 2 * b ≤ 5 * a)
    (hPg : P ^ a ≤ g ^ b) (hQh : Q ^ a ≤ h ^ b)
    (hfirst : g ^ 4 * h ≤ 4 * (T * Q) ^ 2)
    (hsecond : h ^ 4 * g ≤ 4 * (T * P) ^ 2) :
    (P * Q) ^ (5 * a - 2 * b) ≤ (16 * T ^ 4) ^ b := by
  have hpq : 0 < P * Q := mul_pos hP hQ
  have hgh : 0 ≤ g * h := mul_nonneg hg hh
  have hlow : (P * Q) ^ a ≤ (g * h) ^ b := by
    rw [mul_pow, mul_pow]
    exact mul_le_mul hPg hQh (pow_nonneg hQ.le _) (pow_nonneg hg _)
  have hhigh : (g * h) ^ 5 ≤ (P * Q) ^ 2 * (16 * T ^ 4) := by
    calc
      _ = (g ^ 4 * h) * (h ^ 4 * g) := by ring
      _ ≤ (4 * (T * Q) ^ 2) * (4 * (T * P) ^ 2) :=
        mul_le_mul hfirst hsecond (by positivity) (by positivity)
      _ = _ := by ring
  have hprod : (P * Q) ^ (5 * a) ≤ (P * Q) ^ (2 * b) * (16 * T ^ 4) ^ b := by
    calc
      _ = ((P * Q) ^ a) ^ 5 := by rw [← pow_mul, Nat.mul_comm 5 a]
      _ ≤ ((g * h) ^ b) ^ 5 := pow_le_pow_left₀ (pow_nonneg hpq.le _) hlow _
      _ = ((g * h) ^ 5) ^ b := by rw [← pow_mul, ← pow_mul, Nat.mul_comm b 5]
      _ ≤ ((P * Q) ^ 2 * (16 * T ^ 4)) ^ b := pow_le_pow_left₀ (pow_nonneg hgh _) hhigh _
      _ = _ := by rw [mul_pow, ← pow_mul]
  have hsplit : 5 * a = (5 * a - 2 * b) + 2 * b := by omega
  rw [hsplit, pow_add, mul_comm ((P * Q) ^ (5 * a - 2 * b))] at hprod
  exact le_of_mul_le_mul_left hprod (pow_pos hpq _)

/-- When three distinct labels are balanced at the three blocks, each
local relation helps bound the product of all three blocks. -/
theorem three_balanced_block_bound {P Q R T : ℝ}
    (hP : 0 < P) (hQ : 0 < Q) (hR : 0 < R) (hT : 0 ≤ T)
    (hfirst : P ^ 4 ≤ 4 * T ^ 2 * Q * R)
    (hsecond : Q ^ 4 ≤ 4 * T ^ 2 * P * R)
    (hthird : R ^ 4 ≤ 4 * T ^ 2 * P * Q) :
    P * Q * R ≤ 8 * T ^ 3 := by
  let D := P * Q * R
  have hD : 0 < D := mul_pos (mul_pos hP hQ) hR
  have hpow : D ^ 4 ≤ D ^ 2 * (8 * T ^ 3) ^ 2 := by
    calc
      _ = P ^ 4 * Q ^ 4 * R ^ 4 := by dsimp [D]; ring
      _ ≤ (4 * T ^ 2 * Q * R) * (4 * T ^ 2 * P * R) * (4 * T ^ 2 * P * Q) :=
        mul_le_mul (mul_le_mul hfirst hsecond (by positivity) (by positivity))
          hthird (by positivity) (by positivity)
      _ = _ := by dsimp [D]; ring
  have hs : D ^ 2 ≤ (8 * T ^ 3) ^ 2 := by
    have heq : D ^ 4 = D ^ 2 * D ^ 2 := by ring
    rw [heq] at hpow
    exact le_of_mul_le_mul_left hpow (pow_pos hD _)
  exact (sq_le_sq₀ hD.le (by positivity)).mp hs

/-- If the four linear divisibility quotients are positive and their product
is below two, each divisibility is an equality in absolute value. -/
theorem four_quotients_eq_one {a b c d : ℕ}
    (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hd : 0 < d)
    (hprod : a * b * c * d < 2) : a = 1 ∧ b = 1 ∧ c = 1 ∧ d = 1 := by
  have hab : a * b = 1 := by
    have hpos := Nat.mul_pos ha hb
    have hcd : a * b ≤ a * b * c * d :=
      calc
        _ ≤ a * b * c := Nat.le_mul_of_pos_right _ hc
        _ ≤ _ := Nat.le_mul_of_pos_right _ hd
    omega
  have hcd : c * d = 1 := by
    rw [hab, one_mul] at hprod
    have hpos := Nat.mul_pos hc hd
    omega
  have hale := Nat.le_mul_of_pos_right a hb
  have hble := Nat.le_mul_of_pos_left b ha
  have hcle := Nat.le_mul_of_pos_right c hd
  have hdle := Nat.le_mul_of_pos_left d hc
  omega

/-- An unbounded family satisfies even the strict size inequalities for the
five-block profile with two opposed direction groups in each of two labels.
The starting whole prime powers are 5³, 13², 17², 29, and 37. -/
theorem unbounded_five_block_size_profile (B : ℕ) :
    ∃ n : ℕ, 0 < n ∧ B < 125 ^ n * 169 ^ n * 289 ^ n * 29 ^ n * 37 ^ n ∧
      (125 ^ n) ^ 4 < (169 ^ n) ^ 2 * 289 ^ n * 29 ^ n * 37 ^ n ∧
      (169 ^ n) ^ 4 < (125 ^ n) ^ 2 * 289 ^ n * 29 ^ n * 37 ^ n ∧
      (289 ^ n) ^ 4 < 125 ^ n * 169 ^ n * (29 ^ n) ^ 2 * (37 ^ n) ^ 2 ∧
      (29 ^ n) ^ 4 < 125 ^ n * 169 ^ n * (289 ^ n) ^ 2 ∧
      (37 ^ n) ^ 4 < 125 ^ n * 169 ^ n * (289 ^ n) ^ 2 := by
  have hgrow (n : ℕ) : n + 1 ≤ (6550799125 : ℕ) ^ n := by
    induction n with
    | zero => decide
    | succ n ih => rw [pow_succ]; omega
  let n := B + 1
  have hn : 0 < n := by omega
  have hp {a b : ℕ} (hab : a < b) : a ^ n < b ^ n := Nat.pow_lt_pow_left hab hn.ne'
  refine ⟨n, hn, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [← mul_pow, ← mul_pow, ← mul_pow, ← mul_pow]
    have h := hgrow n
    change B < (6550799125 : ℕ) ^ n
    omega
  · simpa only [mul_pow, ← pow_mul, Nat.mul_comm 4 n, Nat.mul_comm 2 n] using
      hp (by decide : (125 : ℕ) ^ 4 < 169 ^ 2 * 289 * 29 * 37)
  · simpa only [mul_pow, ← pow_mul, Nat.mul_comm 4 n, Nat.mul_comm 2 n] using
      hp (by decide : (169 : ℕ) ^ 4 < 125 ^ 2 * 289 * 29 * 37)
  · simpa only [mul_pow, ← pow_mul, Nat.mul_comm 4 n, Nat.mul_comm 2 n] using
      hp (by decide : (289 : ℕ) ^ 4 < 125 * 169 * 29 ^ 2 * 37 ^ 2)
  · simpa only [mul_pow, ← pow_mul, Nat.mul_comm 4 n, Nat.mul_comm 2 n] using
      hp (by decide : (29 : ℕ) ^ 4 < 125 * 169 * 289 ^ 2)
  · simpa only [mul_pow, ← pow_mul, Nat.mul_comm 4 n, Nat.mul_comm 2 n] using
      hp (by decide : (37 : ℕ) ^ 4 < 125 * 169 * 289 ^ 2)

#print axioms equal_norm_square_difference_bound
#print axioms coprime_equal_norm_are_conjugate
#print axioms conjugate_square_coordinates
#print axioms doubled_gap_with_common_divisor
#print axioms other_block_gap_inequality
#print axioms two_block_gap_bound
#print axioms three_balanced_block_bound
#print axioms four_quotients_eq_one
#print axioms unbounded_five_block_size_profile

end Cuboid
