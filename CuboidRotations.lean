import CuboidExplicitCutoff
import CuboidSignedFaces
import Mathlib.Data.Nat.Find

/-!
Shared rotations of the three equal-hypotenuse triangles.
The computer search and the Gaussian allocation step are external to Lean.
The last criterion records exactly what a maximal-point argument would need.
-/

namespace Cuboid.Rotations

/-- The projection of three rotated labels is a sphere precisely at a
zero of a binary quadratic. The two supplied coefficients may already
have had a common factor removed. -/
theorem binary_equation {x y z a b c m q u v A B C : ℤ}
    (ha : y^2 + x^2 + z^2 - (q*m)^2 = q^2*A)
    (hb : a*x + b*y + c*z = q^2*B)
    (hc : a^2+b^2+c^2-(q*m)^2 = q^2*C)
    (hq : q ≠ 0)
    (he : (u*x+v*a)^2 + (u*y+v*b)^2 + (u*z+v*c)^2 = (u^2+v^2)*(q*m)^2) :
    A*u^2 + 2*B*u*v + C*v^2 = 0 := by
  apply mul_left_cancel₀ (pow_ne_zero 2 hq)
  linear_combination he - u^2*ha - 2*u*v*hb - v^2*hc

/-- A nonzero root with square length lies in one of the two signed
directions checked by the search. The discriminant root is integral. -/
theorem slope_certificate {A B C u v t : ℤ} (hc : C ≠ 0) (ht : t ≠ 0)
    (hs : u^2+v^2=t^2) (he : A*u^2+2*B*u*v+C*v^2=0) :
    ∃ k r : ℤ, k^2 = B^2-A*C ∧ C*v = (k-B)*u ∧ C^2+(k-B)^2 = r^2 := by
  have hu : u ≠ 0 := by
    rintro rfl
    simp [hc] at he
    simp [he] at hs
    exact (pow_ne_zero 2 ht) hs.symm
  have hd : (B*u+C*v)^2 = u^2*(B^2-A*C) := by linear_combination C*he
  have hdu : u ∣ B*u+C*v := (Int.pow_dvd_pow_iff (by decide : 2 ≠ (0:ℕ))).mp
    ⟨B^2-A*C, hd⟩
  obtain ⟨k,hk⟩ := hdu
  have hkv : C*v = (k-B)*u := by linear_combination hk
  have hnorm : (C*t)^2 = u^2 * (C^2+(k-B)^2) := by
    linear_combination -C^2*hs + (C*v+(k-B)*u)*hkv
  have ht' : u ∣ C*t := (Int.pow_dvd_pow_iff (by decide : 2 ≠ (0:ℕ))).mp
    ⟨C^2+(k-B)^2, hnorm⟩
  obtain ⟨r,hr⟩ := ht'
  rw [hk,mul_pow] at hd
  rw [hr,mul_pow] at hnorm
  exact ⟨k,r,mul_left_cancel₀ (pow_ne_zero 2 hu) hd,hkv,
    (mul_left_cancel₀ (pow_ne_zero 2 hu) hnorm).symm⟩

/-- If the second coefficient on the diagonal vanishes, exchange axes. -/
theorem two_pivots {A B C u v t : ℤ} (hp : 0 < A+C) (ht : t ≠ 0)
    (hs : u^2+v^2=t^2) (he : A*u^2+2*B*u*v+C*v^2=0) :
    ∃ k r : ℤ, k^2 = B^2-A*C ∧
      ((C ≠ 0 ∧ C*v = (k-B)*u ∧ C^2+(k-B)^2 = r^2) ∨
       (C = 0 ∧ A*u = (k-B)*v ∧ A^2+(k-B)^2 = r^2)) := by
  by_cases hc : C = 0
  · obtain ⟨k,r,h₁,h₂,h₃⟩ := slope_certificate (A := C) (B := B) (C := A)
      (u := v) (v := u) (by omega) ht (by rw [add_comm,hs]) (by linear_combination he)
    rw [mul_comm C A] at h₁
    exact ⟨k,r,h₁,Or.inr ⟨hc,h₂,h₃⟩⟩
  · obtain ⟨k,r,h₁,h₂,h₃⟩ := slope_certificate hc ht hs he
    exact ⟨k,r,h₁,Or.inl ⟨hc,h₂,h₃⟩⟩

/-- Rotate a face and its opposite edge by the second root. -/
theorem second_pair (x a D T : ℤ) (hx : x^2+a^2 = D^2) :
    (D^2*x-2*T*a)^2 + (D^2*a+2*T*x)^2 = D^2*(D^4+4*T^2) := by
  linear_combination (D^4+4*T^2)*hx

