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

end Cuboid
