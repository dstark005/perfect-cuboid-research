import CuboidMixedQuartics

namespace Cuboid.ProjectionRanks

/-- Use the half-angle parameters a/b and c/d of the two triangles at z.
The product of the two integer norms tests the shared body equation. -/
theorem shared_norms (a b c d : ℤ) :
    ((a*c)^2 + (b*d)^2) * ((a*d)^2 + (b*c)^2) =
      (c*d*(b^2-a^2))^2 + (a*b*(d^2-c^2))^2 + (2*a*b*c*d)^2 ∧
    ((a*c)^2 + (b*d)^2) + ((a*d)^2 + (b*c)^2) =
      (a^2+b^2)*(c^2+d^2) ∧
    ((a*c)^2 + (b*d)^2) - ((a*d)^2 + (b*c)^2) =
      (b^2-a^2)*(d^2-c^2) := by
  exact ⟨by ring, by ring, by ring⟩

theorem shared_body_iff (a b c d x y z D : ℤ)
    (hx : 2*a*b*x = (b^2-a^2)*z) (hy : 2*c*d*y = (d^2-c^2)*z)
    (hne : 2*a*b*c*d ≠ 0) :
    z^2 * (((a*c)^2 + (b*d)^2) * ((a*d)^2 + (b*c)^2)) =
      (2*a*b*c*d*D)^2 ↔ x^2+y^2+z^2 = D^2 := by
  have h₁ : c*d*(b^2-a^2)*z = 2*a*b*c*d*x := by linear_combination -c*d*hx
  have h₂ : a*b*(d^2-c^2)*z = 2*a*b*c*d*y := by linear_combination -a*b*hy
  rw [(shared_norms a b c d).1]
  have h :
      z^2 * ((c*d*(b^2-a^2))^2 + (a*b*(d^2-c^2))^2 + (2*a*b*c*d)^2) =
        (2*a*b*c*d)^2 * (x^2+y^2+z^2) := by
    linear_combination
      (c*d*(b^2-a^2)*z + 2*a*b*c*d*x)*h₁ +
      (a*b*(d^2-c^2)*z + 2*a*b*c*d*y)*h₂
  rw [h, mul_pow (2*a*b*c*d) D 2]
  exact mul_right_inj' (pow_ne_zero 2 hne)

theorem shared_abscissa_ratio (D k z u v L : ℚ)
    (hk : (D-k)*(D+k) = z^2)
    (hu : L*u = D+k) (hv : L*v = k-D)
    (hL : L ≠ 0) :
    -u*z^2 = v*(D+k)^2 := by
  apply mul_left_cancel₀ hL
  linear_combination -z^2*hu - (D+k)^2*hv + (D+k)*hk

#print axioms shared_norms
#print axioms shared_body_iff
#print axioms shared_abscissa_ratio

/-- The eight rational directions, evaluated in a basis through the box point. -/
theorem slope_difference (a b c d s t : ℚ) :
    (b*s-a*t)*(c*s+d*t)-(d*s-c*t)*(a*s+b*t) =
      -(a*d-b*c)*(s^2+t^2) := by ring

theorem rotate_difference (a b c : ℚ) :
    (a-c)*(1+b*c)-(b-c)*(1+a*c)=(a-b)*(1+c^2) ∧
    (1+a*c)*(1+b*c)+(a-c)*(b-c)=(1+a*b)*(1+c^2) := by
  constructor <;> ring

theorem translated_cubic (r s t : ℚ) :
    (r*s*t)^2=(0+r*s)*(0+r*t)*(0+s*t) ∧
    2*(r*s*t)*((r+s+t)/2)=r*s*r*t+r*s*s*t+r*t*s*t := by
  constructor <;> ring

theorem double_distances (r s t : ℚ) :
    let X := ((r+s+t)/2)^2-(r*s+r*t+s*t)
    X+r*s=((r+s-t)/2)^2 ∧ X+r*t=((r-s+t)/2)^2 ∧
    X+s*t=((-r+s+t)/2)^2 := by
  dsimp
  exact ⟨by ring,by ring,by ring⟩

/-- When the translated point has order three, the tangent through it
    intersects there a third time. One of the four signed sums vanishes. -/
theorem three_factors (u v w : ℚ) :
    (u^2*v^2+u^2*w^2+v^2*w^2)^2-4*(u*v*w)^2*(u^2+v^2+w^2)=
    (u*v+u*w+v*w)*(u*v+u*w-v*w)*(u*v-u*w+v*w)*(u*v-u*w-v*w) := by ring

theorem eight_factor (u v w : ℚ) :
    (u^2*v^2+u^2*w^2+v^2*w^2)^2-4*(u*v*w)^2*(v^2+w^2)=
    (u^2*v^2+u^2*w^2-v^2*w^2)^2 := by ring

theorem three_discriminant {x L : ℚ}
    (h : 3*x^4-4*(1+L)*x^3+6*L*x^2-L^2=0) :
    (3*x^2-2*x^3-L)^2=4*(x*(x-1))^3 := by
  linear_combination -h

