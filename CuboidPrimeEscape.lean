import Cuboid
import Mathlib.Algebra.Order.Ring.Abs
import Mathlib.RingTheory.Coprime.Lemmas
import Mathlib.RingTheory.Int.Basic
import Mathlib.Tactic.LinearCombination

/-!
The last square test on a primitive Euler brick can fail only at primes
outside an arbitrarily prescribed finite set and all six length supports
simultaneously. This is a limitation on tests for a square, not a solution
of the perfect cuboid problem.
-/

namespace Cuboid

private theorem avoid_between (s : ℤ) (hs : 40000 ≤ s) :
    ¬ ∃ d : ℤ, d^2 = (s+1)^4 + 64*s*(s-1)^2 := by
  let l := s^2 + 34*s - 639
  have hl : 0 ≤ l := by dsimp [l]; nlinarith
  have lower : l^2 < (s+1)^4 + 64*s*(s-1)^2 := by
    dsimp [l]
    linarith only [hs]
  have upper : (s+1)^4 + 64*s*(s-1)^2 < (l+1)^2 := by
    dsimp [l]
    nlinarith only [hs, mul_nonneg (show 0 ≤ s by omega) (show 0 ≤ s-40000 by omega)]
  rintro ⟨d, hd⟩
  rcases le_or_gt |d| l with h | h
  · linarith only [hd, lower, sq_abs d, pow_le_pow_left₀ (abs_nonneg d) h 2]
  · linarith only [hd, upper, sq_abs d,
      pow_le_pow_left₀ (show 0 ≤ l+1 by omega) (show l+1 ≤ |d| by omega) 2]

private theorem avoid_coprime {a b c K L : ℤ}
    (h : IsCoprime (4*a*b) c) (he : K = c^4 + (4*a*b)^2)
    (hL : 16*L = (4*a*b)^3*c^4*(16*c^8-K^2)) : IsCoprime K L := by
  have hab : IsCoprime K (4*a*b) := by
    rw [he, sq, IsCoprime.add_mul_left_left_iff]
    exact h.symm.pow_left
  have hc : IsCoprime K c := by
    rw [he, show c^4 + (4*a*b)^2 = (4*a*b)^2 + c*c^3 by ring,
      IsCoprime.add_mul_left_left_iff]
    exact h.pow_left
  have htwo : IsCoprime K 2 :=
    hab.of_isCoprime_of_dvd_right ⟨2*a*b, by ring⟩
  have hlast : IsCoprime K (16*c^8-K^2) := by
    rw [show 16*c^8-K^2 = 2^4*c^8+K*(-K) by ring, IsCoprime.add_mul_left_right_iff]
    exact htwo.pow_right.mul_right hc.pow_right
  have hall : IsCoprime K (16*L) := by
    rw [hL]
    exact (hab.pow_right.mul_right hc.pow_right).mul_right hlast
  exact hall.of_isCoprime_of_dvd_right (dvd_mul_left _ _)

private theorem avoid_formulas (a b c : ℤ) (hab : a^2+b^2 = c^2)
    (h4 : IsCoprime (4*a*b) c) :
    let x := a*(4*b^2-c^2)
    let y := b*(c^2-4*a^2)
    let z := 4*a*b*c
    let d := c^3
    let e := a*(4*b^2+c^2)
    let f := b*(4*a^2+c^2)
    let K := c^4+(4*a*b)^2
    IsCoprime K (x*y*z*d*e*f) ∧ x^2+y^2 = d^2 ∧ x^2+z^2 = e^2 ∧
    y^2+z^2 = f^2 ∧ x^2+y^2+z^2 = c^2*K := by
  intro x y z d e f K
  have hxy : x*y = a*b*(4*c^4-K) := by
    dsimp only [x,y,K]
    linear_combination 4*a*b*c^2*hab
  have hef : e*f = a*b*(4*c^4+K) := by
    dsimp only [e,f,K]
    linear_combination 4*a*b*c^2*hab
  have hface : x^2+y^2 = d^2 := by
    dsimp only [x,y,d]
    linear_combination (16*a^2*b^2+c^4)*hab
  refine ⟨?_,hface,?_,?_,?_⟩
  · refine avoid_coprime h4 (show K = c^4+(4*a*b)^2 from rfl) ?_
    rw [mul_assoc (x*y*z*d) e f, hxy, hef]
    dsimp only [z,d]
    ring
  · dsimp only [x,z,e]; ring
  · dsimp only [y,z,f]; ring
  · rw [hface]; dsimp only [d,z,K]; ring

