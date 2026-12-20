import CuboidEleven
import Mathlib.RingTheory.Ideal.Quotient.Basic

/-!
Local algebra and numerical implications of a proposed quadratic bound
for one irreducible obstruction at the last Witt elimination. See
research/cuboid_tangent.md for the hypotheses not proved here.
-/
namespace Cuboid.Tangent
open Cuboid.Explicit Cuboid.WittBound

/-- Cancellation of the order-j error by a differentiated identity.
The inputs give the Leibniz expansion, with h = g^(j-1). -/
theorem cancel_step {R : Type*} [CommRing R]
    (j c c' g g' h w w' : R) :
    j*g'*(c+g*h*w)-g*(c'+j*g'*h*w+g*h*w') =
      (j*g'*c-g*c')+g*(g*h)*(-w') := by ring

theorem unit_step {R : Type*} [CommRing R] [IsDomain R]
    {j b c d g : R} (hj : j≠0) (hb : b≠0) (hc : c≠0) (hg : g=0) :
    j*b*c-g*d ≠ 0 := by
  rw [hg, zero_mul, sub_zero]
  exact mul_ne_zero (mul_ne_zero hj hb) hc

/-- If the ideal contains c plus an error and contains the nth power
of the error times a scalar, it contains the same scalar times c^n. -/
theorem clear_error {R : Type*} [CommRing R] (I : Ideal R)
    {a c x : R} {n : ℕ} (hf : c+x ∈ I) (hx : a*x^n ∈ I) :
    a*c^n ∈ I := by
  have he : Ideal.Quotient.mk I c = -Ideal.Quotient.mk I x := by
    apply eq_neg_of_add_eq_zero_left
    rw [← map_add]
    exact Ideal.Quotient.eq_zero_iff_mem.mpr hf
  have hz := (Ideal.Quotient.eq_zero_iff_mem (I:=I)).mpr hx
  rw [map_mul,map_pow] at hz
  apply Ideal.Quotient.eq_zero_iff_mem.mp
  rw [map_mul,map_pow,he,neg_eq_neg_one_mul, mul_pow, mul_left_comm,hz,mul_zero]

theorem tangent_degree {d m h k : ℕ} (hl : d-m≤h) (hh : h+k≤d) :
    k≤m := by omega

/-- Multiplicity times each partial degree is bounded by u. -/
theorem resultant {u m a b k x y : ℕ}
    (hm : 1≤m) (hk : k≤m) (ha : a*m≤u) (hb : b*m≤u)
    (hx : x≤(k+1)*u) (hy : y≤(k+1)*u) :
    a*y+b*x≤4*u^2 := by
  have bound (c v : ℕ) (hc : c*m≤u) (hv : v≤(k+1)*u) : c*v ≤ 2*u^2 := by
    calc
      _ ≤ c*((m+m)*u) := Nat.mul_le_mul_left _ (hv.trans
        (Nat.mul_le_mul_right _ (by omega)))
      _ = 2*(c*m)*u := by ring
      _ ≤ 2*u*u := Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ hc)
      _ = _ := by ring
  linarith only [bound a y ha hy,bound b x hb hx]

/-- Charge each direction polynomial for every distinct forced curve
detected by its one resultant, then add over the different directions. -/
theorem total_degree {ι : Type*} (s : Finset ι) (a b m cost : ι → ℕ) (u : ℕ)
    (ha : ∑ i ∈ s, a i*m i ≤ u) (hb : ∑ i ∈ s, b i*m i ≤ u)
    (hc : ∀ i ∈ s, cost i ≤ 2*u*(a i*m i+b i*m i)) :
    ∑ i ∈ s, cost i ≤ 4*u^2 := by
  refine (Finset.sum_le_sum hc).trans ?_
  rw [← Finset.mul_sum, Finset.sum_add_distrib]
  calc
    _ ≤ 2*u*(u+u) := Nat.mul_le_mul_left _ (Nat.add_le_add ha hb)
    _ = _ := by ring

theorem last_budget {p u e : ℕ} (hu : 4≤u) (he : e≤u^3) :
    (u^3+e)*p*u^3+u^3*p+2*p≤4*u^6*p := by
  have h6 : u^3≤u^6 := Nat.pow_le_pow_right (by omega) (by decide)
  have h2 : 2≤u^3 := le_trans (show 2≤4^3 by decide) (Nat.pow_le_pow_left hu 3)
  have h : u^3*p+2*p≤2*u^6*p := by
    rw [← Nat.add_mul]
    exact Nat.mul_le_mul_right _ (by omega)
  calc
    _ = (u^3+e)*p*u^3+(u^3*p+2*p) := by ring
    _ ≤ (u^3+u^3)*p*u^3+2*u^6*p := Nat.add_le_add
      (Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (Nat.add_le_add_left he _))) h
    _ = _ := by ring

def b := 5000000
def k := 1300002
def n0 := 530000000
def rb := b*(n0+300)
def jb := rb*286*1001
def regularN := 3100000000000000000000
def modifiedN := 48000000000000000

theorem parameters :
    33*3^9≤650000 ∧ 650000*2+2=k ∧ 650000*6+20<b ∧
    (k+10)*2000000000+16*k+10<b*n0 ∧
    (k+10)*40000000000000000+10<b*10^17 ∧
    4*jb+1+9≤regularN ∧ 18*rb+9≤modifiedN ∧ modifiedN<2^56 := by decide

