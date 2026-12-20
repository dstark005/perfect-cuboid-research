import CuboidWittBound
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse

/-!
One-prime argument. The abstract two steps use products of submodules,
not ideal closure. Arithmetic, geometric and projection inputs remain
external. See cuboid_prime.md for the proposed instantiation.
-/

namespace Cuboid.PrimeStep
open Cuboid.Explicit Cuboid.WittBound

section
variable {K R : Type} [Field K] [CommRing R] [Algebra K R] {F I : Type}

/-- Upper degree space A, upper height space W, substituted relation space E. -/
def stepSpace (A W E N : Submodule K R) (U : F → R) : Submodule K R :=
  N ⊔ (A ⊓ W ⊓ ⨅ f, (Submodule.span K {U f} ⊔ E ⊔ N) * A)

theorem first {A W E N : Submodule K R} {U : F → R} {x : R}
    (hx : x ∈ A) (hw : x ∈ W)
    (h : ∀ f, ∃ y ∈ A, ∃ z ∈ E * A, x = U f * y + z) :
    x ∈ stepSpace A W E N U := by
  refine Submodule.mem_sup_right ⟨⟨hx,hw⟩, (Submodule.mem_iInf _).2 fun f => ?_⟩
  obtain ⟨y, hy, z, hz, eq⟩ := h f
  rw [eq]
  have inc : E ≤ Submodule.span K {U f} ⊔ E ⊔ N :=
    le_trans le_sup_right le_sup_left
  exact Submodule.add_mem _ (Submodule.mul_mem_mul
    (Submodule.mem_sup_left (Submodule.mem_sup_left
      (Submodule.subset_span (Set.mem_singleton _)))) hy)
    ((show E*A ≤ (Submodule.span K {U f} ⊔ E ⊔ N)*A from mul_le_mul_left inc A) hz)

/-- No product of the previous null space by unbounded multipliers. -/
theorem second {A W E N : Submodule K R} {U : F → R} {x r t y : R}
    [Fintype I] (d m : I → R)
    (hx : x ∈ A) (hw : x ∈ W) (hr : r ∈ E) (h1 : (1:R) ∈ A)
    (hy : y ∈ A) (hu : ∀ f, U f = t ∨ U f = 1)
    (hd : ∀ i, d i ∈ N) (hm : ∀ i, m i ∈ A)
    (eq : x = (∑ i, d i * m i) + t * y + r) :
    x ∈ stepSpace A W E N U := by
  refine Submodule.mem_sup_right ⟨⟨hx,hw⟩, (Submodule.mem_iInf _).2 fun f => ?_⟩
  have ht : U f ∈ Submodule.span K {U f} ⊔ E ⊔ N :=
    Submodule.mem_sup_left (Submodule.mem_sup_left
      (Submodule.subset_span (Set.mem_singleton _)))
  rcases hu f with h|h
  · nth_rw 2 [h] at ht
    rw [eq]
    refine Submodule.add_mem _ (Submodule.add_mem _
      (Submodule.sum_mem _ fun i _ => Submodule.mul_mem_mul
        (Submodule.mem_sup_right (hd i)) (hm i)) (Submodule.mul_mem_mul ht hy)) ?_
    simpa using Submodule.mul_mem_mul (Submodule.mem_sup_left
      (S := Submodule.span K {U f} ⊔ E) (T := N) (Submodule.mem_sup_right hr)) h1
  · nth_rw 2 [h] at ht
    simpa using Submodule.mul_mem_mul ht hx

/-- Recover the row identity before taking the second step. -/
theorem expand [Fintype I] (a b v w r : I → R) (t u : R)
    (h : ∀ i, v i = u*b i + t*w i + r i) :
    (∑ i, a i*v i) = u*(∑ i, a i*b i) + t*(∑ i, a i*w i) + ∑ i, a i*r i := by
  simp only [h,mul_add, Finset.sum_add_distrib, Finset.mul_sum]
  congr 2 <;> apply Finset.sum_congr rfl <;> intros <;> ring

