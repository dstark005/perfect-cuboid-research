import CuboidRotations
import Mathlib.Data.Nat.GCD.Basic
import Mathlib.Algebra.GCDMonoid.Basic
import Mathlib.Algebra.Field.ZMod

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

local instance prime7 : Fact (Nat.Prime 7) := ⟨by decide⟩
local instance prime19 : Fact (Nat.Prime 19) := ⟨by decide⟩

set_option maxHeartbeats 5000000 in
theorem mod_seven {x y z a b c n : ZMod 7} (h : x^2+y^2+z^2=1) (ha : x^2+a^2=1)
    (hb : y^2+b^2=1) (hc : z^2+c^2=1)
    (hn : n^2=1+4*(x*a+y*b+z*c)^2) : x*a+y*b+z*c=0 :=
  mod_test (R := ZMod 7) [0,1,4] (by decide) (by decide) (by decide) h ha hb hc hn

set_option maxHeartbeats 10000000 in
theorem mod_nineteen {x y z a b c n : ZMod 19} (h : x^2+y^2+z^2=1) (ha : x^2+a^2=1)
    (hb : y^2+b^2=1) (hc : z^2+c^2=1)
    (hn : n^2=1+4*(x*a+y*b+z*c)^2) : x*a+y*b+z*c=0 :=
  mod_test (R := ZMod 19) [0,1,4,9,11,16] (by decide) (by decide) (by decide) h ha hb hc hn

#print axioms short_ratio
#print axioms denominator_content
#print axioms direct_products
#print axioms direct_recovery
#print axioms mod_seven
#print axioms mod_nineteen

private theorem zero_two {R : Type*} [Field R] (h7 : (7:R) ≠ 0)
    {X Y Z : R} (hs : X+Y+Z=1) (hx : X*(1-X)=0) (hy : Y*(1-Y)=0)
    (hz : 1+4*(Z*(1-Z))=0) : False := by
  have he : Z=1-X-Y := by linear_combination hs
  rw [he] at hz
  rcases mul_eq_zero.mp hx with h|h <;> rcases mul_eq_zero.mp hy with k|k
  · rw [h,k] at hz; apply one_ne_zero (α := R); linear_combination hz
  · rw [h,← sub_eq_zero.mp k] at hz; apply one_ne_zero (α := R); linear_combination hz
  · rw [← sub_eq_zero.mp h,k] at hz; apply one_ne_zero (α := R); linear_combination hz
  · rw [← sub_eq_zero.mp h,← sub_eq_zero.mp k] at hz; apply h7; linear_combination -hz

