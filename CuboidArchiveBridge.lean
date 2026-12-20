import CuboidReciprocalFrame

/-!
Algebraic checks for the Saunderson archive review. See
research/cuboid_archive_bridge.md for the arithmetic inputs.
-/
namespace Cuboid.ArchiveBridge

/-- The three involution quotients of the old genus-three model. -/
theorem factor_maps (v w t : ℚ) :
    let u := w^2-v^2
    let P := v^2*(t^2-1)^2+4*u*t^2
    let Q := w^2*(t^2-1)^2+4*u*t^2
    P=v^2*(t^2+1)^2+4*(u-v^2)*t^2 ∧
    Q=w^2*(t^2+1)^2-4*v^2*t^2 ∧
    P=u*(t^2+1)^2+(v^2-u)*(t^2-1)^2 ∧
    Q=u*(t^2+1)^2+v^2*(t^2-1)^2 := by
  dsimp
  refine ⟨?_,?_,?_,?_⟩ <;> ring

/-- Common Weierstrass model for the even quartics. -/
theorem quartic_map {r t A B : ℚ} (h : t^2=(r^2+A)*(r^2+B)) :
    let X := 2*t+2*r^2+A+B
    (2*r*X)^2 = X*(X^2-2*(A+B)*X+(A-B)^2) := by
  dsimp
  linear_combination -4*(2*t+2*r^2+A+B)*h

theorem minus_model (v w x : ℚ) :
    x^2-2*(v^2+w^2)*x+(v^2-w^2)^2 =
      (x-(w-v)^2)*(x-(w+v)^2) := by ring

/-- A tangent parabola meets one of the two rational branch points.
The group-law argument for order eight is given in the note. -/
theorem plus_tangent (v w r : ℚ) :
    (v^2*r^2+4*(w^2-2*v^2))*(w^2*r^2-4*v^2) -
       (v*w*r^2+2*(w-v)^2*r+4*v*(w-2*v))^2 =
       -4*v*(r-2)^2*(v-w)^2*(r*w+2*v) := by ring

/-- Duplication numerator for Y²=X(X²+AX+B). -/
theorem duplication (x A B : ℚ) :
    (3*x^2+2*A*x+B)^2-4*(A+2*x)*x*(x^2+A*x+B)=(x^2-B)^2 := by ring

/-- The two possible residues at 3 of the middle quotient (linear
factors of the nodal cubic). A tangent at the node cannot have slope
in the residue field. -/
theorem nonsplit_three : ∀ u v m : ZMod 3, u^2+v^2=1 →
    ((u^2=1 ∧ v^2=0 ∧ m^2 ≠ -1) ∨ (u^2=0 ∧ v^2=1 ∧ m^2 ≠ -1)) := by
  decide

theorem nodal_models (x : ZMod 3) :
    x*(x^2-2*(2*0-1)*x+1^2) = x*(x+1)^2 ∧
    x*(x^2-2*(2*1-0)*x+0^2) = x^2*(x-1) := by
  revert x
  decide

/-- Eliminating the abscissa of a point of order three on
Y²=X(X-1)(X-l) gives a fixed rank-zero curve. -/
theorem three_discriminant {x l : ℚ}
    (h : 3*x^4-4*(1+l)*x^3+6*l*x^2-l^2=0) :
    (l+2*x^3-3*x^2)^2 = 4*(x*(x-1))^3 := by linear_combination -h

theorem signed_branch {x l r : ℚ} (hx : x*(1-r^2)=1)
    (h : l+2*x^3-3*x^2=2*x^3*r^3) (hr : r ≠ 1) :
    l*(1-r)*(1+r)^3=1+2*r := by
  have eq : (1-r)^2*(l*(1-r)*(1+r)^3-(1+2*r))=0 := by
    linear_combination (1-r^2)^3*h +
      ((2*r^3-2)*((x*(1-r^2))^2+x*(1-r^2)+1)+
       3*(1-r^2)*(x*(1-r^2)+1))*hx
  exact sub_eq_zero.mp ((mul_eq_zero.mp eq).resolve_left
    (pow_ne_zero 2 (sub_ne_zero.mpr (Ne.symm hr))))

