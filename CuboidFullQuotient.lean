import CuboidQuotientGrid

/-!
All degrees in a single column of the four-root count. See
research/cuboid_full_quotient.md for the determinant and counting arguments.
-/
noncomputable section
namespace Cuboid.FullQuotient
open Finset

/-- Powers of x, y, the interval length and the modulus in one block. -/
theorem block_power (c j : ℕ) :
    (∑ i ∈ range (c+2*j+1), min j (i/2)) = j*(c+j) := by
  induction c with
  | zero =>
    simp only [zero_add]
    induction j with
    | zero => simp
    | succ j ih =>
      rw [show 2*(j+1)+1 = 2*j+1+1+1 by omega, sum_range_succ, sum_range_succ]
      have eq : ∑ i ∈ range (2*j+1), min (j+1) (i/2) =
          ∑ i ∈ range (2*j+1), min j (i/2) := by
        apply sum_congr rfl
        intro i hi
        rw [mem_range] at hi
        omega
      rw [eq, ih, show min (j+1) ((2*j+1)/2)=j by omega,
          show min (j+1) ((2*j+1+1)/2)=j+1 by omega]
      ring
  | succ c ih =>
    rw [show c+1+2*j+1=c+2*j+1+1 by omega, sum_range_succ, ih,
        show min j ((c+2*j+1)/2)=j by omega]
    ring

def S (n c : ℝ) := n*(n+1)*(3*c+2*n+1)/6
def E (n : ℝ) := n*(n+1)*(n+2)/3
def V (n c : ℝ) := (n+1)*(c*(c+1)/2+n*c+n*(2*n+1)/3+n/2)

theorem profile (n : ℕ) (c : ℝ) :
    (∑ j ∈ range (n+1), (j:ℝ)*(c+j)) = S n c ∧
    (∑ j ∈ range (n+1), (j:ℝ)*(c+2*j+1)) = S n c+E n ∧
    (∑ j ∈ range (n+1), (c+2*(j:ℝ))*(c+2*j+1)/2) = V n c ∧
    (∑ j ∈ range (n+1), (c+2*(j:ℝ)+1)) = (n+1:ℝ)*(c+n+1) := by
  induction n with
  | zero => norm_num [S,E,V]
  | succ n ih =>
    obtain ⟨ha,hb,hc,hd⟩ := ih
    rw [sum_range_succ, ha, sum_range_succ, hb, sum_range_succ, hc, sum_range_succ, hd]
    push_cast
    unfold S E V
    refine ⟨?_,?_,?_,?_⟩ <;> ring

theorem y_power (n : ℕ) (c : ℝ) :
    (∑ j ∈ range (n+1), ((n:ℝ)-j)*(c+2*j+1)) = S n c := by
  simp_rw [sub_mul, sum_sub_distrib, ← mul_sum]
  rw [(profile n c).2.2.2, (profile n c).2.1]
  unfold S E
  ring

theorem pivots {i j i' j' : ℕ}
    (a : (i:ℤ)-2*j = (i':ℤ)-2*j')
    (b : min j (i/2) = min j' (i'/2)) : i=i' ∧ j=j' := by omega

theorem kernel_shape {a b c i j : ℤ} :
    i-2*j ≤ c-(a-2*b) ↔ i+a-2*(j+b) ≤ c := by omega

theorem lower_terms {i j k : ℕ} {c : ℤ} (hi : 2*k ≤ i)
    (hj : k ≤ j) (hc : (i:ℤ)-2*j ≤ c) :
    ((i-2*k:ℕ):ℤ)-2*(j-k:ℕ) ≤ c := by omega

/-- Each omitted multiplier column other than the top block costs strictly
less in offset degree than the number of columns in the top block. -/
theorem top_saving {r m s : ℝ} (hr : 0 ≤ r-m)
    (hd : r=m ∨ 1 ≤ r-m)
    (hs : s ≤ m*(m-1)/2+(r-m)*m) : s ≤ r*(r-1)/2 := by
  rcases hd with h|h
  · subst r
    linarith
  · nlinarith [mul_nonneg hr (show 0 ≤ r-m-1 by linarith)]