/-- Away from the body, no three distinct radicands can vanish at
one prime. Relabel and re-sign so the omitted class is +++. -/
theorem no_common_three {R : Type*} [Field R] (h4 : (4:R) ≠ 0)
    (h7 : (7:R) ≠ 0) (h17 : (17:R) ≠ 0 ∨ ∀ t : R, 3*t^2 ≠ 1)
    {X Y Z a b c : R} (hX : ∃ t : R, X=t^2)
    (hs : X+Y+Z=1) (ha : a^2=X*(1-X)) (hb : b^2=Y*(1-Y)) (hc : c^2=Z*(1-Z))
    (hu : 1+4*(-a+b+c)^2=0) (hv : 1+4*(a-b+c)^2=0)
    (hw : 1+4*(a+b-c)^2=0) : False := by
  have h16 : (16:R) ≠ 0 := by
    rw [show (16:R)=4*4 by ring]
    exact mul_ne_zero h4 h4
  have h₁ : c*(b-a)=0 := by
    apply (mul_eq_zero.mp (show 16*(c*(b-a))=0 by linear_combination hu-hv)).resolve_left h16
  have h₂ : b*(c-a)=0 := by
    apply (mul_eq_zero.mp (show 16*(b*(c-a))=0 by linear_combination hu-hw)).resolve_left h16
  have h₃ : a*(c-b)=0 := by
    apply (mul_eq_zero.mp (show 16*(a*(c-b))=0 by linear_combination hv-hw)).resolve_left h16
  have hza (h : a=0) : X*(1-X)=0 := by rw [← ha,h]; ring
  have hzb (h : b=0) : Y*(1-Y)=0 := by rw [← hb,h]; ring
  have hzc (h : c=0) : Z*(1-Z)=0 := by rw [← hc,h]; ring
  by_cases h : c=0
  · rw [h,zero_sub,mul_neg,neg_eq_zero] at h₂
    rcases mul_eq_zero.mp h₂ with j|j
    · apply zero_two h7 (X:=Y) (Y:=Z) (Z:=X) (by linear_combination hs) (hzb j) (hzc h)
      rw [j,h] at hu
      linear_combination hu-4*ha
    · apply zero_two h7 (X:=X) (Y:=Z) (Z:=Y) (by linear_combination hs) (hza j) (hzc h)
      rw [j,h] at hu
      linear_combination hu-4*hb
  have hba := sub_eq_zero.mp ((mul_eq_zero.mp h₁).resolve_left h)
  subst b
  by_cases j : a=0
  · apply zero_two h7 hs (hza j) (hzb j)
    rw [j] at hu
    linear_combination hu-4*hc
  have hca := sub_eq_zero.mp ((mul_eq_zero.mp h₃).resolve_left j)
  subst c
  have nz : Z ≠ 0 := by intro hz; rw [hz,zero_mul] at hc; exact j (sq_eq_zero_iff.mp hc)
  have ny : Y ≠ 0 := by intro hy; rw [hy,zero_mul] at hb; exact j (sq_eq_zero_iff.mp hb)
  have he : X=Y := sub_eq_zero.mp ((mul_eq_zero.mp
    (show (X-Y)*Z=0 by linear_combination hb-ha+(X-Y)*hs)).resolve_right nz)
  have hf : X=Z := sub_eq_zero.mp ((mul_eq_zero.mp
    (show (X-Z)*Y=0 by linear_combination hc-ha+(X-Z)*hs)).resolve_right ny)
  have h3 : 3*X=1 := by linear_combination hs+he+hf
  rcases h17 with h17|h17
  · apply h17
    linear_combination 9*hu-36*ha+(12*X-8)*h3
  · obtain ⟨t,ht⟩ := hX
    exact h17 t (ht ▸ h3)

theorem exception_seventeen : ∀ t : ZMod 17, 3*t^2 ≠ 1 := by decide
theorem exception_seven : ∀ t : ZMod 7, 1+4*t^2 ≠ 0 := by decide

/-- In one quadratic field every nonsquare radicand would have the
same squarefree part. The no-common-prime condition then forces at
least one of a chosen triple to be a square. -/
theorem one_of_three {A B C d : ℕ}
    (ha : IsSquare A ∨ d ∣ A) (hb : IsSquare B ∨ d ∣ B) (hc : IsSquare C ∨ d ∣ C)
    (hd : 1 < d) (hn : ∀ p : ℕ, p.Prime → p ∣ d → p ∣ A → p ∣ B → p ∣ C → False) :
    IsSquare A ∨ IsSquare B ∨ IsSquare C := by
  obtain ⟨p,hp,hpd⟩ := Nat.exists_prime_and_dvd hd.ne'
  rcases ha with h|h
  · exact Or.inl h
  rcases hb with i|i
  · exact Or.inr (Or.inl i)
  rcases hc with k|k
  · exact Or.inr (Or.inr k)
  exact (hn p hp hpd (hpd.trans h) (hpd.trans i) (hpd.trans k)).elim

#print axioms no_common_three
#print axioms one_of_three

/-- The remaining local case. At an odd prime of the body the three
signed sums cannot all vanish unless all three edge-face products vanish. -/
theorem at_body {R : Type*} [Field R] (h2 : (2:R) ≠ 0) {a b c : R}
    (h : -a+b+c=0) (i : a-b+c=0) (j : a+b-c=0) :
    a=0 ∧ b=0 ∧ c=0 := by
  refine ⟨?_,?_,?_⟩
  · exact (mul_eq_zero.mp (show 2*a=0 by linear_combination i+j)).resolve_left h2
  · exact (mul_eq_zero.mp (show 2*b=0 by linear_combination h+j)).resolve_left h2
  · exact (mul_eq_zero.mp (show 2*c=0 by linear_combination h+i)).resolve_left h2

