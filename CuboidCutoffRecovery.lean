import CuboidCutoffPairs

namespace Cuboid.CutoffRecovery
open Cuboid.CutoffPairs

/-- One of the three square tests from the normalized opposite face
    and the two angle equations. -/
theorem from_face {a b c x f : ℚ} (rel : a*b+b*c+c*a=1)
    (hface : x^2+f^2=1)
    (hedge : 4*b*c*x^2=(1-b^2)*(1-c^2)) (hn : b+c ≠ 0) :
    (2*b*c*f/(b+c))^2=(1-a^2)*b*c := by
  have e := (three_squares (a:=b) (b:=c) (c:=a) (by linear_combination rel)).2
  field_simp
  linear_combination 4*b^2*c^2*hface - b*c*hedge + b*c*e

theorem body {a b c X Y Z : ℚ} (rel : a*b+b*c+c*a=1)
    (hX : X^2=(1-a^2)*b*c) (hY : Y^2=(1-b^2)*c*a) (hZ : Z^2=(1-c^2)*a*b) :
    (Y*Z)^2+(Z*X)^2+(X*Y)^2=(2*a*b*c)^2 := by
  rw [mul_pow Y Z,mul_pow Z X,mul_pow X Y,hX,hY,hZ]
  linear_combination a*b*c*(three_squares rel).1

/-- The same calculation applies in all three cyclic orders. The second
    equality recovers the original parameter from the reconstructed box. -/
theorem face_and_parameter {a b c X Y Z : ℚ} (rel : a*b+b*c+c*a=1)
    (hX : X^2=(1-a^2)*b*c) (hY : Y^2=(1-b^2)*c*a) (hZ : Z^2=(1-c^2)*a*b) :
    (Y*Z)^2+(a*(b+c)*X)^2=(2*a*b*c)^2 ∧
    a*(b*(c+a)*Y*(c*(a+b)*Z)+(Z*X)*(X*Y))=(Y*Z)*(2*a*b*c) := by
  constructor
  · have e := (three_squares (a:=b) (b:=c) (c:=a) (by linear_combination rel)).2
    rw [mul_pow Y Z,mul_pow (a*(b+c)) X,hX,hY,hZ]
    linear_combination -a^2*b*c*e
  · linear_combination a*Y*Z*hX + a*b*c*Y*Z*rel

theorem integer_forms {M L P Q U V a b c : ℚ}
    (ha : L*a=M) (hb : Q*b=P) (hc : U*c=V) :
    (L*Q*U)^2*((1-a^2)*b*c)=(L^2-M^2)*P*Q*U*V ∧
    (L*Q*U)^2*((1-b^2)*c*a)=(Q^2-P^2)*M*L*U*V ∧
    (L*Q*U)^2*((1-c^2)*a*b)=(U^2-V^2)*M*P*L*Q ∧
    (L*Q*U)^2*(2*a*b*c)=2*M*P*V*L*Q*U := by
  rw [← ha,← hb,← hc]
  refine ⟨?_,?_,?_,?_⟩ <;> ring

theorem fraction {M L P Q a b z : ℚ}
    (ha : L*a=M) (hb : Q*b=P) (he : 4*a*b*z^2=(1-a^2)*(1-b^2)) :
    4*M*L*P*Q*z^2=(L^2-M^2)*(Q^2-P^2) := by
  rw [← ha,← hb]
  linear_combination L^2*Q^2*he

#print axioms from_face
#print axioms body
#print axioms face_and_parameter
#print axioms integer_forms
#print axioms fraction
end Cuboid.CutoffRecovery
