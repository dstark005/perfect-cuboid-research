import CuboidCrossMaps

namespace Cuboid.DirectPair

/-- Reflection taking the rational unit edge vector to the first axis.
The last two coordinates then give the norm condition on the signed sum. -/
theorem reflection {K : Type*} [Field K] {x y z f g h t : K}
    (hx : x^2+y^2+z^2=1) (hf : f^2+g^2+h^2=2) (ht : t=x*f+y*g+z*h) :
    ((1+x)*g-y*(t+f))^2+((1+x)*h-z*(t+f))^2=(1+x)^2*(2-t^2) := by
  linear_combination (t+f)^2*hx + (1+x)^2*hf + 2*(1+x)*(t+f)*ht

/-- A vanished slack over an inert prime makes the two vectors proportional. -/
theorem proportional {K : Type*} [Field K] {x y z f g h t : K}
    (hx : x^2+y^2+z^2=1) (hf : f^2+g^2+h^2=2) (ht : t=x*f+y*g+z*h)
    (he : t^2=2) (hn : 1+x ≠ 0)
    (hi : ∀ a b : K, a^2+b^2=0 → a=0 ∧ b=0) : f=t*x := by
  have h0 := reflection hx hf ht
  rw [he,sub_self,mul_zero] at h0
  obtain ⟨hu,hv⟩ := hi _ _ h0
  apply mul_left_cancel₀ hn
  linear_combination -y*hu-z*hv-(1+x)*ht-(t+f)*hx

theorem three_square {K : Type*} [Field K] {x f t : K}
    (h : x^2+f^2=1) (he : t^2=2) (hf : f=t*x) : 3*x^2=1 := by
  rw [hf] at h
  linear_combination h-x^2*he

theorem denominator {m t u : ℚ} (h : t*m^2=u) :
    m^4*(2-t^2)=2*m^4-u^2 := by
  rw [← h]; ring

theorem three : ∀ x y z f g h : ZMod 3,
    x^2+f^2=1 → y^2+g^2=1 → z^2+h^2=1 → x*f+y*g+z*h=0 := by decide

theorem even_leg : ∀ x y : ZMod 8, x^2=1 → x^2+y^2=1 → y=0 ∨ y=4 := by decide

theorem four_units : ∀ x y : ZMod 8, x^2=1 → (y=0 ∨ y=4) → x*y=y := by decide

/-- At the three Pythagorean slopes, two squared quotient parameters
could coincide only at a successful center. -/
theorem collision {a y z w L : ℚ} (ha : a ≠ 0)
    (hl : L=1+y^2-4*a*y)
    (hs : L*(z+w)=4*a*L+8*a^2*y) (hp : L*z*w=L+8*a^2)
    (hc : z*w-a*(z+w)=1) : (y-a)^2=1+a^2 := by
  apply mul_left_cancel₀ (show 4*a^2 ≠ 0 by positivity)
  linear_combination -L*hc + hp - a*hs - 4*a^2*hl

theorem opposite {K : Type*} [Field K] (a z w : K) :
    ((z-a)^2-(1+a^2))*((w-a)^2-(1+a^2)) =
    (z*w-a*(z+w)-1)^2-(1+a^2)*(z-w)^2 := by ring

theorem opposite_sum {K : Type*} [Field K] {a b : K} (hb : b^2=1+a^2) (z w : K) :
    (z-a-b)*(w-a+b)+(w-a-b)*(z-a+b)=2*(z*w-a*(z+w)-1) := by
  linear_combination -2*hb

theorem small_torsion {m : ℕ} (hm : m ≤ 6) (ho : Odd m) : m < 6 := by
  obtain ⟨n,h⟩ := ho
  omega

#print axioms reflection
#print axioms proportional
#print axioms three_square
#print axioms denominator
#print axioms three
#print axioms four_units
#print axioms collision
#print axioms opposite_sum
#print axioms small_torsion

theorem integral_sq {x : ℚ} {z : ℤ} (h : x^2=(z:ℚ)) :
    ∃ a : ℤ, a^2=z := by
  have hd : x.den^2=1 := by
    simpa only [Rat.den_pow,Rat.den_intCast] using congrArg Rat.den h
  have hu : x.den=1 := (pow_eq_one_iff.mp hd).resolve_right (by decide)
  rw [← (Rat.den_eq_one_iff x).mp hu] at h
  exact ⟨x.num,by exact_mod_cast h⟩