/-- In a triple of expanding directions it suffices that every
nonsquare have one common prime divisor. No numerical cutoff is evaluated.
The witness hypotheses record the arithmetic still required of a box. -/
theorem forcing_route (M : ℕ) (bound : ∀ p : PrimitiveBox, p.D ≤ (M:ℤ))
    (step : ∀ p : PrimitiveBox, ∃ A B C d : ℕ, 1 < d ∧
      (IsSquare A ∨ d ∣ A) ∧ (IsSquare B ∨ d ∣ B) ∧ (IsSquare C ∨ d ∣ C) ∧
      (∀ l : ℕ, l.Prime → l ∣ d → l ∣ A → l ∣ B → l ∣ C → False) ∧
      ((IsSquare A ∨ IsSquare B ∨ IsSquare C) → ∃ q : PrimitiveBox, p.D < q.D)) :
    ¬ ExistsPerfect := by
  intro hex
  obtain ⟨p,hmax⟩ := Rotations.largest_from_bound M bound hex
  obtain ⟨A,B,C,d,hd,ha,hb,hc,hn,hs⟩ := step p
  obtain ⟨q,hq⟩ := hs (one_of_three ha hb hc hd hn)
  exact hq.not_ge (hmax q)

/- One 89-adic square class has odd valuation. The other three are
nonsquare units. All four equations hold to the precision used. -/
set_option maxHeartbeats 3000000 in
theorem obstruction_89 :
    let x : ZMod 7921 := 72
    let y : ZMod 7921 := 55
    let z : ZMod 7921 := 46
    let a : ZMod 7921 := 588
    let b : ZMod 7921 := 3802
    let c : ZMod 7921 := 6820
    let D : ZMod 7921 := 5163
    x^2+y^2+z^2=D^2 ∧ x^2+a^2=D^2 ∧ y^2+b^2=D^2 ∧ z^2+c^2=D^2 ∧
    D^4+4*(a*x+b*y+c*z)^2=2538 ∧ D^4+4*(a*x+b*y-c*z)^2=7867 ∧
    D^4+4*(a*x-b*y+c*z)^2=3668 ∧ D^4+4*(-a*x+b*y+c*z)^2=89*53 ∧
    (∀ w : ZMod 89, w^2≠46 ∧ w^2≠35 ∧ w^2≠19) := by decide

#print axioms at_body
#print axioms forcing_route
#print axioms obstruction_89

private theorem away_body {R : Type*} [Field R] {x y z f g h D : R}
    (h4 : (4:R) ≠ 0) (hp7 : (7:R) ≠ 0 ∨ ∀ t : R, 1+4*t^2 ≠ 0)
    (hp17 : (17:R) ≠ 0 ∨ ∀ t : R, 3*t^2 ≠ 1) (hd : D ≠ 0)
    (hs : x^2+y^2+z^2=D^2) (hx : x^2+f^2=D^2)
    (hy : y^2+g^2=D^2) (hz : z^2+h^2=D^2)
    (hu : D^4+4*(-(x*f)+y*g+z*h)^2=0) (hv : D^4+4*(x*f-y*g+z*h)^2=0)
    (hw : D^4+4*(x*f+y*g-z*h)^2=0) : False := by
  let k := (D^2)⁻¹
  have hk : k*D^2=1 := inv_mul_cancel₀ (pow_ne_zero 2 hd)
  have row (a b : R) (hab : a^2+b^2=D^2) :
      (k*(a*b))^2=(k*a^2)*(1-k*a^2) := by
    have e : 1-k*a^2=k*b^2 := by linear_combination -hk - k*hab
    rw [e]; ring
  have test (t : R) (he : D^4+4*t^2=0) : 1+4*(k*t)^2=0 := by
    linear_combination k^2*he-(k*D^2+1)*hk
  have u := test _ hu
  have v := test _ hv
  have w := test _ hw
  rcases hp7 with h7|h7
  · refine no_common_three h4 h7 hp17 (X:=k*x^2) (Y:=k*y^2) (Z:=k*z^2)
      ⟨D⁻¹*x,by simp [k,mul_pow,inv_pow]⟩ ?_ (row _ _ hx) (row _ _ hy) (row _ _ hz) ?_ ?_ ?_
    · linear_combination k*hs+hk
    · linear_combination u
    · linear_combination v
    · linear_combination w
  · exact h7 _ u

