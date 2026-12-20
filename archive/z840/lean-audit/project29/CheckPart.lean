import CuboidRotations
import Mathlib.Data.Nat.GCD.Basic
import Mathlib.Algebra.GCDMonoid.Basic

/-! Divisor ratios for successful rotations. The split-prime allocation used to
supply a square gcd is discussed in research/cuboid_companion_sieve.md. -/

namespace Cuboid.CompanionSieve

theorem factor_test (D T n : ℤ) :
    n^2 = D^4+4*T^2 ↔ (n+2*T)*(n-2*T) = D^4 := by
  constructor <;> intro h <;> linear_combination h

/-- At one prime of D, unequal valuations have minimum 2t when
t < e. If t ≥ e then both valuations are 2e. -/
theorem even_minimum (e t i j : ℕ) (hs : i+j = 4*e)
    (hl : t < e → min i j = 2*t)
    (hh : e ≤ t → 2*e ≤ min i j) :
    min i j = 2*min t e := by
  rcases lt_or_ge t e with h|h
  · rw [hl h,min_eq_left h.le]
  · specialize hh h
    omega

/-- Coprime parts of the two positive factors must be fourth powers. -/
theorem fourth_power_factors {U V D h : ℕ} (hd : 0 < D)
    (hm : U*V=D^4) (hg : Nat.gcd U V = h^2) :
    ∃ a b : ℕ, D=h*a*b ∧ U=h^2*a^4 ∧ V=h^2*b^4 ∧ Nat.Coprime a b := by
  have hu : h^2 ∣ U := hg ▸ Nat.gcd_dvd_left U V
  have hv : h^2 ∣ V := hg ▸ Nat.gcd_dvd_right U V
  obtain ⟨s,hs⟩ := hu
  obtain ⟨t,ht⟩ := hv
  have he : h^4*(s*t) = D^4 := by rw [← hm, hs, ht]; ring
  have hn : h ≠ 0 := by
    intro h0
    rw [h0] at he
    simp at he
    exact (pow_ne_zero 4 hd.ne') he.symm
  have hp : 0 < h^2 := by positivity
  have hc : Nat.gcd s t = 1 := by
    rw [hs,ht,Nat.gcd_mul_left] at hg
    exact Nat.eq_of_mul_eq_mul_left hp (by simpa using hg)
  obtain ⟨d,hD⟩ := (Nat.pow_dvd_pow_iff (by decide : 4 ≠ (0:ℕ))).mp
    (show h^4 ∣ D^4 from ⟨s*t,he.symm⟩)
  rw [hD,mul_pow] at he
  have hst := Nat.eq_of_mul_eq_mul_left (by positivity : 0 < h^4) he
  have hgc : IsUnit (GCDMonoid.gcd s t) := Nat.isUnit_iff.mpr hc
  obtain ⟨a,ha⟩ := exists_eq_pow_of_mul_eq_pow hgc hst
  obtain ⟨b,hb⟩ := exists_eq_pow_of_mul_eq_pow
    (show IsUnit (GCDMonoid.gcd t s) from Nat.isUnit_iff.mpr (by
      change Nat.gcd t s = 1
      rw [Nat.gcd_comm,hc])) (show t*s=d^4 by rwa [mul_comm])
  rw [ha,hb,← mul_pow] at hst
  have hab := (Nat.pow_left_inj (by decide : 4 ≠ (0:ℕ))).mp hst
  refine ⟨a,b,by rw [hD,← hab,mul_assoc], by rw [hs,ha], by rw [ht,hb],?_⟩
  rw [ha,hb] at hc
  exact Nat.Coprime.of_dvd_left (dvd_pow_self a (by decide : 4 ≠ (0:ℕ)))
    (Nat.Coprime.of_dvd_right (dvd_pow_self b (by decide : 4 ≠ (0:ℕ))) hc)

/-- The converse is unconditional. A matching ratio certifies the radicand. -/
theorem ratio_success {D T h a b : ℤ} (hd : D=h*a*b)
    (ht : 4*T=h^2*(a^4-b^4)) :
    (h^2*(a^4+b^4))^2 = 4*(D^4+4*T^2) := by
  rw [hd]
  linear_combination -(4*T+h^2*(a^4-b^4))*ht

/-- Two distinct sign classes may be oriented to differ on exactly
one row. Keeping the two possible signs avoids any ordering convention. -/
theorem shared_row {x f D T U : ℤ} (he : x^2+f^2=D^2)
    (h : T-U=2*x*f) :
    D^2+(T-U)=(x+f)^2 ∧ D^2-(T-U)=(x-f)^2 := by
  rw [h,← he]
  constructor <;> ring

/-- Normalized pair of signed sums on an arbitrary commutative ring.
This is the polynomial relation tested by the residue tables. -/
theorem residue_pair {R : Type*} [CommRing R] {x y z a b c : R}
    (h : x^2+y^2+z^2=1) (ha : x^2+a^2=1)
    (hb : y^2+b^2=1) (hc : z^2+c^2=1) :
    let X := x^2
    let Y := y^2
    let Z := z^2
    X+Y+Z=1 ∧ (x*a)^2=X*(1-X) ∧ (y*b)^2=Y*(1-Y) ∧ (z*c)^2=Z*(1-Z) ∧
      (x*a+y*b+z*c)-(-x*a+y*b+z*c)=2*(x*a) := by
  dsimp
  refine ⟨h,?_,?_,?_,?_⟩
  · linear_combination x^2*ha
  · linear_combination y^2*hb
  · linear_combination z^2*hc
  · ring

/-- Both success tests produce the same point on a cubic with full
rational 2-torsion. This implication does not assume a rank bound. -/
theorem pair_curve {A B u v : ℚ} (hu : u^2=1+(A+B)^2)
    (hv : v^2=1+(A-B)^2) :
    let r := (u+v)/2
    (B*(r^2-A^2))^2 = r^2*(r^2-A^2)*(r^2-A^2-1) := by
  let r := (u+v)/2
  let s := (u-v)/2
  have hrs : r*s=A*B := by
    dsimp [r,s]
    linear_combination hu/4 - hv/4
  have hsum : r^2+s^2=1+A^2+B^2 := by
    dsimp [r,s]
    linear_combination hu/2 + hv/2
  have eq : B^2*(r^2-A^2)=r^2*(r^2-A^2-1) := by
    linear_combination (r*s+A*B)*hrs - r^2*hsum
  change (B*(r^2-A^2))^2 = r^2*(r^2-A^2)*(r^2-A^2-1)
  linear_combination (r^2-A^2)*eq

#print axioms fourth_power_factors
#print axioms ratio_success
#print axioms residue_pair
#print axioms pair_curve

/-- Per-prime content and the factor of the body removed at one endpoint. -/
theorem body_exchange (e t : ℕ) (ht : t ≤ 2*e) :
    min e t + (t-e) = t ∧ t-e ≤ min e t := by omega

/-- At a nonincreasing endpoint, the common multiplier must exceed
the product of the reduced numerator and denominator. -/
theorem short_ratio {D a b h C k D' : ℤ} (hd : 0 < D)
    (hb : 0 < b) (ha : b < a) (he : D=h*a*b)
    (hk : 2*k=a^4+b^4) (hc : 0 < C) (hch : C ≤ h)
    (hscale : D*k=D'*C^2) (hmax : D' ≤ D) :
    a*b < C ∧ (a*b)^2 < D := by
  have hle : k ≤ C^2 := le_of_mul_le_mul_left
    (calc D*k = D'*C^2 := hscale
          _ ≤ D*C^2 := mul_le_mul_of_nonneg_right hmax (sq_nonneg _)) hd
  have hs : b^2 < a^2 := by nlinarith
  have hlt : (a*b)^2 < k := by nlinarith only [hk,sq_pos_of_ne_zero (sub_ne_zero.mpr hs.ne')]
  have hab : a*b < C := by
    by_contra! h
    exact hlt.not_ge (hle.trans (pow_le_pow_left₀ hc.le h 2))
  have hp : 0 < a := hb.trans ha
  refine ⟨hab, ?_⟩
  rw [he,sq,mul_assoc h]
  exact mul_lt_mul_of_pos_right (hab.trans_le hch) (by positivity)

/-- For the two projected fractions, the numerator gcds against D²
have total exponent 2e. The last hypothesis is the unit argument when
the third edge is divisible by the prime. -/
theorem denominator_content (e u v w : ℕ) (h : u+v=2*e+2*w)
    (hu : 0 < w → u=0 ∨ v=0) :
    min u (2*e) + min v (2*e) = 2*e := by omega

theorem direct_products {x y z f g D : ℤ}
    (hf : f^2=y^2+z^2) (hg : g^2=x^2+z^2)
    (hd : x^2+y^2+z^2=D^2) :
    (f*g+x*y)*(f*g-x*y)=D^2*z^2 ∧
    (f*g+x*y)^2+(x*g-y*f)^2=D^4 ∧
    (f*g-x*y)^2+(x*g+y*f)^2=D^4 := by
  have h1 : f^2+x^2=D^2 := by linear_combination hf + hd
  have h2 : g^2+y^2=D^2 := by linear_combination hg + hd
  refine ⟨?_,?_,?_⟩
  · linear_combination g^2*hf + (y^2+z^2)*hg + z^2*hd
  · linear_combination (g^2+y^2)*h1 + D^2*h2
  · linear_combination (g^2+y^2)*h1 + D^2*h2

/-- A pair surviving the three integer square tests gives all four
equations, independently of success or failure of the rotations. -/
theorem direct_recovery {m n r s z c D : ℤ}
    (hd : D^2=(m^2+n^2)*(r^2+s^2)) (hz : z^2=4*m*n*r*s)
    (hc : c^2=D^2-z^2) :
    let x := m*r-n*s
    let y := m*s-n*r
    x^2+y^2=c^2 ∧ x^2+z^2=(m*r+n*s)^2 ∧
    y^2+z^2=(m*s+n*r)^2 ∧ x^2+y^2+z^2=D^2 := by
  dsimp
  refine ⟨?_,?_,?_,?_⟩
  · linear_combination -hd + hz - hc
  · linear_combination hz
  · linear_combination hz
  · linear_combination -hd + hz

private theorem zero_row {R : Type*} [Field R] {X Y Z a b c n : R}
    (hs : X+Y+Z=1) (h0 : X=0)
    (ha : a^2=X*(1-X)) (hb : b^2=Y*(1-Y)) (hc : c^2=Z*(1-Z))
    (hn : n^2=1+4*(a+b+c)^2)
    (hl : n^2=1+16*Y*(1-Y) → Y*(1-Y)=0) :
    a+b+c=0 := by
  subst X
  have haz : a=0 := sq_eq_zero_iff.mp (by simpa using ha)
  have hbc : b^2=c^2 := by linear_combination hb - hc + (Z-Y)*hs
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp hbc with he|he
  · have h0' := hl (by rw [haz,← he] at hn; linear_combination hn + 16*hb)
    have hb0 := sq_eq_zero_iff.mp (hb.trans h0')
    rw [haz,← he,hb0]; ring
  · rw [haz,he]; ring

private theorem mod_test {R : Type*} [Field R] (S : List R)
    (hrow : ∀ x a : R, x^2+a^2=1 → x^2 ∈ S)
    (hzero : ∀ X Y : R, X ∈ S → Y ∈ S → 1-X-Y ∈ S → X=0 ∨ Y=0 ∨ 1-X-Y=0)
    (hl : ∀ X n : R, X ∈ S → n^2=1+16*X*(1-X) → X*(1-X)=0)
    {x y z a b c n : R} (h : x^2+y^2+z^2=1) (ha : x^2+a^2=1)
    (hb : y^2+b^2=1) (hc : z^2+c^2=1)
    (hn : n^2=1+4*(x*a+y*b+z*c)^2) : x*a+y*b+z*c=0 := by
  have hx := hrow _ _ ha
  have hy := hrow _ _ hb
  have hz := hrow _ _ hc
  have he : 1-x^2-y^2=z^2 := by linear_combination -h
  have h0 := hzero _ _ hx hy (he.symm ▸ hz)
  rw [he] at h0
  obtain ⟨_,hu,hv,hw,_⟩ := residue_pair h ha hb hc
  rcases h0 with h0|h0|h0
  · exact zero_row h h0 hu hv hw hn (hl _ _ hy)
  · rw [add_comm (x*a)] at hn ⊢
    exact zero_row (by linear_combination h) h0 hv hu hw hn (hl _ _ hx)
  · rw [add_comm _ (z*c),← add_assoc] at hn ⊢
    exact zero_row (by linear_combination h) h0 hw hu hv hn (hl _ _ hx)

