import CuboidLinkedBlocks

namespace Cuboid.CosineSieve

theorem linked {x y z g k : ℚ} (hg : g^2+y^2=1) (hk : k^2+z^2=1)
    (hb : x^2+y^2+z^2=1) :
    let c := g*k+y*z
    let v := g*k-y*z
    c*v=x^2 ∧ 1-c^2=(y*k-z*g)^2 ∧ 1-v^2=(y*k+z*g)^2 ∧
    (1+c)*(1+v)=(g+k)^2 ∧ (1-c)*(1-v)=(g-k)^2 := by
  dsimp
  refine ⟨?_,?_,?_,?_,?_⟩
  · linear_combination k^2*hg+(1-y^2)*hk-hb
  · linear_combination -(k^2+z^2)*hg-hk
  · linear_combination -(k^2+z^2)*hg-hk
  · linear_combination (k^2-1)*hg-y^2*hk
  · linear_combination (k^2-1)*hg-y^2*hk

/-- A direct construction of the two rational abscissas. No descent theorem
or rank bound is required for the integer eight-form sieve. -/
theorem direct_rotation {x g k D : ℤ} (h : D^2+x^2=g^2+k^2) :
    (D+k)*(k-D)+(x+g)^2=2*x*(x+g) ∧
    D*(D+k)+x*(x+g)=g*(g+x)+k*(k+D) := by
  exact ⟨by linear_combination -h, by linear_combination h⟩

theorem direct_fraction {x g k D : ℤ} (h : D^2+x^2=g^2+k^2) :
    (x*(D+k)-D*(x+g))*(x+g)=(D*(D+k)+x*(x+g))*(k-D) := by
  linear_combination D*h

theorem first_square {x y g k D : ℤ} (hg : g^2+y^2=D^2) (hk : x^2+y^2=k^2) :
    ((D+k)^2-(x+g)^2)*((D+g)*(x+k))=(y*(D+g+x+k))^2 := by
  linear_combination -((D+g)*(x+k)+(x+k)^2)*hg-((D+g)*(x+k)+(D+g)^2)*hk

theorem second_square {x y g k D : ℤ} (hg : g^2+y^2=D^2) (hk : x^2+y^2=k^2) :
    ((k-D)^2-(x+g)^2)*((D+g)*(x+k))= -((D+g)*(x+k)-y^2)^2 := by
  linear_combination (k^2-x^2-(D+g)*(x+k))*hg+(y^2-(D+g)*(x+k))*hk

theorem class_product {x y z g k D : ℤ} (hg : g^2+y^2=D^2)
    (hk : k^2+z^2=D^2) (hb : x^2+y^2+z^2=D^2) :
    let C := g*k+y*z
    ((D+g)*(D+k)+y*z)^2=2*(D+g)*(D+k)*(D^2+C) ∧
    ((x+g)*(x+k)+y*z)^2=2*(x+g)*(x+k)*(x^2+C) ∧
    (D^2+C)*(x^2+C)=C*(g+k)^2 := by
  dsimp
  refine ⟨?_,?_,?_⟩
  · linear_combination (D^2-k^2)*hg+y^2*hk
  · linear_combination -(k^2-x^2)*(hg-hb)-z^2*(hk-hb)
  · linear_combination -(k^2+g*k+y*z)*hg-(D^2-y^2+g*k+y*z)*hk+
      (D^2+g*k+y*z)*hb

theorem inverse_content (A B s t : ℤ) :
    A*(A*s-B*t)+B*(B*s+A*t)=(A^2+B^2)*s ∧
    A*(B*s+A*t)-B*(A*s-B*t)=(A^2+B^2)*t := by
  exact ⟨by ring,by ring⟩

theorem content_divides (A B s t e i j : ℤ) (bez : i*s+j*t=1)
    (hs : e ∣ A*s-B*t) (ht : e ∣ B*s+A*t) : e ∣ A^2+B^2 := by
  have h := dvd_add (dvd_mul_of_dvd_right hs (i*A-j*B)) (dvd_mul_of_dvd_right ht (i*B+j*A))
  convert h using 1
  linear_combination -(A^2+B^2)*bez

