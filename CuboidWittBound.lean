import CuboidExplicitCutoff
import Mathlib.RingTheory.MvPolynomial.Homogeneous

/-!
Numerical part of a conditional height argument using Asiryan v2.
The geometric, differential and obstruction inputs are hypotheses.
See research/cuboid_witt_bound.md. No large tower is evaluated.
-/
namespace Cuboid.WittBound
open Cuboid.Explicit

def step (u : ℕ) := u * ((u+1)*(u+2)/2)

theorem degree_step {u : ℕ} (hu : 4 ≤ u) :
    4 ≤ step u ∧ step u ≤ u^3 := by
  have h : 1 ≤ (u+1)*(u+2)/2 := by
    have : 2 ≤ (u+1)*(u+2) := by nlinarith
    omega
  have g : (u+1)*(u+2)/2 ≤ u^2 := by
    have : (u+1)*(u+2) ≤ 2*u^2 := by nlinarith
    omega
  exact ⟨hu.trans (Nat.le_mul_of_pos_right _ h),
    (Nat.mul_le_mul_left u g).trans_eq (by ring)⟩

theorem degree_iterate {a : ℕ} (ha : 4 ≤ a) (ha' : a ≤ 2^59) (i : ℕ) :
    4 ≤ step^[i] a ∧ step^[i] a ≤ 2^(59*3^i) := by
  induction i with
  | zero => simpa using And.intro ha ha'
  | succ i ih =>
    rw [Function.iterate_succ_apply', pow_succ 3, ← Nat.mul_assoc, pow_mul]
    have h := degree_step ih.1
    exact ⟨h.1, h.2.trans (Nat.pow_le_pow_left ih.2 3)⟩

private theorem restore {a u d b : ℕ} (h : u ≤ 2^d) (ha : a ≤ 2^d)
    (hd : 6 ≤ d) (hb : d+10 ≤ b) :
    max (12*(12*(u+2))+a) (12*(12*(u+2))+36) < 2^b := by
  have h₁ := Nat.pow_le_pow_right (n:=2) (by decide) hd
  have h₂ := Nat.pow_le_pow_right (n:=2) (by decide) hb
  rw [pow_add] at h₂
  omega

theorem elimination {a b : ℕ} (ha : 4 ≤ a) (ha' : a ≤ 2^59) (hb : 10500000 ≤ b) :
    let u := step^[11] a
    max (12*(12*(u+2))+a) (12*(12*(u+2))+36) < 2^b := by
  exact restore (degree_iterate ha ha' 11).2
    (ha'.trans (Nat.pow_le_pow_right (by decide) (by decide))) (by decide)
    ((show 59*3^11+10 ≤ 10500000 by decide).trans hb)

/-- The coefficient term is absorbed before exponentiating. -/
private theorem absorb_core {l A C G F H h : ℝ}
    (hl : 100 ≤ l) (hA : 0 ≤ A) (hC : 0 ≤ C) (hH : 0 ≤ H)
    (hF : 0 < F) (hAF : l*A ≤ F) (hAC : l*A ≤ C) (hCG : l*C ≤ G)
    (hs : h ≤ 4*H/F + 3*l) (hp : H ≤ 3*(A*(1+h)+C)) :
    H ≤ 2*G := by
  have h₁ : 100*A ≤ F := le_trans (mul_le_mul_of_nonneg_right hl hA) hAF
  have h₂ : A*(4*H/F) ≤ H/25 := by
    rw [← mul_div_assoc, div_le_div_iff₀ hF (by norm_num)]
    linarith only [mul_le_mul_of_nonneg_right h₁ hH]
  have h₃ := mul_le_mul_of_nonneg_right hs hA
  have h₄ := mul_le_mul_of_nonneg_right hl hC
  have h₅ := mul_le_mul_of_nonneg_right hl hA
  linarith

theorem absorb {l H h : ℝ} {p q n g : ℕ}
    (hl : 100 ≤ l) (hH : 0 ≤ H) (hn : p+1 ≤ n) (hq : p+1 ≤ q) (hg : q+1 ≤ g)
    (hs : h ≤ 4*H/l^n + 3*l) (hp : H ≤ 3*(l^p*(1+h)+l^q)) :
    H ≤ 2*l^g := by
  have lo : 1 ≤ l := by linarith
  have hpow {i j : ℕ} (e : i+1 ≤ j) : l*l^i ≤ l^j := by
    rw [mul_comm, ← pow_succ]
    exact pow_le_pow_right₀ lo e
  exact absorb_core hl (by positivity) (by positivity) hH (by positivity)
    (hpow hn) (hpow hq) (hpow hg) hs hp

/-- B = 2^j, K = 2^(2^u), X = K^20 B. -/
def size (j u : ℕ) := (2^(2^u))^20 * 2^j

theorem size_cube (j u : ℕ) :
    size j u ^ 3 = 2^(60*2^u+3*j) := by
  unfold size
  rw [← pow_mul, ← pow_add, ← pow_mul]
  congr 1
  ring

theorem obstruction_margin {j u N : ℕ} (hj : j ≤ u) (hu : u+9 ≤ N) :
    size j u ^ 3 + 2 ≤ tower 2 N := by
  have he : 60*2^u+3*j+2 ≤ 2^N := by
    have e := Nat.pow_le_pow_right (n:=2) (by decide) hu
    rw [pow_add] at e
    have f := Nat.lt_two_pow_self (n := u)
    omega
  rw [size_cube]
  have e := Nat.pow_le_pow_right (n:=2) (by decide) he
  rw [pow_add] at e
  have f : 0 < 2^(60*2^u+3*j) := by positivity
  change _ ≤ 2^(2^N)
  omega

theorem height_trigger {D : ℤ} {m N : ℕ} (hd : (tower 4 N : ℤ) ≤ D)
    (hm : m+2 ≤ tower 2 N) : (2:ℝ)^m < Real.log D := by
  have h₂ : (1:ℝ)/2 ≤ Real.log 2 := by
    have hh := Real.log_le_sub_one_of_pos (show (0:ℝ) < (2:ℝ)⁻¹ by norm_num)
    rw [Real.log_inv] at hh
    linarith
  have hD : (2:ℝ)^(tower 3 N) ≤ D := by
    change ((2^(tower 3 N) : ℕ) : ℤ) ≤ D at hd
    exact_mod_cast hd
  have hl := Real.log_le_log (by positivity) hD
  rw [Real.log_pow] at hl
  have h₃ : (2:ℝ)^(m+2) ≤ (tower 3 N : ℝ) := by
    change _ ≤ ((2^(tower 2 N) : ℕ) : ℝ)
    rw [Nat.cast_pow, Nat.cast_ofNat]
    exact pow_le_pow_right₀ (by norm_num) hm
  rw [pow_add] at h₃
  have h₄ := mul_le_mul h₃ h₂ (by norm_num) (by positivity)
  linarith only [hl, h₄, (show (0:ℝ) < 2^m by positivity)]

theorem dominant {b j u : ℕ} (hu : b+60 ≤ u) :
    2*((2:ℝ)^b)^(10^17) ≤ 2^(size j u ^ 3) := by
  have he := Nat.pow_le_pow_right (n:=2) (by decide) hu
  rw [pow_add] at he
  have ht := Nat.lt_two_pow_self (n:=b)
  have hm : b*10^17+1 ≤ size j u ^ 3 := by
    rw [size_cube]
    change b*100000000000000000+1 ≤ _
    apply Nat.succ_le_of_lt
    apply lt_of_le_of_lt _ (Nat.lt_two_pow_self (n:=60*2^u+3*j))
    calc
      b * 100000000000000000 ≤ 2^b * 2^60 := Nat.mul_le_mul ht.le (by decide)
      _ ≤ 2^u := he
      _ ≤ 60*2^u+3*j := Nat.le_add_right_of_le (Nat.le_mul_of_pos_left _ (by decide))
  rw [← pow_mul, mul_comm, ← pow_succ]
  exact pow_le_pow_right₀ (by norm_num) hm

/-- The input is the common consequence of the arithmetic transfer and
the plane projection for one and the same auxiliary equation. -/
def Transfer (b j u : ℕ) : Prop := ∀ p : PrimitiveBox,
  let H := Real.log (p.D : ℝ)
  let l := (2:ℝ)^b
  (2:ℝ)^(size j u ^ 3) < H → ∃ h : ℝ,
    h ≤ 4*H/l^2000003000 + 3*l ∧
    H ≤ 3*(l^2000002017*(1+h)+l^60000000000000000)

theorem conditional_cutoff {b j u N : ℕ} (hb : 10500000 ≤ b) (hj : j ≤ u)
    (hu : b+60 ≤ u) (hN : u+9 ≤ N) (tr : Transfer b j u) :
    (∀ p : PrimitiveBox, p.D < (tower 4 N : ℤ)) ∧
    (BoundedWitness (tower 4 N) ↔ ExistsPerfect) := by
  have bound (p : PrimitiveBox) : p.D < (tower 4 N : ℤ) := by
    by_contra! hd
    have hh := height_trigger hd (obstruction_margin hj hN)
    obtain ⟨h,hs,hp⟩ := tr p hh
    have hl : (100:ℝ) ≤ 2^b := by
      exact (show (100:ℝ) ≤ 2^7 by norm_num).trans
        (pow_le_pow_right₀ (by norm_num) (by omega))
    have hn := absorb (g:=10^17) hl ((by positivity : (0:ℝ) < 2^(size j u ^ 3)).le.trans hh.le)
      (by decide) (by decide) (by decide) hs hp
    exact hh.not_ge (hn.trans (dominant hu))
  exact ⟨bound, finite_search_of_primitive_body_bound _
    (fun x y z a b c d h hp => (bound ⟨x,y,z,a,b,c,d,h,hp⟩).le)⟩

def bits := 10500000
def rb := bits * (2000003000 + 300)
def jb := rb * 364 * 1001
def safeSeed := 31000000000000000000000
def auditSeed := 400000000000000000

theorem standard (tr : Transfer bits jb (4*jb+1)) :
    (∀ p : PrimitiveBox, p.D < (tower 4 safeSeed : ℤ)) ∧
    (BoundedWitness (tower 4 safeSeed) ↔ ExistsPerfect) :=
  conditional_cutoff (by decide) (by decide) (by decide) (by decide) tr

theorem adapted (tr : Transfer bits (16*rb) (18*rb)) :
    (∀ p : PrimitiveBox, p.D < (tower 4 auditSeed : ℤ)) ∧
    (BoundedWitness (tower 4 auditSeed) ↔ ExistsPerfect) :=
  conditional_cutoff (by decide) (by decide) (by decide) (by decide) tr

private theorem grow {a b : ℕ} (h : a+8 ≤ b) (i : ℕ) :
    tower i a + 8 ≤ tower i b := by
  induction i with
  | zero => exact h
  | succ i ih =>
    have h₁ := Nat.pow_le_pow_right (n:=2) (by decide) ih
    rw [pow_add] at h₁
    have h₂ : 0 < 2^tower i a := by positivity
    rw [tower, tower]
    omega

/-- Even counting three projections for each ordered triple, at a
different, larger reference ceiling. Not an interval exponent. -/
theorem compare_search {a b : ℕ} (h : a+8 ≤ b) :
    (3*(tower 4 a)^3)^29 < tower 4 b := by
  have he : 48+87*tower 3 a < tower 3 b := by
    have e := Nat.pow_le_pow_right (n:=2) (by decide) (grow h 2)
    rw [pow_add] at e
    have f : 0 < 2^tower 2 a := by positivity
    change 48+87*2^tower 2 a < 2^tower 2 b
    omega
  rw [show 4 = 3+1 from rfl, tower, tower, mul_pow, ← pow_mul, ← pow_mul]
  calc
    _ ≤ 2^48 * 2^(tower 3 a * (3*29)) := by
      exact Nat.mul_le_mul_right _ (by decide)
    _ < _ := by
      rw [← pow_add]
      apply Nat.pow_lt_pow_right (by decide)
      convert he using 1
      ring

theorem published_comparison :
    (3*(tower 4 safeSeed)^3)^29 < tower 4 (2^80) :=
  compare_search (by decide)

/-- An equation in the three squared edges. The norm is unchanged by
substitution because doubling the exponent vector is injective. -/
structure Equation (p : PrimitiveBox) (l : ℕ) where
  f : MvPolynomial (Fin 3) ℤ
  ne : f ≠ 0
  deg : ℕ
  bound : deg ≤ l
  hom : f.IsHomogeneous deg
  zero : MvPolynomial.eval ![p.x^2,p.y^2,p.z^2] f = 0

noncomputable def weight {p : PrimitiveBox} {l : ℕ} (e : Equation p l) :=
  Real.log (max 1 (∑ i ∈ e.f.support, |((e.f.coeff i : ℤ) : ℝ)|))

/-- The separation, elimination, classification and plane height input. -/
def Plane (b : ℕ) : Prop := ∀ (p : PrimitiveBox) (e : Equation p (2^b)),
  let l := (2:ℝ)^b
  Real.log (p.D : ℝ) ≤
    3*((960*l)^2000000000*(1+l^16*(1+weight e))+(960*l)^40000000000000000)

/-- The Witt construction, arithmetic obstruction and passage from the
coefficient supremum to the sum norm. -/
def SmallEquation (b j u : ℕ) : Prop := ∀ p : PrimitiveBox,
  let H := Real.log (p.D : ℝ)
  let l := (2:ℝ)^b
  (2:ℝ)^(size j u ^ 3) < H → ∃ e : Equation p (2^b),
    weight e ≤ 4*H/l^2000003000 + 3*Real.log l

private theorem coefficient {b i t : ℕ} (he : 10*i ≤ b*t) :
    (960*(2:ℝ)^b)^i ≤ ((2:ℝ)^b)^(i+t) := by
  have h : (960:ℝ)^i ≤ ((2:ℝ)^b)^t := by
    rw [← pow_mul]
    calc
      _ ≤ ((2:ℝ)^10)^i := pow_le_pow_left₀ (by norm_num) (by norm_num) i
      _ ≤ _ := by rw [← pow_mul]; exact pow_le_pow_right₀ (by norm_num) he
  rw [mul_pow, pow_add, mul_comm]
  exact mul_le_mul_of_nonneg_left h (by positivity)

private theorem scale_first {l h C : ℝ} {i : ℕ} (hl : 2 ≤ l) (hh : 0 ≤ h)
    (hc : C ≤ l^i) :
    C*(1+l^16*(1+h)) ≤ l^(i+17)*(1+h) := by
  have h₁ : 1 ≤ l^16*(1+h) := one_le_mul_of_one_le_of_one_le
      (one_le_pow₀ (by linarith)) (by linarith)
  have h₂ : 1+l^16*(1+h) ≤ l^17*(1+h) := by
    rw [show 17 = 16+1 by decide, pow_succ l 16, mul_comm (l^16) l, mul_assoc l]
    linarith only [h₁, mul_le_mul_of_nonneg_right hl (show 0 ≤ l^16*(1+h) by linarith)]
  rw [pow_add, mul_assoc]
  exact mul_le_mul hc h₂ (by positivity) (by positivity)

theorem from_equations {b j u : ℕ} (hb : 10500000 ≤ b)
    (plane : Plane b) (arith : SmallEquation b j u) : Transfer b j u := by
  intro p H l hh
  obtain ⟨e,he⟩ := arith p hh
  have hw : 0 ≤ weight e := Real.log_nonneg (le_max_left _ _)
  have hl : 2 ≤ (2:ℝ)^b := (show (2:ℝ) ≤ 2^1 by norm_num).trans
    (pow_le_pow_right₀ (by norm_num) (by omega))
  have h₁ := coefficient (b:=b) (i:=2000000000) (t:=2000) (by omega)
  have h₂ := coefficient (b:=b) (i:=40000000000000000) (t:=20000000000000000) (by omega)
  refine ⟨weight e, he.trans (add_le_add le_rfl
    (mul_le_mul_of_nonneg_left (Real.log_le_self (by positivity)) (by norm_num))), ?_⟩
  exact (plane p e).trans (mul_le_mul_of_nonneg_left
    (add_le_add (scale_first hl hw h₁) h₂) (by norm_num))

theorem full_standard (hp : Plane bits) (ha : SmallEquation bits jb (4*jb+1)) :
    (∀ p : PrimitiveBox, p.D < (tower 4 safeSeed : ℤ)) ∧
    (BoundedWitness (tower 4 safeSeed) ↔ ExistsPerfect) :=
  standard (from_equations (by decide) hp ha)

theorem full_adapted (hp : Plane bits) (ha : SmallEquation bits (16*rb) (18*rb)) :
    (∀ p : PrimitiveBox, p.D < (tower 4 auditSeed : ℤ)) ∧
    (BoundedWitness (tower 4 auditSeed) ↔ ExistsPerfect) :=
  adapted (from_equations (by decide) hp ha)

#print axioms full_standard
#print axioms full_adapted
#print axioms elimination
#print axioms absorb
#print axioms obstruction_margin
#print axioms conditional_cutoff
#print axioms standard
#print axioms adapted
#print axioms published_comparison
end Cuboid.WittBound
