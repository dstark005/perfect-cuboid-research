import CuboidTail
import Mathlib.Algebra.BigOperators.Ring.Finset

/-!
Marker expansion, truncation support and rank bill for the proposed
two separate discrepancy cutoffs. The adelic and packet arguments
are external. The final implications take LowFactor and Plane as inputs.
-/
namespace Cuboid.Channels
open Cuboid.Explicit Cuboid.WittBound Cuboid.Tangent
open scoped BigOperators
set_option maxRecDepth 5000
set_option exponentiation.threshold 2000
set_option maxHeartbeats 1200000

section Marker
variable {ι R : Type*} [Fintype ι] [DecidableEq ι] [CommRing R]

def count (w : ι → Fin 3) (k : Fin 3) : ℕ :=
  (Finset.univ.filter (fun i => w i = k)).card

def weighted (F : ι → Fin 3 → R) (z u : R) : R :=
  ∑ w : ι → Fin 3, z ^ count w 1 * u ^ count w 2 * ∏ i, F i (w i)

theorem product (F : ι → Fin 3 → R) (z u : R) :
    weighted F z u = ∏ i, (F i 0 + z * F i 1 + u * F i 2) := by
  let f (i : ι) (j : Fin 3) :=
    (if j = 1 then z else 1) * (if j = 2 then u else 1) * F i j
  have h (i : ι) : F i 0 + z * F i 1 + u * F i 2 = ∑ j, f i j := by
    simp [f, Fin.sum_univ_succ, add_assoc]
  simp_rw [h]
  rw [Fintype.prod_sum]
  apply Finset.sum_congr rfl
  intro w _
  simp only [f, Finset.prod_mul_distrib, ← Finset.prod_filter, Finset.prod_const, count]

/-- The two marker variables may themselves be indeterminates.
On the left 0 denotes the ideal section, on the right the actual section. -/
theorem reexpand (A C J : ι → R) (z u : R) :
    weighted (fun i => ![A i - C i - J i, C i, J i]) z u =
    weighted (fun i => ![A i, C i, J i]) (z-1) (u-1) := by
  rw [product, product]
  apply Finset.prod_congr rfl
  intro i _
  simp
  ring

/-- Sum of the coefficients of (z-1)^a through degree h. -/
def cut (h a : ℕ) : R :=
  ∑ i ∈ Finset.range (min h a + 1), (-1 : R)^(a-i) * a.choose i

theorem cut_zero (h : ℕ) : cut (R := R) h 0 = 1 := by simp [cut]

