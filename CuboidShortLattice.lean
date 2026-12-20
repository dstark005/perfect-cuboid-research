import CuboidFaceGenus

/-! Numerical and algebraic parts of the short-point cover for independent
cosine pairs, and the translated elliptic curve calculation. -/
namespace Cuboid.ShortLattice

def norm (x z y a b : ℝ) := x*a^2+2*z*a*b+y*b^2
def areaSq (x z y : ℝ) := x*y-z^2

theorem orthogonal (x z y a b : ℝ) :
    norm x z y a b + norm x z y (-b) a = (a^2+b^2)*(x+y) := by
  unfold norm
  ring

theorem gaussian_short {x y z T a b : ℝ} (ht : 0 ≤ T)
    (hn : 17 ≤ a^2+b^2) (hs : norm x z y a b + norm x z y (-b) a ≤ T) :
    65*x ≤ 2*T ∨ 65*y ≤ 2*T := by
  rw [orthogonal] at hs
  by_contra! e
  have hp : 0 ≤ x+y := by linarith [e.1,e.2]
  linarith only [hs, e.1, e.2, ht, mul_le_mul_of_nonneg_right hn hp]

theorem reduced_lower {x z y : ℝ} (hx : 0 < x) (hy : x ≤ y)
    (hz : -x ≤ 2*z) (hz' : 2*z ≤ x) :
    3*x^2 ≤ 4*areaSq x z y := by
  unfold areaSq
  nlinarith [mul_nonneg (sub_nonneg.mpr hz) (sub_nonneg.mpr hz')]

theorem det_upper {x z y T : ℝ} (h : x+y ≤ T) (h' : 0 ≤ x+y) :
    4*areaSq x z y ≤ T^2 := by
  unfold areaSq
  nlinarith [sq_nonneg (x-y), sq_nonneg z]

theorem index_cut {x y z t T I : ℝ} (ht : 0 ≤ T) (hp : 0 ≤ t)
    (tr : x+y ≤ T) (tr' : 0 ≤ x+y)
    (lo : 3*t^2*I^2 ≤ 4*areaSq x z y) :
    (19 ≤ I → 65*t ≤ 2*T) ∧ (38 ≤ I → 65*t ≤ T) := by
  have h := lo.trans (det_upper tr tr')
  constructor
  · intro hI
    have hi : 19^2 ≤ I^2 := by nlinarith
    nlinarith [mul_le_mul_of_nonneg_left hi (sq_nonneg t)]
  · intro hI
    have hi : 38^2 ≤ I^2 := by nlinarith
    nlinarith [mul_le_mul_of_nonneg_left hi (sq_nonneg t)]

theorem positive_gap {x z y T t : ℝ} (ht : 0 < T)
    (h : 2*T < 65*t) (lo : 3*t^2 ≤ 4*areaSq x z y) :
    3*T^2 < 4225*areaSq x z y := by
  nlinarith

theorem ray_identity (x z y a b : ℝ) :
    (x+y)*norm x z y a b =
      areaSq x z y*(a^2+b^2) + (x*a+z*b)^2 + (z*a+y*b)^2 := by
  unfold norm areaSq
  ring

theorem ray_floor {x z y T a b : ℝ} (ht : 0 < T) (h : x+y ≤ T)
    (hp : 0 ≤ norm x z y a b) (hn : 0 < a^2+b^2)
    (hD : 3*T^2 < 4225*areaSq x z y) :
    3*T*(a^2+b^2) < 4225*norm x z y a b := by
  have h₁ := mul_lt_mul_of_pos_right hD hn
  have h₂ := mul_le_mul_of_nonneg_right h hp
  apply lt_of_mul_lt_mul_left _ ht.le
  linarith only [h₁,h₂,ray_identity x z y a b,sq_nonneg (x*a+z*b),sq_nonneg (z*a+y*b)]

theorem change_basis (x z y r s a b : ℝ) :
    4*x*(norm x z y r (-b)+norm x z y s a) =
    (2*x*r-2*z*b)^2+(2*x*s+2*z*a)^2+4*areaSq x z y*(a^2+b^2) := by
  unfold norm areaSq
  ring

theorem shortest_norm {x z y r s a b T : ℝ}
    (hx : 0 < x) (ht : 2*T < 65*x)
    (h : norm x z y r (-b)+norm x z y s a ≤ T)
    (lo : 3*x^2 ≤ 4*areaSq x z y) :
    a^2+b^2 < 44 := by
  have e := mul_le_mul_of_nonneg_right lo (show 0 ≤ a^2+b^2 by positivity)
  have e' := mul_le_mul_of_nonneg_left h (show 0 ≤ 4*x by positivity)
  have h₁ : 3*x^2*(a^2+b^2) ≤ 4*x*T := by
    linarith only [e,e',change_basis x z y r s a b,
      sq_nonneg (2*x*r-2*z*b),sq_nonneg (2*x*s+2*z*a)]
  apply lt_of_mul_lt_mul_left _ (show 0 ≤ 3*x^2 by positivity)
  nlinarith only [h₁, mul_lt_mul_of_pos_left ht hx, sq_pos_of_pos hx]

theorem complete_rate {L ell : ℝ} (hL : 0 < L) (he : 1000000 ≤ ell)
    (hc : Real.log 120 ≤ 2*L/ell) :
    Real.log 120 + 4*L/65 + 518*L/ell < L/16 := by
  have h₁ : 0 < ell := by linarith
  have h₂ : L/ell ≤ L/1000000 := div_le_div_of_nonneg_left hL.le (by norm_num) he
  rw [mul_div_assoc] at hc
  rw [mul_div_assoc 518]
  linarith

theorem record_combine {M F J : ℝ} (hm : 0 ≤ M) (hf : 1 ≤ F)
    (hj : J ≤ 48*M) :
    J + 6*(4*M+8*M)*F^2 ≤ 120*M*F^2 := by
  have e := mul_le_mul_of_nonneg_left (show 1 ≤ F^2 by nlinarith) hm
  linarith

section Translate
variable {G : Type*} [AddCommGroup G]

theorem parametrization {a b r s : ℤ} (h : a*r+b*s=1) (P Q : G) :
    let R := a • P+b • Q
    let V := s • P-r • Q
    r • R+b • V=P ∧ s • R-a • V=Q := by
  dsimp
  constructor
  · rw [smul_add,smul_sub,smul_smul,smul_smul,smul_smul,smul_smul,
      mul_comm r a,mul_comm r b]
    have e : (a*r) • P+(b*s) • P=P := by rw [← add_smul,h,one_smul]
    linear_combination (norm := abel) e
  · rw [smul_add,smul_sub,smul_smul,smul_smul,smul_smul,smul_smul,
      mul_comm s a,mul_comm s b]
    have e : (a*r) • Q+(b*s) • Q=Q := by rw [← add_smul,h,one_smul]
    linear_combination (norm := abel) e

theorem branch_disjoint {P Q S : G} (I : G →+ G) (hI : ∀ g, I (I g) = -g)
    (hS : S+S=0) (hp : P+I Q=S) (hm : P-I Q=S) :
    P+P=0 ∧ Q+Q=0 := by
  have e : I Q+I Q=0 := by
    calc
      _ = (P+I Q)-(P-I Q) := by abel
      _ = _ := by rw [hp,hm,sub_self]
  have e' := congrArg I e
  simp only [map_add,hI,map_zero, ← neg_add, neg_eq_zero] at e'
  exact ⟨by rw [show P+P=P+I Q+(P-I Q) by abel,hp,hm,hS],e'⟩
end Translate

theorem chord_polynomial {K : Type*} [CommRing K] {u v r w : K}
    (hs : (u-v)^2*(r+w)=2*(u+v)*(1-u*v))
    (hp : (u-v)^2*(r*w)=(1+u*v)^2) :
    (u-v)^2*r^2-2*(u+v)*(1-u*v)*r+(1+u*v)^2=0 := by
  linear_combination r*hs-hp

/-- Receive a rational half via a Bezout combination when the divisor is odd. -/
theorem halve_odd {G : Type*} [AddCommGroup G] {V W : G} {n a b : ℤ}
    (h : n • V = (2:ℤ) • W) (hb : a*n+b*2=1) :
    n • (a • W+b • V) = W := by
  rw [smul_add,smul_comm n b, h,smul_smul,smul_smul,mul_comm n a,
    ← add_smul,hb,one_smul]

theorem invert_gaussian {G : Type*} [AddCommGroup G] {P Q R S : G}
    {n a b : ℤ} (hn : n=a^2+b^2)
    (h₁ : n • R=a • P+b • Q) (h₂ : n • S=a • Q-b • P)
    (inj : Function.Injective (fun V : G => n • V)) :
    a • R-b • S=P ∧ b • R+a • S=Q := by
  constructor
  · apply inj
    change n • (a • R-b • S)=n • P
    rw [smul_sub,smul_comm n a,smul_comm n b,h₁,h₂,smul_add,smul_sub,
      smul_smul,smul_smul,smul_smul,smul_smul,hn,sq,sq,add_smul,mul_comm b a]
    abel
  · apply inj
    change n • (b • R+a • S)=n • Q
    rw [smul_add,smul_comm n b,smul_comm n a,h₁,h₂,smul_add,smul_sub,
      smul_smul,smul_smul,smul_smul,smul_smul,hn,sq,sq,add_smul,mul_comm b a]
    abel

theorem sine_product {R : Type*} [CommRing R] {x y z D g k : R}
    (hg : g^2=x^2+z^2) (hk : k^2=x^2+y^2) (hd : D^2=x^2+y^2+z^2) :
    (y*k-z*g)*(y*k+z*g)=(y^2-z^2)*D^2 := by
  linear_combination y^2*hk-z^2*hg-(y^2-z^2)*hd

private theorem abs_min (a b : ℤ) :
    min |a| |b| = max 0 (min a b)+max 0 (min (-a) (-b))+
      (max 0 (min a (-b))+max 0 (min (-a) b)) := by
  rw [abs_eq_max_neg, abs_eq_max_neg]
  rcases le_total 0 a with h|h <;> rcases le_total 0 b with g|g <;> omega

private theorem split_min (x y z : ℤ) (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z)
    (ht : x=0 ∨ y=0 ∨ z=0) : min x (y+z)=min x y+min x z := by omega

/-- Both cosines have a nonzero valuation. The reduced sine numerators
are then units. -/
theorem core_valuation (a b X Y Z D : ℤ) (hx : 0 ≤ X) (hy : 0 ≤ Y)
    (hz : 0 ≤ Z) (hd : 0 ≤ D)
    (prim : X+Y=0 ∨ X+Z=0 ∨ X+D=0 ∨ Y+Z=0 ∨ Y+D=0 ∨ Z+D=0)
    (prod : a+b=2*(X-D))
    (diff : (a=b ∧ a ≤ Y+Z-2*D) ∨ (a≠b ∧ min a b=Y+Z-2*D)) :
    min |a| |b| = min X Y+min X Z+min D Y+min D Z+2*min X D := by
  obtain ⟨h₁,h₂,h₃⟩ := Dependence.common_parts a b X Y Z D hx hy hz hd prim prod diff
  have h₄ := split_min X Y Z hx hy hz (by omega)
  have h₅ := split_min D Y Z hd hy hz (by omega)
  rw [abs_min,h₁,h₂,h₃,h₄,h₅]
  ring

theorem one_unit {X D m a b : ℤ} (hx : 0 ≤ X) (hd : 0 ≤ D)
    (h : X=0 ∨ D=0)
    (hs : a+b=m-2*D) (hp : a = -2*D) :
    min |2*(X-D)| (2*b) = 2*min (X+D) m := by
  rw [abs_eq_max_neg]
  omega

theorem high_triangle {B C U : ℤ} (h : B^2+C^2=U^2) :
    U^4-(2*B*C)^2=(B^2-C^2)^2 := by
  linear_combination -(U^2+B^2+C^2)*h


/-- In units T/65, any nonzero combination has height above 2.
A combination with both coefficients odd is a double and exceeds 4. -/
theorem odd_shortest {x z y r s a b : ℝ}
    (hx : 4 < x) (h : norm x z y r (-b)+norm x z y s a ≤ 65)
    (lo : 3*x^2 ≤ 4*areaSq x z y) :
    a^2+b^2 < 22 := by
  have e := mul_le_mul_of_nonneg_right lo (show 0 ≤ a^2+b^2 by positivity)
  have e' := mul_le_mul_of_nonneg_left h (show 0 ≤ 4*x by linarith)
  have h₁ : 3*x^2*(a^2+b^2) ≤ 4*x*65 := by
    linarith only [e,e',change_basis x z y r s a b,
      sq_nonneg (2*x*r-2*z*b),sq_nonneg (2*x*s+2*z*a)]
  apply lt_of_mul_lt_mul_left _ (show 0 ≤ 3*x^2 by positivity)
  nlinarith

/-- For (4,3) and (5,4) use V=P+Q.  For (5,2) use V=2P+Q,
and for (6,1) use V=P.  V need not be size reduced. -/
theorem no_four_large_directions {t u w : ℝ}
    (ht : 2 < t) (hu : t ≤ u) (hminus : t ≤ t+u-2*w) :
    (4 < u → 65 < 2*t+25*u-14*w ∧ 65 < 2*t+41*u-18*w) ∧
    (4 < t+u-2*w → 65 < 5*t+29*u-24*w ∧ 65 < t+37*u-12*w) := by
  constructor <;> intro h <;> constructor <;> linarith

/-- Area in a basis of the rational saturation bounds the coefficients
of the relation among the three shared points. -/
theorem shared_minor {T t u v w d j : ℝ}
    (ht : 0 < T) (hs : T < 65*t)
    (hv : 0 ≤ v) (hu' : 2*u ≤ T) (hv' : 2*v ≤ T)
    (hd : 3*t^2 ≤ 4*d) (hj : j^2*d = u*v-w^2) :
    j^2 < 38^2 := by
  have h₁ : 4*(u*v-w^2) ≤ T^2 := by
    nlinarith [mul_le_mul hu' hv' (show 0 ≤ 2*v by positivity) ht.le, sq_nonneg w]
  have h₂ : 0 < d := by nlinarith
  apply lt_of_mul_lt_mul_right _ h₂.le
  nlinarith

theorem relation_minors (a b c d e f : ℤ) :
    (c*f-d*e)*a+(b*e-a*f)*c+(a*d-b*c)*e=0 ∧
    (c*f-d*e)*b+(b*e-a*f)*d+(a*d-b*c)*f=0 := by
  constructor <;> ring

theorem shared_specialization (Y Z : ℚ) :
    (1-0*Y)^2*Z^2-2*(1+0*Y)*(Y-0)*Z+(Y+0)^2=(Z-Y)^2 := by ring

theorem projected_rate {L ell : ℝ} (hL : 0 < L) (he : 1000000 ≤ ell)
    (hc : Real.log 256 ≤ 2*L/ell) :
    Real.log 256 + 4*L/65 + 518*L/ell < L/16 := by
  have h₂ : L/ell ≤ L/1000000 := div_le_div_of_nonneg_left hL.le (by norm_num) he
  rw [mul_div_assoc] at hc
  rw [mul_div_assoc 518]
  linarith

theorem projected_combine {M F J A : ℝ} (hm : 0 ≤ M) (hf : 1 ≤ F)
    (hj : J ≤ 48*M) (ha : A ≤ 34*M) :
    3*J + 6*(M+4*M+8*M)*F^2 + A ≤ 256*M*F^2 := by
  have e := mul_le_mul_of_nonneg_left (show 1 ≤ F^2 by nlinarith) hm
  linarith

theorem varying_minor {T t u v w d j k : ℝ}
    (ht : 0 < T) (hk : 0 < k) (hs : T < k*t)
    (hv : 0 ≤ v) (hu' : 2*u ≤ T) (hv' : 2*v ≤ T)
    (hd : 3*t^2 ≤ 4*d) (hj : j^2*d = u*v-w^2) :
    3*j^2 < k^2 := by
  have h₁ : 4*(u*v-w^2) ≤ T^2 := by
    nlinarith [mul_le_mul hu' hv' (show 0 ≤ 2*v by positivity) ht.le, sq_nonneg w]
  have hp : 0 < t := pos_of_mul_pos_right (ht.trans hs) hk.le
  apply lt_of_mul_lt_mul_right _ (sq_nonneg t)
  have hupp := mul_le_mul_of_nonneg_left hd (sq_nonneg j)
  have hlt := pow_lt_pow_left₀ hs ht.le (by decide : 2≠0)
  linarith only [h₁,hj,hupp,hlt]

theorem subpower_rate {L ell J : ℝ} (hL : 0 < L) (he : 0 < ell)
    (hJ : ell ≤ J) (hc : Real.log 256 ≤ 2*L/ell) :
    Real.log 256 + 4*L/J + 518*L/ell ≤ 524*L/ell := by
  have h := div_le_div_of_nonneg_left (show 0 ≤ 4*L by positivity) he hJ
  simp only [mul_div_assoc] at h hc ⊢
  linarith


section Coupling
variable {K : Type*} [Field K]

/-- The signed determinant of two rows of differentials and the
normal to the scaled sphere.  Clear the product (1+t^2)(1+u^2). -/
theorem tangent_split (t u a b c d : K) :
    u*(1+t^2)*(b-a*t)*(d+c*u) + t*(1+u^2)*(d-c*u)*(b+a*t)
      - (t+u)*(1-t*u)*(b+a*t)*(d+c*u)
    = 2*t*u*((b*t-a)*(d+c*u)+(d*u-c)*(b+a*t)) := by
  ring

theorem mobius_gap (a b t r : K) :
    (b*t-a)*(b+a*r)-(b*r-a)*(b+a*t)=(a^2+b^2)*(t-r) := by ring

theorem tangent_nonzero {a b c d : ℚ}
    (hx : 0 < a^2+b^2) (hy : 0 < c^2+d^2) :
    ¬ (∀ t u : ℚ, (b*t-a)*(d+c*u)+(d*u-c)*(b+a*t)=0) := by
  intro h
  have k (u : ℚ) : d+c*u=0 := by
    apply (mul_eq_zero.mp (show (a^2+b^2)*(d+c*u)=0 by
      linear_combination b*(h 1 u)-(b+a)*(h 0 u))).resolve_left hx.ne'
  have hd : d=0 := by simpa using k 0
  have hc : c=0 := by simpa [hd] using k 1
  simp [hc,hd] at hy

theorem third_sine {t u w : K} (h : w*(t+u)=1-t*u) :
    w*((1+t^2)*(1+u^2))=(t+u)*(1-t*u)*(1+w^2) := by
  linear_combination ((t+u)-w*(1-t*u))*h

theorem saturation_size {T S n I : ℝ} (ht : 0 < T)
    (hi : 0 ≤ I) (hi' : I ≤ 18) (hs : S ≤ T)
    (h : 3*T*n < 4225*(I^2*S)) :
    n < 456300 := by
  have h₁ : I^2*S ≤ I^2*T := mul_le_mul_of_nonneg_left hs (sq_nonneg I)
  have h₂ : I^2*T ≤ 18^2*T := mul_le_mul_of_nonneg_right (by nlinarith) ht.le
  apply lt_of_mul_lt_mul_left _ ht.le
  linarith

theorem resultant_size :
    8*(5*675^2)+2*12960+6 < (20000000 : ℕ) ∧
    25920*(20000000+15) < (10^12 : ℕ) := by norm_num
end Coupling

#print axioms tangent_split
#print axioms tangent_nonzero
#print axioms third_sine
#print axioms saturation_size
#print axioms resultant_size

#print axioms varying_minor
#print axioms subpower_rate
#print axioms odd_shortest
#print axioms no_four_large_directions
#print axioms shared_minor
#print axioms relation_minors
#print axioms shared_specialization
#print axioms projected_combine
#print axioms projected_rate

#print axioms invert_gaussian
#print axioms core_valuation
#print axioms one_unit
#print axioms sine_product
#print axioms high_triangle
#print axioms gaussian_short
#print axioms index_cut
#print axioms ray_floor
#print axioms shortest_norm
#print axioms complete_rate
#print axioms parametrization
#print axioms branch_disjoint
#print axioms chord_polynomial
end Cuboid.ShortLattice
