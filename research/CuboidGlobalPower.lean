import CuboidPrime
import CuboidPrimeLayers

/-!
Finite length argument on a residual submodule, the comparison of
powers, and the numerical endpoints of cuboid_global_power.md.
The geometric length upper bound and translation map are external.
-/
namespace Cuboid.GlobalPower
open Cuboid.Explicit Cuboid.WittBound Cuboid.PrimeStep

section
variable {R Q T : Type} [CommRing R] [AddCommGroup Q] [Module R Q]
  [AddCommGroup T] [Module R T]

/-- Only the image of the starting power needs finite length. -/
theorem residual (u : Module.End R Q) (ψ : Q →ₗ[R] T)
    (hs : Function.Surjective ψ) (hu : ∀ x, ψ (u x) = 0)
    (a m : ℕ) (h : ∀ j, a ≤ j → j < a+m → LinearMap.ker (u^j) ≤ ψ.ker) :
    Module.length R (LinearMap.range (u^(a+m))) + (m:ENat)*Module.length R T ≤
      Module.length R (LinearMap.range (u^a)) := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [← Nat.add_assoc, pow_succ, Nat.cast_succ, add_mul, one_mul,
      add_comm ((m:ENat)*_), ← add_assoc]
    exact (add_le_add_left (PrimeLayers.layer u (u^(a+m)) ψ hs
      (h (a+m) (by omega) (by omega)) hu) _).trans
      (ih (fun j l r => h j l (by omega)))