theorem rotated_norm (A B s t : ℤ) :
    (A*s-B*t)^2+(B*s+A*t)^2=(A^2+B^2)*(s^2+t^2) := by ring

theorem row_recover {A B s t x D g k w : ℤ}
    (hx : x=w*A) (hd : D=w*B) (h : D^2+x^2=g^2+k^2)
    (hp : (x+g)*s=(D+k)*t) (ht : t≠0) (hn : x+g≠0) :
    let S := A*s-B*t
    let T := B*s+A*t
    let N := s^2+t^2
    N*(x+g)=2*w*t*T ∧ N*(D+k)=2*w*s*T ∧
    N*(D-k)= -2*w*t*S ∧ N*(g-x)= -2*w*s*S := by
  dsimp
  have hq : (x+g)^2+(D+k)^2=2*(D*(D+k)+x*(x+g)) := by
    linear_combination -h
  have e : (s^2+t^2)*(x+g)=2*w*t*(B*s+A*t) := by
    apply mul_left_cancel₀ hn
    linear_combination ((x+g)*s+(D+k)*t-2*D*t)*hp+t^2*hq+
      2*t*(x+g)*(s*hd+t*hx)
  have e' : (s^2+t^2)*(D+k)=2*w*s*(B*s+A*t) := by
    apply mul_left_cancel₀ ht
    linear_combination s*e-(s^2+t^2)*hp
  refine ⟨e,e',?_,?_⟩
  · linear_combination -e'+2*(s^2+t^2)*hd
  · linear_combination e-2*(s^2+t^2)*hx

theorem pair_rotation (A B s t : ℤ) :
    (A*s-B*t)+(B*s+A*t)=A*(s+t)+B*(s-t) ∧
    (A*s-B*t)-(B*s+A*t)=A*(s-t)-B*(s+t) := by
  exact ⟨by ring,by ring⟩