/-- Integer version for signed rows. An arbitrary omitted sign class
becomes +++ by choosing the row signs. -/
theorem no_prime_three {x y z f g h D : ℤ}
    (hp : PrimitiveEdges x y z) (hd : ¬ (2:ℤ) ∣ D)
    (hs : x^2+y^2+z^2=D^2) (hx : x^2+f^2=D^2)
    (hy : y^2+g^2=D^2) (hz : z^2+h^2=D^2)
    (p : ℕ) (pr : p.Prime)
    (hu : (p:ℤ) ∣ D^4+4*(-(x*f)+y*g+z*h)^2)
    (hv : (p:ℤ) ∣ D^4+4*(x*f-y*g+z*h)^2)
    (hw : (p:ℤ) ∣ D^4+4*(x*f+y*g-z*h)^2) : False := by
  haveI : Fact p.Prime := ⟨pr⟩
  have u := (ZMod.intCast_zmod_eq_zero_iff_dvd _ p).mpr hu
  have v := (ZMod.intCast_zmod_eq_zero_iff_dvd _ p).mpr hv
  have w := (ZMod.intCast_zmod_eq_zero_iff_dvd _ p).mpr hw
  have S := congrArg (fun n : ℤ => (n : ZMod p)) hs
  have X := congrArg (fun n : ℤ => (n : ZMod p)) hx
  have Y := congrArg (fun n : ℤ => (n : ZMod p)) hy
  have Z := congrArg (fun n : ℤ => (n : ZMod p)) hz
  push_cast at u v w S X Y Z
  have h2 : (2:ZMod p) ≠ 0 := by
    intro h2
    have e : p=2 := (Nat.prime_dvd_prime_iff_eq pr Nat.prime_two).mp
      ((ZMod.natCast_eq_zero_iff 2 p).mp (by simpa using h2))
    subst p
    have h4 : (4:ZMod 2)=0 := by
      rw [show (4:ZMod 2)=2*2 by ring,h2,zero_mul]
    rw [h4,zero_mul,add_zero] at u
    exact hd ((ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).mp (by
      by_contra hn
      exact pow_ne_zero 4 hn u))
  have h4 : (4:ZMod p) ≠ 0 := by
    rw [show (4:ZMod p)=2*2 by ring]
    exact mul_ne_zero h2 h2
  by_cases hD : (D:ZMod p)=0
  · rw [hD,zero_pow (by decide : 4 ≠ (0:ℕ)),zero_add] at u v w
    obtain ⟨a,b,c⟩ := at_body h2 (sq_eq_zero_iff.mp ((mul_eq_zero.mp u).resolve_left h4))
      (sq_eq_zero_iff.mp ((mul_eq_zero.mp v).resolve_left h4))
      (sq_eq_zero_iff.mp ((mul_eq_zero.mp w).resolve_left h4))
    have clearRow (q r : ZMod p) (e : q^2+r^2=(D:ZMod p)^2) (s : q*r=0) : q=0 := by
      rcases mul_eq_zero.mp s with l|l
      · exact l
      · rw [l,hD] at e; exact sq_eq_zero_iff.mp (by simpa using e)
    exact hp p (by exact_mod_cast pr.pos) (Int.prime_iff_natAbs_prime.mpr (by simpa using pr))
      ((ZMod.intCast_zmod_eq_zero_iff_dvd x p).mp (clearRow _ _ X a))
      ((ZMod.intCast_zmod_eq_zero_iff_dvd y p).mp (clearRow _ _ Y b))
      ((ZMod.intCast_zmod_eq_zero_iff_dvd z p).mp (clearRow _ _ Z c))
  · refine away_body h4 ?_ ?_ hD S X Y Z u v w
    · by_cases e : (7:ZMod p)=0
      · have he := (Nat.prime_dvd_prime_iff_eq pr (by decide : Nat.Prime 7)).mp
          ((ZMod.natCast_eq_zero_iff 7 p).mp (by simpa using e))
        subst p; exact Or.inr exception_seven
      · exact Or.inl e
    · by_cases e : (17:ZMod p)=0
      · have he := (Nat.prime_dvd_prime_iff_eq pr (by decide : Nat.Prime 17)).mp
          ((ZMod.natCast_eq_zero_iff 17 p).mp (by simpa using e))
        subst p; exact Or.inr exception_seventeen
      · exact Or.inl e

#print axioms no_prime_three

end Cuboid.CompanionSieve
