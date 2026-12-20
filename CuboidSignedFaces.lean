import CuboidEdgeSeparation

namespace Cuboid

/-- Homogeneous form of the monic split quintic. The order of its five
roots is immaterial. -/
def signedFaceQuintic (s b X : ℤ) : ℤ :=
  (X + b^2) * (X^2 - (s^2 - b^2)^2) * (X^2 - (s^2 + b^2)^2)

/-- Both signs of X give points on the very same curve. Independently
choosing the sign of c gives the sum and difference curves. -/
theorem signed_face_points {x y z a b c D : ℤ}
    (h : IsPerfect x y z a b c D) {e w : ℤ} (he : e^2 = 1) (hw : w^2 = 1) :
    let s := a + e*c
    let X := w*(2*x*z)
    signedFaceQuintic s b X = ((x+w*z) * (2*s*y) * (2*s*D))^2 := by
  obtain ⟨_, _, _, _, _, _, _, h₁, h₂, h₃, hbody⟩ := h
  let s := a + e*c
  let r := a - e*c
  let X := w*(2*x*z)
  have hd : s*r = x^2 - z^2 := by
    dsimp [s, r]
    linear_combination -h₁ + h₃ - c^2 * he
  have hs : s^2 + r^2 = 2*(a^2+c^2) := by
    dsimp [s,r]
    linear_combination 2*c^2 * he
  have hX : X^2 = (2*x*z)^2 := by
    dsimp [X]
    rw [mul_pow, hw, one_mul]
  have hb : X + b^2 = (x+w*z)^2 := by
    dsimp [X]
    linear_combination -h₂ - z^2 * hw
  have hfirst : b^4 - X^2 = s^2*r^2 := by
    rw [hX, ← mul_pow, hd, show b^4 = (b^2)^2 by ring, ← h₂]
    ring
  have hy : (s^2 - b^2)^2 - X^2 = (2*s*y)^2 := by
    linear_combination hfirst + s^2 * hs - 2*s^2*(h₁+h₃-h₂)
  have hD : (s^2 + b^2)^2 - X^2 = (2*s*D)^2 := by
    linear_combination hfirst + s^2 * hs + 2*s^2*(2*hbody-h₁-h₂-h₃)
  change signedFaceQuintic s b X = ((x+w*z) * (2*s*y) * (2*s*D))^2
  unfold signedFaceQuintic
  rw [hb, show X^2 - (s^2 - b^2)^2 = -(2*s*y)^2 by linear_combination -hy,
    show X^2 - (s^2 + b^2)^2 = -(2*s*D)^2 by linear_combination -hD]
  ring

theorem signed_face_origin (s b : ℤ) :
    signedFaceQuintic s b 0 = (b * (s^4 - b^4))^2 := by
  unfold signedFaceQuintic
  ring

/-- The coordinates t and t² of an integral on the central disk have
different parity behavior under t ↦ -t. This is the determinant after
t³ and the constant differential scalars have been removed. -/
theorem signed_face_central_det {F : Type*} [Field F] (a b c d : F) :
    (a+b)*(c-d) - (-a+b)*(c+d) = 2*(a*c-b*d) := by ring

/-- The two normalized slopes in the branch disks are unequal. -/
theorem signed_face_branch_det (a b : ℤ) :
    (1+4*a) ≠ -(1+4*b) := by omega

set_option maxHeartbeats 1000000 in
/-- An independent good-reduction check for m=7/4. -/
theorem signed_face_seven_four_mod19 :
    ∀ t : ZMod 19,
    (∃ y : ZMod 19, y^2 = 1+t) →
    (∃ y : ZMod 19, y^2 = 1-t) →
    (∃ y : ZMod 19, y^2 = 33^2-256*t^2) →
    (∃ y : ZMod 19, y^2 = 65^2-256*t^2) → t = 0 := by decide

/-- For either choice of sign in each ratio there is a common positive
signed sum S. Primitivity of (S,b,c) suffices for the cancellation bound. -/
theorem signed_face_cancellation {S b c G H : ℤ}
    (hS : 0 < S) (hG : G ∣ S) (hH : H ∣ S) (hb : G ∣ b) (hc : H ∣ c)
    (hprim : ∃ u v w : ℤ, u*S + v*b + w*c = 1) : G*H ≤ S := by
  obtain ⟨u,v,w,h⟩ := hprim
  have hcop : IsCoprime G H := by
    obtain ⟨k, hk⟩ := hG
    obtain ⟨r, hr⟩ := hb
    obtain ⟨s, hs⟩ := hc
    refine ⟨u*k+v*r,w*s,?_⟩
    rw [hk, hr, hs] at h
    linear_combination h
  exact Int.le_of_dvd hS (hcop.mul_dvd hG hH)