theorem second_sphere {x y z a b c D T : ℤ}
    (he : x^2+y^2+z^2=D^2) (hf : a^2+b^2+c^2=2*D^2)
    (hT : T = a*x+b*y+c*z) :
    (D^2*x-2*T*a)^2 + (D^2*y-2*T*b)^2 + (D^2*z-2*T*c)^2 =
      D^2*(D^4+4*T^2) := by
  linear_combination D^4*he + 4*T^2*hf + 4*D^2*T*hT

/-- The other rotation of a degenerate brick would give a point on
y² = x(x-1)(x+4). The rational point computation is separate. -/
theorem degenerate_curve {s t w : ℚ} (hc : s^2+t^2=1)
    (hw : w^2=1+4*t^2) :
    (4*t*s*w)^2 = (-4*t^2)*(-4*t^2-1)*(-4*t^2+4) := by
  linear_combination 16*t^2*w^2*hc + 16*t^2*(1-t^2)*hw

/-- Every old body prime has two extreme allocations. The four common
valuations, up to order, are 0, 0, d, 2e-d. -/
theorem four_minima (e d : ℕ) (hd : d ≤ e) :
    min (2*e) (2*e-d) + min (2*e) d + 0 + 0 = 2*e := by omega

/-- t is the minimum exponent at one split prime. l and r are the
valuations of the sum of squares at that prime and its conjugate. -/
theorem content_valuation (e t l r : ℕ) (ht : t ≤ 2*e)
    (hl : (t < 2*e → l = 2*t) ∧ (t = 2*e → 4*e ≤ l))
    (hr : min (2*e) (2*t) ≤ r) (heq : t = 2*e → r = 2*e) :
    min (t+r) l = 2*t := by omega

/-- A uniform height bound yields a largest primitive witness whenever
there is any witness. No enumeration of the interval is required. -/
theorem largest_from_bound (M : ℕ) (bound : ∀ p : PrimitiveBox, p.D ≤ (M:ℤ))
    (h : ExistsPerfect) : ∃ p : PrimitiveBox, ∀ q : PrimitiveBox, q.D ≤ p.D := by
  classical
  obtain ⟨x,y,z,a,b,c,D,hp,hprim⟩ := exists_primitive_witness h
  let P (n : ℕ) := ∃ p : PrimitiveBox, p.D = (n:ℤ)
  have hw : P D.toNat :=
    ⟨⟨x,y,z,a,b,c,D,hp,hprim⟩, (Int.toNat_of_nonneg hp.2.2.2.2.2.2.1.le).symm⟩
  have hb : D ≤ (M:ℤ) := bound ⟨x,y,z,a,b,c,D,hp,hprim⟩
  obtain ⟨p,he⟩ := Nat.findGreatest_spec (show D.toNat ≤ M by omega) hw
  refine ⟨p,fun q => ?_⟩
  have hq := bound q
  have hqp := q.perfect.2.2.2.2.2.2.1
  have hg := Nat.le_findGreatest (P := P) (show q.D.toNat ≤ M by omega)
    (show P q.D.toNat from ⟨q,(Int.toNat_of_nonneg hqp.le).symm⟩)
  omega

/-- A square companion whose primitive scale factor is g cannot fail
to increase height unless g exceeds the original body's square. -/
theorem large_content {D N g T d : ℤ} (hD : 0 < D) (hN : 0 < N)
    (hg : 0 < g) (ht : T ≠ 0) (hs : N^2 = D^4+4*T^2)
    (hscale : D*N = g*d) (hsmall : d ≤ D) : D^2 < g := by
  have hi : D^2 < N := by
    by_contra! hn
    have hle := pow_le_pow_left₀ hN.le hn 2
    nlinarith only [hle,hs,sq_pos_of_ne_zero ht]
  have he : D*N ≤ D*g := by
    rw [hscale,mul_comm D g]
    exact mul_le_mul_of_nonneg_left hsmall hg.le
  exact hi.trans_le (le_of_mul_le_mul_left he hD)

def Companion (p : PrimitiveBox) (g : ℤ) : Prop :=
  ∃ (q : PrimitiveBox) (N T : ℤ), 0 < N ∧ 0 < g ∧ T ≠ 0 ∧
    N^2 = p.D^4 + 4*T^2 ∧ p.D*N = g*q.D