/-- The matrix is fixed over the integers before p is supplied. The
coefficient vector lives in an arbitrary extension of the prime field. -/
theorem detect [Fintype I] [DecidableEq I] {p : ℕ} [CharP K p]
    (H : Matrix I I ℤ) (hp : ¬ (p:ℤ) ∣ H.det) (b : I → K) (hb : b ≠ 0) :
    ∃ i, (∑ j, (H i j : K) * b j) ≠ 0 := by
  let G := (Int.castRingHom K).mapMatrix H
  have hg : IsUnit G := by
    rw [Matrix.isUnit_iff_isUnit_det, isUnit_iff_ne_zero]
    unfold G
    rw [← RingHom.map_det]
    exact fun h => hp ((CharP.intCast_eq_zero_iff K p H.det).mp h)
  by_contra! hx
  apply hb
  apply Matrix.mulVec_injective_of_isUnit hg
  rw [Matrix.mulVec_zero]
  exact funext hx

theorem incompatible [Fintype I] [DecidableEq I] {p : ℕ} [CharP K p]
    (H : Matrix I I ℤ) (hp : ¬ (p:ℤ) ∣ H.det) (b : I → K) (hb : b ≠ 0)
    (ev : R →ₐ[K] K) (N : Submodule K R) (v : I → I → R)
    (hvan : ∀ x ∈ N, ev x = 0)
    (hrow : ∀ i, (∑ j, b j • v i j) ∈ N)
    (he : ∀ i j, ev (v i j) = H i j) : False := by
  obtain ⟨i, hi⟩ := detect H hp b hb
  apply hi
  have h := hvan _ (hrow i)
  simpa only [map_sum, map_smul, he, smul_eq_mul, mul_comm] using h
/-- The same prime handles every derivative and every row. No assumption
that the elimination polynomial is defined over the prime field. -/
theorem joint [Fintype I] [DecidableEq I] {p : ℕ} [CharP K p]
    {T : Type} [Fintype T] (A W W' E : Submodule K R) (U U' : F → R)
    (ev : R →ₐ[K] K) (H : Matrix I I ℤ) (hp : ¬ (p:ℤ) ∣ H.det)
    (b : I → K) (hb : b ≠ 0) (v : I → I → R)
    (he : ∀ i j, ev (v i j) = H i j)
    (d : T → R) (hda : ∀ j, d j ∈ A) (hdw : ∀ j, d j ∈ W)
    (hdiv : ∀ j f, ∃ y ∈ A, ∃ z ∈ E * A, d j = U f * y + z)
    (h1 : (1:R) ∈ A) (t : R) (hu : ∀ f, U' f = t ∨ U' f = 1)
    (ha : ∀ i, (∑ j, b j • v i j) ∈ A)
    (hw : ∀ i, (∑ j, b j • v i j) ∈ W')
    (hident : ∀ i, ∃ (m : T → R) (y r : R), (∀ j, m j ∈ A) ∧ y ∈ A ∧ r ∈ E ∧
      (∑ j, b j • v i j) = (∑ j, d j * m j) + t*y + r)
    (hvan : ∀ x ∈ stepSpace A W' E (stepSpace A W E ⊥ U) U', ev x = 0) : False := by
  refine incompatible H hp b hb ev _ v hvan (fun i => ?_) he
  obtain ⟨m,y,r,hm,hy,hr,eq⟩ := hident i
  exact second d m (ha i) (hw i) hr h1 hy hu
    (fun j => first (hda j) (hdw j) (hdiv j)) hm eq

end

theorem slack {k h l χ J : ℝ} (hj : 0 < J) (hk : 0 < k)
    (hkχ : 100*l ≤ k*χ) (hc : χ ≤ 1) (hh : 0 < h)
    (he : J = 100*l*h) (d : ℝ) :
    (d-1)*h/J + 1/k ≤ d*h/J ∧ (8*l-χ)*h/J + 1/k ≤ 8*l*h/J := by
  have h1 : 1/k ≤ χ*h/J := by
    rw [div_le_div_iff₀ hk hj]
    linarith only [he,mul_le_mul_of_nonneg_right hkχ hh.le]
  have h2 := div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_right hc hh.le) hj.le
  constructor <;> rw [sub_mul,sub_div] <;> linarith only [h1,h2]

/-- Threshold for the external arithmetic argument, separated from plane height. -/
def m (b : ℕ) := 2^(2*b+124)
def seed (b : ℕ) := 2*b+128