/-- The two largest faces b,c have little simultaneous cancellation.
Here G and H are the two cancellation factors, whose coprime product
divides the common signed face sum. -/
theorem signed_face_denominator_bound {x y z a b c D G H q r : ℤ}
    (h : IsPerfect x y z a b c D) (hxy : x ≤ y) (hyz : y ≤ z)
    (hG : 0 < G) (hH : 0 < H) (hbq : b = G*q) (hcr : c = H*r)
    (hshare : G*H ≤ a+b+c) : D < 4*q*r := by
  obtain ⟨hx, hy, hz, ha, hb, hc, hD, h₁, h₂, h₃, hbody⟩ := h
  have hxx := pow_le_pow_left₀ hx.le hxy 2
  have hyy := pow_le_pow_left₀ hy.le hyz 2
  have hab : a ≤ b := by
    by_contra! hh
    nlinarith [mul_pos (sub_pos.mpr hh) (add_pos ha hb)]
  have hDb : 2*D < 3*b := by
    by_contra! hh
    nlinarith [pow_le_pow_left₀ (show 0 ≤ 3*b by positivity) hh 2, sq_pos_of_pos hb]
  have hDc : 4*D < 5*c := by
    by_contra! hh
    nlinarith [pow_le_pow_left₀ (show 0 ≤ 5*c by positivity) hh 2, sq_pos_of_pos hc]
  have hsmall : D*(a+b+c) < 4*b*c := by
    nlinarith only [mul_lt_mul_of_pos_right hDb hc, mul_lt_mul_of_pos_right hDc hb,
      mul_le_mul_of_nonneg_left hab hD.le]
  apply lt_of_mul_lt_mul_right _ (mul_pos hG hH).le
  calc
    D*(G*H) ≤ D*(a+b+c) := mul_le_mul_of_nonneg_left hshare hD.le
    _ < 4*b*c := hsmall
    _ = 4*q*r*(G*H) := by rw [hbq, hcr]; ring

/-- The four linear forms in edge times opposite face yield a square
exactly when the body square does. No square body is assumed here. -/
theorem dual_face_product {x y z a b c : ℤ}
    (ha : x^2+y^2=a^2) (hb : x^2+z^2=b^2) (hc : y^2+z^2=c^2) :
    let A := z*a
    let B := y*b
    let C := x*c
    (A+B+C)*(A+B-C)*(A-B+C)*(-A+B+C) =
      4*(x*y*z)^2*(x^2+y^2+z^2) := by
  let A := z*a
  let B := y*b
  let C := x*c
  have hA : A^2 = z^2*(x^2+y^2) := by dsimp [A]; rw [mul_pow, ha]
  have hB : B^2 = y^2*(x^2+z^2) := by dsimp [B]; rw [mul_pow, hb]
  have hC : C^2 = x^2*(y^2+z^2) := by dsimp [C]; rw [mul_pow, hc]
  change (A+B+C)*(A+B-C)*(A-B+C)*(-A+B+C) = _
  calc
    _ = 4*A^2*B^2 - (A^2+B^2-C^2)^2 := by ring
    _ = _ := by rw [hA,hB,hC]; ring

theorem dual_face_difference {x y z a b : ℤ}
    (ha : x^2+y^2=a^2) (hb : x^2+z^2=b^2) :
    (z*a+y*b)*(z*a-y*b) = x^2*(z^2-y^2) := by
  linear_combination -z^2*ha + y^2*hb

/-- If the row has smaller allocation d at a body prime of exponent e,
the exponent remaining in the unique signed factor is twice e-d. -/
theorem dual_face_allocation_exponent (u e w : ℕ) (hd : min u w = min u e) :
    2*(u+e) - 2*min (2*u) (u+w) = 2*(e-min u e) := by omega

/-- Opposite edges of the gcd pattern impose opposite squareclasses of
the product of the other two opposite pairs. -/
theorem dual_face_cross_residues {F : Type*} [Field F]
    {a b c d e f r₀ r₁ r₂ r₃ : F}
    (h : a*b*c*r₀^2 = a*d*e*r₁^2 + b*d*f*r₂^2 + c*e*f*r₃^2) :
    (a = 0 → f ≠ 0 → r₃ ≠ 0 → IsSquare (-(b*e)*(c*d))) ∧
    (f = 0 → a ≠ 0 → r₁ ≠ 0 → IsSquare ((b*e)*(c*d))) := by
  constructor
  · intro ha hf hr
    rw [ha] at h
    have hh : b*d*r₂^2 + c*e*r₃^2 = 0 := by
      apply mul_left_cancel₀ hf
      linear_combination -h
    refine ⟨b*d*r₂/r₃, ?_⟩
    rw [← pow_two]
    field_simp [hr]
    linear_combination -b*d*hh
  · intro hf ha hr
    rw [hf] at h
    have hh : b*c*r₀^2 = d*e*r₁^2 := by
      apply mul_left_cancel₀ ha
      linear_combination h
    refine ⟨b*c*r₀/r₁, ?_⟩
    rw [← pow_two]
    field_simp [hr]
    linear_combination -b*c*hh

/-- The reciprocal edges supply three additional square equations,
one per partition of the four directions into two pairs. -/
theorem dual_face_edge_square (a b c d e f r₀ r₁ r₂ r₃ : ℤ) :
    (a*b*c*r₀^2)*(a*d*e*r₁^2) - (b*d*f*r₂^2)*(c*e*f*r₃^2) =
    (b*e)*(c*d)*((a*r₀*r₁)^2-(f*r₂*r₃)^2) := by ring

theorem dual_edge_from_semiperimeters (s₀ s₁ s₂ s₃ : ℤ)
    (hs : s₀ = s₁+s₂+s₃) :
    (s₀-s₃)^2 + (s₀-s₂)^2 - (s₀-s₁)^2 = 2*(s₀*s₁ - s₂*s₃) := by
  rw [hs]
  ring

#print axioms dual_face_edge_square
#print axioms dual_edge_from_semiperimeters
#print axioms dual_face_cross_residues
#print axioms dual_face_product
#print axioms dual_face_difference
#print axioms dual_face_allocation_exponent
#print axioms signed_face_points
#print axioms signed_face_origin
#print axioms signed_face_central_det
#print axioms signed_face_branch_det
#print axioms signed_face_seven_four_mod19
#print axioms signed_face_cancellation
#print axioms signed_face_denominator_bound

end Cuboid