/-- If every primitive point supplied two square companions whose
contents obey the product bound, the upper cutoff would imply emptiness.
The pair-existence hypothesis is deliberately explicit. -/
theorem no_box_of_two_companions (M : ℕ)
    (bound : ∀ p : PrimitiveBox, p.D ≤ (M:ℤ))
    (step : ∀ p : PrimitiveBox, ∃ g h : ℤ, Companion p g ∧ Companion p h ∧ g*h ≤ p.D^4) :
    ¬ ExistsPerfect := by
  intro he
  obtain ⟨p,hmax⟩ := largest_from_bound M bound he
  have hD := p.perfect.2.2.2.2.2.2.1
  obtain ⟨g,h,hg,hh,hmul⟩ := step p
  have gain (u : ℤ) (hu : Companion p u) : p.D^2 < u := by
    obtain ⟨q,N,T,hN,hpos,ht,hs,hw⟩ := hu
    exact large_content hD hN hpos ht hs hw (hmax q)
  have hlt : p.D^2*p.D^2 < g*h := by
    have hgp : 0 < g := lt_trans (by positivity) (gain g hg)
    exact lt_trans (mul_lt_mul_of_pos_right (gain g hg) (show 0 < p.D^2 by positivity))
      (mul_lt_mul_of_pos_left (gain h hh) hgp)
  nlinarith only [hlt,hmul]

theorem cutoff_strategy (alt : Explicit.HeightAlternative (32*Explicit.L^2)
    (Explicit.exceptionalHeight Explicit.L))
    (step : ∀ p : PrimitiveBox, ∃ g h : ℤ, Companion p g ∧ Companion p h ∧ g*h ≤ p.D^4) :
    ¬ ExistsPerfect :=
  no_box_of_two_companions _ (Explicit.global_cutoff alt).1 step

/- The class 2 in the 2-isogeny descent would require this quartic
to be a square with at least one of the homogeneous coordinates odd. -/
set_option maxHeartbeats 2000000 in
theorem no_two_class : ∀ x y z : ZMod 8,
    (x^2 = 1 ∨ y^2 = 1) → z^2 ≠ 2*x^4+3*x^2*y^2-2*y^4 := by decide

set_option maxHeartbeats 3000000 in
theorem no_square_companions_mod83 :
    let x : ZMod 83 := 17
    let y : ZMod 83 := 15
    let z : ZMod 83 := 20
    let a : ZMod 83 := 25
    let b : ZMod 83 := 5
    let c : ZMod 83 := 4
    x^2+y^2+z^2 = 1 ∧ x^2+a^2 = 1 ∧ y^2+b^2 = 1 ∧ z^2+c^2 = 1 ∧
    (∀ w : ZMod 83, w^2 ≠ 1+4*(a*x+b*y+c*z)^2 ∧
      w^2 ≠ 1+4*(a*x+b*y-c*z)^2 ∧ w^2 ≠ 1+4*(a*x-b*y+c*z)^2 ∧
      w^2 ≠ 1+4*(-a*x+b*y+c*z)^2) := by decide

/-- A square companion with content g forces D^3 < g times the
common upper bound, independent of the value of the square root. -/
theorem companion_gap {p : PrimitiveBox} {g B : ℤ}
    (bound : ∀ q : PrimitiveBox, q.D ≤ B) (h : Companion p g) :
    p.D^3 < g*B := by
  obtain ⟨q,N,T,hN,hg,ht,hs,he⟩ := h
  have hd := p.perfect.2.2.2.2.2.2.1
  have hi : p.D^2 < N := by
    by_contra! hn
    have hle := pow_le_pow_left₀ hN.le hn 2
    nlinarith only [hle,hs,sq_pos_of_ne_zero ht]
  calc
    p.D^3 = p.D*p.D^2 := by ring
    _ < p.D*N := mul_lt_mul_of_pos_left hi hd
    _ = g*q.D := he
    _ ≤ _ := mul_le_mul_of_nonneg_left (bound q) hg.le

private theorem join_lt {x y z w : ℤ} (hx : 0 < x) (hz : 0 < z)
    (h : x < y) (k : z < w) : x*z < y*w :=
  lt_trans (mul_lt_mul_of_pos_right h hz) (mul_lt_mul_of_pos_left k (hx.trans h))