/-- The assumed strict inequality is for the residual length. No
assumption is made on the length of Q at this possibly embedded point. -/
theorem embedded {B : Type} [CommRing B] (b : B)
    (u : Module.End R Q) (ψ : Q →ₗ[R] T)
    (hs : Function.Surjective ψ) (hu : ∀ x, ψ (u x) = 0)
    (coeff : ∀ x, ψ x ≠ 0 → ∃ y : B, IsUnit y ∧
      ∀ j : ℕ, (u^j) x = 0 → b^j*y = 0)
    (a m : ℕ) (h : Module.length R (LinearMap.range (u^a)) <
      ((m+1:ℕ):ENat)*Module.length R T) : b^(a+m) = 0 := by
  by_contra hn
  have hk (j : ℕ) (_ : a ≤ j) (hj : j < a+(m+1)) : LinearMap.ker (u^j) ≤ ψ.ker := by
    intro x hx
    rw [LinearMap.mem_ker]
    by_contra hx'
    obtain ⟨y,hy,hy'⟩ := coeff x hx'
    have hz : b^j = 0 := hy.mul_left_inj.mp (by
      rw [zero_mul]
      exact hy' j hx)
    apply hn
    rw [← Nat.add_sub_of_le (show j ≤ a+m by omega), pow_add, hz, zero_mul]
  exact h.not_ge (le_trans le_add_self (residual u ψ hs hu a (m+1) hk))

end

/-- The product has enough factors with increment weight < P. -/
theorem good_factors {s h P t : ℕ} (ht : t*P < h*P) :
    (s+1)*h-t ≥ s*h+1 := by
  have := Nat.lt_of_mul_lt_mul_right ht
  rw [Nat.add_mul,one_mul]
  omega

theorem reduction_gap {N C h : ℕ} (hh : C < h) :
    C + (N+1)*(h-1)+1 ≤ (N+2)*h := by
  have e := Nat.mul_le_mul_left (N+1) (Nat.sub_le h 1)
  nlinarith only [e,hh]

private theorem expansion (x y h c : ℕ) (hh : 1 ≤ h) :
    h*(x*h+y)^c + h^c*x^c ≤ h*(x*h)^c + h^c*(x+y)^c := by
  induction c with
  | zero => simp
  | succ c ih =>
    have hn := Nat.pow_le_pow_left (show x*h+y ≤ h*(x+y) by nlinarith) c
    rw [mul_pow] at hn
    simp only [pow_succ]
    linarith only [Nat.mul_le_mul_right (x*h) ih, Nat.mul_le_mul_right (h*y) hn]

/-- No explicit regularity intercept is needed. h can be an arbitrary
large Frobenius power after p is fixed. -/
theorem strict_compare {s u P h y c : ℕ} (hp : 0 < P)
    (hh : (s*u*P+y)^c < h) :
    (s*u*P*h+y)^c < ((s*u)^c+1)*(P*h)^c := by
  have hh0 : 0 < h := Nat.zero_lt_of_lt hh
  have hp1 : 1 ≤ P^c := Nat.one_le_pow _ P hp
  have hp2 : (s*u*P+y)^c < h*P^c := hh.trans_le (Nat.le_mul_of_pos_right _ hp1)
  have aux := Nat.mul_lt_mul_of_pos_left hp2 (Nat.pow_pos (n:=c) hh0)
  have e := expansion (s*u*P) y h c hh0
  apply Nat.lt_of_mul_lt_mul_left (a:=h)
  simp only [mul_pow] at e ⊢
  linarith only [aux,e,Nat.zero_le (h^c*(s^c*u^c*P^c))]

theorem compare_lengths {s u P h y c w D T : ℕ} (hp : 0 < P)
    (hh : (s*u*P+y)^c < h)
    (hi : w*D ≤ (s*u*P*h+y)^c) (ht : (P*h)^c ≤ w*T) :
    D < ((s*u)^c+1)*T := by
  have e := (hi.trans_lt (strict_compare hp hh)).trans_le
    (Nat.mul_le_mul_left ((s*u)^c+1) ht)
  rw [mul_left_comm _ w T] at e
  exact Nat.lt_of_mul_lt_mul_left e

def rise (s u : ℕ) : ℕ → ℕ
  | 0 => 0
  | c+1 => s*rise s u c + (s*u)^(c+1)

def count (u : ℕ) : ℕ → ℕ
  | 0 => 0
  | c+1 => (c+1)*u*(1+count u c)

def deg (n u : ℕ) : ℕ :=
  (1+count u (2*n)+count u (2*n-1))*rise (3*n+3) u (3*n)

theorem iterate (P : ℕ → ℕ → Prop) (s u : ℕ) (h0 : P 0 0)
    (hs : ∀ c a, P c a → P (c+1) (s*a+(s*u)^(c+1))) (c : ℕ) :
    P c (rise s u c) := by
  induction c with
  | zero => exact h0
  | succ c ih => exact hs c _ ih

set_option exponentiation.threshold 4000 in
set_option maxRecDepth 8000 in
set_option maxHeartbeats 800000 in
theorem degrees :
    deg 12 447968000000000000 < 2^3788 ∧
    deg 11 6999950000 < 2^2040 ∧
    deg 12 83995000 < 2^1849 ∧
    deg 11 62995700 < 2^1666 := by decide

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

theorem cutoff {b : ℕ} (hb : 1600 ≤ b)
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
    have h₁ := coefficient (b:=b+1) (i:=2000000000) (t:=15000000) (by omega)
    have h₂ := coefficient (b:=b+1) (i:=40000000000000000) (t:=20000000000000000) (by omega)
    have he := (plane p e).trans (mul_le_mul_of_nonneg_left
      (add_le_add (scale (by linarith only [hl] : (2:ℝ)≤2^(b+1)) hw h₁) h₂) (by norm_num))
    have hy := hs.trans (add_le_add le_rfl
      (mul_le_mul_of_nonneg_left (Real.log_le_self (by positivity)) (by norm_num)))
    have hn := absorb (p:=2015000017) (q:=60000000000000000) (n:=2100000000) (g:=10^17) hl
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
    claim 3788 7704 ∧ claim 2040 4208 ∧ claim 1849 3826 ∧ claim 1666 3460 := by
  exact ⟨cutoff (b:=3788) (by decide), cutoff (b:=2040) (by decide),
    cutoff (b:=1849) (by decide), cutoff (b:=1666) (by decide)⟩

#print axioms residual
#print axioms embedded
#print axioms good_factors
#print axioms reduction_gap
#print axioms strict_compare
#print axioms compare_lengths
#print axioms iterate
#print axioms degrees
#print axioms contacts
#print axioms cutoff
#print axioms endpoints
end Cuboid.GlobalPower
