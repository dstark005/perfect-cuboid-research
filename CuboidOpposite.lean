import CuboidJointDet

/-! Opposite gcds and the six rotations. Exponents are logarithmic.
See research/cuboid_opposite.md for the factorization and counting steps. -/
namespace Cuboid.Opposite

theorem common_root {L M W x y z u g K N J k e : ℝ}
    (h1 : e*L*M=W*x*u^2) (h2 : e*(L^2-M^2)=2*y*z*g^2)
    (h3 : W*x*y*z=2*N*K^2) (h4 : L*M*(L^2-M^2)=N*(k*J)^2)
    (hn : 0<N) (hl : 0≤e*k*J) (hr : 0≤2*K*u*g) :
    e*k*J=2*K*u*g := by
  have h : N*(e*k*J)^2=N*(2*K*u*g)^2 := by
    calc
      _ = e^2*(N*(k*J)^2) := by ring
      _ = (e*L*M)*(e*(L^2-M^2)) := by rw [← h4]; ring
      _ = 2*(W*x*y*z)*u^2*g^2 := by rw [h1,h2]; ring
      _ = _ := by rw [h3]; ring
  exact (sq_eq_sq₀ hl hr).mp (mul_left_cancel₀ hn.ne' h)

theorem opposite_gap {A P B L h : ℝ} (a : 0<A) (p : 0<P)
    (h1 : h^2 ≤ P*B) (h2 : P*L^2 ≤ A*h^2) :
    1+L^2/A^2 ≤ 1+B/A := by
  have h3 := le_trans h2 (mul_le_mul_of_nonneg_left h1 a.le)
  have h4 : L^2 ≤ A*B := by
    apply le_of_mul_le_mul_left _ p
    nlinarith
  gcongr 1
  rw [div_le_div_iff₀ (by positivity) a]
  nlinarith [mul_le_mul_of_nonneg_right h4 a.le]

theorem scale : (113:ℚ)/200*(2-2*113/213)=113/213 ∧
    (4:ℚ)-6*113/213 < 2-2*113/213 ∧
    (2:ℚ)*5649/10000 < 8/7 ∧
    (113:ℚ)/200*(1-2/10000)<5649/10000 := by norm_num

/-- Products of corresponding slots on the two rotations. -/
theorem side_identities {s t q p l D k g x : ℤ}
    (a : D+k=l*s*q) (b : D-k=l*t*p) (c : g+x=l*t*q) (d : g-x=l*s*p) :
    l*(s+t)*(q+p)=2*(D+g) ∧ l*(s-t)*(q-p)=2*(D-g) ∧
    l*(s+t)*(q-p)=2*(k+x) ∧ l*(s-t)*(q+p)=2*(k-x) := by
  refine ⟨?_,?_,?_,?_⟩
  · linear_combination -a-b-c-d
  · linear_combination -a-b+c+d
  · linear_combination -a+b-c+d
  · linear_combination -a+b+c-d

theorem matched {s t q p l D k g x : ℤ}
    (a : D+k=l*s*q) (b : D-k=l*t*p) (c : g+x=l*t*q) (d : g-x=l*s*p)
    (m : (s-t)*q=(s+t)*p) : k=g := by
  have h : 2*(k-g)=0 := by linear_combination a-b-c-d+l*m
  omega

/-- The minima of the two pairs of opposite products recover the
smaller nonzero slot valuation. The two rotations are primitive. -/
theorem slot_min {s t q p : ℕ} (a : min s t=0) (b : min q p=0) :
    min (s+q) (t+p) + min (t+q) (s+p) = min (s+t) (q+p) := by omega

theorem excess_match {a b u z : ℕ}
    (one : z=u+a+4) (two : z=u+b+4) : a=b := by omega

theorem common_two {a b c u v z y : ℕ}
    (p : z=u+a+4) (q : z=u+b+4) (r : y=v+b+4) (s : y=v+c+4)
    (upper : a≤2) (zero : ¬ (a=0 ∧ b=0 ∧ c=0))
    (one : ¬ (a=1 ∧ b=1 ∧ c=1)) :
    a=2 ∧ b=2 ∧ c=2 := by omega

/-- In log base H, v is the scale of the dyadic J interval.
This version permits longer rotations and covers the lower ranges. -/
theorem both_gaps {U v w x y z t : ℝ} (hw : 2 ≤ w) (hu : 10^6*w ≤ U)
    (hv : v ≤ 145*U/10000) (hx : 0 ≤ x)
    (he : 465*U/10000-3*v-2 ≤ x+y+z+t) :
    let M := 1+2409*U/10000-2*v+128*w
    let Q := 5184*U/10000+4*v+2*(z+t)
    let W := Cuboid.JointDet.width U v
    34224 + 47740*(M-2*x) + 37820*(M-2*y+2*v) + 134726*W < 37820*Q ∧
    45 + 9*(M-2*x) + 7*(M-2*y+2*v) + 57*W < 7*Q + 120*(59*U/10000) := by
  dsimp [Cuboid.JointDet.width]
  constructor <;> linarith

theorem hard_window {U j p q s : ℝ} (u : 0<U)
    (hj : 5794*U/10000<j) (hk : 3*j<4*(4353*U/10000))
    (hp : j-4353*U/10000<p) (hd : q+2*(j-4353*U/10000)<4353*U/10000)
    (hs : s < j-4*(j-4353*U/10000)) :
    2*(j-5649*U/10000)<j-4353*U/10000 ∧ 1441*U/10000<p ∧
    q<1471*U/10000 ∧ s<30*U/10000 := by
  refine ⟨?_,?_,?_,?_⟩ <;> linarith

/-- A short slot is enumerable after prescribing three square roots. -/
theorem narrow_gap {U j j₃ : ℝ} (hu : 0<U) (hj : 5794*U/10000 < j)
    (ht : 3*j≤4*j₃) :
    2*(5001*U/10000) - 19*U/10000 - j₃ < 5649*U/10000 := by linarith

theorem full_forms {U j p : ℝ} (hj : 3*j<4*(4353*U/10000))
    (hp : (3*4999+4980)*U/10000 ≤ p) :
    8369*U/10000 < p-2*j := by linarith

theorem two_low {U p x y z : ℝ} (hu : 10^6 ≤ U)
    (hp : p<14351*U/10000) (hm : 8369*U/10000-2<x)
    (hy : 11298*U/10000<y) (hz : 11298*U/10000<z)
    (h : x+y+z≤1+2*p) : False := by linarith

theorem no_zero {U a b c : ℝ} (hu : 10^6≤U)
    (ha : 4046*U/10000-2≤a) (hb : 4046*U/10000-2≤b)
    (hc : 4046*U/10000-2≤c) (h : a+b+c≤U) : False := by linarith

theorem one_deficient {U u g g' : ℝ} (hu : 10^6≤U)
    (hg : 1441*U/10000≤g) (hs : g'≤30*U/10000)
    (h : u+g≤2119*U/10000+2) :
    u+g'+1<2038*U/10000 := by linarith

theorem high_middle {U p x y z a b c : ℝ}
    (hp : p<14351*U/10000) (h : x+y+z+a+b+c≤p)
    (hx : 4076*U/10000-2≤x+a) (hy : 4076*U/10000-2≤y+a)
    (hz : 1104*U/10000-2≤z)
    (hb : 2882*U/10000≤b) (hc : 2882*U/10000≤c)
    (hh : 11298*U/10000<x+y+b+c+2) :
    669*U/10000-6<a ∧ a<1949*U/10000+4 := by constructor <;> linarith

theorem middle_split {U a b u : ℝ} (hu : 10^6≤U)
    (h : a+b<1949*U/10000+4)
    (h1 : u+a≤2119*U/10000+2) (h2 : 2038*U/10000-1≤u+b) :
    a<1441*U/10000 := by linarith

#print axioms common_root
#print axioms opposite_gap
#print axioms scale
#print axioms side_identities
#print axioms matched
#print axioms slot_min
#print axioms excess_match
#print axioms common_two
#print axioms both_gaps
#print axioms hard_window
#print axioms no_zero
#print axioms one_deficient
#print axioms narrow_gap
#print axioms full_forms
#print axioms two_low
#print axioms high_middle
#print axioms middle_split
end Cuboid.Opposite
