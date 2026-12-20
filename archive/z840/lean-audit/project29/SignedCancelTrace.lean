import Cuboid
import Mathlib.Tactic.LinearCombination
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

