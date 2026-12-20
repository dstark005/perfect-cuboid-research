import CuboidPrime

/-!
Degree, translation and height bookkeeping for cuboid_energy.md.
Theorems cutoff and endpoints have explicit external hypotheses.
-/
namespace Cuboid.Energy
open Cuboid.Explicit Cuboid.WittBound Cuboid.PrimeStep
open Finset

/-- A determinant can use each column only once. There are d+1 columns
at total degree d. We charge an extra j even when the remainder is zero. -/
theorem column_sum (q : ℕ) :
    6*(∑ d ∈ range (q+1), (d+1)*(q+1-d)) = (q+1)*(q+2)*(q+3) := by
  have linear (n : ℕ) : 2*(∑ i ∈ range n, (i+1)) = n*(n+1) := by
    induction n with
    | zero => simp
    | succ n ih => rw [sum_range_succ, mul_add, ih]; ring
  induction q with
  | zero => simp
  | succ q ih =>
    have hs : (∑ d ∈ range (q+1), (d+1)*(q+1+1-d)) =
        (∑ d ∈ range (q+1), (d+1)*(q+1-d)) + ∑ d ∈ range (q+1), (d+1) := by
      rw [← sum_add_distrib]
      refine sum_congr rfl fun i hi => ?_
      have := mem_range.mp hi
      rw [show q+1+1-i = q+1-i+1 by omega, mul_add, mul_one]
    rw [sum_range_succ, hs, show q+1+1-(q+1) = 1 by omega, mul_one]
    nlinarith only [ih,linear (q+1)]

theorem energy_minor (q j : ℕ) (a : ℕ → ℕ)
    (ha : ∀ d ≤ q, a d ≤ (d+1)*(j*(q+1-d))) :
    6 * (∑ d ∈ range (q+1), a d) ≤ j*(q+1)*(q+2)*(q+3) := by
  have he := Finset.sum_le_sum (s := range (q+1))
    (fun i hi => ha i (Nat.le_of_lt_succ (mem_range.mp hi)))
  apply (Nat.mul_le_mul_left 6 he).trans
  conv_lhs => arg 2; arg 2; ext d; rw [mul_left_comm]
  rw [← Finset.mul_sum, mul_left_comm, column_sum]
  exact le_of_eq (by ring)

/-- A level-j homogeneous increment only uses indices i ≤ j.
The tariff on the inputs dominates that on the output. -/
theorem tariff (n j p : ℕ) (a : ℕ → ℕ)
    (h : (∑ i ∈ range (j+1), a i * p^i) = p^j) :
    (n+1-j)*p^j ≤ ∑ i ∈ range (j+1), (n+1-i)*(a i*p^i) := by
  rw [← h, Finset.mul_sum]
  refine sum_le_sum fun i hi => Nat.mul_le_mul_right _ ?_
  have := mem_range.mp hi
  omega

/-- Exact cost of all residues in one vector before a Frobenius lift. -/
theorem residues {p n j : ℕ} (hp : 1 ≤ p) (hj : j ≤ n+1) :
    (∑ i ∈ range j, (p-1)*(n+1-i)*p^i) + (n+1) =
      (n+1-j)*p^j + ∑ i ∈ range j, p^(i+1) := by
  induction j with
  | zero => simp
  | succ j ih =>
    rw [sum_range_succ, sum_range_succ, add_right_comm, ih (by omega)]
    have h : (n+1-j) + (p-1)*(n+1-j) = (n+1-(j+1))*p+p := by
      rw [show n+1-j = (n+1-(j+1))+1 by omega]
      nlinarith [show p-1+1=p by omega]
    rw [pow_succ]
    nlinarith only [congrArg (fun a => a*p^j) h]

theorem residue_bound {p n j : ℕ} (hp : 2 ≤ p) (hj : j ≤ n+1) :
    (p-1)*(∑ i ∈ range j, (p-1)*(n+1-i)*p^i) ≤
      ((p-1)*(n+2-j)+1)*p^j := by
  have hs : (p-1)*(∑ i ∈ range j, p^(i+1)) ≤ p*p^j := by
    clear hj
    induction j with
    | zero => simp
    | succ j ih =>
      rw [sum_range_succ, mul_add, pow_succ]
      nlinarith only [ih, congrArg (fun a => a*(p^j*p)) (show p-1+1=p by omega)]
  have h := Nat.mul_le_mul_left (p-1) (residues (show 1 ≤ p by omega) hj).le
  rw [show n+2-j = n+1-j+1 by omega]
  nlinarith only [hs,h,Nat.zero_le ((p-1)*(n+1)),
    congrArg (fun a => a*p^j) (show p-1+1=p by omega)]

theorem costs :
    (∑ j ∈ range 10, (11+2-(j+1))) = 75 ∧
    (∑ j ∈ range 11, (12+2-(j+1))) = 88 ∧
    8*76+7*12=692 ∧ 8*89+7*13=803 ∧
    2*352*99>100*(692+1) ∧ 2*410*99>100*(803+1) := by decide

/-- A common divisor in a three-form group can use the aggregate
budget of the three square roots. The extra factor uses one root. -/
theorem triple {a b c w v d e : ℝ} (hv : 0 ≤ v) (hd : 0 ≤ d)
    (he : 0 ≤ e) (h : 2 ≤ a+b+c) :
    v*(d+2*e) + w*(d+a*e) ≤
      (v+w)*(d+a*e) + v*(d+b*e) + v*(d+c*e) := by
  linarith only [mul_nonneg hv hd, mul_le_mul_of_nonneg_left h (mul_nonneg hv he)]