theorem price_gap {a b u x y U t : ℝ} (hb : b ≥ 1) (hu : 0 ≤ U)
    (hm : x+a*U ≤ y+(a-b)*U)
    (ht : 0 ≤ t) (hs : u ≤ 0) : x+u*t ≤ y-U := by
  nlinarith [mul_nonpos_of_nonpos_of_nonneg hs ht,
    mul_le_mul_of_nonneg_right hb hu]

theorem lift_gap {a d x y U t q : ℝ}
    (hm : x ≤ y-U) (hu : 0 ≤ t) (hs : a ≤ d) (hq : U/2 < U)
    (hh : d*t+q ≤ (x-y)+a*t+U/2) : q < 0 := by
  nlinarith [mul_le_mul_of_nonneg_right hs hu]

def beta (s : ℝ) := (40-3*s)/58
def ratio (s : ℝ) := (1+s)/3

theorem optimum {s : ℝ} (h : s^2=7) :
    1-(6+3*ratio s)*(2*beta s-1) +
        (3*(ratio s)^2-4)*((4-7*beta s)/3) = 0 ∧
    2*ratio s*((4-7*beta s)/3) = 2*beta s-1 := by
  unfold beta ratio
  constructor
  · linear_combination ((7*s+16)/174)*h
  · linear_combination 7/87*h

theorem root_bounds {s : ℝ} (h : s^2=7) (hs : 0 ≤ s) :
    552805/1000000 < beta s ∧ beta s < 552806/1000000 ∧
      1.21 < ratio s ∧ ratio s < 1.22 := by
  unfold beta ratio
  refine ⟨?_,?_,?_,?_⟩ <;> nlinarith

theorem range_bound {U j a v b : ℝ} (ht : j-a < (1-b)*U)
    (hv : b*U+v ≤ j) (ha : 4*a ≤ j) :
    v ≤ (4-7*b)/3*U ∧ (2*b-1)*U+v < a := by constructor <;> linarith

/-- Exact normalized polynomial after inserting the two size bounds. -/
theorem trial_identity (n c θ v U : ℝ) :
    6*( E n*((1/2-2*θ)*U-2*v) + S n c*(-θ*U-2*v) + V n c*v ) =
    (n+1)*((n^2-(6*n^2+3*c*n)*θ)*U+(3*c^2-4*n^2)*v+
         (2-9*θ)*n*U+(3*c-5*n)*v) := by
  unfold E S V
  ring

