import CuboidComplement

/-! The lifted determinant on a quadratic factor.
See research/cuboid_quotient_grid.md for the minor and interval arguments. -/
namespace Cuboid.QuotientGrid
open Finset

abbrev J := Fin 27
def j (a : J) : ℕ := if a.val < 7 then 0 else if a.val < 16 then 1 else 2
def i (a : J) : ℕ := if a.val < 7 then a.val else if a.val < 16 then a.val-7 else a.val-16

theorem shape : PowerGrid.Shape 2 j i := by
  constructor
  · intro a
    simp only [j]; split_ifs <;> omega
  intro a h k
  simp only [j,i] at h k
  by_cases low : a.val<16
  · have ha : 9≤a.val := by split_ifs at h k <;> omega
    refine ⟨⟨a.val-1,by omega⟩,⟨a.val-2,by omega⟩,⟨a.val-9,by omega⟩,?_⟩
    simp only [j,i,Fin.lt_def]
    split_ifs <;> omega
  · have ha : 18≤a.val := by split_ifs at h k <;> omega
    refine ⟨⟨a.val-1,by omega⟩,⟨a.val-2,by omega⟩,⟨a.val-11,by omega⟩,?_⟩
    simp only [j,i,Fin.lt_def]
    split_ifs <;> omega

theorem quad_profile : (∑ a : J, min (j a) (i a/2))=23 ∧
    (∑ a : J, j a)=31 ∧ (∑ a : J, (2-j a))=23 ∧ (∑ a : J, i a)=112 := by
  decide +kernel

def tab (x y t : J → ℤ) : Matrix J J ℤ :=
  Matrix.of fun a b => (x a)^(j b)*(y a)^(2-j b)*(t a)^(i b)

theorem modulus {x y t : J → ℤ} {P C D : ℤ}
    (con : ∀ a, D ∣ x a*(P-t a)^2+C*y a) :
    D^23 ∣ (tab x y t).det := by
  have h := PowerGrid.modulus_power shape x y t P C D con
  rw [quad_profile.1] at h
  exact h

/-- The substitution that defines the content, in homogeneous coordinates. -/
theorem eval_content {p x y c D z : ℤ} (h : x*p^2=c*y+D*z) (a b f : ℤ) :
    p^4*(a*x^2+b*x*y+f*y^2) =
       (a*c^2+b*c*p^2+f*p^4)*y^2 + D*(2*a*c+b*p^2)*y*z + D^2*a*z^2 := by
  rw [show p^4*(a*x^2+b*x*y+f*y^2) =
    a*(x*p^2)^2+b*p^2*(x*p^2)*y+f*p^4*y^2 by ring, h]; ring

theorem content_vanish {p v Q : ℤ} (hp : IsCoprime p Q)
    (hd : Q ∣ p^4*v) (hs : |v| < Q) : v=0 :=
  NextCoeff.small_zero ((show IsCoprime Q (p^4) from hp.symm.pow_right).dvd_of_dvd_mul_left hd) hs

/-- After moving from t to p, the adapted columns have distinct
(s,h) and hence distinct nonzero pivot monomials at primes of D. -/
def h (a : J) := min (j a) (i a/2)
def s (a : J) := 4+i a-2*j a

theorem pivots : ∀ a b : J, s a=s b → h a=h b → a=b := by decide +kernel

theorem multiples {K : Type*} [Field K] {G : Polynomial K} (hG : G ≠ 0)
    (A : Polynomial K) (ha : G*A=0) : A=0 :=
  (mul_eq_zero.mp ha).resolve_left hG

/-- Lower bound on the complementary-minor scalar from an integral
linear combination of the weighted kernel minors, and the local lift. -/
theorem scalar_divisor {ι : Type*} [Fintype ι] (u m : ι → ℤ)
    {g Q D B : ℤ} {k : ℕ}
    (bez : ∑ a, u a*m a=Q^k)
    (each : ∀ a, D^23 ∣ g*m a)
    (aux : B ∣ g) (cop : IsCoprime (D^23) B) :
    D^23*B ∣ g*Q^k := by
  refine cop.mul_dvd ?_ (dvd_mul_of_dvd_left aux _)
  rw [← bez, Finset.mul_sum]
  apply Finset.dvd_sum
  intro a _
  rw [mul_left_comm]
  exact dvd_mul_of_dvd_right (each a) _

theorem paired_size {g K D M Q T A : ℝ}
    (hg : 0≤g)
    (lo : D*M ≤ g*Q) (ker : Q*T ≤ A*K)
    (hi : g*K ≤ 1) (ha : 0≤A) (ht : 0≤T) : D*M*T ≤ A := by
  have hl := mul_le_mul_of_nonneg_right lo ht
  calc
    _ ≤ g*Q*T := hl
    _ = g*(Q*T) := by ring
    _ ≤ g*(A*K) := mul_le_mul_of_nonneg_left ker hg
    _ = A*(g*K) := by ring
    _ ≤ A := by simpa using mul_le_mul_of_nonneg_left hi ha