theorem cut_small {a h : ℕ} (ha : 0 < a) (hh : a ≤ h) :
    cut (R := R) h a = 0 := by
  have hbin := add_pow (1 : R) (-1) a
  simpa [cut, min_eq_right hh, zero_pow ha.ne'] using hbin.symm

def err (h a b : ℕ) : R :=
  (if a = 0 ∧ b = 0 then 1 else 0) - cut h a * cut h b

theorem support {a b h : ℕ} (hn : err (R := R) h a b ≠ 0) :
    (a = 0 ∨ h < a) ∧ (b = 0 ∨ h < b) ∧ (h < a ∨ h < b) := by
  have ha : a = 0 ∨ h < a := by
    by_contra! h'
    exact hn (by simp [err, h'.1, cut_small (Nat.pos_of_ne_zero h'.1) h'.2])
  have hb : b = 0 ∨ h < b := by
    by_contra! h'
    exact hn (by simp [err, h'.1, cut_small (Nat.pos_of_ne_zero h'.1) h'.2])
  refine ⟨ha,hb,?_⟩
  have h0 : ¬ (a = 0 ∧ b = 0) := by
    rintro ⟨rfl,rfl⟩
    exact hn (by simp [err,cut_zero])
  omega
end Marker

section Truncation
open Polynomial
variable {R ι : Type*} [CommRing R] [Fintype ι] [DecidableEq ι]

noncomputable def front (h : ℕ) : R[X] →ₗ[R] R :=
  ∑ i ∈ Finset.range (h+1), lcoeff R i

theorem front_eq (h : ℕ) (f : R[X]) :
    front h f = ∑ i ∈ Finset.range (h+1), f.coeff i := by
  simp [front, LinearMap.sum_apply, lcoeff_apply]

theorem front_right (h : ℕ) (f : R[X]) (v : R) :
    front h (f * C v) = front h f * v := by
  simp only [front_eq, coeff_mul_C, Finset.sum_mul]

theorem front_left (h : ℕ) (f : R[X]) (v : R) :
    front h (C v * f) = v * front h f := by
  rw [mul_comm, front_right, mul_comm]

theorem monomial_cut (h a : ℕ) :
    front h (X ^ a : R[X]) = if a ≤ h then 1 else 0 := by
  simp [front_eq, coeff_X_pow]

theorem binomial_cut (h a : ℕ) :
    front h ((X - 1)^a : R[X]) = cut h a := by
  rw [front_eq,show (X - 1 : R[X]) = X + C (-1) by simp [sub_eq_add_neg]]
  simp only [coeff_X_add_C_pow, cut]
  symm
  refine Finset.sum_subset (Finset.range_mono (by omega)) ?_
  intro i _ hi
  simp only [Finset.mem_range, not_lt] at hi
  rw [Nat.choose_eq_zero_of_lt (show a < i by
    rename_i hmem
    have := Finset.mem_range.mp hmem
    omega), Nat.cast_zero, mul_zero]

theorem front_lift (h a : ℕ) :
    front h ((X - 1)^a : R[X][X]) = C (cut (R := R) h a) := by
  rw [binomial_cut]
  simp [cut, map_sum]

/-- The exact decoder input retained with separate quotas. This proves
the expansion entrywise, without restrictions on the characteristic. -/
theorem good (A E J : ι → R) (h : ℕ) :
    (∑ w : ι → Fin 3, if count w 1 ≤ h ∧ count w 2 ≤ h then
      ∏ i, (![A i - E i - J i, E i, J i] : Fin 3 → R) (w i) else 0) =
    ∑ w : ι → Fin 3, cut h (count w 1) * cut h (count w 2) *
      ∏ i, (![A i, E i, J i] : Fin 3 → R) (w i) := by
  let lift (v : R) : R[X][X] := C (C v)
  have key := reexpand (fun i => lift (A i)) (fun i => lift (E i))
    (fun i => lift (J i)) (X : R[X][X]) (C X)
  apply_fun (fun q => front h (front h q)) at key
  simp only [weighted, map_sum] at key
  refine Eq.trans ?_ (key.trans ?_)
  · apply Finset.sum_congr rfl
    intro w _
    have hv (i : ι) :
        (![lift (A i) - lift (E i) - lift (J i), lift (E i), lift (J i)] : Fin 3 → R[X][X]) (w i)
        = C (C ((![A i - E i - J i, E i, J i] : Fin 3 → R) (w i))) := by
      generalize w i = j
      fin_cases j <;> simp [lift]
    simp_rw [hv, ← map_prod, ← map_pow, mul_assoc, ← map_mul, front_right, monomial_cut]
    by_cases h1 : count w 1 ≤ h
    · simp only [if_pos h1, one_mul, front_right, monomial_cut]
      by_cases h2 : count w 2 ≤ h <;> simp [h1,h2]
    · simp [h1]
  · apply Finset.sum_congr rfl
    intro w _
    have hv (i : ι) :
        (![lift (A i), lift (E i), lift (J i)] : Fin 3 → R[X][X]) (w i)
        = C (C ((![A i, E i, J i] : Fin 3 → R) (w i))) := by
      generalize w i = j
      fin_cases j <;> simp [lift]
    rw [show (C X - 1 : R[X][X]) = C (X - 1) by simp]
    simp_rw [hv, ← map_prod]
    rw [mul_assoc, ← map_pow, ← map_mul, front_right, front_lift, front_left,
      front_right, binomial_cut, mul_assoc]
end Truncation

/-- The split discrepancy at a common intermediate list. -/
theorem split {R : Type*} [Ring R] (Q P X Y Z : R) :
    Q * P * X - Z * (Q * P) = Q * (P * X - Y * P) + (Q * Y - Z * Q) * P := by
  simp only [mul_sub, sub_mul, mul_assoc]
  abel

/-- A layer with scale r contributes λr to the horizontal saving.
Here x is the sum of those scale multiples times B, y is B times
the number of final discrepancies, z is the log cost of the label. -/
theorem cost {x y z l k m : ℝ}
    (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z)
    (hl : 1 ≤ 2^20*l) (hm : m ≤ 2^22*k)
    (hlabel : 4*z ≤ k*y) :
    z + 2*x + 2*m*y ≤ 2^24*(l*x+k*y) ∧ 4*z ≤ l*x+k*y := by
  have h1 := mul_le_mul_of_nonneg_right hl hx
  have h2 := mul_le_mul_of_nonneg_right hm hy
  constructor <;> linarith only [h1,h2,hlabel,hx,hz]

theorem label {v y β n B X z κ : ℝ}
    (hn : 0 ≤ n) (hv : v = 0 ∨ β*n < 2*v) (hy : y = B*v) (hb : 0 < B)
    (hκ : κ*β = 10000) (hk : 0 < κ) (hX : X = n*B)
    (hz : z ≤ 1001*X) (h0 : v = 0 → z = 0) :
    4*z ≤ κ*y := by
  rcases hv with a|a
  · rw [hy,a,h0 a]; simp
  have h := mul_lt_mul_of_pos_left a (mul_pos hk hb)
  rw [hy]
  rw [hX] at hz
  nlinarith only [h,hz,congrArg (fun u : ℝ => u*(n*B)) hκ,
    mul_nonneg hn hb.le]

theorem gain {x v β n B l κ : ℝ} (hl : 0 < l) (hlk : l ≤ κ)
    (hb : 0 < B) (hs : β*n < 2*x ∨ β*n < 2*v)
    (hx : 0 ≤ x) (hv : 0 ≤ v) :
    25*(l*β/10000)*(n*B) < (l*(B*x)+κ*(B*v))/200 := by
  have h1 : β*n < 2*(x+v) := by rcases hs with h|h <;> linarith
  have h2 := mul_lt_mul_of_pos_left h1 (mul_pos hl hb)
  have h3 := mul_le_mul_of_nonneg_right hlk (mul_nonneg hb.le hv)
  linarith only [h2,h3]

theorem rectangle {U z V t : ℝ} (hu : 0 ≤ U)
    (hz : 4*z ≤ U) (hv : V ≤ 2^24*U)
    (ht : 0 ≤ t) (hs : 2^24*t ≤ 1/800) :
    U/200 ≤ (U-z)/100-t*V := by
  linarith only [hz, hu, mul_le_mul_of_nonneg_left hv ht,
    mul_le_mul_of_nonneg_right hs hu]

theorem whole_error {U X c n w R a f : ℝ} (hr : 0 < R)
    (hc : 1 ≤ c*R) (hn : 0 ≤ n) (hx : X = n*R^2)
    (hg : 25*c*X ≤ U/200) (hf : f + a*w ≤ R) :
    c*X ≤ U/200-n*f-w*(n*a) := by
  have h : n*R ≤ c*X := by
    rw [hx]
    linarith only [mul_le_mul_of_nonneg_right hc (mul_nonneg hn hr.le)]
  linarith only [h, hg, mul_le_mul_of_nonneg_left hf hn, mul_nonneg hn hr.le]

theorem position {g R f c : ℝ} (hr : 0 < R)
    (h1 : 1 ≤ 6*g*R) (h2 : 100*g ≤ c) (hf : f ≤ R) :
    f < 85*g*R^2 ∧ 1 ≤ c*R := by
  constructor <;> linarith only [h1, hf, hr, mul_le_mul_of_nonneg_right h1 hr.le,
    mul_le_mul_of_nonneg_right h2 hr.le]

/-- Floor for the modified argument with the position and mask
placement tests kept unchanged except for the choice of t. -/
theorem floor {g A C B L W fee : ℝ}
    (ha : 0 < A) (hc : A ≤ C) (hb : 0 < B) (hl : 0 ≤ L)
    (hw : W ≤ 364) (he : 1000000*g*A ≤ 1)
    (hf : A ≤ fee) (h14 : fee < 85*g*B) (hL : 2*W*L = C*B) :
    A^3 < 2*(L/32) := by
  have h1 : 1000000*A^2 < 85*B := by
    linarith only [mul_le_mul_of_nonneg_right he hb.le,
      mul_lt_mul_of_pos_right (hf.trans_lt h14) ha]
  linarith only [mul_lt_mul_of_pos_right h1 ha, mul_le_mul_of_nonneg_right hc hb.le,
    mul_le_mul_of_nonneg_right hw hl,hL,hl]

def index (b n : ℕ) := 3*(b*(n+210)+256)+9
theorem indices :
    index 108000000 4926 = 1664064000777 ∧
    index 575000000 881 = 1881975000777 ∧
    index 10500000 2000003000 = 63000101115000777 ∧
    index 1024 10 = 676617 ∧
    index 10500000 2286 + 47 = 78624000824 ∧
    index 1950000 12308 + 47 = 73230300824 := by decide

def proposal (b n k N : ℕ) : Prop :=
  let r := b*(n+210)+256
  LowFactor b k n (2*r) (3*r) → Plane k →
    (∀ p : PrimitiveBox, p.D < (tower 4 N : ℤ)) ∧
    (BoundedWitness (tower 4 N) ↔ ExistsPerfect)

theorem ceilings :
    proposal 108000000 4926 256 1664064000777 ∧
    proposal 575000000 881 243 1881975000777 := by
  constructor <;> exact Cuboid.Tangent.conditional (by decide) (by decide)
    (by decide) (by decide) (by decide)

#print axioms product
#print axioms reexpand
#print axioms cut_zero
#print axioms cut_small
#print axioms support
#print axioms good
#print axioms split
#print axioms cost
#print axioms label
#print axioms gain
#print axioms rectangle
#print axioms whole_error
#print axioms position
#print axioms floor
#print axioms indices
#print axioms ceilings
end Cuboid.Channels