theorem trigger {D : ℤ} {b : ℕ} (hd : (tower 3 (seed b) : ℤ) ≤ D) :
    (2:ℝ)^(m b) < Real.log D := by
  have h₂ : (1:ℝ)/2 ≤ Real.log 2 := by
    have hh := Real.log_le_sub_one_of_pos (show (0:ℝ) < (2:ℝ)⁻¹ by norm_num)
    rw [Real.log_inv] at hh
    linarith
  have hD : (2:ℝ)^(tower 2 (seed b)) ≤ D := by
    change ((2^(tower 2 (seed b)) : ℕ) : ℤ) ≤ D at hd
    exact_mod_cast hd
  have hl := Real.log_le_log (by positivity) hD
  rw [Real.log_pow] at hl
  have hd' : m b+2 ≤ 2^(seed b) := by
    rw [seed, show 2*b+128 = (2*b+124)+4 by omega, pow_add, m]
    have hn : 0 < 2^(2*b+124) := by positivity
    omega
  have h₃ : (2:ℝ)^(m b+2) ≤ (tower 2 (seed b) : ℝ) := by
    change _ ≤ ((2^(2^seed b) : ℕ) : ℝ)
    rw [Nat.cast_pow, Nat.cast_ofNat]
    exact pow_le_pow_right₀ (by norm_num) hd'
  rw [pow_add] at h₃
  have h₄ := mul_le_mul h₃ h₂ (by norm_num) (Nat.cast_nonneg (tower 2 (seed b)))
  have pos : (0:ℝ) < 2^(m b) := pow_pos (show (0:ℝ) < 2 by norm_num) (m b)
  linarith only [hl, h₄, pos]


/-- Power comparison at the lower end of the interval search. -/
theorem root_margin (b : ℕ) :
    (10000:ℕ)*2^(m b+1) < tower 2 (seed b) := by
  have e : m b + 1 + 14 ≤ 2^(seed b) := by
    rw [seed, show 2*b+128 = (2*b+124)+4 by omega, pow_add, m]
    have hn : 0 < 2^(2*b+124) := by positivity
    omega
  calc
    _ < 2^14*2^(m b+1) := Nat.mul_lt_mul_of_pos_right (by decide) (Nat.pow_pos (by decide))
    _ ≤ tower 2 (seed b) := by
      rw [mul_comm, ← pow_add]
      exact Nat.pow_le_pow_right (by decide) e

theorem dominant' (b : ℕ) :
    2*((2:ℝ)^(b+1))^(10^17) ≤ 2^(m b) := by
  rw [← pow_mul, mul_comm, ← pow_succ]
  apply pow_le_pow_right₀ (by norm_num)
  apply le_trans _ (show 2^(b+60) ≤ m b from Nat.pow_le_pow_right (by decide) (by omega))
  rw [pow_add]
  have h : b+1 ≤ 2^b := Nat.lt_two_pow_self
  change (b+1)*100000000000000000+1 ≤ _
  omega

def eqInput (b : ℕ) : Prop := ∀ p : PrimitiveBox,
  let H := Real.log (p.D : ℝ)
  let l := (2:ℝ)^(b+1)
  (2:ℝ)^(m b) < H → ∃ e : Equation p (2^(b+1)),
    weight e ≤ 4*H/l^2000020000 + 3*Real.log l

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

theorem cutoff {b : ℕ} (hb : 1950000 ≤ b)
    (arith : eqInput b) (plane : Plane (b+1)) :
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
    have h₁ := coefficient (b:=b+1) (i:=2000000000) (t:=19000) (by omega)
    have h₂ := coefficient (b:=b+1) (i:=40000000000000000) (t:=20000000000000000) (by omega)
    have he := (plane p e).trans (mul_le_mul_of_nonneg_left
      (add_le_add (scale (by linarith only [hl] : (2:ℝ)≤2^(b+1)) hw h₁) h₂) (by norm_num))
    have hy := hs.trans (add_le_add le_rfl
      (mul_le_mul_of_nonneg_left (Real.log_le_self (by positivity)) (by norm_num)))
    have hn := absorb (p:=2000019017) (q:=60000000000000000) (n:=2000020000) (g:=10^17) hl
      ((by positivity : (0:ℝ) < 2^(m b)).le.trans hh.le)
      (by decide) (by decide) (by decide) hy he
    exact hh.not_ge (hn.trans (dominant' b))
  exact ⟨bound, finite_search_of_primitive_body_bound _
    (fun x y z a b c d h hp => (bound ⟨x,y,z,a,b,c,d,h,hp⟩).le)⟩

theorem indices : seed 1950000 = 3900128 ∧ seed 10500000 = 21000128 := by decide

#print axioms first
#print axioms second
#print axioms expand
#print axioms detect
#print axioms incompatible
#print axioms joint
#print axioms slack
#print axioms root_margin
#print axioms trigger
#print axioms dominant'
#print axioms cutoff
#print axioms indices
end Cuboid.PrimeStep
