import CuboidHeightGap

namespace Cuboid.PairedHalves

/-- The two cross products used to divide the translated points by 2. -/
theorem cross {x y z f g k D : ℤ}
    (hf : f^2=y^2+z^2) (hg : g^2=x^2+z^2) (hk : k^2=x^2+y^2)
    (hb : D^2=x^2+y^2+z^2) :
    (k*f)^2=(x*z)^2+(D*y)^2 ∧ (g*f)^2=(D*z)^2+(x*y)^2 := by
  constructor
  · rw [mul_pow,mul_pow,mul_pow,hf,hk,hb]; ring
  · rw [mul_pow,mul_pow,mul_pow,hf,hg,hb]; ring

/-- A rational half of the point whose abscissa is a².
The last equation computes the square of the numerator of duplication. -/
theorem half {a b c x D : ℚ} (hb : b^2=a^2+x^2) (hc : c^2=a^2+D^2) :
    let u := (a+b)*(a+c)
    let v := u*(b+c)
    u+x^2=(a+b)*(b+c) ∧ u+D^2=(a+c)*(b+c) ∧
    v^2=u*(u+x^2)*(u+D^2) ∧ (u^2-x^2*D^2)^2 = 4*v^2*a^2 := by
  dsimp
  rw [show x^2=b^2-a^2 by linarith,show D^2=c^2-a^2 by linarith]
  refine ⟨by ring,by ring,by ring,?_⟩
  have id : ((a+b)*(a+c))^2-(b^2-a^2)*(c^2-a^2)=2*((a+b)*(a+c)*(b+c))*a := by ring
  rw [id]
  ring

theorem r_parameters {x y z f k D : ℚ} (hy : y ≠ 0)
    (hf : f^2=y^2+z^2) (hp : (k*f)^2=(x*z)^2+(D*y)^2) :
    (x*f/y)^2=(x*z/y)^2+x^2 ∧ (k*f/y)^2=(x*z/y)^2+D^2 ∧
    (x*z/y+x*f/y)*(x*z/y+k*f/y)=x*(z+f)*(x*z+k*f)/y^2 ∧
    (x*z/y+k*f/y)*(x*f/y+k*f/y)=f*(x+k)*(x*z+k*f)/y^2 := by
  refine ⟨?_,?_,?_,?_⟩
  · field_simp; linear_combination x^2*hf
  · rw [div_pow, hp]; field_simp
  · field_simp
  · field_simp

theorem s_parameters {x y z f g D : ℚ} (hy : y ≠ 0)
    (hf : f^2=y^2+z^2) (hp : (g*f)^2=(D*z)^2+(x*y)^2) :
    (g*f/y)^2=(D*z/y)^2+x^2 ∧ (D*f/y)^2=(D*z/y)^2+D^2 ∧
    (D*z/y+g*f/y)*(D*z/y+D*f/y)=D*(z+f)*(D*z+g*f)/y^2 ∧
    (D*z/y+D*f/y)*(g*f/y+D*f/y)=D*f*(z+f)*(D+g)/y^2 := by
  refine ⟨?_,?_,?_,?_⟩
  · rw [div_pow, hp]; field_simp
  · field_simp; linear_combination D^2*hf
  · field_simp
  · field_simp; ring

/-- Passing from a relation of doubles to a 2-descent coordinate of the halves.
For epsilon=1, T is the chosen point of order four. -/
theorem descend {G : Type*} [AddCommGroup G] (d : G →+ ZMod 2)
    (h2 : ∀ W : G, W+W=0 → d W=0) (A B T : G) (m n e : ℤ)
    (h : m • (A+A)+n • (B+B)=e • (T+T)) :
    (m : ZMod 2)*d A + (n : ZMod 2)*d B = (e : ZMod 2)*d T := by
  have hr : (m • A+n • B-e • T)+(m • A+n • B-e • T)=0 := by
    rw [smul_add,smul_add,smul_add] at h
    rw [← sub_eq_zero] at h
    convert h using 1
    abel
  have hh := h2 _ hr
  simp only [map_sub,map_add,map_zsmul,zsmul_eq_mul] at hh
  exact sub_eq_zero.mp hh