theorem auxiliary {s r : ℚ} (h : s^2*(1-r)*(1+r)^3=1+2*r) :
    (2*s*(1-r)*(1+r)^2)^2=(-2*r)^3-(-2*r)^2-4*(-2*r)+4 := by
  linear_combination 4*(1-r)*(1+r)*h

theorem dual_descent_mod16 : ∀ m n z : ZMod 16,
    (m^8=1 ∨ n^8=1) → z^2 ≠ -m^4+14*m^2*n^2-n^4 := by
  decide

theorem no_odd_branch {r : ℚ} (hu : r^2<1) (hr : r ≠ 0)
    (hp : 1+2*r ≠ 0) (h : -2*r= -2 ∨ -2*r=0 ∨ -2*r=1 ∨ -2*r=2 ∨ -2*r=4) :
    False := by
  rcases h with h|h|h|h|h
  · have he : r=1 := by linarith
    rw [he] at hu; norm_num at hu
  · exact hr (by linarith)
  · exact hp (by linarith)
  · have he : r= -1 := by linarith
    rw [he] at hu; norm_num at hu
  · have he : r= -2 := by linarith
    rw [he] at hu; norm_num at hu

#print axioms factor_maps
#print axioms quartic_map
#print axioms plus_tangent
#print axioms duplication
#print axioms nonsplit_three
#print axioms three_discriminant
#print axioms signed_branch
#print axioms auxiliary
#print axioms dual_descent_mod16
#print axioms no_odd_branch


/-- In the common product, x,y,z denote the three squared edges. -/
def quintic (x y z : ℚ) : ℚ :=
  let n := x+y+z
  let e := x*y+x*z+y*z
  n*(n^2+16*e)^2+128*x*y*z*(16*e-n^2)

def rad (n t : ℚ) : ℚ := n^2+4*t^2

theorem pair_elimination (n a b c : ℚ) :
    rad n (a+b+c)*rad n (a-b-c)*rad n (-a+b-c)*rad n (-a-b+c) =
    let k := n^2+4*(a^2+b^2+c^2)
    (k^2+64*(b^2*c^2-a^2*b^2-a^2*c^2))^2-
      4*b^2*c^2*(8*k-64*a^2)^2 := by
  unfold rad
  dsimp
  ring

/-- Each rotation radicand has isolated odd-order zeros above the
five roots of the same polynomial on a fixed Euler fiber. -/
theorem norm_identity {x y z a b c : ℚ}
    (ha : a^2=x*(y+z)) (hb : b^2=y*(x+z)) (hc : c^2=z*(x+y)) :
    let n := x+y+z
    rad n (a+b+c)*rad n (a-b-c)*rad n (-a+b-c)*rad n (-a-b+c) =
      n^3*quintic x y z := by
  intro n
  rw [pair_elimination]
  dsimp
  rw [ha,hb,hc]
  unfold quintic n
  ring

theorem branch_values (y z : ℚ) :
    quintic 0 y z=(y+z)*(y^2+18*y*z+z^2)^2 ∧
    quintic (-y) y z=z*(48*y^2+z^2)^2 ∧
    quintic (-z) y z=y*(y^2+48*z^2)^2 ∧
    quintic (-(y+z)) y z=2048*y*z*(y+z)*(y^2+y*z+z^2) := by
  unfold quintic
  refine ⟨?_,?_,?_,?_⟩ <;> ring

/-- A bound for the number of excluded geometric points, after lifting.
At the 80 simple zeros only eight of the sixteen sheets remain. -/
theorem pattern_threshold {p s : ℚ} (hp : 600000 ≤ p) (hs : s^2=p)
    (hn : 0 ≤ s) : 16*(8+8+24)+8*80 < p+1-770*s := by
  have h : 774 < s := by
    by_contra! hh
    nlinarith [mul_nonneg hn (sub_nonneg.mpr hh)]
  nlinarith [mul_nonneg (sub_nonneg.mpr h.le) (sub_nonneg.mpr h.le)]