/-- The geometric and arithmetic work needed to force a *small degree*
factor is an input, along with a plane estimate in unrounded form. -/
def LowFactor (b k n j u : ℕ) : Prop := ∀ p : PrimitiveBox,
  let h := Real.log (p.D : ℝ)
  (2:ℝ)^(size j u ^ 3)<h → ∃ e : Equation p (2^k),
    weight e ≤ 5*h/((2:ℝ)^b)^n

private theorem core {a x y z h v : ℝ} (hx : 0<x) (hy : 0≤y)
    (ha : 1≤a) (hh : 0<h) (hv : v≤5*h/x)
    (h1 : 1024*(a*y)≤x) (h2 : 1024*z<h) (h3 : 1≤z)
    (h4 : a*y≤z) (hp : h≤3*(y*(1+a*(1+v))+z)) : False := by
  have hmul : a*y*v≤h/100 := by
    have hk := mul_le_mul_of_nonneg_left hv (show 0≤a*y by positivity)
    refine hk.trans ?_
    rw [← mul_div_assoc,div_le_div_iff₀ hx (by norm_num)]
    nlinarith only [mul_le_mul_of_nonneg_right h1 hh.le,mul_pos hx hh]
  linarith only [hmul,hp,h2,h3,h4,mul_le_mul_of_nonneg_right ha hy]

theorem conditional {b k n j u N : ℕ}
    (hj : j≤u) (hu : b+60≤u) (hN : u+9≤N)
    (h1 : (k+10)*2000000000+16*k+10≤b*n)
    (h2 : (k+10)*40000000000000000+10≤b*10^17)
    (arith : LowFactor b k n j u) (plane : Plane k) :
    (∀ p : PrimitiveBox, p.D < (tower 4 N : ℤ)) ∧
    (BoundedWitness (tower 4 N) ↔ ExistsPerfect) := by
  have bound (p : PrimitiveBox) : p.D < (tower 4 N : ℤ) := by
    by_contra! hd
    have hh := height_trigger hd (obstruction_margin hj hN)
    obtain ⟨e,hs⟩ := arith p hh
    have pos : 0≤weight e := Real.log_nonneg (le_max_left _ _)
    have h := (dominant hu).trans_lt hh
    have hp : 0<Real.log (p.D:ℝ) :=
      lt_trans (by positivity : (0:ℝ)<2^(size j u ^ 3)) hh
    have hc : (960:ℝ)*2^k≤2^(k+10) := by
      rw [pow_add,mul_comm]
      exact mul_le_mul_of_nonneg_left (by norm_num) (by positivity)
    have hg := (plane p e).trans (mul_le_mul_of_nonneg_left
      (add_le_add (mul_le_mul_of_nonneg_right
        (pow_le_pow_left₀ (by positivity) hc 2000000000) (by positivity))
        (pow_le_pow_left₀ (by positivity) hc 40000000000000000)) (by norm_num))
    apply core (by positivity) (by positivity)
      (one_le_pow₀ (one_le_pow₀ (by norm_num))) hp hs _ _ _ _ hg
    · rw [show (1024:ℝ)=2^10 by norm_num,←pow_mul,←pow_mul,←pow_mul,
        ←pow_add,←pow_add]
      exact pow_le_pow_right₀ (by norm_num) (by omega)
    · refine lt_of_le_of_lt ?_ h
      rw [show (1024:ℝ)=2^10 by norm_num,←pow_mul,←pow_mul,←pow_add]
      exact (pow_le_pow_right₀ (by norm_num : (1:ℝ)≤2) (by omega :
        10+(k+10)*40000000000000000≤b*10^17)).trans
        (le_mul_of_one_le_left (by positivity) (by norm_num))
    · exact one_le_pow₀ (one_le_pow₀ (by norm_num))
    · rw [←pow_mul,←pow_mul,←pow_mul,←pow_add]
      exact pow_le_pow_right₀ (by norm_num) (by omega)
  exact ⟨bound, finite_search_of_primitive_body_bound _
    (fun x y z a b c d h hp => (bound ⟨x,y,z,a,b,c,d,h,hp⟩).le)⟩

theorem regular (ha : LowFactor b k n0 jb (4*jb+1)) (hp : Plane k) :
    (∀ p : PrimitiveBox, p.D < (tower 4 regularN : ℤ)) ∧
    (BoundedWitness (tower 4 regularN) ↔ ExistsPerfect) :=
  conditional (by decide) (by decide) (by decide) (by decide) (by decide) ha hp

theorem modified (ha : LowFactor b k n0 (16*rb) (18*rb)) (hp : Plane k) :
    (∀ p : PrimitiveBox, p.D < (tower 4 modifiedN : ℤ)) ∧
    (BoundedWitness (tower 4 modifiedN) ↔ ExistsPerfect) :=
  conditional (by decide) (by decide) (by decide) (by decide) (by decide) ha hp

#print axioms cancel_step
#print axioms unit_step
#print axioms clear_error
#print axioms tangent_degree
#print axioms resultant
#print axioms total_degree
#print axioms last_budget
#print axioms parameters
#print axioms regular
#print axioms modified
end Cuboid.Tangent
