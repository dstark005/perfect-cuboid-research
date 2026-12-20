import CuboidSharedRank
import CuboidMixedQuartics

namespace Cuboid.CutoffAudit

/-- For the two assignments left on 55905520/88887569 it suffices to check
    three of the four first forms at 5. Primitivity excludes s=t=0. -/
theorem last_pair {s t u v w : ZMod 5} (primitive : s ≠ 0 ∨ t ≠ 0)
    (assignment :
      (s=u^2 ∧ s+t=v^2 ∧ s-t=763099779865*w^2) ∨
      (s=88887569*u^2 ∧ t=8585*w^2 ∧ s+t=2*v^2)) : False := by
  rcases assignment with ⟨h,h₁,h₂⟩ | ⟨h,h₁,h₂⟩
  · rw [show (763099779865 : ZMod 5)=0 by decide, zero_mul] at h₂
    have st := sub_eq_zero.mp h₂
    rw [← st] at primitive h₁
    rw [← two_mul,h] at h₁
    exact Cuboid.MixedQuartics.mod_five.2 u v (h ▸ primitive.elim id id) h₁
  · rw [show (8585 : ZMod 5)=0 by decide, zero_mul] at h₁
    rw [show (88887569 : ZMod 5)=2^2 by decide, ← mul_pow] at h
    rw [h₁, add_zero] at h₂
    have hn : s ≠ 0 := primitive.resolve_right (not_not.mpr h₁)
    exact Cuboid.MixedQuartics.mod_five.1 (2*u) v (h ▸ hn) (h.symm.trans h₂)

/-- The squared denominator and numerator of a flat parameter produce a
    fourth root of -1 at every odd prime of either opposite norm factor. -/
theorem flat_forces_fourth_root {K : Type*} [Field K] (P Q : K)
    (prim : P ≠ 0 ∨ Q ≠ 0) (zero : P^4+Q^4=0) :
    ∃ x : K, x^4= -1 := by
  have hq : Q ≠ 0 := by
    intro he
    rw [he,zero_pow (by decide : (4:ℕ) ≠ 0),add_zero] at zero
    exact prim.elim (fun h => pow_ne_zero 4 h zero) (fun h => h he)
  refine ⟨P/Q, ?_⟩
  rw [div_pow, div_eq_iff (pow_ne_zero 4 hq), neg_one_mul]
  exact eq_neg_of_add_eq_zero_left zero

/-- No need to formalize the multiplicative order computation separately.
    The Fermat power supplied by a prime congruent to 5 modulo 8 conflicts
    with the fourth power relation. -/
theorem obstruction {K : Type*} [Field K] (odd : (-1:K) ≠ 1)
    (k : ℕ) (fermat : ∀ x : K, x ≠ 0 → x^(8*k+4)=1)
    (P Q : K) (prim : P ≠ 0 ∨ Q ≠ 0) (zero : P^4+Q^4=0) : False := by
  obtain ⟨x,h⟩ := flat_forces_fourth_root P Q prim zero
  have hx : x ≠ 0 := by
    intro he
    rw [he,zero_pow (by decide : (4:ℕ) ≠ 0)] at h
    exact neg_ne_zero.mpr one_ne_zero h.symm
  have e := fermat x hx
  rw [pow_add,pow_mul,show x^8=(x^4)^2 by ring,h, neg_one_sq, one_pow,one_mul] at e
  exact odd e

/-- Identity for the local character test at a scale prime. The sign of b
    is free. This polynomial version includes vanishing reduced B. -/
theorem scale_identity {K : Type*} [Field K] {a b B c : K}
    (ht : a^2+b^2=B^2) (hc : c^2= -1) :
    (B+b+c*a)^2=2*(B+b)*(b+c*a) := by
  linear_combination -ht + a^2*hc

/-- If the first two rows are flat the remaining half-angle is determined.
    Its numerator/denominator condition is separate from 1-c² being square. -/
theorem isolated {p q c : ℚ} (rel : p^2*q^2+q^2*c+c*p^2=1)
    {h : ℚ} (hs : 1-c^2=h^2) :
    (p^2+q^2)*c=1-(p*q)^2 ∧
    (p^2+q^2)^2-(1-(p*q)^2)^2=((p^2+q^2)*h)^2 := by
  have he : (p^2+q^2)*c=1-(p*q)^2 := by linear_combination rel
  refine ⟨he,?_⟩
  rw [← he]
  linear_combination (p^2+q^2)^2*hs

#print axioms last_pair
#print axioms obstruction
#print axioms scale_identity
#print axioms isolated
end Cuboid.CutoffAudit
