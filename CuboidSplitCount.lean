import CuboidNaturalLifts

/-! Identities and costs for the conic argument. The elliptic group,
descent and determinant method are used outside this file. -/
namespace Cuboid.SplitCount
set_option exponentiation.threshold 4096
variable {R : Type*} [CommRing R]

theorem param (a b c d v w : R) :
    let A := w*(c*w+d*v)
    let B := v*(c*w+d*v)
    let C := -w*(a*w+b*v)
    a*A^2+b*A*B+c*A*C+d*B*C = 0 := by
  dsimp
  ring

theorem product (a b c d δ ε t : R) :
    let A := c+d*t
    let B := t*(c+d*t)
    let C := -(a+b*t)
    (B+δ*A)*(C+ε*A) = (t+δ)*(c+d*t)*((-a+ε*c)+(-b+ε*d)*t) := by
  dsimp
  ring

theorem monic (a b c d f g t y : R)
    (h : y^2 = (a*t+b)*(c*t+d)*(f*t+g)) :
    let K := a*c*f
    (K*y)^2 = (K*t+c*f*b)*(K*t+a*f*d)*(K*t+a*c*g) := by
  dsimp
  rw [mul_pow, h]
  ring

theorem signed {A B C E : R} (h : A+B+C+E = 0) :
    (A+B)*(A+C) = B*C - A*E ∧
    (A+B)*C = -C*(C+E) := by
  have he : E = -(A+B+C) := by linear_combination h
  rw [he]
  constructor <;> ring

theorem mixed {A B C E : R} (h : A+B+C+E = 0)
    (hm : (A+B)*C = -A^2) : C*(C+E) = A^2 := by
  rw [(signed h).2] at hm
  rw [neg_mul] at hm
  exact neg_inj.mp hm

theorem tangent {A B C E : R} (h : A+B+C+E = 0)
    (hm : (A+B)*(A+C) = A^2) : B*C = A*(A+E) := by
  rw [(signed h).1] at hm
  linear_combination hm

theorem duplicate (x a b c : R) :
    (3*x^2+2*a*x+b)^2-4*(2*x+a)*(x^3+a*x^2+b*x+c) =
    x^4-2*b*x^2-8*c*x+b^2-4*a*c := by ring

theorem height_recurrence {j S M : ℕ}
    (h : 3*S ≤ 16*M*(4^j-1)) :
    3*(4*S+16*M) ≤ 16*M*(4^(j+1)-1) := by
  have he : 4^(j+1)-1 = 4*(4^j-1)+3 := by
    have hp : 0 < (4:ℕ)^j := by positivity
    rw [pow_succ]
    omega
  rw [he]
  nlinarith

def d : ℕ := 4^28
def M : ℕ := 2^32
def k : ℕ := d^2
def m : ℕ := d*(k+1)

theorem prices :
    d = 2^56 ∧ m < 2^169 ∧
    64*M*k + (32*M*d)*(d-1) ≤ 96*M*k ∧
    200*(96*M*k+1) < m-1 ∧
    56*(10*M) < 2^44 ∧
    (2^44 : ℕ)*1000 < 2^100 ∧
    4*m + 5 < 2^172 ∧
    (130 : ℕ)<621 := by
  unfold m k d M
  decide +kernel

#print axioms param
#print axioms product
#print axioms monic
#print axioms signed
#print axioms mixed
#print axioms tangent
#print axioms duplicate
#print axioms height_recurrence
#print axioms prices
end Cuboid.SplitCount