/-- When a coefficient has valuation one the paired forms cannot both
vanish to order at least two.  The complementary form is a unit. -/
theorem simple_coefficient {p A B s t : ℤ} (hp : Prime p)
    (ha : p ∣ A) (hA : ¬p^2 ∣ A) (hs : ¬p ∣ s)
    (ht : p^2 ∣ t) (hrot : p^2 ∣ A*s+B*t) : False := by
  obtain ⟨q,hq⟩ := ha
  have h : p^2 ∣ A*s := by
    have hh := dvd_sub hrot (dvd_mul_of_dvd_right ht B)
    simpa using hh
  rw [hq,pow_two,mul_assoc] at h
  have hd := (mul_dvd_mul_iff_left hp.ne_zero).mp h
  have hq' := (hp.dvd_or_dvd hd).resolve_right hs
  exact hA (by rw [hq,pow_two]; exact mul_dvd_mul_left p hq')

theorem twist_point {m c t h : ℚ} (ht : t^2=m*c) (hh : h^2=1-c^2) :
    (m*t*h)^2=(-m*c)^3-m^2*(-m*c) := by
  rw [mul_pow,mul_pow,ht,hh]
  ring

theorem translated {m c : ℚ} (hm : m≠0) (hc : c≠0) :
    -m^2 / (-m*c)=m/c := by field_simp

section Group
variable {G H : Type*} [AddCommGroup G] [AddCommGroup H]

theorem split_halves (P Q W : G) (h : P-Q=W+W) :
    ∃ U V : G, U+V=P ∧ U-V=Q := by
  refine ⟨Q+W,W,?_,by abel⟩
  calc
    Q+W+W = Q+(W+W) := by abel
    _ = P := by rw [← h]; abel

theorem incompatible_odd (ρ : G →+ H) (P Q : G) (a b : ℤ)
    (ha : a%2=1) (hp : ρ P+ρ P=0) (hne : ρ P≠0)
    (hq : ρ Q=0) (he : a • P=b • Q) : False := by
  have h := congrArg ρ he
  rw [map_zsmul,map_zsmul,hq,smul_zero,LinkedBlocks.odd_on_two _ hp _ ha] at h
  exact hne h

theorem same_coset (ρ : G →+ H) (P Q : G)
    (h : ρ P=ρ Q) (ht : ∀ T : G, T+T=0 → ρ T=0 → T=0)
    (hp : ∀ T : G, T+T=0 → ρ P≠ρ T)
    (hexp : ∀ a : H, a+a=0)
    (W S T : G) (a b : ℤ) (hs : S+S=0) (hu : T+T=0)
    (he : P=a • W+S) (hf : Q=b • W+T) :
    a%2=1 ∧ b%2=1 ∧ S=T := by
  have aux : ∀ (n : ℤ) (U : G), U+U=0 → ρ P=ρ (n • W+U) → n%2=1 := by
    intro n U hU e
    by_contra hn
    apply hp U hU
    rw [map_add,map_zsmul,show n=2*(n/2) by omega,mul_comm,mul_zsmul,
      two_zsmul,hexp,smul_zero,zero_add] at e
    exact e
  have ha := aux a S hs (congrArg ρ he)
  have hb := aux b T hu (h.trans (congrArg ρ hf))
  refine ⟨ha,hb,sub_eq_zero.mp (ht (S-T) ?_ ?_)⟩
  · rw [show S-T+(S-T)=S+S-(T+T) by abel,hs,hu,sub_zero]
  · rw [he,hf,map_add,map_add,map_zsmul,map_zsmul,
      LinkedBlocks.odd_on_two _ (hexp _) _ ha,
      LinkedBlocks.odd_on_two _ (hexp _) _ hb] at h
    rw [map_sub,add_left_cancel h,sub_self]

end Group

/-- The x coordinates of the sum and difference, using the chord formulas. -/
theorem chord_product {m a b s t : ℚ}
    (hs : s^2=a^3-m^2*a) (ht : t^2=b^3-m^2*b) (hab : a≠b) :
    (((s-t)/(a-b))^2-a-b)*(((s+t)/(a-b))^2-a-b) =
      ((a*b+m^2)/(a-b))^2 := by
  have h := sub_ne_zero.mpr hab
  field_simp
  ring_nf
  simp only [show s^4=(s^2)^2 by ring, show t^4=(t^2)^2 by ring, hs, ht]
  ring

theorem oriented {m a b R : ℚ} (hm : m≠0) (hab : a≠b)
    (h : ((a*b+m^2)/(a-b))^2=m^2*R^2) :
    (a/m)*(b/m)+1=R*(a/m-b/m) ∨ (a/m)*(b/m)+1=(-R)*(a/m-b/m) := by
  have hn := sub_ne_zero.mpr hab
  rw [← mul_pow, sq_eq_sq_iff_eq_or_eq_neg] at h
  rcases h with h|h
  · left; field_simp at h ⊢; linarith
  · right; field_simp at h ⊢; linarith

section
variable {K : Type*} [Field K]

theorem at_collision (a b c d r : K)
    (h : a*b+c*d=r*(a*d-b*c)) (hr : r^2+1=0) :
    a+r*c=0 ∨ b-r*d=0 := by
  apply mul_eq_zero.mp
  linear_combination h-c*d*hr

theorem projective_image (a b c d r : K)
    (h : a*b+c*d=r*(a*d-b*c)) :
    (a+r*c)*b=(r*a-c)*d := by linear_combination h

theorem pole (a b c d r : K) (hc : c=0) (ha : a≠0)
    (h : a*b+c*d=r*(a*d-b*c)) : b=r*d := by
  apply mul_left_cancel₀ ha
  rw [hc] at h
  linear_combination h

theorem at_plus (c v : K) (h : c*v=1) :
    (1+c)*(1+v)*c=(1+c)^2 ∧ (1-c)*(1-v)*c= -(1-c)^2 := by
  constructor
  · linear_combination (1+c)*h
  · linear_combination (c-1)*h

theorem at_minus (c v : K) (h : c*v= -1) :
    (1+c)*(1-v)*c=(1+c)^2 := by linear_combination -(1+c)*h

end

theorem gp_prime (u v w : ℤ) (hu : u<0) (hv : 0≤v) (hw : 0≤w)
    (h : u+v=2*w) : 0<v := by omega

theorem gp_middle (u v w : ℤ) (hu : u<0) (hv : 0≤v) (hw : 0≤w)
    (h : v+w=2*u) : False := by omega

theorem gp_index (j n : ℕ) (hj : 0<j) (hn : j<n) (hd : n ∣ 2*j) :
    n=2*j := by
  obtain ⟨k,hk⟩ := hd
  by_cases h : k≤1
  · interval_cases k <;> simp_all
  · have := Nat.mul_le_mul_left n (show 2≤k by omega)
    omega

theorem gp_depth (v w : ℤ) (even : w%2=0) (h : v-2+v=2*w) (hv : v%2=0) :
    False := by omega

/-- Classes of the three cosines multiply to [2].  If the product of the
three flat classes avoids both [1] and [2], one mismatch has odd support. -/
theorem mandatory_mismatch {G : Type*} [AddCommGroup G]
    (x y z a b c t : G) (ht : t+t=0)
    (h : a+b+c=t) (hne : x+y+z≠0) (hnt : x+y+z≠t) :
    (x≠a ∧ x≠a+t) ∨ (y≠b ∧ y≠b+t) ∨ (z≠c ∧ z≠c+t) := by
  by_contra! hu
  have hx : x=a ∨ x=a+t := or_iff_not_imp_left.mpr hu.1
  have hy : y=b ∨ y=b+t := or_iff_not_imp_left.mpr hu.2.1
  have hz : z=c ∨ z=c+t := or_iff_not_imp_left.mpr hu.2.2
  rcases hx with hx|hx <;> rcases hy with hy|hy <;> rcases hz with hz|hz <;>
    rw [hx,hy,hz] at hne hnt
  · exact hnt h
  · apply hne; rw [← add_assoc,h,ht]
  · apply hne; rw [show a+(b+t)+c=a+b+c+t by abel,h,ht]
  · apply hnt; rw [show a+(b+t)+(c+t)=a+b+c+(t+t) by abel,h,ht,add_zero]
  · apply hne; rw [show a+t+b+c=a+b+c+t by abel,h,ht]
  · apply hnt; rw [show a+t+b+(c+t)=a+b+c+(t+t) by abel,h,ht,add_zero]
  · apply hnt; rw [show a+t+(b+t)+c=a+b+c+(t+t) by abel,h,ht,add_zero]
  · apply hne; rw [show a+t+(b+t)+(c+t)=a+b+c+(t+t)+t by abel,h,ht,add_zero,ht]

end Cuboid.CosineSieve

open Cuboid.CosineSieve
#print axioms linked
#print axioms direct_rotation
#print axioms direct_fraction
#print axioms first_square
#print axioms second_square
#print axioms class_product
#print axioms inverse_content
#print axioms content_divides
#print axioms rotated_norm
#print axioms row_recover
#print axioms pair_rotation
#print axioms simple_coefficient
#print axioms twist_point
#print axioms translated
#print axioms split_halves
#print axioms incompatible_odd
#print axioms same_coset
#print axioms chord_product
#print axioms oriented
#print axioms at_collision
#print axioms projective_image
#print axioms pole
#print axioms at_plus
#print axioms at_minus
#print axioms gp_prime
#print axioms gp_middle
#print axioms gp_index
#print axioms gp_depth
#print axioms mandatory_mismatch