/-- Remaining budget after the simplex quadrature comparison, the lower
slots, the lower order terms and the dual correction at length twelve. -/
theorem margin {x a b c d e f : ℝ}
    (hx : 38/100000 ≤ x) (ha : a ≤ 45/1000000) (hb : b ≤ 58/1000000)
    (hc : c ≤ 12/1000000) (hd : d ≤ 1/10^12) (he : e ≤ 1/10^7)
    (hf : f ≤ 1/10^12) : 26/100000 < x-a-b-c-d-e-f := by
  linarith

def newInput (b : ℕ) : Prop := ∀ p : PrimitiveBox,
  let H := Real.log (p.D : ℝ)
  let l := (2:ℝ)^(b+1)
  (2:ℝ)^(m b) < H → ∃ e : Equation p (2^(b+1)),
    weight e ≤ 4*H/l^2000030000 + 3*Real.log l

private theorem coefficient {b i t : ℕ} (he : 10*i ≤ b*t) :
    (960*(2:ℝ)^b)^i ≤ ((2:ℝ)^b)^(i+t) := by
  have h : (960:ℝ)^i ≤ ((2:ℝ)^b)^t := by
    rw [← pow_mul]
    calc
      _ ≤ ((2:ℝ)^10)^i := pow_le_pow_left₀ (by norm_num) (by norm_num) i
      _ ≤ _ := by rw [← pow_mul]; exact pow_le_pow_right₀ (by norm_num) he
  rw [mul_pow, pow_add, mul_comm]
  exact mul_le_mul_of_nonneg_left h (by positivity)

private theorem scale {l h C : ℝ} {i : ℕ} (hl : 2 ≤ l) (hh : 0 ≤ h)
    (hc : C ≤ l^i) :
    C*(1+l^16*(1+h)) ≤ l^(i+17)*(1+h) := by
  have h₁ : 1 ≤ l^16*(1+h) := one_le_mul_of_one_le_of_one_le
      (one_le_pow₀ (by linarith)) (by linarith)
  have h₂ : 1+l^16*(1+h) ≤ l^17*(1+h) := by
    rw [show 17 = 16+1 by decide, pow_succ l 16, mul_comm (l^16) l, mul_assoc l]
    linarith only [h₁, mul_le_mul_of_nonneg_right hl (show 0 ≤ l^16*(1+h) by linarith)]
  rw [pow_add, mul_assoc]
  exact mul_le_mul hc h₂ (by positivity) (by positivity)

theorem cutoff {b : ℕ} (hb : 880000 ≤ b)
    (arith : newInput b) (plane : Plane (b+1)) :
    (∀ p : PrimitiveBox, p.D < (tower 3 (seed b) : ℤ)) ∧
    (BoundedWitness (tower 3 (seed b)) ↔ ExistsPerfect) := by
  have bound (p : PrimitiveBox) : p.D < (tower 3 (seed b) : ℤ) := by
    by_contra! hd
    have hh := trigger hd
    obtain ⟨e,hs⟩ := arith p hh
    have hw : 0 ≤ weight e := Real.log_nonneg (le_max_left _ _)
    have hl : (100:ℝ) ≤ 2^(b+1) := by
      exact (show (100:ℝ) ≤ 2^7 by norm_num).trans
        (pow_le_pow_right₀ (by norm_num) (by omega))
    have h₁ := coefficient (b:=b+1) (i:=2000000000) (t:=24000) (by omega)
    have h₂ := coefficient (b:=b+1) (i:=40000000000000000) (t:=20000000000000000) (by omega)
    have he := (plane p e).trans (mul_le_mul_of_nonneg_left
      (add_le_add (scale (by linarith only [hl] : (2:ℝ)≤2^(b+1)) hw h₁) h₂) (by norm_num))
    have hy := hs.trans (add_le_add le_rfl
      (mul_le_mul_of_nonneg_left (Real.log_le_self (by positivity)) (by norm_num)))
    have hn := absorb (p:=2000024017) (q:=60000000000000000) (n:=2000030000) (g:=10^17) hl
      ((by positivity : (0:ℝ) < 2^(m b)).le.trans hh.le)
      (by decide) (by decide) (by decide) hy he
    exact hh.not_ge (hn.trans (dominant' b))
  exact ⟨bound, finite_search_of_primitive_body_bound _
    (fun x y z a b c d h hp => (bound ⟨x,y,z,a,b,c,d,h,hp⟩).le)⟩


def claim (b N : ℕ) : Prop :=
  newInput b → Plane (b+1) →
    (∀ p : PrimitiveBox, p.D < (tower 3 N : ℤ)) ∧
    (BoundedWitness (tower 3 N) ↔ ExistsPerfect)

theorem endpoints : claim 880000 1760128 ∧ claim 2680000 5360128 := by
  constructor
  · exact cutoff (b:=880000) (by decide)
  · exact cutoff (b:=2680000) (by decide)

#print axioms column_sum
#print axioms energy_minor
#print axioms tariff
#print axioms residues
#print axioms residue_bound
#print axioms costs
#print axioms triple
#print axioms margin
#print axioms cutoff
#print axioms endpoints
end Cuboid.Energy