theorem three_parameter {x L : ℚ} (hx : x ≠ 0) (hu : x-1 ≠ 0)
    (h : (3*x^2-2*x^3-L)^2=4*(x*(x-1))^3) :
    let t := (3*x^2-2*x^3-L)/(2*x^2*(x-1))
    x*(1-t^2)=1 ∧ 2*x^3*t^3=3*x^2-2*x^3-L := by
  let t := (3*x^2-2*x^3-L)/(2*x^2*(x-1))
  have ht : x*t^2=x-1 := by
    unfold t
    rw [div_pow,h]
    field_simp
    norm_num
  have hh : 2*x^2*(x-1)*t=3*x^2-2*x^3-L := by
    unfold t
    field_simp
  change x*(1-t^2)=1 ∧ 2*x^3*t^3=3*x^2-2*x^3-L
  constructor
  · linear_combination -ht
  · linear_combination 2*x^2*t*ht+hh

def num (z : ℚ) := (z-1)^3*(z+3)

theorem parametrization (t : ℚ) (h : t-1 ≠ 0) :
    let z := (t+1)/(t-1)
    num z*(1-t^2)^3=16*z*(3*(1-t^2)-2-2*t^3) := by
  dsimp [num]
  field_simp
  ring

theorem parameter_shift (z : ℚ) :
    8*z-num z= -(z^4-6*z^2-3) ∧
    16*z-num z= -(z+1)^3*(z-3) := by
  unfold num
  constructor <;> ring

theorem genus_two_first (z : ℚ) (h : z+1 ≠ 0) :
    let u := -8/(z+1)
    (u+2)*(u^4+8*u^3-64*u-128)*(z+1)^8 =
       256*((16*z)^2-(num z)^2) := by
  dsimp [num]
  field_simp
  ring

theorem genus_two_second (z : ℚ) (h : z+1 ≠ 0) :
    let u := -((3-z)/(z+1))^2
    u*(u^2+10*u+1)*(u^2+2*u+9)*(z+1)^10 =
       64*(z-3)^2*((16*z)^2-6*(16*z)*num z+(num z)^2) := by
  dsimp [num]
  field_simp
  ring

theorem quadratic_parameter (r : ℚ) :
    (1+r)^2-6*(1+r)*r*(1-r)+(r*(1-r))^2=(r^2+2*r-1)^2 := by ring

theorem fourth_power_quotient (x d : ℚ) :
    (-d*x^2)*((-d*x^2)^2+6*d*(-d*x^2)-3*d^2)=
    (d*x)^2*(d*(-x^4+6*x^2+3)) := by ring

theorem field_factor {K : Type*} [Field K] {w : K} (h : w^2=3) (x : K) :
    (x^2-(3+2*w))*(x^2-(3-2*w))=x^4-6*x^2-3 := by
  linear_combination -4*h

theorem field_curve {K : Type*} [Field K] {x a c y : K} (h : x*(x^2-a)=c*y^2) :
    (c^2*y)^2=(c*x)^3-a*c^2*(c*x) := by
  linear_combination -c^3*h

theorem pair_square (a b : ℚ) :
    (a-1)*(b-1)-(a+1)*(b+1)= -2*(a+b) ∧
    (a-1)*(b-1)+(a+1)*(b+1)=2*(1+a*b) := by
  constructor <;> ring

theorem order_four_a (a : ℚ) :
    let d := a^3+2*a+1
    let n := a*(a+1)
    a*(a^2-1)*n*(n^2-d^2)=
      -a^2*(a-1)*(a+1)^2*(a^3-a^2+a+1)*(a^3+a^2+3*a+1) := by
  dsimp
  ring

theorem order_four_b (a : ℚ) :
    let d := 2*a^3+a^2+2*a-1
    let n := a*(a-1)*(a+1)
    a*(a^2-1)*n*(n^2-d^2)=
      -a^2*(a-1)^2*(a+1)^2*(a^3+a^2+3*a-1)*(3*a^3+a^2+a-1) := by
  dsimp
  ring

theorem order_four_same_side (a : ℚ) :
    let d := a^3+2*a^2+1
    let n := -a*(a+1)
    a*(a^2-1)*n*(n^2-d^2)=
      a^2*(a-1)*(a+1)^2*(a^3+a^2-a+1)*(a^3+3*a^2+a+1) := by
  dsimp
  ring

theorem genus_two_third (a : ℚ) (ha : a-1 ≠ 0) :
    let z := -12/(a-1)
    (z^2-24*z+72)*(z^3-24*z^2+288*z-864)*(a-1)^6 =
      12^4*(3*(a-1)*(a^3+a^2-a+1)*(1-2*a-a^2)) := by
  dsimp
  field_simp
  ring

theorem third_mod_five :
    ∀ x y : ZMod 5, x = 1 ∨ x = 3 →
      x^2-2*(x-12)*x-(x-12)^2 ≠ y^2 := by decide

theorem pole_pair (a b : ℚ) :
    (a+b)^2-(a-b)^2=4*a*b ∧
    (1+a^2)*(1+b^2)=(1+a*b)^2+(a-b)^2 := by
  constructor <;> ring

theorem double_shift {x u v y z : ℚ}
    (hy : y^2=x*(x-u)*(x-v))
    (hz : 2*y*z=3*x^2-2*(u+v)*x+u*v) :
    (2*y)^2*(z^2+u+v-2*x)=(x^2-u*v)^2 := by
  linear_combination (2*y*z+(3*x^2-2*(u+v)*x+u*v))*hz+4*(u+v-2*x)*hy

#print axioms order_four_same_side
#print axioms genus_two_third
#print axioms third_mod_five
#print axioms double_shift
#print axioms double_distances
#print axioms three_factors
#print axioms eight_factor
#print axioms three_parameter
#print axioms parametrization
#print axioms genus_two_first
#print axioms genus_two_second
#print axioms order_four_a
#print axioms order_four_b

end Cuboid.ProjectionRanks
