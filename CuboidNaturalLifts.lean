import CuboidLocalProduct

/-!
The numerical estimates, finite counting implications, and a few local
algebra steps of cuboid_natural_lifts.md.  The global section, graph, and
arithmetic transfer hypotheses, and the curve arguments, are external.
-/
namespace Cuboid.NaturalLifts
open Cuboid.LocalProduct Finset
set_option exponentiation.threshold 4096
set_option maxRecDepth 6000
set_option maxHeartbeats 2000000

def inc11 : List ℕ := [1, 1, 1, 1, 1, 1, 1, 1, 9, 60, 284, 1, 1, 1, 1, 1, 4, 12, 31, 71, 148, 280]
def inc12 : List ℕ := [1, 1, 1, 4, 3454, 368014, 12159220, 184241395,
  1618409593, 9565709217, 42012389517, 146855274791, 3153696, 17277395,
  75719164, 276046240, 862858031, 2367871461, 5812279680, 12951034226,
  26497951061, 50203185946, 88500299066, 144759713530]

def budget (s u a R l v w : ℕ) (S : List ℕ) : Prop :=
  let A := estimate u 0 (S.take s)
  let B := estimate u (2*s) S
  S.length = 2*s ∧ S.all (fun g => 0 < g) = true ∧ a + S.sum = R ∧
  A < 2^l ∧ B < 2^v ∧ 2*B + 2*A^2 < 2^w ∧
  2*B < (2^(l+1))^2 ∧ A + 2^(l+1) < 2^(l+2)

theorem budgets :
    budget 11 6999950000 16 928 271 543 544 inc11 ∧
    budget 12 447968000000000000 (2^34) (2^39) 259 519 521 inc12 := by
  unfold budget
  decide +kernel

/-- If a regular expression on the lift is divisible by p^i, the leading
slot detects its reduction, given the stated Witt slot formula. -/
theorem lead {R K : Type*} [CommRing R] [Field K] (red : R →+* K)
    (p : R) (w : R → K) (i n : ℕ)
    (ker : ∀ z, red z = 0 → p ∣ z)
    (slot : ∀ z, w (p^i*z) = (red z)^n)
    {x : R} (hx : p^i ∣ x) (hz : w x = 0) : p^(i+1) ∣ x := by
  obtain ⟨z, rfl⟩ := hx
  rw [slot] at hz
  have he : red z = 0 := by
    by_contra h
    exact pow_ne_zero n h hz
  obtain ⟨y, hy⟩ := ker z he
  exact ⟨y, by rw [hy, pow_succ, mul_assoc]⟩

theorem triangular {K : Type*} [Field K] {u b X Y : K} (n : ℕ)
    (hu : u ≠ 0) (hx : u^n*X + b = 0) (hy : u^n*Y + b = 0) :
    X = Y :=
  mul_left_cancel₀ (pow_ne_zero n hu) (add_right_cancel (hx.trans hy.symm))

theorem charge {ι : Type*} (S : Finset ι) (bad pole : ι → ℕ)
    {P M d : ℕ} (hp : 0 < P) (total : ∑ i ∈ S, P * pole i ≤ P * M)
    (each : ∀ i ∈ S, P * bad i ≤ d * (P * pole i)) :
    ∑ i ∈ S, bad i ≤ d*M := by
  apply Nat.le_of_mul_le_mul_left _ hp
  rw [Finset.mul_sum]
  refine (sum_le_sum each).trans ?_
  rw [← Finset.mul_sum, mul_left_comm P d]
  exact Nat.mul_le_mul_left d total

/-- A finite sample capped at allowance + 1 detects an excessive omission. -/
theorem uncapping {ι : Type*} (S : Finset ι) (n : ι → ℕ) {M : ℕ}
    (h : ∑ i ∈ S, min (n i) (M+1) ≤ M) : ∑ i ∈ S, n i ≤ M := by
  refine le_trans (Finset.sum_le_sum ?_) h
  intro i hi
  have a := (Finset.single_le_sum (f := fun j => min (n j) (M+1))
    (fun _ _ => Nat.zero_le _) hi).trans h
  omega

theorem exceptions {A B d : ℕ} (h : d ≤ A) :
    B + d^2 + (B + d*A) ≤ 2*B + 2*A^2 := by
  nlinarith [Nat.mul_le_mul_right A h, Nat.mul_le_mul_left d h]

/-- The reduction of the vertex equation has a unit factor. -/
theorem vertex {R : Type*} [CommRing R] {t v : R} (n : ℕ)
    (h : IsUnit t) (hz : t^n * v = 0) : v = 0 := by
  exact (h.pow n).mul_right_eq_zero.mp hz

theorem supports {a b c d ε m w x y z : ℕ} (ha : a*a ∣ w) (hb : b*b ∣ x)
    (hc : c*c ∣ y) (hd : d*d ∣ z) (he : ε ∣ 2)
    (hm : m ∣ ε * (a*b*c*d)) : m ∣ 2 * (w*x*y*z) := by
  have f {u t : ℕ} (h : u*u ∣ t) : u ∣ t := dvd_trans (dvd_mul_right u u) h
  exact dvd_trans hm (mul_dvd_mul he (mul_dvd_mul
    (mul_dvd_mul (mul_dvd_mul (f ha) (f hb)) (f hc)) (f hd)))

def block : ℕ := 2^280

theorem columns {e r m : ℕ} (he : e ≤ 2^259) (hr : r ≤ 6)
    (hc : 65 ≤ e*2^r)
    (hm : 2*m + e*2^r*e = e*2^r*(2*block+3)) :
    1000*(2*block+r+1) < 31*(m-1) ∧ m ≤ 2^546 := by
  have hr' : 2^r ≤ (64:ℕ) := (Nat.pow_le_pow_right (by decide : 0 < (2:ℕ)) hr)
  have hu := Nat.mul_le_mul he hr'
  have h1 := Nat.mul_le_mul_left (e*2^r) he
  have h2 := Nat.mul_le_mul_right (2*block+3-2^259) hc
  have h3 := Nat.mul_le_mul_right (2*block+3) hu
  rw [Nat.mul_sub] at h2
  unfold block at *
  omega

theorem price :
    (2^810*2^6*2^259*(2^259*2^6*(2^280+6))*2^259 : ℕ) < 2^2400 ∧
    (2^30+1036 : ℕ)*1000 < 2^100 ∧
    (3*(2^521 + 2^2400 + 2^259*2^44 + 2^518 + 1) : ℕ) < 2^2410 ∧
    (10000*2410 : ℕ) < 4*2^100 ∧ (3*10000 : ℕ) < 64*621 := by
  decide +kernel

#print axioms budgets
#print axioms lead
#print axioms triangular
#print axioms charge
#print axioms uncapping
#print axioms exceptions
#print axioms vertex
#print axioms supports
#print axioms columns
#print axioms price

end Cuboid.NaturalLifts
