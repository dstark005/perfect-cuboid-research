import CuboidConicCount

/-! Explicit independent input pairs for the projection floor.
See research/cuboid_projection_floor.md for the height and counting argument. -/
namespace Cuboid.IndependentFloor

def u (t : ℚ) := (2*t^2-1)/3
def v (t : ℚ) := (2-t^2)/(3*t^2)
def num (t : ℚ) := (t^2+3*t+1)^2
def den (t : ℚ) := 3*(1+t)^2*(1+t^2)
def br (t : ℚ) := (1-2*t^2)*(2-t^2)

theorem twist (t : ℚ) :
    (u t)^3-u t = 4*br t*(1+t^2)/27 := by
  unfold u br
  ring

theorem reciprocal {t : ℚ} (ht : t ≠ 0) :
    t^6*((v t)^3-v t)=(u t)^3-u t := by
  unfold u v
  field_simp
  ring

/-- Cleared chord formula. Replacing t by -t exchanges the two signs. -/
theorem chord {t : ℚ} (ht : t ≠ 0) :
    ((u t+v t)*den t-num t)*(v t-u t)^2*t^6 =
      ((u t)^3-u t)*(1-t^3)^2*den t := by
  unfold num den u v
  field_simp
  ring

theorem shifts (t : ℚ) :
    den t - num t = br t ∧ den t + num t = (2*t^2+3*t+2)^2 := by
  unfold den num br
  constructor <;> ring

theorem diff (t : ℚ) :
    num t*den (-t)-num (-t)*den t = 12*t*(1+t^2)*br t := by
  unfold num den br
  ring

theorem projected (t : ℚ) :
    num t*num (-t)=(t^4-7*t^2+1)^2 ∧
    den t*den (-t)=(3*(1-t^4))^2 := by
  unfold num den
  constructor <;> ring

theorem gram {L p q r : ℝ} (hl : 7≤L)
    (hp : |p-L|≤2) (hq : |q-L|≤2) (hr : |r-2*L|≤3) :
    0<p*q-((r-p-q)/2)^2 := by
  rw [abs_le] at hp hq hr
  have a : 5 ≤ p := by linarith
  have b : 5 ≤ q := by linarith
  have e : 0 ≤ (7-(r-p-q))*(7+(r-p-q)) :=
    mul_nonneg (by linarith) (by linarith)
  nlinarith [mul_le_mul a b (by norm_num) (by linarith)]

theorem independent_transfer {a b : ℤ} (hp : a+b=0) (hq : a-b=0) :
    a=0 ∧ b=0 := by omega

theorem binary_obstruction :
    ∀ a b z : ZMod 8, (a^4=1 ∨ b^4=1) →
      z^2 ≠ (b^2-2*a^2)*(2*b^2-a^2) := by
  decide +kernel

#print axioms twist
#print axioms reciprocal
#print axioms chord
#print axioms shifts
#print axioms diff
#print axioms projected
#print axioms gram
#print axioms independent_transfer
#print axioms binary_obstruction
end Cuboid.IndependentFloor
