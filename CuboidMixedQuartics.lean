import CuboidCosineSieve

namespace Cuboid.MixedQuartics

/-- Determinant coordinates for a binary linear form. -/
theorem det_linear (a b c d e f s t : ℚ) :
    (a*d-b*c)*(e*s+f*t) =
      (e*d-f*c)*(a*s+b*t)+(a*f-b*e)*(c*s+d*t) := by ring

/-- Divide by L₀⁴ to obtain the split cubic. P/L₀ is the abscissa.
    The hypotheses separate the two determinant identities from the twist. -/
theorem four_projection {L₀ L₁ L₂ L₃ d₀₁ d₀₂ d₀₃ d₂₁ d₃₁ K y : ℚ}
    (h₂ : d₀₁*L₂=d₂₁*L₀+d₀₂*L₁)
    (h₃ : d₀₁*L₃=d₃₁*L₀+d₀₃*L₁)
    (hy : y^2=K*L₀*L₁*L₂*L₃) :
    let P := K*d₀₂*d₀₃*L₁
    let r := -K*d₂₁*d₀₃
    let s := -K*d₃₁*d₀₂
    P*(P-r*L₀)*(P-s*L₀)*L₀=(K*d₀₁*d₀₂*d₀₃*y)^2 := by
  dsimp
  rw [mul_pow, hy]
  linear_combination
    -K^3*d₀₂^2*d₀₃^2*L₀*L₁*(d₃₁*L₀+d₀₃*L₁)*h₂ -
     K^3*d₀₂^2*d₀₃^2*L₀*L₁*d₀₁*L₂*h₃

/-- An elliptic point with nonzero ordinate lies outside the four branch points. -/
theorem affine_lift {P L r s Z : ℚ} (hL : L ≠ 0) (hZ : Z ≠ 0)
    (h : P*(P-r*L)*(P-s*L)*L=Z^2) :
    (Z/L^2)^2=(P/L)*(P/L-r)*(P/L-s) ∧ Z/L^2 ≠ 0 := by
  refine ⟨?_,div_ne_zero hZ (pow_ne_zero _ hL)⟩
  field_simp
  linear_combination -h

/-- The quotient at a root translated to zero, in cleared coordinates.
    New coordinates are (P/x, y*(x²-v)/x²). -/
theorem quotient {x y u v : ℚ} (h : y^2=x*(x^2+u*x+v)) :
    let P := x^2+u*x+v
    (y*(x^2-v))^2=P*(P^2-2*u*P*x+(u^2-4*v)*x^2)*x := by
  dsimp
  rw [mul_pow,h]
  ring

theorem swap_ratio {x g k D : ℚ} (h : D^2+x^2=g^2+k^2) :
    (D+g)*((x+g)+(k-D))=(x+k)*((x+g)-(k-D)) := by
  linear_combination -h

theorem swap_forms (A B s t : ℚ) :
    let S := A*s-B*t
    let T := B*s+A*t
    A*(T-S)-B*(T+S)=(A^2+B^2)*(t-s) ∧
    B*(T-S)+A*(T+S)=(A^2+B^2)*(t+s) := by
  dsimp
  exact ⟨by ring, by ring⟩

/-- Interpolate the seven normalized forms at the same two squared coordinates. -/
theorem interpolate {i j h t z c u v : ℚ}
    (hi : t+i*z=c*u^2) (hj : t+j*z=c*v^2) :
    (i-j)*z=c*(u-v)*(u+v) ∧
    (i-j)*(t+h*z)=c*((h-j)*u^2+(i-h)*v^2) := by
  constructor
  · linear_combination hi-hj
  · linear_combination (h-j)*hi+(i-h)*hj

theorem split_pair (p q u v : ℚ) :
    (p*u-q*v)*(p*u+q*v)=p^2*u^2-q^2*v^2 := by ring

theorem quadratic_change (a b c d e f u v : ℚ) :
    let I := a*u+b*v
    let J := c*u+d*v
    (e*d^2+f*c^2)*I^2-2*(e*b*d+f*a*c)*I*J+(e*b^2+f*a^2)*J^2 =
      (a*d-b*c)^2*(e*u^2+f*v^2) := by dsimp; ring

/-- The second lift needs only a rational two-torsion point.
    The abscissa is P/I and the ordinate K*c₂*D*y/I². -/
