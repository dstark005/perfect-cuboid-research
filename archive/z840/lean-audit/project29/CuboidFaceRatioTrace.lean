import GaussianHeight

namespace Cuboid

theorem cuboid_face_ratio_curves {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    b ^ 4 - (2 * x * z) ^ 2 = (a + c) ^ 2 * (c - a) ^ 2 ∧
    ((a + c) ^ 2 - b ^ 2) ^ 2 - (2 * x * z) ^ 2 = (2 * (a + c) * y) ^ 2 ∧
    ((a + c) ^ 2 + b ^ 2) ^ 2 - (2 * x * z) ^ 2 = (2 * (a + c) * D) ^ 2 := by
  obtain ⟨_, _, _, _, _, _, _, h₁, h₂, h₃, hbody⟩ := h
  have hdiff : z ^ 2 - x ^ 2 = (a + c) * (c - a) := by linear_combination h₃ - h₁
  have hsum := congrArg (fun n : ℤ => n ^ 2) h₂
  have hdif := congrArg (fun n : ℤ => n ^ 2) hdiff
  dsimp only at hsum hdif
  have hfirst : b ^ 4 - (2 * x * z) ^ 2 = (a + c) ^ 2 * (c - a) ^ 2 := by
    linear_combination hdif - hsum
  refine ⟨hfirst, ?_, ?_⟩
  · linear_combination hfirst - 2 * (a + c) ^ 2 * (h₁ + h₃ - h₂)
  · linear_combination hfirst + 2 * (a + c) ^ 2 * (2 * hbody - h₁ - h₂ - h₃)


end Cuboid