theorem no_higher_order {r s t : ℚ} (he : t^2=r^3) (hr : r ≠ 0)
    (hs : s=t/r) : s^2=r ∧ s^3=t := by
  rw [hs,div_pow,div_pow]
  constructor
  · rw [div_eq_iff (pow_ne_zero 2 hr)]
    linear_combination he
  · rw [div_eq_iff (pow_ne_zero 3 hr)]
    linear_combination t*he

#print axioms norm_identity
#print axioms branch_values
#print axioms pattern_threshold
#print axioms no_higher_order


/-- The two paired factors of the archived edge-cuboid test. -/
def testOne (u v : ℚ) : ℚ := 20*u^2*v^2-(u^2+v^2)^2
def testTwo (u v : ℚ) : ℚ := (3*u^2+v^2)*(u^2+3*v^2)

theorem dgh_factors (p q : ℚ) :
    -(p^4-4*p^2*q^2-q^4)*(p^4+4*p^2*q^2-q^4)*(3*p^4+q^4)*(p^4+3*q^4)
    =testOne (p^2) (q^2)*testTwo (p^2) (q^2) := by
  unfold testOne testTwo
  ring

theorem companion (p q : ℚ) :
    testOne ((p+q)^2) ((p-q)^2)*testTwo ((p+q)^2) ((p-q)^2) =
    16^2*((p^4-2*p^3*q-2*p^2*q^2-2*p*q^3+q^4)*
    (p^4-2*p^3*q+6*p^2*q^2-2*p*q^3+q^4)*
    (p^4+2*p^3*q-2*p^2*q^2+2*p*q^3+q^4)*
    (p^4+2*p^3*q+6*p^2*q^2+2*p*q^3+q^4)) := by
  unfold testOne testTwo
  ring