theorem second_projection {I J c₀ c₁ c₂ K D y Q : ℚ}
    (hq : c₀*I^2+c₁*I*J+c₂*J^2=D^2*Q)
    (hy : y^2=K*I*J*Q) :
    let P := K*c₂*J
    P*(P^2+K*c₁*P*I+K^2*c₀*c₂*I^2)*I=(K*c₂*D*y)^2 := by
  dsimp
  rw [mul_pow (K*c₂*D) y, hy]
  linear_combination K^3*c₂^2*I*J*hq

theorem four_classes {K L₀ L₁ L₂ L₃ k₀ k₁ k₂ k₃ u₀ u₁ u₂ u₃ w : ℚ}
    (h₀ : L₀=k₀*u₀^2) (h₁ : L₁=k₁*u₁^2)
    (h₂ : L₂=k₂*u₂^2) (h₃ : L₃=k₃*u₃^2)
    (hw : K*k₀*k₁*k₂*k₃=w^2) :
    (w*u₀*u₁*u₂*u₃)^2=K*L₀*L₁*L₂*L₃ := by
  rw [h₀,h₁,h₂,h₃]
  linear_combination -(u₀*u₁*u₂*u₃)^2*hw

theorem nonsplit_affine {I P U V Z : ℚ} (hi : I ≠ 0) (hz : Z ≠ 0)
    (h : P*(P^2+U*P*I+V*I^2)*I=Z^2) :
    (Z/I^2)^2=(P/I)*((P/I)^2+U*(P/I)+V) ∧ Z/I^2 ≠ 0 := by
  refine ⟨?_,div_ne_zero hz (pow_ne_zero _ hi)⟩
  field_simp
  linear_combination -h

/-- The two extra allocations at 256/16385. Only three entries are needed. -/
theorem mod_five :
    (∀ u v : ZMod 5, u^2 ≠ 0 → u^2 ≠ 2*v^2) ∧
    (∀ u v : ZMod 5, u^2 ≠ 0 → 2*u^2 ≠ v^2) := by decide

/-- Integrality on the short model forces the denominator form to
    divide the product of its three determinants times the twist. -/
theorem torsion_divisor {L M a b c d s t u v K N : ℤ}
    (hl : L=a*s+b*t) (hm : M=c*s+d*t) (hp : u*s+v*t=1)
    (hi : L*N=K*M) : L ∣ K*(a*d-b*c) := by
  refine ⟨K*(d*u-c*v)+N*(b*(-u)+a*v), ?_⟩
  rw [hl] at hi ⊢
  rw [hm] at hi
  linear_combination -K*(a*d-b*c)*hp+(b*u-a*v)*hi

theorem remove_coprime {L C G u v : ℤ} (h : L ∣ C*G) (hg : u*G+v*L=1) :
    L ∣ C := by
  obtain ⟨w, hw⟩ := h
  refine ⟨u*w+v*C, ?_⟩
  linear_combination u*hw-C*hg

theorem two_small_forms {s t H : ℤ} (ht : 0 ≤ t) (hst : t ≤ s)
    (h : (s ≤ H ∨ t ≤ H ∨ s+t ≤ H) ∧
         (s ≤ H ∨ s+t ≤ H ∨ s-t ≤ H)) : t ≤ H ∧ s ≤ 2*H := by omega

theorem scale_bound {s t B D : ℤ}
    (ht : 0 ≤ t) (hs : t ≤ s) (hb : 0 ≤ B)
    (hD : D ≤ B*(s^2+t^2))
    (h₁ : t ≤ 144*B^4) (h₂ : s ≤ 2*(144*B^4)) :
    D ≤ 103680*B^9 := by
  have p := pow_le_pow_left₀ (ht.trans hs) h₂ 2
  have q := pow_le_pow_left₀ ht h₁ 2
  calc
    D ≤ B*((2*(144*B^4))^2+(144*B^4)^2) :=
      hD.trans (mul_le_mul_of_nonneg_left (add_le_add p q) hb)
    _ = _ := by ring

#print axioms torsion_divisor
#print axioms two_small_forms
#print axioms remove_coprime
#print axioms scale_bound
#print axioms four_classes
#print axioms nonsplit_affine
#print axioms mod_five
#print axioms four_projection
#print axioms affine_lift
#print axioms quotient
#print axioms interpolate
#print axioms second_projection

end Cuboid.MixedQuartics
