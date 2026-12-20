import CuboidConicCount

/-! A lower bound for the raw projections, before global exclusions.
The counting and local square arguments are in cuboid_projection_floor.md. -/
namespace Cuboid.ProjectionFloor
noncomputable section

def A (c : ℝ) := 3-6*c^2-c^4
def B (c : ℝ) := 1+6*c^2-3*c^4
def F (c : ℝ) := 1-6*c^2+c^4
def G (c : ℝ) := 4*c*(1+c^2)

theorem bounds {c : ℝ} (hc : 0<c) (ht : c<1/10) :
    0<F c ∧ 0<G c ∧ 1≤B c ∧ B c<A c ∧ A c≤3 := by
  have h2 : c^2<1/100 := by nlinarith
  have h4 : c^4≤c^2 := by nlinarith [mul_nonneg (sq_nonneg c) (show 0≤1-c^2 by linarith)]
  unfold A B F G
  refine ⟨?_, by positivity, ?_, ?_, ?_⟩ <;> nlinarith [sq_nonneg (c^2)]

theorem shifts (c : ℝ) :
    B c^2-c*A c^2 = (1-c)*(F c-G c)^2 ∧
    B c^2+c*A c^2 = (1+c)*(F c+G c)^2 := by
  unfold A B F G
  constructor <;> ring

theorem point (c : ℝ) :
    c*A c^2*(B c^4-c^2*A c^4) =
      c*(1-c^2)*(A c*(F c-G c)*(F c+G c))^2 := by
  unfold A B F G
  ring

theorem box (c : ℝ) :
    (c*A c)^2+(1-c^2)*(F c^2+G c^2)=B c^2 ∧
    B c^2-(1-c^2)*F c^2=(c*(c^4-2*c^2+5))^2 ∧
    B c^2-(1-c^2)*G c^2=(5*c^4-2*c^2+1)^2 ∧
    2*(1-c^2)*F c*G c=c*(A c^2-B c^2) := by
  unfold A B F G
  refine ⟨?_,?_,?_,?_⟩ <;> ring

theorem projection {c v : ℝ} (hc : 0<c) (hv : c<v) :
    Real.sqrt (c*v+((v-c)/2)^2) + Real.sqrt (((v-c)/2)^2) = v := by
  rw [show c*v+((v-c)/2)^2=((v+c)/2)^2 by ring,
    Real.sqrt_sq (by linarith : 0≤(v+c)/2),Real.sqrt_sq (by linarith : 0≤(v-c)/2)]
  ring

theorem missing (c : ℝ) :
    B c^2 - (c*A c)^2 =
      (1-c^2)*(((1+c^2)^2)^2+(8*c^2)^2) := by
  unfold A B
  ring

theorem square_area (c : ℝ) : (1+c^2)^2*(8*c^2)/2 = (2*c*(1+c^2))^2 := by ring

theorem missing_triangle {c b d : ℚ} (hd : 0<d) (hs : 1-c^2=d^2)
    (hm : (1+6*c^2-3*c^4)^2 - (c*(3-6*c^2-c^4))^2=b^2) :
    ((1+c^2)^2)^2+(8*c^2)^2=(b/d)^2 ∧ (1+c^2)^2*(8*c^2)/2=(2*c*(1+c^2))^2 := by
  constructor
  · rw [div_pow,eq_div_iff (by positivity),← hs,← hm]
    ring
  · ring

theorem mismatch_17 : (∀ x : ZMod 17, x^2 ≠ 3) ∧
    (∀ x : ZMod 17, 2*x^2 ≠ 3) := by decide +kernel

theorem exponent : (2:ℚ)*(1/10-1/16)=3/40 ∧
    (1:ℚ)/16 < 3/40 ∧ (1:ℚ)/16 < 4/9 := by norm_num

end
#print axioms bounds
#print axioms shifts
#print axioms point
#print axioms box
#print axioms projection
#print axioms missing
#print axioms square_area
#print axioms missing_triangle
#print axioms mismatch_17
#print axioms exponent
end Cuboid.ProjectionFloor