theorem leading_gap {s r θ v h : ℝ}
    (hs : s^2=7) (hp : 0 ≤ s) (hh : 0 ≤ h) (hu : h ≤ 1/100)
    (hr : ratio s-h ≤ r) (hr' : r ≤ ratio s)
    (ht : θ = 2*beta s-1+2*h) (hv : 0 ≤ v) (hv' : v ≤ (4-7*beta s)/3) :
    1-(6+3*r)*θ+(3*r^2-4)*v+((2-9*θ)+(3*r-5)*v)*h ≤ -9*h := by
  obtain ⟨hb,hb',ha,ha'⟩ := root_bounds hs hp
  have h1 : (3*r^2-4)*v ≤ (3*(ratio s)^2-4)*((4-7*beta s)/3) := by
    apply mul_le_mul _ hv' hv
    · nlinarith
    · nlinarith
  have h2 : (6+3*ratio s)*(2*beta s-1)+11*h ≤ (6+3*r)*θ := by
    rw [ht]
    nlinarith [mul_le_mul_of_nonneg_right hr (show 0 ≤ 2*beta s-1 by linarith),
      mul_le_mul_of_nonneg_right (show 2*beta s-1 ≤ 1 by linarith) hh,
      mul_le_mul_of_nonneg_right (show 1 ≤ r by linarith) hh]
  have h3 : ((2-9*θ)+(3*r-5)*v)*h ≤ 2*h := by
    apply mul_le_mul_of_nonneg_right _ hh
    nlinarith [mul_nonpos_of_nonpos_of_nonneg (show 3*r-5 ≤ 0 by linarith) hv]
  linarith only [h1,h2,h3,(optimum hs).1]

theorem trial_unit (n r θ v : ℝ) (hn : n ≠ 0) :
    6*(E n*(1/2-2*θ-2*v)+S n (r*n)*(-θ-2*v)+V n (r*n)*v) =
    (n+1)*n^2*(1-(6+3*r)*θ+(3*r^2-4)*v+((2-9*θ)+(3*r-5)*v)*(1/n)) := by
  unfold E S V
  field_simp
  ring

theorem trial_gap {n r θ v : ℝ} (hn : 100 ≤ n)
    (h : 1-(6+3*r)*θ+(3*r^2-4)*v+((2-9*θ)+(3*r-5)*v)*(1/n) ≤ -9*(1/n)) :
    E n*(1/2-2*θ-2*v)+S n (r*n)*(-θ-2*v)+V n (r*n)*v ≤ -n*(n+1) := by
  have h0 : 0 < n := by linarith
  have he := mul_le_mul_of_nonneg_left h (show 0 ≤ (n+1)*n^2 by positivity)
  rw [← trial_unit n r θ v h0.ne', show (n+1)*n^2*(-9*(1/n)) = -9*n*(n+1)
      by field_simp] at he
  nlinarith

theorem trial_error {n r U : ℝ} (hn : 100 ≤ n) (hr : r ≤ 2) (hu : 100*n ≤ U) :
    4*E n+8*S n (r*n) - n*(n+1)*U+n*U < -U := by
  unfold E S
  have h1 : 8*(r*n*(n*(n+1))) ≤ 8*(2*n*(n*(n+1))) := by
    have h0 := mul_le_mul_of_nonneg_right hr (show 0 ≤ n*(n*(n+1)) by positivity)
    linarith
  nlinarith [mul_le_mul_of_nonneg_right hu (show 0 ≤ n^2-1 by nlinarith),
    mul_nonneg (show 0 ≤ n-100 by linarith) (sq_nonneg n)]

/-- A change of integral basis in the multipliers retains their own powers
    of D. The primitive minors give a Bezout identity after the change. -/
theorem quotient_divisor {ι : Type*} [Fintype ι] (u m : ι → ℤ)
    {s e k : ℕ} {g D Q B : ℤ}
    (bez : ∑ a, u a*m a=Q^k*D^e)
    (each : ∀ a, D^s ∣ g*m a)
    (aux : B ∣ g) (cop : IsCoprime (D^s) B) :
    D^s*B ∣ g*(Q^k*D^e) := by
  refine cop.mul_dvd ?_ (dvd_mul_of_dvd_left aux _)
  rw [← bez, Finset.mul_sum]
  apply Finset.dvd_sum
  intro a _
  rw [mul_left_comm]
  exact dvd_mul_of_dvd_right (each a) _

theorem tilt_pivot {i j i' j' d : ℕ} (hi : i < d) (hi' : i' < d)
    (h : i+d*j=i'+d*j') : i=i' ∧ j=j' := by
  have he : i=i' := by
    have hm := congrArg (fun k => k%d) h
    simpa only [Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hi, Nat.mod_eq_of_lt hi'] using hm
  exact ⟨he, Nat.eq_of_mul_eq_mul_left (by omega) (Nat.add_left_cancel (he ▸ h : i'+d*j=i'+d*j'))⟩

theorem component_zero {v p Q : ℤ} (b : ℕ) (hp : IsCoprime p Q)
    (hd : Q ∣ p^(2*b)*v) (hs : |v| < Q) : v=0 :=
  NextCoeff.small_zero ((show IsCoprime Q (p^(2*b)) from hp.symm.pow_right).dvd_of_dvd_mul_left hd) hs

theorem component_term {K : Type*} [Field K] {p x y : K} (hy : y ≠ 0)
    {i j b r : ℕ} (hj : j ≤ b) (hi : r+2*j=2*b+i) :
    p^(2*b)*(p^i*x^j*y^(b-j)) = p^r*y^b*(p^2*x/y)^j := by
  rw [div_pow, mul_pow, ← pow_mul]
  have he : y^b = y^j*y^(b-j) := by rw [← pow_add, Nat.add_sub_of_le hj]
  rw [he]
  field_simp
  rw [mul_assoc (x^j), show p^r*p^(2*j)=p^(2*b)*p^i by rw [← pow_add,hi,pow_add]]
  ring

theorem ratio_injective {a b a' b' q : ℤ} (hq : q ≠ 0)
    (h : a*(b'*q^2) = a'*(b*q^2)) : a*b'=a'*b := by
  apply mul_right_cancel₀ (pow_ne_zero 2 hq)
  simpa only [mul_assoc] using h

/-- Penalizing the degree gives a strict gap to *every* possible
    multiplier support at once, even when several costs tie. -/
theorem choose_price {ι : Type*} (A : Finset ι) (e d : ι → ℝ)
    (U : ℝ) (hU : 0 < U) (t : ι) (ht : t ∈ A)
    (hd : ∀ i ∈ A, 0 ≤ d i) (he : e t+d t*U ≤ -U) :
    ∃ i ∈ A, e i ≤ -U ∧ ∀ j ∈ A, d j + 1 ≤ d i → e i ≤ e j-U := by
  obtain ⟨i,hi,h⟩ := Finset.exists_min_image A (fun j => e j+d j*U) ⟨t,ht⟩
  refine ⟨i,hi,?_,?_⟩
  · have h' : e i+d i*U ≤ e t+d t*U := h t ht
    linarith [mul_nonneg (hd i hi) hU.le]
  · intro j hj hji
    have h' : e i+d i*U ≤ e j+d j*U := h j hj
    linarith [mul_le_mul_of_nonneg_right hji hU.le]

theorem separated_weights {x y d e a b g : ℝ}
    (hg : 0 < g) (hab : 3*g ≤ b-a) (hde : 1 ≤ d-e)
    (h1 : |(x-a*d)-(y-a*e)| ≤ g)
    (h2 : |(x-b*d)-(y-b*e)| ≤ g) : False := by
  rw [abs_le] at h1 h2
  nlinarith [mul_le_mul_of_nonneg_left hde (show 0 ≤ b-a by linarith)]

theorem overlap_bound {r m a e : ℝ} (hs : a ≤ m*(m-1)/2)
    (he : e ≤ (r-m)*(m-1)) (hm : 0 ≤ r-m) : a+e ≤ r*(r-1)/2 := by
  nlinarith [sq_nonneg (r-m)]

end Cuboid.FullQuotient

#print axioms Cuboid.FullQuotient.choose_price
#print axioms Cuboid.FullQuotient.separated_weights
#print axioms Cuboid.FullQuotient.overlap_bound
#print axioms Cuboid.FullQuotient.block_power
#print axioms Cuboid.FullQuotient.profile
#print axioms Cuboid.FullQuotient.y_power
#print axioms Cuboid.FullQuotient.pivots
#print axioms Cuboid.FullQuotient.kernel_shape
#print axioms Cuboid.FullQuotient.lower_terms
#print axioms Cuboid.FullQuotient.top_saving
#print axioms Cuboid.FullQuotient.price_gap
#print axioms Cuboid.FullQuotient.lift_gap
#print axioms Cuboid.FullQuotient.optimum
#print axioms Cuboid.FullQuotient.root_bounds
#print axioms Cuboid.FullQuotient.range_bound
#print axioms Cuboid.FullQuotient.trial_identity
#print axioms Cuboid.FullQuotient.leading_gap
#print axioms Cuboid.FullQuotient.trial_unit
#print axioms Cuboid.FullQuotient.trial_gap
#print axioms Cuboid.FullQuotient.trial_error
#print axioms Cuboid.FullQuotient.quotient_divisor
#print axioms Cuboid.FullQuotient.tilt_pivot
#print axioms Cuboid.FullQuotient.component_zero
#print axioms Cuboid.FullQuotient.component_term
#print axioms Cuboid.FullQuotient.ratio_injective
