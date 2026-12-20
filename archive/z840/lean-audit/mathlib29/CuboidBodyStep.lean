import Mathlib.Tactic.Linarith

theorem bodyStep (x y z c : ℤ) (h : y ^ 2 + z ^ 2 = c ^ 2) :
    x ^ 2 + y ^ 2 + z ^ 2 = x ^ 2 + c ^ 2 := by
  nlinarith