theorem separate_odd {u v P Q : ℕ} (huv : Nat.Coprime u v)
    (he : Q+3*P=64*u^2*v^2) (hf : P+(u^2+v^2)^2=20*u^2*v^2)
    {t : ℕ} (ht : t ∣ Q) (ho : ¬ 2 ∣ t) : Nat.Coprime t P := by
  apply Nat.coprime_of_dvd
  intro p hp hpt hpp
  have h64 : p ∣ 64*u^2*v^2 := he ▸ dvd_add (dvd_trans hpt ht) (dvd_mul_of_dvd_right hpp 3)
  have hne : ¬ p ∣ 64 := by
    intro h
    have htwo := hp.dvd_of_dvd_pow (show p ∣ 2^6 by norm_num; exact h)
    have e := (Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp htwo
    exact ho (e ▸ hpt)
  have hv : p ∣ u^2*v^2 := by
    rw [mul_assoc] at h64
    exact (hp.dvd_mul.mp h64).resolve_left hne
  have hh : p ∣ P+(u^2+v^2)^2 := by rw [hf,mul_assoc]; exact dvd_mul_of_dvd_right hv 20
  have hh' := hp.dvd_of_dvd_pow ((Nat.dvd_add_iff_right hpp).mpr hh)
  have both : p ∣ u^2 ∧ p ∣ v^2 := by
    rcases hp.dvd_mul.mp hv with h | h
    · exact ⟨h,(Nat.dvd_add_iff_right h).mpr hh'⟩
    · exact ⟨(Nat.dvd_add_iff_left h).mpr hh',h⟩
  have := Nat.dvd_gcd (hp.dvd_of_dvd_pow both.1) (hp.dvd_of_dvd_pow both.2)
  rw [huv.gcd_eq_one] at this
  exact hp.not_dvd_one this

theorem two_part {u v : ℕ} (h : Nat.Coprime u v) :
    ∃ k t : ℕ, (3*u^2+v^2)*(u^2+3*v^2)=k^2*t ∧ ¬ 2 ∣ t := by
  have hc : ¬ (2 ∣ u ∧ 2 ∣ v) := by
    rintro ⟨a,b⟩
    have e := Nat.dvd_gcd a b
    rw [h.gcd_eq_one] at e
    norm_num at e
  have p8 : ∀ a b : ZMod 8, ¬ (4*a=0 ∧ 4*b=0) →
      (4*(3*a^2+b^2)=4 ∧ 4*(a^2+3*b^2)=4) ∨
      (3*a^2+b^2=4 ∧ a^2+3*b^2=4) := by decide
  have convert4 : ∀ n : ℕ, (n : ZMod 8)=4 → n%8=4 := by
    intro n he
    have e := congrArg ZMod.val he
    rw [ZMod.val_natCast] at e
    exact e
  have h4 : ¬ (4*(u:ZMod 8)=0 ∧ 4*(v:ZMod 8)=0) := by
    rintro ⟨a,b⟩
    have eq : ∀ n : ℕ, 4*(n:ZMod 8)=0 → 2 ∣ n := by
      intro n hh
      have hh' : 8 ∣ 4*n := (ZMod.natCast_eq_zero_iff _ _).mp (by push_cast; exact hh)
      omega
    exact hc ⟨eq u a,eq v b⟩
  rcases p8 u v h4 with ⟨a,b⟩|⟨a,b⟩
  · have ha := convert4 (4*(3*u^2+v^2)) (by push_cast; exact a)
    have hb := convert4 (4*(u^2+3*v^2)) (by push_cast; exact b)
    refine ⟨1,(3*u^2+v^2)*(u^2+3*v^2),by simp,?_⟩
    intro he
    rcases Nat.prime_two.dvd_mul.mp he with ht | ht <;> omega
  · have ha := convert4 (3*u^2+v^2) (by push_cast; exact a)
    have hb := convert4 (u^2+3*v^2) (by push_cast; exact b)
    obtain ⟨a',ha',hoa⟩ : ∃ n, 3*u^2+v^2=4*n ∧ ¬2 ∣ n :=
      ⟨(3*u^2+v^2)/4,by omega,by omega⟩
    obtain ⟨b',hb',hob⟩ : ∃ n, u^2+3*v^2=4*n ∧ ¬2 ∣ n :=
      ⟨(u^2+3*v^2)/4,by omega,by omega⟩
    refine ⟨4,a'*b',by rw [ha',hb']; ring,?_⟩
    exact fun h' => (Nat.prime_two.dvd_mul.mp h').elim hoa hob

theorem paired_square {u v P n : ℕ} (huv : Nat.Coprime u v) (hu : 0 < u)
    (hf : P+(u^2+v^2)^2=20*u^2*v^2)
    (hn : P*((3*u^2+v^2)*(u^2+3*v^2))=n^2) :
    ∃ m : ℕ, (3*u^2+v^2)*(u^2+3*v^2)=m^2 := by
  obtain ⟨k,t,hk,ht⟩ := two_part huv
  have he : (3*u^2+v^2)*(u^2+3*v^2)+3*P=64*u^2*v^2 := by
    have hm : (3*u^2+v^2)*(u^2+3*v^2)+3*P =
        3*(P+(u^2+v^2)^2)+4*u^2*v^2 := by ring
    rw [hm,hf]
    ring
  have hc := separate_odd huv he hf (show t ∣ _ from ⟨k^2,by rw [hk,mul_comm]⟩) ht
  have hkp : 0 < k^2 := by
    have h : 0 < k^2*t := by rw [← hk]; positivity
    exact Nat.pos_of_mul_pos_right h
  have e : n^2=k^2*(t*P) := by rw [← hn,hk]; ring
  obtain ⟨d,hd⟩ := (Nat.pow_dvd_pow_iff (by decide : 2 ≠ (0:ℕ))).mp
    (show k^2 ∣ n^2 from ⟨t*P,e⟩)
  rw [hd,mul_pow] at e
  have eg := (Nat.eq_of_mul_eq_mul_left hkp e).symm
  obtain ⟨m,hm⟩ := exists_eq_pow_of_mul_eq_pow
    (show IsUnit (GCDMonoid.gcd t P) from Nat.isUnit_iff.mpr hc.gcd_eq_one) eg
  exact ⟨k*m,by rw [hk,hm,mul_pow]⟩

