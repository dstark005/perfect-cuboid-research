import CuboidRotationForcing

/-!
Three fixed congruent-number curves for all four rotation tests.
The explicit twist calculation is independent of a height bound.
See research/cuboid_rotation_ranks.md for the arithmetic interpretation.
-/
namespace Cuboid.RotationRanks

/-- The paired cosines have square product at a perfect input. -/
theorem opposite {x y z g h : ℚ} (hg : g^2=x^2+z^2) (hh : h^2=x^2+y^2) :
    (g*h+y*z)*(g*h-y*z) = (x^2+y^2+z^2)*x^2 := by
  linear_combination h^2*hg + (x^2+z^2)*hh

/-- The common twist coefficients multiply to twice a square. -/
theorem gram {x y z f g h : ℚ} (hf : f^2=y^2+z^2)
    (hg : g^2=x^2+z^2) (hh : h^2=x^2+y^2) :
    2*(g*h+y*z)*(h*f+z*x)*(f*g+x*y) =
      (x^2+y^2+z^2)*(x*f+y*g+z*h)^2 := by
  have hy : g^2+y^2=x^2+y^2+z^2 := by linear_combination hg
  have hz : h^2+z^2=x^2+y^2+z^2 := by linear_combination hh
  have hx : f^2+x^2=x^2+y^2+z^2 := by linear_combination hf
  have core :
      (g*h+y*z)*(h*f+z*x)*(f*g+x*y)*2 =
      (g*h+y*z)^2*(f^2+x^2)+(h*f+z*x)^2*(g^2+y^2)+
      (f*g+x*y)^2*(h^2+z^2)-(f^2+x^2)*(g^2+y^2)*(h^2+z^2) := by ring
  rw [hx,hy,hz] at core
  have hs :
      (g*h+y*z)^2+(h*f+z*x)^2+(f*g+x*y)^2 =
      (x^2+y^2+z^2)^2+(x*f+y*g+z*h)^2 := by
    linear_combination (g^2+h^2-x^2)*hf + (y^2+z^2+h^2-y^2)*hg +
      (y^2+z^2+x^2+z^2-z^2)*hh
  linear_combination core + (x^2+y^2+z^2)*hs

/-- The same row class J occurs on both sides of the rotation.
Use A=(g+z)(h+y), C=gh+yz and B=(g-z)(h-y). -/
theorem row_descent {A B C x : ℚ} (h : A*B=x^4) (hc : A+B=2*C) :
    (A+x^2)^2=2*A*(C+x^2) ∧ (A-x^2)^2=2*A*(C-x^2) := by
  constructor <;> linear_combination A*hc - h

/-- c is the retained cosine, v the new complementary cosine.
The change in squared body is d up to scale. -/
theorem twist_row {c v d a m b : ℚ}
    (hc : c=m*a^2) (h : c*v*d=b^2) (ha : a ≠ 0) :
    m*d*v=(b/a)^2 := by
  rw [div_pow,eq_div_iff (pow_ne_zero 2 ha)]
  rw [hc] at h
  linear_combination h

