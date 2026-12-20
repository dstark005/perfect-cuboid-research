import CuboidNormDescent

/-! Two dependent rows predict the same first nonzero coefficient
of a single face square. See research/cuboid_two_dependent.md. -/
namespace Cuboid.TwoDependent

section Algebra
variable {R : Type*} [CommRing R]

theorem translated {r A B y w : R}
    (h : y*(1+A)*(1+B)=(1-A)*(1-B))
    (hw : w*(1+r)^2=4*r) :
    (1-y)*(1+A)*(1+B)*(1+r)^2 = 2*(A+B)*(1+r)^2 ∧
    w*(1+r)^2=4*r := by
  exact ⟨by linear_combination -(1+r)^2*h, hw⟩

/-- Work modulo the square of the chosen leg. The factor four
allows a common statement at 2, where r can lose two digits. -/
theorem near_unit {r A B k v : R}
    (hr : 4*r=0) (hs : r^2=0)
    (hab : A+B=2*k)
    (hv : v*((1+r*A)*(1+r*B))=2*(A+B)*(1+r)^2) :
    v = 4*k := by
  have h₁ : (1+r*A)*(1+r*B) = 1+2*r*k := by
    linear_combination r*hab+A*B*hs
  have h₂ : 2*(A+B)*(1+r)^2=4*k := by
    rw [hab]
    linear_combination (2+r)*k*hr
  rw [h₁,h₂] at hv
  have hz : (1+2*r*k)*(1-2*r*k)=1 := by linear_combination -4*k^2*hs
  calc
    v = v*((1+2*r*k)*(1-2*r*k)) := by rw [hz,mul_one]
    _ = 4*k*(1-2*r*k) := by rw [← mul_assoc,hv]
    _ = _ := by linear_combination -2*k^2*hr

/-- c and v are the two cosines in row x.
Y and Z are squared edges and W is the squared leg ratio. -/
theorem face_coefficient {X Y Z c v W g : R}
    (body : X+Y+Z=1) (prod : c*v=X) (diff : (c-v)^2=4*Y*Z)
    (face : 4*(1-Y)=W*g) :
    W*g*(1-Z)=(c+v)^2 := by
  rw [← face]
  linear_combination -4*body - 4*prod - diff

theorem lower_small {a b k g : R} (h : a+b=2*k) (hg : g=(a+b)^2) :
    g = 4*k^2 := by rw [hg,h]; ring

theorem upper_small {a b k g c : R} (h : a+b=k) (hc : c^2=1)
    (hg : g=(2*c*a+2*c*b)^2) : g=4*k^2 := by
  rw [hg, ← mul_add, h, mul_pow, mul_pow, hc]
  ring

theorem joined {g i j : R} (left : g=4*i) (right : g=4*j^2) :
    4*(j^2-i) = 0 := by linear_combination left-right

end Algebra

theorem height_compare {u L x y : ℝ} (hu : 2 ≤ u) (hx : 0 ≤ x)
    (lo : y*(u-2/3) ≤ L+2/3) (hi : L-2/3 ≤ x*(u+2/3)) :
    y ≤ 2*x+1 := by
  apply le_of_mul_le_mul_right _ (show 0 < u-2/3 by linarith)
  linarith only [hi,lo,hu,mul_nonneg hx (sub_nonneg.mpr hu)]

theorem index_cap {u L x : ℝ} (hu : 2 ≤ u) (hx : 0 ≤ x)
    (lo : x*(u-2/3) ≤ L+2/3) : x ≤ L+1 := by
  linarith only [lo,hx,mul_nonneg hx (sub_nonneg.mpr hu)]

theorem distinct {x y : ℕ} (hx : 5 ≤ x) (hy : y ≤ 2*x+1) : y < x^2 := by
  nlinarith

/-- U is the triangle hypotenuse, d the selected leg, f its complement.
Both the actual height and the integer modulus matter here. -/
theorem hypotenuse {d f U x y : ℕ} (hd : 0 < d) (hp : d^2+f^2=U^2)
    (hx : 5 ≤ x) (hy : y ≤ 2*x+1) (hy' : 0 < y)
    (modulus : d^2 ∣ 4*(x^2-y)) :
    U < 4*x^2 := by
  have hxy := distinct hx hy
  have h₁ : f < U := by nlinarith
  have h₂ : U ≤ d^2 := by nlinarith [Nat.pow_le_pow_left h₁ 2]
  have h₃ := Nat.le_of_dvd (by omega : 0 < 4*(x^2-y)) modulus
  omega

theorem triangle_cap {U x N : ℕ} (h : U < 4*x^2) (hx : x ≤ N) :
    U < (2*N)^2 := by
  nlinarith [Nat.pow_le_pow_left hx 2]

/-- Three possible rows. Euclidean parameters through 2N in each
coordinate and opposite-parity norm parameters with count at most N. -/
theorem records {t i N : ℕ} (ht : t ≤ (2*N)^2) (hi : i ≤ N) :
    3*t*i ≤ 12*N^3 := by
  calc
    _ ≤ 3*(2*N)^2*N := Nat.mul_le_mul (Nat.mul_le_mul_left 3 ht) hi
    _ = _ := by ring

#print axioms near_unit
#print axioms face_coefficient
#print axioms joined
#print axioms height_compare
#print axioms hypotenuse
#print axioms records
end Cuboid.TwoDependent