set_option maxHeartbeats 600000 in
/-- For every positive modulus and every lower bound, all three faces
can be exact, with the body sum congruent to 1, yet nonsquare. In addition,
after removing c², the nonsquare factor K is coprime to the modulus and
to the product of the six given lengths. Coprimality of x with the xy
diagonal implies primitivity. -/
theorem body_square_escapes (M B : ℤ) (hM : 0 < M) :
    ∃ x y z d e f c K : ℤ,
    0 < x ∧ 0 < y ∧ 0 < z ∧ 0 < d ∧ 0 < e ∧ 0 < f ∧ B < d ∧ IsCoprime x d ∧
    x^2+y^2 = d^2 ∧ x^2+z^2 = e^2 ∧ y^2+z^2 = f^2 ∧
    x^2+y^2+z^2 = c^2*K ∧ 0 < c ∧ (x^2+y^2+z^2) ≡ 1 [ZMOD M] ∧
    IsCoprime K (M*(x*y*z*d*e*f)) ∧ ¬ ∃ D : ℤ, D^2 = x^2+y^2+z^2 := by
  let k := M*(100+|B|)
  let t := 2*k
  let a := 2*t
  let b := t^2-1
  let c := t^2+1
  let x := a*(4*b^2-c^2)
  let y := b*(c^2-4*a^2)
  let z := 4*a*b*c
  let d := c^3
  let e := a*(4*b^2+c^2)
  let f := b*(4*a^2+c^2)
  let K := c^4+(4*a*b)^2
  have hk : 100+|B| ≤ k := by
    dsimp [k]
    nlinarith only [show 1 ≤ M by omega, abs_nonneg B]
  have hB := abs_nonneg B
  have haB := le_abs_self B
  have ht : 200 ≤ t := by dsimp [t]; omega
  have ht' : 0 < t := by omega
  have ht2 : 40000 ≤ t^2 := by nlinarith
  have pa : 0 < a := by dsimp [a]; positivity
  have pb : 0 < b := by dsimp [b]; omega
  have pc : 0 < c := by dsimp [c]; positivity
  have p₁ : 0 < 4*b^2-c^2 := by
    dsimp [b,c]
    nlinarith only [ht2, mul_nonneg (sq_nonneg t) (show 0 ≤ t^2-40000 by omega)]
  have p₂ : 0 < c^2-4*a^2 := by
    dsimp [a,c]
    nlinarith only [ht2, mul_nonneg (sq_nonneg t) (show 0 ≤ t^2-40000 by omega)]
  have bd : B < d := by
    have bc : B < c := by
      have : B < t := by dsimp [t]; omega
      dsimp [c]
      nlinarith
    have hc2 : 0 ≤ c^2-1 := by nlinarith
    exact lt_of_lt_of_le bc (show c ≤ c^3 by nlinarith only [mul_nonneg pc.le hc2])
  have htC : IsCoprime t c := ⟨-t,1,by dsimp [c]; ring⟩
  have h2 : IsCoprime 2 c := ⟨-k*t,1,by dsimp [c,t]; ring⟩
  have hx : IsCoprime x c := by
    rw [show x = 2^5*t+c*(2*t*(3*t^2-13)) by dsimp [x,a,b,c]; ring,
      IsCoprime.add_mul_left_left_iff]
    exact h2.pow_left.mul_left htC
  have h4 : IsCoprime (4*a*b) c := by
    rw [show 4*a*b = -(2^4*t)+c*(8*t) by dsimp [a,b,c]; ring,
      IsCoprime.add_mul_left_left_iff]
    exact (h2.pow_left.mul_left htC).neg_left
  have hab : a^2+b^2 = c^2 := by dsimp [a,b,c]; ring
  obtain ⟨hK,hface,he1,he2,he⟩ := avoid_formulas a b c hab h4
  change x^2+y^2+z^2 = c^2*K at he
  have hm : M ∣ t := ⟨2*(100+|B|),by dsimp [t,k]; ring⟩
  have hc : c ≡ 1 [ZMOD M] := by
    apply Int.modEq_iff_dvd.mpr
    dsimp [c]
    rw [show 1-(t^2+1) = t*(-t) by ring]
    exact dvd_mul_of_dvd_left hm _
  have ha : 4*a*b ≡ 0 [ZMOD M] := by
    apply Int.modEq_iff_dvd.mpr
    rw [show 0-4*a*b = t*(-8*b) by dsimp [a]; ring]
    exact dvd_mul_of_dvd_left hm _
  have hkm : K ≡ 1 [ZMOD M] := by
    simpa [K] using (hc.pow 4).add (ha.pow 2)
  have hcop : IsCoprime K M := by
    obtain ⟨q,hq⟩ := Int.modEq_iff_dvd.mp hkm
    exact ⟨1,q,by linear_combination -hq⟩
  refine ⟨x,y,z,d,e,f,c,K,mul_pos pa p₁,mul_pos pb p₂,by dsimp [z]; positivity,
    by dsimp [d]; positivity,by dsimp [e]; positivity,by dsimp [f]; positivity,
    bd,hx.pow_right,hface,he1,he2,he,pc,?_,hcop.mul_right hK,?_⟩
  · rw [he]
    simpa using (hc.pow 2).mul hkm
  · rintro ⟨D,hD⟩
    rw [he] at hD
    obtain ⟨j,hj⟩ := (Int.pow_dvd_pow_iff (by decide : (2 : ℕ) ≠ 0)).mp
      (show c^2 ∣ D^2 from ⟨K,hD⟩)
    rw [hj,mul_pow] at hD
    have hjK := mul_left_cancel₀ (show c^2 ≠ 0 by positivity) hD
    apply avoid_between (t^2) ht2
    exact ⟨j,by rw [hjK]; dsimp [K,a,b,c]; ring⟩

#print axioms body_square_escapes

end Cuboid