/-- A pair of signed sums gives a leg product on the lcm circle. -/
theorem exact_product {x f : ℚ} {l A : ℤ} (h : x^2+f^2=1)
    (ha : 2*x*f*(l:ℚ)^2=(A:ℚ)) :
    ∃ X Y : ℤ, X^2+Y^2=l^2 ∧ 2*X*Y=A := by
  have hp : ((l:ℚ)*(x+f))^2=((l^2+A:ℤ):ℚ) := by
    push_cast
    linear_combination (l:ℚ)^2*h+ha
  have hq : ((l:ℚ)*(x-f))^2=((l^2-A:ℤ):ℚ) := by
    push_cast
    linear_combination (l:ℚ)^2*h-ha
  obtain ⟨p,hp'⟩ := integral_sq hp
  obtain ⟨q,hq'⟩ := integral_sq hq
  have hd : (p:ZMod 2)^2=(q:ZMod 2)^2 := by
    have h1 := congrArg (fun n : ℤ => (n:ZMod 2)) hp'
    have h2 := congrArg (fun n : ℤ => (n:ZMod 2)) hq'
    dsimp at h1 h2
    push_cast at h1 h2
    rw [h1,h2]
    exact (show ∀ a b : ZMod 2, a^2+b=a^2-b by decide) _ _
  have hsame := (show ∀ a b : ZMod 2, a^2=b^2 → a-b=0 by decide) _ _ hd
  obtain ⟨n,hn⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd (p-q) 2).mp
    (by push_cast; exact hsame)
  refine ⟨q+n,n,?_,?_⟩
  · rw [show p=q+2*n by omega] at hp'
    nlinarith
  · rw [show p=q+2*n by omega] at hp'
    nlinarith

theorem scaling {d M N u v : ℚ} (hd : d ≠ 0) (hm : M ≠ 0) (hn : N ≠ 0) :
    (u/(d*M)^2-v/(d*N)^2)*(d*M*N)^2=u*N^2-v*M^2 := by
  field_simp

theorem gaussian_product (a b c d : ℤ) :
    (a*c-b*d)^2+(a*d+b*c)^2=(a^2+b^2)*(c^2+d^2) := by ring

#print axioms exact_product
#print axioms scaling
#print axioms gaussian_product

/-- The two independent right triangles at the lcm of two roots of
reduced denominators. The rational input has unit squared body. -/
theorem cosine {x y z g h : ℚ} (hg : g^2=x^2+z^2) (hh : h^2=x^2+y^2)
    (hn : x^2+y^2+z^2=1) (l : ℚ) :
    let C := l^2*(g*h+y*z)
    let K := l^2*(y*g+z*h)
    let H := l^2*(y*h-z*g)
    C^2=K^2+(l*x)^4 ∧ C^2+H^2=l^4 := by
  dsimp
  have h1 : (g*h+y*z)^2-(y*g+z*h)^2=(g^2-z^2)*(h^2-y^2) := by ring
  have h2 : (g*h+y*z)^2+(y*h-z*g)^2=(g^2+y^2)*(h^2+z^2) := by ring
  have h3 : g^2-z^2=x^2 := by linear_combination hg
  have h4 : h^2-y^2=x^2 := by linear_combination hh
  have h5 : g^2+y^2=1 := by linear_combination hg+hn
  have h6 : h^2+z^2=1 := by linear_combination hh+hn
  rw [h3,h4] at h1
  rw [h5,h6] at h2
  constructor
  · linear_combination l^4*h1
  · linear_combination l^4*h2

theorem half_sums {T S K A m n i j : ℤ}
    (ht : T=24*i*n^2) (hs : S=24*j*m^2)
    (hk : T+S=2*K) (ha : T-S=2*A) :
    K+A=24*i*n^2 ∧ K-A=24*j*m^2 := by omega

theorem divisor_product {C K X : ℤ} (hc : C^2=K^2+X^4) :
    (C-K)*(C+K)=X^4 := by linear_combination hc

theorem divisor_bounds {C K X l : ℤ} (hk : 0 < K) (hx : 0 < X)
    (hc : C^2=K^2+X^4) (hp : 0 < C) (hl : C<l^2) :
    0 < C-K ∧ C-K<X^2 ∧ X^4<(C-K)*(2*l^2-(C-K)) := by
  have h1 : K<C := by nlinarith [show 0<X^4 by positivity]
  have h2 : C<K+X^2 := by
    nlinarith [show 0 < K*X^2 by positivity,show 0 < K+X^2 by positivity]
  refine ⟨by omega,by omega,?_⟩
  rw [← divisor_product hc]
  exact mul_lt_mul_of_pos_left (by linarith) (by omega)

#print axioms cosine
#print axioms half_sums
#print axioms divisor_product
#print axioms divisor_bounds
end Cuboid.DirectPair