/-- The two steps in the 2-isogeny descent on the fixed elliptic curve. -/
theorem dual_two_odd : ∀ s t n : ZMod 8, s^2=1 →
    n^2 ≠ 2*s^4-20*s^2*t^2+32*t^4 := by decide

theorem dual_two_even : ∀ r t n : ZMod 8, t^2=1 →
    n^2 ≠ 2*r^4-5*r^2*t^2+2*t^4 := by decide

theorem paired_curve {t z : ℚ} (hz : z^2=(3*t^2+1)*(t^2+3)) :
    (3*t*z)^2=(3*t^2)*(3*t^2+1)*(3*t^2+9) := by
  linear_combination 9*t^2*hz

theorem only_equal {t z : ℚ} (ht : 0<t) (hz : z^2=(3*t^2+1)*(t^2+3))
    (points : ∀ X Y : ℚ, 0 < X → Y^2=X*(X+1)*(X+9) → X=3) : t=1 := by
  have h := points _ _ (by positivity) (paired_curve hz)
  nlinarith

#print axioms companion
#print axioms paired_square
#print axioms dual_two_odd
#print axioms dual_two_even
#print axioms only_equal


/-- The only remaining external hypothesis is the rational point list
of one fixed curve. P is the nonnegative first paired factor. -/
theorem paired_exclusion {u v P n : ℕ} (huv : Nat.Coprime u v)
    (hu : 0 < u) (hv : 0 < v)
    (hf : P+(u^2+v^2)^2=20*u^2*v^2)
    (hn : P*((3*u^2+v^2)*(u^2+3*v^2))=n^2)
    (points : ∀ X Y : ℚ, 0 < X → Y^2=X*(X+1)*(X+9) → X=3) : u=v := by
  obtain ⟨m,hm⟩ := paired_square huv hu hf hn
  have h : ((m:ℚ)/v^2)^2 = (3*((u:ℚ)/v)^2+1)*(((u:ℚ)/v)^2+3) := by
    have h' : (3*(u:ℚ)^2+v^2)*((u:ℚ)^2+3*v^2)=(m:ℚ)^2 := by
      exact_mod_cast hm
    field_simp
    linear_combination -h'
  have he := only_equal (by positivity) h points
  rw [div_eq_iff (by positivity : (v:ℚ) ≠ 0),one_mul] at he
  exact_mod_cast he

theorem slope_criterion {r t : ℚ} (h : 2*t*r=t^2-1) :
    4*t^2*(4-r^2)=testOne t 1 ∧
    4*t^2*(4+3*r^2)=testTwo t 1 := by
  unfold testOne testTwo
  constructor
  · linear_combination -(2*t*r+t^2-1)*h
  · linear_combination 3*(2*t*r+t^2-1)*h

#print axioms paired_exclusion
#print axioms slope_criterion


/-- A vanishing one-minus slope would force an odd body sum to have
an even cube. P denotes xyz and F denotes fgh. -/
theorem zero_single_cube {a S C P F N : ℚ}
    (h : a^2*(1+(S-2*a)^2) = -4*C)
    (hs : S*P = -F) (hc : 64*P^2*C = -N^3) (hz : S-2*a=0) :
    N^3=4*F^2 := by
  rw [hz] at h
  rw [sub_eq_zero.mp hz] at hs
  have hF : F = -(2*a*P) := by linear_combination hs
  rw [hF]
  linear_combination hc - 16*P^2*h

theorem odd_cube : ∀ n f : ZMod 2, n=1 → n^3 ≠ 4*f^2 := by decide

#print axioms zero_single_cube
#print axioms odd_cube

end Cuboid.ArchiveBridge
