import CuboidLcm

namespace Cuboid.RowRanks

/-- Abscissa of the tangent double, with its denominator cleared.
For a monic split cubic this applies after translating any root to zero. -/
theorem double {u v a b : ℚ} (hv : v^2=u*(u+a)*(u+b)) :
    (3*u^2+2*(a+b)*u+a*b)^2-4*v^2*(2*u+a+b)=(u^2-a*b)^2 := by
  linear_combination -4*(2*u+a+b)*hv

theorem shifts {r u v : ℚ} (hv : v^2=u*(u+r^4)*(u+1)) :
    (u^2-r^4)^2+4*v^2*r^4=((u+r^4)^2-r^4*(r^4-1))^2 ∧
    (u^2-r^4)^2+4*v^2=((u+1)^2-(1-r^4))^2 := by
  constructor
  · linear_combination 4*r^4*hv
  · linear_combination 4*hv

/-- The flat first-curve point needs only the first Pythagorean row. -/
theorem flat {a b f : ℤ} (hf : a^2+f^2=b^2) :
    (a*b*f)^2=(-f^2)*(-f^2-a^2)*(-f^2+b^2) := by
  rw [show -f^2-a^2= -b^2 by linarith,show -f^2+b^2=a^2 by linarith]
  ring

theorem rows {x y z f g h D : ℤ} (hf : f^2=y^2+z^2) (hh : h^2=x^2+y^2)
    (hg : g^2+y^2=D^2) :
    (y*h*g)^2=(-y^2)*(-y^2-x^2)*(-y^2+D^2) ∧
    (y*h*z)^2=(-y^2)*(-y^2-x^2)*(-y^2+f^2) := by
  rw [show -y^2-x^2= -h^2 by linarith,show -y^2+D^2=g^2 by linarith,
      show -y^2+f^2=z^2 by linarith]
  constructor <;> ring

/-- The two rank filters share a coordinate relation over the rationals.
On the second curve use the translate with roots 0, -r² and -1. -/
theorem linked {r c v k w s : ℚ}
    (hp : c*v=r^2) (hk : c^2=k^2+r^4)
    (hw : c^2+w^2=1) (hs : s^2=(1+c)*(1+v)) :
    (c*s)^2=c*(c+r^2)*(c+1) ∧
    (c*k*w)^2=(-c^2)*(-c^2+r^4)*(-c^2+1) := by
  constructor
  · rw [mul_pow,hs,← hp]; ring
  · rw [show -c^2+r^4= -k^2 by linarith,show -c^2+1=w^2 by linarith]; ring

theorem sums {y z g h : ℚ} (hg : y^2+g^2=1) (hh : z^2+h^2=1) :
    (g+h)^2=(1+(g*h+y*z))*(1+(g*h-y*z)) := by
  linear_combination (1-h^2)*hg+y^2*hh

theorem area {u v r : ℚ} (hu : u^2=1+r^2) (hv : v^2=1-r^2) :
    (u+v)^2+(u-v)^2=2^2 ∧ (u+v)*(u-v)=2*r^2 := by
  constructor
  · linear_combination 2*hu+2*hv
  · linear_combination hu-hv

/-- A shared coordinate and one rational circle lift suffice for recovery.
Here k and w are sines of the complementary cosines v and c. -/
theorem recover_factors {a c v k w : ℚ}
    (ha : a^2=(1+c)*(1+v)) (hh : a ≠ 0)
    (hw : c^2+w^2=1) (hk : v^2+k^2=1) :
    let e := k*(1+c)/a
    let b := w*(1+v)/a
    let d := w*k/a
    e^2=(1+c)*(1-v) ∧ b^2=(1-c)*(1+v) ∧ d^2=(1-c)*(1-v) ∧ a*d=e*b := by
  dsimp
  have h1 : w^2=(1-c)*(1+c) := by linarith
  have h2 : k^2=(1-v)*(1+v) := by linarith
  refine ⟨?_,?_,?_,?_⟩
  · field_simp; rw [ha,h2]; ring
  · field_simp; rw [ha,h1]; ring
  · field_simp; rw [ha,h1,h2]; ring
  · field_simp; rw [ha]; ring

theorem recover_box {a b c d e v r : ℚ}
    (ha : a^2=(1+c)*(1+v)) (hb : b^2=(1-c)*(1+v)) (hd : d^2=(1-c)*(1-v))
    (he : e^2=(1+c)*(1-v)) (hx : a*d=e*b) (hr : c*v=r^2) :
    ((e-b)/2)^2+((a+d)/2)^2=1 ∧ ((e+b)/2)^2+((a-d)/2)^2=1 ∧
    ((e-b)/2)^2+((e+b)/2)^2+r^2=1 := by
  refine ⟨?_,?_,?_⟩
  · linear_combination (ha+hd+he+hb+2*hx)/4
  · linear_combination (ha+hd+he+hb-2*hx)/4
  · linear_combination (he+hb)/2-hr

#print axioms recover_factors
#print axioms recover_box
#print axioms double
#print axioms shifts
#print axioms flat
#print axioms rows
#print axioms linked
#print axioms sums
#print axioms area

end Cuboid.RowRanks