/-- At an odd prime the sum and difference of a hypotenuse and a leg,
after removing the common power, cannot both vanish. -/
theorem tri_parity (plus minus base leg : ℕ)
    (hp : plus+minus=2*leg) (hm : min plus minus=base) :
    plus%2=base%2 := by omega

/-- At most two of the four lengths vanish. -/
theorem part (a b c d : ℕ) (habc : min a (min b c)=0)
    (habd : min a (min b d)=0) (hacd : min a (min c d)=0)
    (hbcd : min b (min c d)=0) :
    min (a+b) (c+d)=min a c+min a d+min b c+min b d := by omega

/-- The four coordinates, as odd prime valuation bits. The row has u_x=1.
b,c are the two other scales, r,s,t the gcds xy,xz,yz. -/
theorem classes (x D f b c r s t : ZMod 2) :
    x+t+(c+r+t)=x+c+r ∧
    f+r+(c+r+t)=f+c+t ∧
    D+t+(b+s+t)=D+b+s ∧
    (x+c+r)+(D+b+s)=x+D+b+c+r+s ∧
    (f+c+t)+(D+f+t+b)=D+b+c := by
  have two (v : ZMod 2) : v+v=0 := by
    rw [← two_mul,show (2 : ZMod 2)=0 by decide,zero_mul]
  refine ⟨?_,?_,?_,?_,?_⟩
  · linear_combination two t
  · linear_combination two r
  · linear_combination two t
  · ring
  · linear_combination two f + two t

/-- If o and l were low then the odd edge and its face with h
would have the same square class. -/
theorem odd_middle (o r s F : ZMod 2)
    (ho : o+r+s=0) (hr : r=0) (hf : F+s=0) : o=F := by
  subst r
  rw [add_zero] at ho
  exact add_right_cancel (ho.trans hf.symm)

/-- If l and h were low, the face opposite h would be square. -/
theorem both_even (r H : ZMod 2) (hr : r=0) (hh : H+r=0) : H=0 := by
  simpa [hr] using hh

theorem even_odd (m n a b : ZMod 2) (hm : m=0) (hn : n=1)
    (he : m*a+n*b=0) : b=0 := by simpa [hm,hn] using he

/-- An odd-prime component of order divisible by 4 cannot be
  carried to either zero or a two-torsion point by an odd multiple. -/
theorem even_forced (d n : ℕ) (hd : 4 ∣ d) (hm : d ∣ 2*n) :
    2 ∣ n := by have := dvd_trans hd hm; omega

/-- A square ratio in a right triangle gives a rational triangle of square area. -/
theorem square_area {s t : ℚ} (ht : (s^2)^2+t^2=1) :
    (2*s^2)^2+(t^2)^2=(1+s^4)^2 ∧
    (2*s^2)*t^2=2*(s*t)^2 := by
  constructor
  · linear_combination (t^2+1-s^4)*ht
  · ring

/-- All-height consequence of the three exclusion inputs. -/
theorem two_rows (o l h : ℕ) (po : 1 ≤ o) (pl : 1 ≤ l) (ph : 1 ≤ h)
    (ol : o=1 → l=1 → False) (lh : l=1 → h=1 → False) :
    2 ≤ l ∨ (2 ≤ o ∧ 2 ≤ h) := by
  by_cases hl : l=1
  · have a : o≠1 := fun e => ol e hl
    have b : h≠1 := lh hl
    exact Or.inr ⟨by omega,by omega⟩
  · exact Or.inl (by omega)

#print axioms cross
#print axioms half
#print axioms r_parameters
#print axioms s_parameters
#print axioms descend
#print axioms tri_parity
#print axioms part
#print axioms classes
#print axioms odd_middle
#print axioms both_even
#print axioms even_forced
#print axioms even_odd
#print axioms square_area
#print axioms two_rows
end Cuboid.PairedHalves