/-- Three successful images exclude every height with D^5 ≥ B^3. -/
theorem three_height {p : PrimitiveBox} {g h i B : ℤ}
    (bound : ∀ q : PrimitiveBox, q.D ≤ B) (hg : Companion p g)
    (hh : Companion p h) (hi : Companion p i) (hc : g*h*i ≤ p.D^4) :
    p.D^5 < B^3 := by
  have hd := p.perfect.2.2.2.2.2.2.1
  have hb := hd.trans_le (bound p)
  have hp : 0 < p.D^3 := by positivity
  apply lt_of_mul_lt_mul_left _ (show 0 ≤ p.D^4 by positivity)
  calc
    p.D^4*p.D^5 = (p.D^3*p.D^3)*p.D^3 := by ring
    _ < (g*B*(h*B))*(i*B) := join_lt (mul_pos hp hp) hp
      (join_lt hp hp (companion_gap bound hg) (companion_gap bound hh)) (companion_gap bound hi)
    _ = g*h*i*B^3 := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_right hc (by positivity)

/-- Four successful images exclude every height with D^2 ≥ B. -/
theorem four_height {p : PrimitiveBox} {g h i j B : ℤ}
    (bound : ∀ q : PrimitiveBox, q.D ≤ B) (hg : Companion p g)
    (hh : Companion p h) (hi : Companion p i) (hj : Companion p j)
    (hc : g*h*i*j = p.D^4) : p.D^2 < B := by
  have hd := p.perfect.2.2.2.2.2.2.1
  have hb := hd.trans_le (bound p)
  have hp : 0 < p.D^3 := by positivity
  have hh' : p.D^4*(p.D^2)^4 < p.D^4*B^4 := by
    calc
      _ = (p.D^3*p.D^3)*(p.D^3*p.D^3) := by ring
      _ < (g*B*(h*B))*(i*B*(j*B)) := join_lt (mul_pos hp hp) (mul_pos hp hp)
        (join_lt hp hp (companion_gap bound hg) (companion_gap bound hh))
        (join_lt hp hp (companion_gap bound hi) (companion_gap bound hj))
      _ = g*h*i*j*B^4 := by ring
      _ = _ := by rw [hc]
  by_contra! hle
  exact (not_le_of_gt hh') (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hb.le hle 4)
    (by positivity))

/-- Reversing the same signed rotation twice returns the original row
up to a common positive scalar. -/
theorem reverse_row (x a N T : ℤ) :
    (N*(N^2+4*T^2))*(N*x-2*T*a) -
      2*(-T*(N^2+4*T^2))*(N*a+2*T*x) = (N^2+4*T^2)^2*x ∧
    (N*(N^2+4*T^2))*(N*a+2*T*x) +
      2*(-T*(N^2+4*T^2))*(N*x-2*T*a) = (N^2+4*T^2)^2*a := by
  constructor <;> ring

theorem reverse_sum {x y z a b c N T : ℤ}
    (he : x^2+y^2+z^2=N) (hf : a^2+b^2+c^2=2*N)
    (ht : a*x+b*y+c*z=T) :
    (N*x-2*T*a)*(N*a+2*T*x) + (N*y-2*T*b)*(N*b+2*T*y) +
    (N*z-2*T*c)*(N*c+2*T*z) = -T*(N^2+4*T^2) := by
  linear_combination (N^2-4*T^2)*ht + 2*N*T*he - 2*N*T*hf

/-- The two adjacent bricks use distinct signs at the middle vertex.
The three N values are squared body lengths and need not be squares. -/
theorem path_growth {U N V g h : ℤ} (hu : 0 < U) (hn : 0 < N) (hv : 0 < V)
    (hg : 0 < g) (hh : 0 < h)
    (hp : N^3 < g^2*U) (hq : N^3 < h^2*V) (hc : g*h ≤ N^2) :
    N^2 < U*V := by
  have hk : 0 < N^3 := by positivity
  apply lt_of_mul_lt_mul_left _ (show 0 ≤ N^4 by positivity)
  calc
    N^4*N^2 = N^3*N^3 := by ring
    _ < (g^2*U)*(h^2*V) := join_lt hk hk hp hq
    _ = (g*h)^2*(U*V) := by ring
    _ ≤ (N^2)^2*(U*V) := mul_le_mul_of_nonneg_right
      (pow_le_pow_left₀ (mul_pos hg hh).le hc 2) (mul_pos hu hv).le
    _ = _ := by ring

#print axioms reverse_row
#print axioms reverse_sum
#print axioms path_growth
#print axioms three_height
#print axioms four_height
#print axioms binary_equation
#print axioms two_pivots
#print axioms second_pair
#print axioms second_sphere
#print axioms degenerate_curve
#print axioms content_valuation
#print axioms no_two_class
#print axioms no_square_companions_mod83
#print axioms cutoff_strategy
end Cuboid.Rotations