/-- A rational non-2-torsion point on the indicated twist. -/
theorem curve_point {m v a w : ℚ}
    (hm : 0<m) (hv : 0<v) (hl : v<1)
    (ha : m*v=a^2) (hw : v^2+w^2=1) :
    let X := -m*v
    let Y := m*a*w
    Y^2=X^3-m^2*X ∧ Y ≠ 0 ∧ X= -a^2 := by
  have ha0 : a ≠ 0 := by
    intro e
    rw [e] at ha
    exact (mul_pos hm hv).ne' (by simpa using ha)
  have hw0 : w ≠ 0 := by
    intro e
    rw [e] at hw
    nlinarith [mul_pos hv (sub_pos.mpr hl)]
  dsimp
  refine ⟨?_,mul_ne_zero (mul_ne_zero hm.ne' ha0) hw0, by rw [← ha]; ring⟩
  linear_combination -m^2*w^2*ha + m^3*v*hw

/-- Conversely, at the level of one twist a rational point with
negative square abscissa gives the cosine and its rational sine. -/
theorem recover_circle {X Y a m : ℚ} (h : Y^2=X^3-m^2*X)
    (hx : X= -a^2) (hm : 0<m) (hy : Y ≠ 0) :
    let v := a^2/m
    0<v ∧ v<1 ∧ v^2+(Y/(m*a))^2=1 := by
  rw [hx] at h
  have ha : a ≠ 0 := by
    intro e
    rw [e] at h
    exact hy (sq_eq_zero_iff.mp (by simpa using h))
  have he : (a^2/m)^2+(Y/(m*a))^2=1 := by
    field_simp
    linear_combination h
  have hpos : 0 < a^2/m := by positivity
  refine ⟨hpos,?_,he⟩
  nlinarith [sq_pos_of_ne_zero (div_ne_zero hy (mul_ne_zero hm.ne' ha))]

/-- Map the point on E_(m*d) to E_m over a field with r²=d.
Conjugating r negates the image point. -/
theorem untwist {K : Type*} [Field K] {X Y m d r : K} (hr : r^2=d)
    (hd : d ≠ 0) (he : Y^2=X^3-(m*d)^2*X) :
    (Y/(r*d))^2=(X/d)^3-m^2*(X/d) ∧
    Y/((-r)*d)= -(Y/(r*d)) := by
  constructor
  · rw [div_pow,mul_pow,hr]
    field_simp
    linear_combination he
  · rw [neg_mul,div_neg_eq_neg_div]

#print axioms gram
#print axioms opposite
#print axioms row_descent
#print axioms twist_row
#print axioms curve_point
#print axioms recover_circle
#print axioms untwist


/-- If a linear combination is unchanged by the two sign changes, both
coefficients vanish. The application is in the rational vector space
of points modulo torsion after tensoring with the rationals. -/
theorem independent_mod_fixed {V : Type*} [AddCommGroup V] [Module ℚ V]
    {P Q : V} {a b : ℚ} (hp : P ≠ 0) (hq : Q ≠ 0)
    (hs : a • P + b • Q = -(a • P) + b • Q)
    (ht : a • P + b • Q = a • P + -(b • Q)) :
    a=0 ∧ b=0 := by
  have hu : (2*a) • P = 0 := by
    rw [mul_smul,two_smul]
    exact eq_neg_iff_add_eq_zero.mp (add_right_cancel hs)
  have hv : (2*b) • Q = 0 := by
    rw [mul_smul,two_smul]
    exact eq_neg_iff_add_eq_zero.mp (add_left_cancel ht)
  exact ⟨(mul_eq_zero.mp ((smul_eq_zero.mp hu).resolve_right hp)).resolve_left (by norm_num),
    (mul_eq_zero.mp ((smul_eq_zero.mp hv).resolve_right hq)).resolve_left (by norm_num)⟩

/-- If all nonsquare directions have the same nontrivial squarefree
representative, one of the three tests is forced to succeed. -/
theorem rank_forces {A B C a b c u v w : ℕ}
    (hA : A=a*u^2) (hB : B=b*v^2) (hC : C=c*w^2)
    (ha : 0<a) (hb : 0<b) (hc : 0<c)
    (hab : a ≠ 1 → b ≠ 1 → a=b) (hac : a ≠ 1 → c ≠ 1 → a=c)
    (hcop : ∀ p : ℕ, p.Prime → p ∣ A → p ∣ B → p ∣ C → False) :
    IsSquare A ∨ IsSquare B ∨ IsSquare C := by
  by_cases h1 : a=1
  · exact .inl ((isSquare_iff_exists_sq _).mpr ⟨u,by simpa [h1] using hA⟩)
  by_cases h2 : b=1
  · exact .inr (.inl ((isSquare_iff_exists_sq _).mpr ⟨v,by simpa [h2] using hB⟩))
  by_cases h3 : c=1
  · exact .inr (.inr ((isSquare_iff_exists_sq _).mpr ⟨w,by simpa [h3] using hC⟩))
  have ha1 : 1<a := by omega
  exact CompanionSieve.one_of_three (.inr (show a ∣ A from ⟨u^2,hA⟩))
    (.inr (show a ∣ B from ⟨v^2, by rw [hab h1 h2,hB]⟩))
    (.inr (show a ∣ C from ⟨w^2, by rw [hac h1 h3,hC]⟩))
    ha1 (fun p h _ => hcop p h)

/-- Half of the sum of the two distances below is the exponent for
a flipped row. The two unchosen flips sum to the third distance. -/
theorem paired_exponents {a b r s t : ℕ} (h : 2*a+s=r+t) (k : 2*b+r=s+t) :
    a+b=t := by omega

/-- Three denominators in one outgoing direction have exactly the
new factor in common. -/
theorem denominator_gcd (g a b c : ℕ) (hc : Nat.gcd a (Nat.gcd b c)=1) :
    Nat.gcd (g*a) (Nat.gcd (g*b) (g*c)) = g := by
  rw [Nat.gcd_mul_left,Nat.gcd_mul_left,hc,mul_one]

/-- B is the old factor, g the new one, K the product of the other
three. The exchange identity gives g B³ = N² + 4T², N = B K. -/
theorem window {B g K T : ℤ} (hB : 0<B) (hk : 0<K) (ht : T ≠ 0)
    (he : g*B^3=(B*K)^2+4*T^2) (hr : T^2 ≤ 2*(B*K)^2)
    (hi : B ≤ K) :
    K < g ∧ g*B ≤ 9*K^2 ∧ K^2 < g*B := by
  have hs : K^2 < g*B := by
    apply lt_of_mul_lt_mul_left _ (show 0 ≤ B^2 by positivity)
    nlinarith only [he,sq_pos_of_ne_zero ht]
  have hu : g*B ≤ 9*K^2 := by
    apply le_of_mul_le_mul_left _ (show 0 < B^2 by positivity)
    nlinarith only [he,hr]
  refine ⟨?_,hu,hs⟩
  by_contra! hh
  have h0 := mul_le_mul_of_nonneg_right hh hB.le
  nlinarith only [h0, hs, mul_le_mul_of_nonneg_left hi hk.le]

/-- Minimal B among four implies B³ ≤ K. This is the strongest
forced lower endpoint for the shared divisor. -/
theorem smallest_window {B g K : ℤ} (hk : 0<K) (hg : 0<g)
    (hs : K^2 < g*B) (hm : B^3 ≤ K) : K^5 < g^3 := by
  apply lt_of_mul_lt_mul_right _ hk.le
  calc
    K^5*K = (K^2)^3 := by ring
    _ < (g*B)^3 := by gcongr
    _ = g^3*B^3 := by ring
    _ ≤ g^3*K := mul_le_mul_of_nonneg_left hm (by positivity)

/-- Each directed overlap uses the outgoing factor of the first vertex
and the old factor of the second. -/
theorem directed_cycle (a b c x y z : ℤ) :
    (a*y)*(b*z)*(c*x)=(a*z)*(c*y)*(b*x) := by ring

#print axioms independent_mod_fixed
#print axioms rank_forces
#print axioms paired_exponents
#print axioms denominator_gcd
#print axioms window
#print axioms smallest_window
#print axioms directed_cycle


/-- Components of the rotated unit complex number before cancelling
the square of B. P+iS is the primitive input numerator. -/
theorem reverse_numerators {P S A Z B g K L : ℤ}
    (hP : B^2*A=(K^2-4*L^2)*P+4*K*L*S)
    (hS : B^2*Z=(K^2-4*L^2)*S-4*K*L*P)
    (hn : K^2+4*L^2=B*g) (hb : B ≠ 0) :
    (K^2-4*L^2)*Z+4*K*L*A=g^2*S := by
  apply mul_left_cancel₀ (pow_ne_zero 2 hb)
  linear_combination (K^2-4*L^2)*hS + 4*K*L*hP +
    (K^2+4*L^2+B*g)*S*hn

/-- Reduction of the reverse equation. Use K=C*M, L=C*u, g=C*Q'
and cancel C² first. The modular argument does not need Q coprime to Q'. -/
theorem residue_lift {M u g Q A Z S : ℤ}
    (h : (M^2-4*u^2)*Z+4*M*u*A=g^2*S)
    (ht : M^2+4*u^2=g*Q)
    (hc : IsCoprime (2*M) g) :
    g ∣ M*Z+2*u*A := by
  have hd : g ∣ (2*M)*(M*Z+2*u*A) := by
    exact ⟨g*S+Q*Z,by linear_combination h + Z*ht⟩
  exact hc.symm.dvd_of_dvd_mul_left hd

/-- At the smallest direction the signed residue uniquely recovers 2L.
This integer version uses strict inequalities instead of rounding. -/
theorem residue_unique {g K A Z a b : ℤ} (hA : IsCoprime A g)
    (ha : g ∣ K*Z+a*A) (hb : g ∣ K*Z+b*A)
    (hla : -g<2*a) (hua : 2*a<g) (hlb : -g<2*b) (hub : 2*b<g) :
    a=b := by
  have hd : g ∣ (a-b)*A := by
    rw [show (a-b)*A=K*Z+a*A-(K*Z+b*A) by ring]
    exact dvd_sub ha hb
  obtain ⟨t,ht⟩ := hA.symm.dvd_of_dvd_mul_right hd
  have hg : 0<g := by omega
  rcases lt_trichotomy t 0 with h | h | h
  · nlinarith only [ht,hla,hub,hg,show t ≤ -1 by omega]
  · rw [h,mul_zero] at ht
    exact sub_eq_zero.mp ht
  · nlinarith only [ht,hua,hlb,hg,show 1 ≤ t by omega]

theorem centered_bound {g K L : ℤ} (hk : 25 ≤ K) (h : K^5 < g^3)
    (hl : L^2 ≤ 2*K^2) : -g<2*(2*L) ∧ 2*(2*L)<g := by
  have hh : (8*K)^3 < g^3 := by
    calc
      (8*K)^3 = 512*K^3 := by ring
      _ ≤ K^2*K^3 := by gcongr; nlinarith
      _ = K^5 := by ring
      _ < g^3 := h
  have hg : 8*K < g := by
    by_contra! he
    have hpos : 0 < g := by
      by_contra! hg0
      have hh0 : g^3 ≤ 0 := by nlinarith [mul_nonpos_of_nonneg_of_nonpos (sq_nonneg g) hg0]
      have : 0<K^5 := by positivity
      omega
    exact hh.not_ge (pow_le_pow_left₀ hpos.le he 3)
  constructor <;> nlinarith

/-- The real part of the product of either pair of outgoing circle
coordinates, with one conjugated, recovers an old coordinate. -/
theorem cancel_common_angle {u v w z a b : ℚ}
    (h : a^2+b^2=1) :
    (u*a-v*b)*(w*a-z*b)+(u*b+v*a)*(w*b+z*a)=u*w+v*z ∧
    (u*b+v*a)*(w*a-z*b)-(u*a-v*b)*(w*b+z*a)=v*w-u*z := by
  constructor
  · linear_combination (u*w+v*z)*h
  · linear_combination (v*w-u*z)*h

#print axioms reverse_numerators
#print axioms residue_lift
#print axioms residue_unique
#print axioms centered_bound
#print axioms cancel_common_angle


/-- For a smallest starting direction the old factor lies strictly
below the fifth root of the new one. -/
theorem fifth_root {B g K : ℤ} (hb : 0<B) (hm : B^3 ≤ K)
    (hs : K^2 < g*B) : B^5<g := by
  apply lt_of_mul_lt_mul_right _ hb.le
  calc
    B^5*B = (B^3)^2 := by ring
    _ ≤ K^2 := pow_le_pow_left₀ (by positivity) hm 2
    _ < g*B := hs

theorem gaussian_radius {B C g n r : ℤ} (hc : 0<C) (hr : 0<r)
    (hb : B=C*r^2) (hg : g=C*n) (hsmall : B^5<g) :
    r^10 < n := by
  apply lt_of_mul_lt_mul_left _ hc.le
  have he : C ≤ C^5 := by
    have h1 : 1 ≤ C := by omega
    simpa using (pow_le_pow_right₀ h1 (show 1 ≤ 5 by decide))
  calc
    C*r^10 ≤ C^5*r^10 := mul_le_mul_of_nonneg_right he (by positivity)
    _ = B^5 := by rw [hb]; ring
    _ < C*n := by rwa [← hg]

/-- If gamma=a+ib, alpha=x+iy and Re(gamma*alpha²)=m²,
complete the square modulo n = norm(gamma). -/
theorem modular_square {a b x y m n : ℤ}
    (h : a*(x^2-y^2)-2*b*x*y=m^2) (hn : a^2+b^2=n) :
    (a*x-b*y)^2=a*m^2+n*y^2 := by
  linear_combination a*h+y^2*hn

/-- The first-coordinate weight H may be floor(sqrt n)+1.
The strict bound is what permits just one shortest vector. -/
theorem short_vector {n H r m : ℤ} (hn : 64<n) (hr : 0<r) (hh : 0<H)
    (h1 : n ≤ H^2) (h2 : H^2 ≤ 4*n) (h3 : r^10 < n)
    (hm : m^4 ≤ n*r^2) : (H*r+m^2)^2 < H*n := by
  have hn0 : 0<n := by omega
  have hs : 64*r^4 < n := by
    by_cases h : r=1
    · simpa [h] using hn
    have h6 : 64 ≤ r^6 := by
      have h' := pow_le_pow_left₀ (show (0:ℤ) ≤ 2 by decide) (show 2 ≤ r by omega) 6
      norm_num at h'
      exact h'
    exact lt_of_le_of_lt (show 64*r^4 ≤ r^10 by
      rw [show r^10=r^6*r^4 by ring]
      exact mul_le_mul_of_nonneg_right h6 (by positivity)) h3
  have h4 : 4*H*r^2 < n := by
    have z : (4*H*r^2)^2 < n^2 := by
      calc
        _ = 16*r^4*H^2 := by ring
        _ ≤ 16*r^4*(4*n) := mul_le_mul_of_nonneg_left h2 (by positivity)
        _ = 64*r^4*n := by ring
        _ < n^2 := by rw [sq n]; exact mul_lt_mul_of_pos_right hs hn0
    nlinarith
  have h5 : m^2 ≤ H*r := by
    have hu := hm.trans (mul_le_mul_of_nonneg_right h1 (sq_nonneg r))
    nlinarith [mul_pos hh hr]
  calc
    _ ≤ (H*r+H*r)^2 := by gcongr
    _ = H*(4*H*r^2) := by ring
    _ < H*n := mul_lt_mul_of_pos_left h4 hh

/-- Weighted complex Lagrange identity. Coordinates in order are
z=(a+ib,c+id), w=(e+if,g+ih). -/
theorem gaussian_lagrange (a b c d e f g h H : ℤ) :
    (H*(a^2+b^2)+c^2+d^2)*(H*(e^2+f^2)+g^2+h^2) =
    H*((a*g-b*h-c*e+d*f)^2+(a*h+b*g-c*f-d*e)^2) +
    (H*(a*e+b*f)+c*g+d*h)^2+(H*(b*e-a*f)+d*g-c*h)^2 := by ring

theorem no_independent_shorter {n H l s v u w : ℤ}
    (hh : 0<H) (hl : 0≤l) (hs : s≤l) (hc : l^2<H*n)
    (he : l*s=H*v+u^2+w^2) (hd : v=0 ∨ n≤v) : v=0 := by
  rcases hd with hz|hz
  · exact hz
  have ha := mul_le_mul_of_nonneg_left hs hl
  have hb := mul_le_mul_of_nonneg_left hz hh.le
  nlinarith [sq_nonneg u,sq_nonneg w]

/-- Once the angle is known the retained cosine has at most two
choices. The mixed coefficient is the observed complementary sine. -/
theorem inverse_quadratic {c v w t a : ℚ} (hu : v^2+w^2=1)
    (ha : a^2=c*v*(1-c*v)) (ht : t=a+c*w) :
    c^2-(v+2*t*w)*c+t^2=0 := by
  linear_combination (t+a-c*w)*ht + ha - c^2*hu

#print axioms fifth_root
#print axioms gaussian_radius
#print axioms modular_square
#print axioms short_vector
#print axioms gaussian_lagrange
#print axioms no_independent_shorter
#print axioms inverse_quadratic


/-- Real and imaginary components of conjugate(Theta)*beta², where
Theta=conjugate(pi)*beta and K-2iL=pi*beta. -/
theorem common_factor {a b u v K L : ℤ}
    (hr : a*u-b*v=K) (hi : a*v+b*u= -2*L) :
    let p := a*u+b*v
    let q := a*v-b*u
    p*(u^2-v^2)+q*(2*u*v)=(u^2+v^2)*K ∧
    p*(2*u*v)-q*(u^2-v^2)= -2*(u^2+v^2)*L ∧
    p^2+q^2=K^2+4*L^2 := by
  dsimp
  refine ⟨?_,?_,?_⟩
  · linear_combination (u^2+v^2)*hr
  · linear_combination (u^2+v^2)*hi
  · linear_combination (a*u-b*v+K)*hr + (a*v+b*u-2*L)*hi

#print axioms common_factor

end Cuboid.RotationRanks