theorem lift {r n : ℕ} (A : Matrix (Fin r) (Fin r) ℤ) (m : ℕ)
    (u y : Fin r → ℤ) (c : Fin r → Fin n → ℤ)
    (approx : ∀ a b, (A a b : ZMod (m^(r*(r-1)/2))) =
        ((y a * ∑ k : Fin n, ((m:ℤ)*u a)^k.val*c b k : ℤ) : ZMod (m^(r*(r-1)/2)))) :
    (m:ℤ)^(r*(r-1)/2) ∣ A.det := by
  let B : Matrix (Fin r) (Fin r) ℤ := Matrix.of fun a b =>
    ∑ k : Fin n, ((m:ℤ)*u a)^k.val*c b k
  have h : (m:ℤ)^(r*(r-1)/2) ∣ B.det := by
    simpa only [Fintype.card_fin] using (PowerGrid.local_det u c (m:ℤ))
  let f := Int.castRingHom (ZMod (m^(r*(r-1)/2)))
  let E : Matrix (Fin r) (Fin r) ℤ := Matrix.of fun a b => y a * B a b
  have he : f.mapMatrix A = f.mapMatrix E := by
    ext a b
    exact approx a b
  have hb : (m:ℤ)^(r*(r-1)/2) ∣ E.det := by
    unfold E
    rw [Matrix.det_mul_column]
    exact dvd_mul_of_dvd_right h _
  rw [← Nat.cast_pow,← ZMod.intCast_zmod_eq_zero_iff_dvd] at hb ⊢
  change f A.det = 0
  rw [f.map_det,he,← f.map_det]
  exact hb

def cols (a : ℕ) := 280+2*a
set_option maxRecDepth 8192 in
set_option maxHeartbeats 2000000 in
theorem profile :
    (∑ a ∈ range 201, cols a)=96480 ∧
    (∑ a ∈ range 201, a*cols a)=11001400 ∧
    (∑ a ∈ range 201, (200-a)*cols a)=8294600 ∧
    (∑ a ∈ range 201, (cols a-1)*cols a/2)=24460360 ∧
    (∑ a ∈ range 201, a*(279+a))=8294600 := by decide +kernel

theorem range_bound {U j a v : ℝ} (hu : 0<U)
    (ht : j-a < 442*U/1000) (hv : 558*U/1000+v≤j) (ha : 4*a≤j) :
    v ≤ 31334*U/1000000 ∧ 116*U/1000+v < a := by constructor <;> linarith

theorem start {U v w x y D : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤31334*U/1000000) (hx : x≤4+268*U/1000-2*v)
    (h : x+y-D≤8-116*U/1000-2*v) :
    1640160+11001400*x+8294600*y+24460360*(1+v+64*U/10000)<8294600*D := by
  linarith

theorem second {U v w x y D : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤31334*U/1000000) (hx : x≤4+268*U/1000-2*v+128*w)
    (h : x+y-D≤8-232*U/1000+256*w) :
    let t := 1+v+7*U/1000
    1640160+11001400*x+8294600*y+24460360*t<8294600*D ∧
    29+7*x+5*y+31*t<5*D+66*(7*U/1000) := by
  dsimp only; constructor <;> linarith

set_option maxHeartbeats 2000000 in
theorem lift_gap {U v w x y D u : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤31334*U/1000000) (hx : x≤4+268*U/1000-2*v)
    (h : x+y-D≤8-116*U/1000-2*v)
    (hu : 64*U/10000≤u) (k : ℕ) (hk : k≤7) :
    10000+31*x+23*y+(112-(k:ℝ)*(k-1:ℝ)/2)*(v+u) <
    23*D+(27-(k:ℝ))*(26-(k:ℝ))/2*u := by
  have hh : k=0 ∨ k=1 ∨ k=2 ∨ k=3 ∨ k=4 ∨ k=5 ∨ k=6 ∨ k=7 := by omega
  rcases hh with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> norm_num <;> linarith

theorem end_lift {U v w x y D u : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤31334*U/1000000) (hx : x≤4+268*U/1000-2*v)
    (h : x+y-D≤8-116*U/1000-2*v)
    (hu : 2*U/100≤u) :
    29+7*x+5*y+31*(v+u)<5*D+66*u := by linarith

theorem sizes {U v w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤31334*U/1000000) :
    4+268*U/1000+128*w<269*U/1000 ∧
    10-116*U/1000+256*w+2*v<0 ∧
    5+268*U/1000+256*w<279*U/1000 ∧
    5+152*U/1000+256*w<232*U/1000 ∧
    21*5+21*269*U/1000+110*v<10*U ∧
    679*(1+v+7*U/1000)+200*269*U/1000<81*U := by
  refine ⟨?_,?_,?_,?_,?_,?_⟩ <;> linarith

theorem cost : (203:ℚ)*694/999+1/10<160 ∧ (164:ℕ)+2*6+1≤180 ∧
    (558:ℚ)/1000+180/10^6<5604/10000+57/10^6 := by norm_num

#print axioms shape
#print axioms quad_profile
#print axioms modulus
#print axioms eval_content
#print axioms content_vanish
#print axioms pivots
#print axioms multiples
#print axioms scalar_divisor
#print axioms paired_size
#print axioms lift
#print axioms profile
#print axioms range_bound
#print axioms start
#print axioms second
#print axioms lift_gap
#print axioms end_lift
#print axioms sizes
#print axioms cost
end Cuboid.QuotientGrid
