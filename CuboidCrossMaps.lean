import CuboidArchiveMaps

/-! Algebraic steps in the exclusion of maps from a full signed
curve to a different rotation target. See research/cuboid_cross_maps.md. -/
namespace Cuboid.CrossMaps

theorem uw_shift (x a : ℚ) :
    let z := 36*x+12-24*a^2
    (24*a^2+z-12)*(144*a^4-24*a^2*z+2448*a^2+z^2+12*z-288) =
      36^3*x*(x^2+(1-2*a^2)*x+a^2*(1+a^2)) := by dsimp; ring

theorem uw_dual {k a : ℚ} (hk : k ≠ 0) (ha : 2*a=k-1/k) (x : ℚ) :
    x^2-2*(1-2*a^2)*x+(1-2*a^2)^2-4*a^2*(1+a^2)=
    (x-(2-k^2))*(x-(2-1/k^2)) := by
  have h : a=(k-1/k)/2 := by linarith
  rw [h]; field_simp; ring

theorem success_parameters {p q : ℚ} (h : p^2-q^2 ≠ 0) :
    let u := (p^2+q^2)/2
    let v := (p^2-q^2)/2
    u^2-v^2=(p*q)^2 ∧
    u/v-v/u=4*p^2*q^2/(p^4-q^4) ∧
    u^2+v^2=(p^4+q^4)/2 := by
  have hplus : p^2+q^2 ≠ 0 := by
    intro he
    apply h
    nlinarith [sq_nonneg p,sq_nonneg q]
  dsimp
  refine ⟨by ring,?_,by ring⟩
  rw [show p^4-q^4=(p^2-q^2)*(p^2+q^2) by ring]
  field_simp
  ring

theorem genus_two_neighbors (k x : ℚ) :
    x^2-2*(k^4+(k^2-1)^2)*x+(k^4-(k^2-1)^2)^2 =
      (x-1)*(x-(2*k^2-1)^2) ∧
    x^2+2*(1+(k^2-1)^2)*x+(1-(k^2-1)^2)^2 =
      (x+k^4)*(x+(k^2-2)^2) ∧
    (2*k^2-1)^2-1=4*k^2*(k^2-1) ∧
    k^4-(k^2-2)^2=4*(k^2-1) := by
  refine ⟨?_,?_,?_,?_⟩ <;> ring

theorem pole_split {K : Type*} [Field K] (s : K) (h : (s-2)*(2*s-1)=0)
    (h3 : (3:K) ≠ 0) : (s=2 ∧ 2*s-1 ≠ 0) ∨ (2*s=1 ∧ s-2 ≠ 0) := by
  have both : s-2=0 → 2*s-1=0 → False := by
    intro a b
    apply h3
    linear_combination b - 2*a
  rcases mul_eq_zero.mp h with h | h
  · exact Or.inl ⟨sub_eq_zero.mp h, both h⟩
  · exact Or.inr ⟨sub_eq_zero.mp h,fun e => both e h⟩

theorem split_product {k : ℚ} (hk : k ≠ 0) :
    (k^2-2)*(2*k^2-1)=k^2*(2*(k-1/k)^2-1) := by field_simp; ring

theorem progressions (u v w z : ℚ) (h : u^2-v^2=w^2)
    (h' : u^2-2*v^2=z^2) :
    (u-z)^2+(u+z)^2=(2*w)^2 ∧ (u-z)*(u+z)=2*v^2 := by
  constructor
  · linear_combination 4*h-2*h'
  · linear_combination h'

theorem avg_fourths {p q u : ℚ} (h : p^4+q^4=2*u^2) :
    u^4-(p*q)^4=((p^4-q^4)/2)^2 := by
  linear_combination -(p^4+q^4+2*u^2)*h/4

theorem uv_obstruction : ∀ u v : ZMod 8, u^2=1 → v^2=0 →
    2*u^2-v^2=2 ∧ u^2-2*v^2=1 ∧ u^2+v^2=1 := by decide

#print axioms uw_shift
#print axioms uw_dual
#print axioms success_parameters
#print axioms genus_two_neighbors
#print axioms pole_split
#print axioms split_product
#print axioms progressions
#print axioms avg_fourths
#print axioms uv_obstruction
end Cuboid.CrossMaps
