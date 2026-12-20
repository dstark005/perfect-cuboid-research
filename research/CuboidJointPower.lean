import CuboidGlobalPower

/-!
Joint residual counts with a separate untranslatable homogenizing
variable. The slice, upper length and geometry are external inputs.
-/
namespace Cuboid.JointPower
open Cuboid.Explicit Cuboid.WittBound Cuboid.PrimeStep

section
variable {R Q T : Type} [CommRing R] [AddCommGroup Q] [Module R Q]
  [AddCommGroup T] [Module R T]

/-- v can be any starting multiplier. It need not be a power of u. -/
theorem chain (v u : Module.End R Q) (ψ : Q →ₗ[R] T)
    (hs : Function.Surjective ψ) (hu : ∀ x, ψ (u x) = 0)
    (m : ℕ) (h : ∀ j < m, LinearMap.ker (v*u^j) ≤ ψ.ker) :
    Module.length R (LinearMap.range (v*u^m)) + (m:ENat)*Module.length R T ≤
      Module.length R (LinearMap.range v) := by
  induction m with
  | zero => rw [pow_zero,mul_one,Nat.cast_zero,zero_mul,add_zero]
  | succ m ih =>
    rw [pow_succ, ← mul_assoc, Nat.cast_succ, add_mul, one_mul,
      add_comm ((m:ENat)*_), ← add_assoc]
    exact (add_le_add_left (PrimeLayers.layer u (v*u^m) ψ hs
      (h m (Nat.lt_succ_self m)) hu) _).trans
      (ih (fun j hj => h j (Nat.lt_succ_of_lt hj)))

