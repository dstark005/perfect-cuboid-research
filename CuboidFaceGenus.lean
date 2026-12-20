import CuboidTwoDependent

/-! Arithmetic for the varying-index cover and a fixed cosine.
Genus, plane Mordell and the use of heights remain external inputs. -/
namespace Cuboid.FaceGenus

theorem fixed_cosine {K : Type*} [CommRing K] {v c t s f : K}
    (hv : v=c*t^2) (hs : s^2=1-v^2) (hf : f^2=1-c*v) :
    (s*f)^2=(1-c^2*t^4)*(1-c^2*t^2) := by
  rw [mul_pow, hs, hf, hv]
  ring

theorem six_simple {K : Type*} [Field K] [CharZero K] {c t : K}
    (hc : c ≠ 0) (hd : c^2 ≠ 1)
    (hz : (1-c^2*t^4)*(1-c^2*t^2)=0) :
    -4*c^2*t^3*(1-c^2*t^2) + (1-c^2*t^4)*(-2*c^2*t) ≠ 0 := by
  have ht : t ≠ 0 := by intro h; simp [h] at hz
  have sep (h : 1-c^2*t^4=0) (e : 1-c^2*t^2=0) : False := by
    apply hd
    linear_combination c^2*h-(1+c^2*t^2)*e
  rcases mul_eq_zero.mp hz with h|h
  · rw [h, zero_mul, add_zero]
    exact mul_ne_zero (by simp [hc,ht]) (fun e => sep h e)
  · rw [h, mul_zero, zero_add]
    exact mul_ne_zero (fun e => sep e h) (by simp [hc,ht])

theorem uniform_gap {C T D A B : ℝ} (h : D ≤ C+T)
    (m : T ≤ A*(1+4*C)+B) : D ≤ (1+4*A)*C+A+B := by
  linarith

theorem branch_floor {n e : ℕ} (h : (5 ≤ n ∧ e=1) ∨ (10 ≤ n ∧ e=2)) :
    8 ≤ 2*(n-e) := by omega

/-- The combined degree and coefficient budget plus one grows at
most fourfold after a binary step. -/
theorem ladder {a a' d : ℕ} (h : a+1 ≤ 9*4^d) (hs : a' ≤ 4*a+3) :
    a'+1 ≤ 9*4^(d+1) := by rw [pow_succ]; omega

theorem norm_parameters {a b k : ℕ} (hk : 5 ≤ k) (h : a^2+b^2 ≤ 2*k) :
    9*a^2+9*b^2+2 ≤ 20*k ∧ 2*(9*a^2+9*b^2)+1 ≤ 37*k := by omega

/-- Q is any positive integer with Q^(P+1) ≤ N. -/
theorem balance {P Q N k : ℕ} {u : ℝ}
    (hq : 1 ≤ Q) (hn : Q^(P+1) ≤ N)
    (index : (k:ℝ)*(u-2/3) ≤ (N:ℝ))
    (curve : u ≤ 9*((300*k:ℕ):ℝ)^P) :
    u*(Q:ℝ) ≤ 302*N := by
  have e : (Q:ℝ)^P*Q ≤ N := by rw [← pow_succ]; exact_mod_cast hn
  have g : (1:ℝ) ≤ (Q:ℝ) := by exact_mod_cast hq
  have f : (Q:ℝ) ≤ N := le_trans (le_mul_of_one_le_left (by positivity) (one_le_pow₀ g)) e
  by_cases h : 300*k ≤ Q
  · have a := pow_le_pow_left₀ (show (0:ℝ) ≤ ((300*k:ℕ):ℝ) by positivity)
      (show ((300*k:ℕ):ℝ) ≤ Q by exact_mod_cast h) P
    have b := mul_le_mul_of_nonneg_right a (show (0:ℝ) ≤ Q by positivity)
    have c := mul_le_mul_of_nonneg_right curve (show (0:ℝ) ≤ Q by positivity)
    linarith
  · have he : (Q:ℝ) ≤ 300*k := by exact_mod_cast (le_of_not_ge h)
    rcases le_total u (2/3) with hu|hu
    · linarith [mul_le_mul_of_nonneg_right hu (show (0:ℝ) ≤ Q by positivity)]
    · linarith [mul_le_mul_of_nonneg_right he (sub_nonneg.mpr hu)]

#print axioms fixed_cosine
#print axioms six_simple
#print axioms uniform_gap
#print axioms branch_floor
#print axioms ladder
#print axioms balance
end Cuboid.FaceGenus
