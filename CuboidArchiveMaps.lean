import CuboidArchiveBridge

/-!
Checks for the signed three-root cover. The Jacobian and divisor arguments
are mathematical inputs, recorded in research/cuboid_archive_maps.md.
-/
namespace Cuboid.ArchiveMaps
open Cuboid.ArchiveBridge

theorem root_extract {x d : ℚ} (hx : x ≠ 0) (hx' : x ≠ 1)
    (h : 3*x^4-4*(1+d)*x^3+6*d*x^2-d^2=0) :
    ∃ r : ℚ, x*(1-r^2)=1 ∧ d*(1-r)*(1+r)^3=1+2*r := by
  let t := (d+2*x^3-3*x^2)/2
  have he : t^2=(x*(x-1))^3 := by
    unfold t
    linear_combination three_discriminant h / 4
  have hv : x*(x-1) ≠ 0 := mul_ne_zero hx (sub_ne_zero.mpr hx')
  obtain ⟨hp,hq⟩ := no_higher_order he hv (rfl : t/(x*(x-1))=t/(x*(x-1)))
  let r := t/(x*(x-1))/x
  have h1 : x*(1-r^2)=1 := by
    unfold r
    rw [div_pow,hp]
    field_simp
    ring
  have h2 : d+2*x^3-3*x^2=2*x^3*r^3 := by
    unfold r
    rw [div_pow,hq]
    unfold t
    field_simp
  have hr : r ≠ 1 := by
    rintro rfl'
    rw [rfl'] at h1
    norm_num at h1
  exact ⟨r,h1,signed_branch h1 h2 hr⟩

theorem auxiliary_rotation {r s : ℚ} (hr : r ≠ 0)
    (h : (1+s^2)*(1-r)*(1+r)^3=1+2*r) :
    (2*s*(1-r)*(1+r)^2/r^3)^2 =
      (2+2/r)*(2+2/r-1)*(2+2/r-4) := by
  field_simp
  linear_combination 2*(1-r)*(1+r)*h

/-- The rotation curve has no rational cyclic subgroup of order three,
assuming only the point list on the fixed auxiliary curve. -/
theorem no_three_kernel {x s : ℚ} (hs : s ≠ 0)
    (h : 3*x^4-4*(1+(1+s^2))*x^3+6*(1+s^2)*x^2-(1+s^2)^2=0)
    (points : ∀ X Y : ℚ, Y^2=X*(X-1)*(X-4) → Y=0) : False := by
  have hx : x ≠ 0 := by
    intro he
    rw [he] at h
    have h' : (1+s^2)^2=0 := by linear_combination -h
    exact (by positivity : (1+s^2)^2 ≠ 0) h'
  have hx' : x ≠ 1 := by
    intro he
    rw [he] at h
    have h' : s^4=0 := by linear_combination -h
    exact pow_ne_zero 4 hs h'
  obtain ⟨r,h1,h2⟩ := root_extract hx hx' h
  have hr : r ≠ 0 := by
    intro he
    rw [he] at h1
    exact hx' (by simpa using h1)
  have hm : 1-r ≠ 0 := by
    intro he
    rw [← sub_eq_zero.mp he] at h1
    norm_num at h1
  have hp : 1+r ≠ 0 := by
    intro he
    rw [show r = -1 by linarith] at h1
    norm_num at h1
  exact div_ne_zero (mul_ne_zero (mul_ne_zero (mul_ne_zero (by norm_num) hs) hm)
    (pow_ne_zero 2 hp)) (pow_ne_zero 3 hr) (points _ _ (auxiliary_rotation hr h2))

theorem row_curve {a y z : ℚ} (ha : a ≠ 0)
    (h : z^2=(1+y^2)*(1+(2*a-y)^2)) :
    let X := (z+(y-a)^2+1+a^2)/(2*a^2)
    ((y-a)/a*(X-1))^2=X*(X-1)*(X-(1+1/a^2)) := by
  intro X
  have he : ((y-a)/a)^2*(X-1)=X*(X-(1+1/a^2)) := by
    unfold X
    field_simp
    linear_combination -h
  rw [mul_pow, pow_two (X-1), ← mul_assoc, he]
  ring

theorem row_square {a y z b c : ℚ} (ha : a ≠ 0)
    (hb : b^2=1+y^2) (hc : c^2=1+(2*a-y)^2) (hz : z=b*c) :
    (z+(y-a)^2+1+a^2)/(2*a^2)=((b+c)/(2*a))^2 := by
  rw [hz]
  field_simp
  linear_combination -hb-hc

theorem kummer {K : Type*} [Field K] {a y i z : K} (hi : i^2= -1)
    (hz : z^2=(1+y^2)*(1+(2*a-y)^2)) :
    let c := (y+i)*(y-2*a-i)
    (c+z)^2=2*c*(z+(y-a)^2+1-a^2) := by
  intro c
  have he : c=(y-a)^2+1-a^2-2*a*i := by unfold c; linear_combination -hi
  rw [he]
  linear_combination hz+4*a^2*hi

theorem triple_eval {K : Type*} [Field K] (a S i : K) (hi : i^2= -1) :
    let P := fun Y => (S+Y)*(Y^2-4*a*Y+1)+8*a^2*Y
    P (-i)=4*a*i*(S-2*a-i) ∧ P (2*a+i)= -4*a^2*(S-2*a-i) := by
  dsimp
  constructor
  · linear_combination (S-i)*hi
  · linear_combination (S+2*a+i)*hi

theorem triple_class {K : Type*} [Field K] (a S i : K) (hi : i^2= -1) :
    (4*a*i*(S-2*a-i))*(-4*a^2*(S-2*a-i)) =
      2*a*(2*a*(1-i)*(S-2*a-i))^2 := by
  linear_combination -8*a^3*(S-2*a-i)^2*hi

theorem quarter_obstruction : ∀ x y z n : ZMod 4,
    (x^2=1 ∨ y^2=1 ∨ z^2=1) → x^2+y^2+z^2 ≠ 4*n := by decide

theorem odd_quarter_obstruction : ∀ x y z n : ZMod 4,
    x^2=1 → y^2=1 → z^2=1 → x^2+y^2+z^2 ≠ 2*n := by decide

theorem cauchy (x y z f g h : ℚ) :
    (x^2+y^2+z^2)*(f^2+g^2+h^2)-(x*f+y*g+z*h)^2 =
    (x*g-y*f)^2+(y*h-z*g)^2+(z*f-x*h)^2 := by ring

/-- The prime separating the other two quartics from the rotation curve.
Here m² is the numerator of the absolute value of 4a and q its denominator. -/
theorem no_exception {m q : ℕ} (hm : Odd m) (hq : 0 < q)
    (he : m^4=2*q^2+1) : False := by
  obtain ⟨k,hk⟩ := hm
  let t := k^2+k
  have hm2 : m^2=4*t+1 := by unfold t; rw [hk]; ring
  have hprod : (4*t)*(2*t+1)=q^2 := by
    have h : 2*((4*t)*(2*t+1))+1=2*q^2+1 := by
      rw [← he,show m^4=(m^2)^2 by ring,hm2]; ring
    omega
  have hc : Nat.Coprime (4*t) (2*t+1) := by
    apply Nat.coprime_of_dvd
    intro p hp hd hd'
    have hd2 : p ∣ 2*(2*t+1) := dvd_mul_of_dvd_right hd' 2
    rw [show 2*(2*t+1)=4*t+2 by ring] at hd2
    have hp2 := (Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp
      ((Nat.dvd_add_iff_right hd).mpr hd2)
    rw [hp2] at hd'
    omega
  obtain ⟨j,hj⟩ := exists_eq_pow_of_mul_eq_pow
    (show IsUnit (GCDMonoid.gcd (4*t) (2*t+1)) from Nat.isUnit_iff.mpr hc.gcd_eq_one) hprod
  have hjm : j < m := by
    by_contra! h
    have := Nat.pow_le_pow_left h 2
    omega
  have hj0 : j ≠ 0 := by
    rintro rfl'
    rw [rfl'] at hj
    have : 0 < q^2 := by positivity
    rw [hj] at hprod
    norm_num at hprod
    omega
  have := Nat.pow_le_pow_left (show j+1 ≤ m by omega) 2
  rw [show (j+1)^2=j^2+2*j+1 by ring] at this
  omega

/-- A square on the full cover must have the same parity on the two
sets of three branch points. The pairwise sums are the minus parity. -/
theorem masks : ∀ x y z : ZMod 2, y+z=0 → x+z=0 → x+y=0 →
    (x=0 ∧ y=0 ∧ z=0) ∨ (x=1 ∧ y=1 ∧ z=1) := by decide

theorem split_uvw {K : Type*} [Field K] {a b : K} (hb : b^2=1+a^2) (t : K) :
    let p := a*(1-t)+b*(1+t)
    (1-t)^2+p^2=2*b*((b+a)+(b-a)*t^2) ∧
    (1-t)^2+(2*a*(1-t)-p)^2=2*b*((b-a)+(b+a)*t^2) := by
  dsimp
  constructor <;> linear_combination -(1-t)^2*hb

theorem split_w {k : ℚ} (hk : k ≠ 0) (u : ℚ) :
    k^3*((k-1/k)^2*(k+u/k)-(1/k+k*u))=
      k^4*(k^2-2)+(1-2*k^2)*u := by field_simp; ring

theorem split_ratios (t : ℚ) :
    t^2*(t-2)+t*(2*t-1)=t*(t^2-1) ∧
    2*t-1+t*(t-2)=t^2-1 := by constructor <;> ring

#print axioms masks
#print axioms split_uvw
#print axioms split_w

/-- The two halves would give a triangle of square area. The standard
Fermat right-triangle theorem is passed explicitly as an input. -/
theorem different_halves {a b c : ℚ} (ha : a ≠ 0)
    (hsum : 2*a=b^2) (htarget : 1+a^2=c^2)
    (fermat : ∀ x y z m : ℚ, 0 < x → 0 < y → x^2+y^2=z^2 → x*y=2*m^2 → False) :
    False := by
  have hb : b ≠ 0 := by
    intro e
    rw [e] at hsum
    exact ha (by linarith)
  apply fermat (b^2) 2 (2*c) b (by positivity) (by norm_num)
  · rw [← hsum]
    linear_combination 4*htarget
  · ring

theorem descent_labels {j k l t c : ℚ} (h : j*k*l=c^2) :
    (t*j)*(t*k)*(t*l)=t*(t*c)^2 := by
  linear_combination t^3*h

#print axioms different_halves
#print axioms descent_labels

#print axioms no_exception
#print axioms no_three_kernel
#print axioms row_curve
#print axioms row_square
#print axioms kummer
#print axioms triple_eval
#print axioms triple_class
#print axioms odd_quarter_obstruction

/-- After extending a cyclic isogeny at both ends, apply the
Mazur-Kenku list. The classification itself is external. -/
theorem possible_degree {n : ℕ} (hn : 0 < n)
    (h : 4*n ≤ 19 ∨ 4*n ∈ ([21,25,27,37,43,67,163] : List ℕ)) :
    n=1 ∨ n=2 ∨ n=3 ∨ n=4 := by
  simp at h
  omega

theorem quotient_roots (x s r : ℚ) :
    x^2+2*(1+s^2)*x+(1-s^2)^2=(x+(s+1)^2)*(x+(s-1)^2) ∧
    x^2-2*(s^2+r^2)*x+(s^2-r^2)^2=(x-(s+r)^2)*(x-(s-r)^2) ∧
    (s+1)^2-(s-1)^2=4*s ∧ (s+r)^2-(s-r)^2=4*s*r := by
  refine ⟨?_,?_,?_,?_⟩ <;> ring

theorem difference_fourths {s r b : ℚ} (he : s^2-r^2=1)
    (h : s=b^2) : b^4-1=r^2 := by
  rw [h] at he
  linear_combination he

theorem ratio_fourths {s r b : ℚ} (hr : r ≠ 0) (he : s^2-r^2=1)
    (h : s*r=b^2) : (b/r)^4-1=(1/r)^2 := by
  field_simp
  linear_combination r^2*he-(s*r+b^2)*h

theorem no_reciprocal : ∀ n x y : ZMod 2, n=1 → n^2 ≠ 4*x*y := by decide

#print axioms possible_degree
#print axioms quotient_roots
#print axioms ratio_fourths
#print axioms no_reciprocal
end Cuboid.ArchiveMaps