theorem charge {B : Type} [CommRing B] (a b : B)
    (v u : Module.End R Q) (ψ : Q →ₗ[R] T)
    (hs : Function.Surjective ψ) (hu : ∀ x, ψ (u x) = 0)
    (coeff : ∀ x, ψ x ≠ 0 → ∃ y : B, IsUnit y ∧
      ∀ j : ℕ, (v*u^j) x = 0 → a*b^j*y = 0)
    (m : ℕ) (ha : ∀ j < m, a*b^j ≠ 0) :
    (m:ENat)*Module.length R T ≤ Module.length R (LinearMap.range v) := by
  apply le_trans le_add_self (chain v u ψ hs hu m ?_)
  intro j hj x hx
  rw [LinearMap.mem_ker]
  by_contra hx'
  obtain ⟨y,hy,hy'⟩ := coeff x hx'
  exact ha j hj (hy.mul_left_inj.mp (by rw [zero_mul]; exact hy' j hx))
end

/-- On the affine chart, all residual primes in a common slice share
one upper length bound. -/
theorem joint {ι : Type} (S : Finset ι) (m D T : ι → ℕ)
    {s u P h y c w : ℕ} (hp : 0 < P) (hh : (s*u*P+y)^c < h)
    (hi : w*(∑ i ∈ S, D i) ≤ (s*u*P*h+y)^c)
    (hc : ∀ i ∈ S, m i*T i ≤ D i) (ht : ∀ i ∈ S, (P*h)^c ≤ w*T i) :
    ∑ i ∈ S, m i ≤ (s*u)^c := by
  have aux : (∑ i ∈ S, m i)*(P*h)^c ≤ w*(∑ i ∈ S, D i) := by
    rw [Finset.sum_mul,Finset.mul_sum]
    apply Finset.sum_le_sum
    intro i hi'
    exact (Nat.mul_le_mul_left (m i) (ht i hi')).trans (by
      rw [mul_left_comm]
      exact Nat.mul_le_mul_left w (hc i hi'))
  exact Nat.le_of_lt_succ (Nat.lt_of_mul_lt_mul_right
    ((aux.trans hi).trans_lt (GlobalPower.strict_compare hp hh)))

/-- The missing coordinate at infinity is paid for by P*h
successive ordinary powers for every one unit of degree. -/
theorem infinity {s u P h y c w D T : ℕ} (hp : 0 < P)
    (hh : (s*u*P+y)^(c+1) < h)
    (hi : w*D ≤ (s*u*P*h+y)^(c+1))
    (ht : (P*h)^c ≤ w*T) :
    D < (P*h*((s*u)^(c+1)+1))*T := by
  have t : (P*h)^(c+1) ≤ w*(P*h*T) := by
    rw [pow_succ',mul_left_comm w]
    exact Nat.mul_le_mul_left _ ht
  have e := GlobalPower.compare_lengths hp hh hi t
  rw [← mul_assoc,mul_comm _ (P*h)] at e
  exact e

def groups (n c : ℕ) := if c ≤ 2*n then 2^(2*n) else 0

def cost (n u c : ℕ) : ℕ := (1+2*groups n c)*((2*n+4)*u)^c+1

def rise (n u : ℕ) : ℕ → ℕ
  | 0 => 0
  | c+1 => (2*n+4)*rise n u c + cost n u (c+1)

def deg (n u : ℕ) : ℕ := n*rise n u (2*n+1)+u

theorem iterate (P : ℕ → ℕ → Prop) (n u : ℕ) (h0 : P 0 0)
    (hs : ∀ c a, P c a → P (c+1) ((2*n+4)*a+cost n u (c+1))) (c : ℕ) :
    P c (rise n u c) := by
  induction c with
  | zero => exact h0
  | succ c ih => exact hs c _ ih

theorem clear (n u E P i : ℕ) (hi : i ≤ E*P) (hn : 1 ≤ n) :
    i ≤ (n*E+u)*P ∧ n*(E*P)+u*P=(n*E+u)*P := by
  constructor
  · exact hi.trans (Nat.mul_le_mul_right _ ((Nat.le_mul_of_pos_left E hn).trans
      (Nat.le_add_right _ _)))
  · ring

set_option exponentiation.threshold 4000 in
set_option maxRecDepth 8000 in
set_option maxHeartbeats 800000 in
theorem degrees :
    deg 12 447968000000000000 < 2^1590 ∧
    deg 11 6999950000 < 2^864 ∧
    deg 12 83995000 < 2^783 ∧
    deg 11 62995700 < 2^708 := by decide

theorem contacts :
    (12+2)*(8*12+1) < 10^12 ∧ (11+2)*(8*11+1) < 1562 ∧
    (12+2)*(8*12+1) < 1360 ∧ (11+2)*(8*11+1) < 1160 ∧
    2*5000*99 > (7*1360+1)*100 ∧ 2*4300*99 > (7*1160+1)*100 := by decide

def newInput (b : ℕ) : Prop := ∀ p : PrimitiveBox,
  let H := Real.log (p.D : ℝ)
  let l := (2:ℝ)^(b+1)
  (2:ℝ)^(m b) < H → ∃ e : Equation p (2^(b+1)),
    weight e ≤ 4*H/l^2100000000 + 3*Real.log l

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

theorem cutoff {b : ℕ} (hb : 700 ≤ b)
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
    have h₁ := coefficient (b:=b+1) (i:=2000000000) (t:=30000000) (by omega)
    have h₂ := coefficient (b:=b+1) (i:=40000000000000000) (t:=20000000000000000) (by omega)
    have he := (plane p e).trans (mul_le_mul_of_nonneg_left
      (add_le_add (scale (by linarith only [hl] : (2:ℝ)≤2^(b+1)) hw h₁) h₂) (by norm_num))
    have hy := hs.trans (add_le_add le_rfl
      (mul_le_mul_of_nonneg_left (Real.log_le_self (by positivity)) (by norm_num)))
    have hn := absorb (p:=2030000017) (q:=60000000000000000) (n:=2100000000) (g:=10^17) hl
      ((by positivity : (0:ℝ) < 2^(m b)).le.trans hh.le)
      (by decide) (by decide) (by decide) hy he
    exact hh.not_ge (hn.trans (dominant' b))
  exact ⟨bound, finite_search_of_primitive_body_bound _
    (fun x y z a b c d h hp => (bound ⟨x,y,z,a,b,c,d,h,hp⟩).le)⟩


def claim (b N : ℕ) : Prop :=
  newInput b → Plane (b+1) →
    (∀ p : PrimitiveBox, p.D < (tower 3 N : ℤ)) ∧
    (BoundedWitness (tower 3 N) ↔ ExistsPerfect)

theorem endpoints :
    claim 1590 3308 ∧ claim 864 1856 ∧ claim 783 1694 ∧ claim 708 1544 := by
  exact ⟨cutoff (b:=1590) (by decide), cutoff (b:=864) (by decide),
    cutoff (b:=783) (by decide), cutoff (b:=708) (by decide)⟩

#print axioms chain
#print axioms charge
#print axioms joint
#print axioms infinity
#print axioms iterate
#print axioms clear
#print axioms degrees
#print axioms contacts
#print axioms cutoff
#print axioms endpoints
end Cuboid.JointPower
