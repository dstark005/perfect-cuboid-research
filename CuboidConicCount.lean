import CuboidNextCoeff

/-! Algebra and determinant checks for research/cuboid_conic_count.md. -/
namespace Cuboid.ConicCount
open Finset

section Arc

def vol {R : Type*} [CommRing R] (a b c d e f g h i : R) : R :=
  a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)

theorem two_roots {K : Type*} [Field K] {A B x y : K} (ha : A ≠ 0)
    (hx : A*x^2+B=0) (hy : A*y^2+B=0) : y=x ∨ y= -x := by
  have h : A*((y-x)*(y+x))=0 := by linear_combination hy - hx
  rcases mul_eq_zero.mp (mul_eq_zero.mp h |>.resolve_left ha) with h1|h2
  · exact Or.inl (sub_eq_zero.mp h1)
  · exact Or.inr (eq_neg_of_add_eq_zero_left h2)

theorem pattern {a b c d e f g h i m u : ℤ}
    (h1 : m ∣ a-u*b) (h2 : m ∣ d-u*e) (h3 : m ∣ g-u*h) :
    m ∣ vol a b c d e f g h i := by
  have r : vol a b c d e f g h i =
      (a-u*b)*(e*i-f*h)-(d-u*e)*(b*i-c*h)+(g-u*h)*(b*f-c*e) := by
    unfold vol
    ring
  rw [r]
  exact dvd_add (dvd_sub (dvd_mul_of_dvd_left h1 _) (dvd_mul_of_dvd_left h2 _))
    (dvd_mul_of_dvd_left h3 _)

theorem circle {s t : ℝ} (hs : 0<s) (ht : 0<t) (he : s^2+t^2=1) :
    let q := t/(1+s)
    0<q ∧ q<1 ∧ s*(1+q^2)=1-q^2 ∧ t*(1+q^2)=2*q := by
  dsimp only
  refine ⟨by positivity, (div_lt_one (by positivity)).mpr (by nlinarith), ?_, ?_⟩
  · field_simp
    linear_combination (s+1)*he
  · field_simp
    linear_combination he

theorem scaling (a b c d e f g h i x y z : ℝ) :
    vol (x*a) (y*b) (z*c) (x*d) (y*e) (z*f) (x*g) (y*h) (z*i)
      = x*y*z*vol a b c d e f g h i := by
  unfold vol
  ring

theorem arc_formula (p q r u v w : ℝ) :
    vol (u*(1-p^2)) (u*(2*p)) (u*(1+p^2))
        (v*(1-q^2)) (v*(2*q)) (v*(1+q^2))
        (w*(1-r^2)) (w*(2*r)) (w*(1+r^2)) =
    4*u*v*w*(p-q)*(q-r)*(r-p) := by
  unfold vol
  ring

theorem arc_distinct {p q r u v w : ℝ} (hu : u ≠ 0) (hv : v ≠ 0) (hw : w ≠ 0)
    (hp : p ≠ q) (hq : q ≠ r) (hr : r ≠ p) :
    vol (u*(1-p^2)) (u*(2*p)) (u*(1+p^2))
        (v*(1-q^2)) (v*(2*q)) (v*(1+q^2))
        (w*(1-r^2)) (w*(2*r)) (w*(1+r^2)) ≠ 0 := by
  rw [arc_formula]
  exact mul_ne_zero (mul_ne_zero (mul_ne_zero
    (mul_ne_zero (mul_ne_zero (mul_ne_zero (by norm_num) hu) hv) hw)
    (sub_ne_zero.mpr hp)) (sub_ne_zero.mpr hq)) (sub_ne_zero.mpr hr)

theorem arc_gap {p q r u v w M S δ : ℝ}
    (hs : 0<S) (hm : 0<M) (hd : 0<δ) (width : 16*M*δ = 3*S)
    (hu : |u|≤M) (hv : |v|≤M) (hw : |w|≤M)
    (hp : |p-q|≤δ) (hq : |q-r|≤δ) (hr : |r-p|≤δ) :
    |4*u*v*w*(p-q)*(q-r)*(r-p)| < S^3/8 := by
  simp only [abs_mul,abs_of_pos (by norm_num : (0:ℝ)<4)]
  calc
    _ ≤ 4*M*M*M*δ*δ*δ := by gcongr
    _ = 4*(3*S/16)^3 := by rw [← width]; ring
    _ < _ := by linarith [show 0<S^3 by positivity]

end Arc

section Local

abbrev I := Fin 12
abbrev Mat := Matrix I I ℤ
def j (a : I) : ℕ := if a.val < 5 then 0 else 1
def i (a : I) : ℕ := if a.val < 5 then a.val else a.val-5

theorem shape : PowerGrid.Shape 1 j i := by
  constructor
  · intro a
    simp only [j]
    split <;> omega
  intro a h k
  simp only [j,i] at h k
  have ha : 7≤a.val := by split_ifs at h k <;> omega
  refine ⟨⟨a.val-1,by omega⟩,⟨a.val-2,by omega⟩,⟨a.val-7,by omega⟩,?_⟩
  simp only [j,i,Fin.lt_def]
  split_ifs <;> omega

theorem small_profile : (∑ a : I, min (j a) (i a/2))=5 ∧
    (∑ a : I, j a)=7 ∧ (∑ a : I, (1-j a))=5 ∧ (∑ a : I, i a)=31 := by
  decide +kernel

def tab (x y t : I → ℤ) : Mat :=
  Matrix.of fun a b => (x a)^(j b)*(y a)^(1-j b)*(t a)^(i b)

theorem signed_moduli {x y t : I → ℤ} {P C d e : ℤ}
    (plus : ∀ a, d ∣ x a*(P-t a)^2+C*y a)
    (minus : ∀ a, e ∣ x a*(P-t a)^2-C*y a) (cop : IsCoprime d e) :
    (d*e)^5 ∣ (tab x y t).det := by
  have h1 := PowerGrid.modulus_power shape x y t P C d plus
  have h2 := PowerGrid.modulus_power shape x y t P (-C) e
    (fun a => by simpa only [neg_mul,← sub_eq_add_neg] using minus a)
  rw [small_profile.1] at h1 h2
  rw [mul_pow]
  exact cop.pow.mul_dvd h1 h2

theorem lift12 (A : Mat) (m : ℕ) {r : ℕ} (u y : I → ℤ) (c : I → Fin r → ℤ)
    (approx : ∀ a b, (A a b : ZMod (m^66)) =
        ((y a * ∑ k : Fin r, ((m:ℤ)*u a)^k.val*c b k : ℤ) : ZMod (m^66))) :
    (m:ℤ)^66 ∣ A.det := by
  let B : Mat := Matrix.of fun a b => ∑ k : Fin r, ((m:ℤ)*u a)^k.val*c b k
  have h : (m:ℤ)^66 ∣ B.det := by
    simpa only [I,Fintype.card_fin,show (12:ℕ)*(12-1)/2=66 by decide] using
      (PowerGrid.local_det u c (m:ℤ))
  let f := Int.castRingHom (ZMod (m^66))
  let E : Mat := Matrix.of fun a b => y a * B a b
  have he : f.mapMatrix A = f.mapMatrix E := by
    ext a b
    exact approx a b
  have hb : (m:ℤ)^66 ∣ E.det := by
    unfold E
    rw [Matrix.det_mul_column]
    exact dvd_mul_of_dvd_right h _
  rw [← Nat.cast_pow,← ZMod.intCast_zmod_eq_zero_iff_dvd] at hb ⊢
  change f A.det = 0
  rw [f.map_det,he,← f.map_det]
  exact hb

theorem joint12 {x y t : I → ℤ} {P C d e : ℤ} {m : ℕ}
    (plus : ∀ a, d ∣ x a*(P-t a)^2+C*y a)
    (minus : ∀ a, e ∣ x a*(P-t a)^2-C*y a) (cop : IsCoprime d e)
    (aux : IsCoprime (d*e) (m:ℤ)) {n : ℕ} (u : I → ℤ) (c : I → Fin n → ℤ)
    (approx : ∀ a b, (tab x y t a b : ZMod (m^66)) =
        ((y a * ∑ k : Fin n, ((m:ℤ)*u a)^k.val*c b k : ℤ) : ZMod (m^66)))
    (small : |(tab x y t).det| < (d*e)^5*(m:ℤ)^66) :
    (tab x y t).det = 0 :=
  NextCoeff.small_zero (aux.pow.mul_dvd (signed_moduli plus minus cop)
    (lift12 _ m u y c approx)) small

end Local

def cols (j : ℕ) := 286+2*j
set_option maxRecDepth 8192 in
set_option maxHeartbeats 2000000 in
theorem profile :
    (∑ j ∈ range 201, cols j)=97686 ∧
    (∑ j ∈ range 201, j*cols j)=11122000 ∧
    (∑ j ∈ range 201, (200-j)*cols j)=8415200 ∧
    (∑ j ∈ range 201, (cols j-1)*cols j/2)=25042255 ∧
    (∑ j ∈ range 201, j*(285+j))=8415200 := by
  decide +kernel

theorem window {U J a v : ℝ} (ht : J-a < 879*U/2000)
    (hv : 1121*U/2000+v ≤ J) (ha : 4*a ≤ J) :
    v ≤ 51*U/2000 ∧ 121*U/1000+v < a := by constructor <;> linarith

theorem budget {U p q D v x y : ℝ} (h : 1121*U/2000+v≤p+q+D/2+2)
    (a : 121*U/1000+v-1≤p) (b : 121*U/1000+v-1≤q)
    (hx : x≤2+U/2-2*p) (hy : y≤2+U/2-2*q) :
    x≤4+129*U/500-2*v ∧ y≤4+129*U/500-2*v ∧
    x+y-D≤8-121*U/1000-2*v := by refine ⟨?_,?_,?_⟩ <;> linarith

theorem gaps {U v w x y D : ℝ} (hw : 2 ≤ w) (hU : 10^6*w≤U)
    (hv : v≤51*U/2000) (hx : x≤4+129*U/500-2*v)
    (h : x+y-D≤8-121*U/1000-2*v) :
    let t := 1+v+247*U/25000
    1660662 +11122000*x+8415200*y+25042255*t < 8415200*D ∧
    29 +7*x+5*y+31*t < 5*D+66*(247*U/25000) := by
  dsimp only
  constructor <;> linarith

theorem diminished {U v w x y D : ℝ} (hw : 2 ≤ w) (hU : 10^6*w≤U)
    (hv : v≤51*U/2000) (hx : x≤4+129*U/500-2*v+128*w)
    (h : x+y-D≤8-121*U/500+256*w) :
    29+7*x+5*y+31*v<5*D := by linarith

theorem terminal_size {U w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U) :
    5+129*U/500+256*w<1121*U/4000 ∧ 5+137*U/1000+256*w<121*U/500 := by
  constructor <;> linarith

theorem lattice_gap {U v w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤51*U/2000) :
    10-121*U/1000+256*w+2*v<0 := by linarith

theorem heights {U v w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U) (hv : v≤51*U/2000) :
    685*(1+v+247*U/25000)+200*(26*U/100) < 80*U ∧
    138000*(18+80*U) < 12000000*U ∧
    4+129*U/500+128*w < 26*U/100 := by
  refine ⟨?_,?_,?_⟩ <;> linarith

/-- Once all factors not fitting the small rectangle have been charged
via local determinants, the interpolated graphs have both degrees ≤ 6. -/
theorem factor_split {a b : ℕ} (ha : a ≤ 685) (hb : b ≤ 200) (h : 1 ≤ b) :
    (b=1 ∧ a≤6) ∨ ((6<a ∨ 1<b) ∧ a+6*b≤1885 ∧ 2*a*b≤274000) := by
  by_cases k : b=1 ∧ a≤6
  · exact Or.inl k
  right
  have m : 2*a*b ≤ 2*685*200 := Nat.mul_le_mul (Nat.mul_le_mul_left _ ha) hb
  omega

theorem graph_resultant {U v w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤51*U/2000) :
    13*4+13*26*U/100+42*v < 9*U/2 ∧ 12*4+12*(9*U/2) < 55*U ∧
    (57:ℝ)*694/999 + 1/10 < 40 := by
  refine ⟨?_,?_,?_⟩ <;> linarith

/-- Natural logarithms divided by log Z, with u = log m / log H. -/
theorem packing {u v a f : ℝ} (hu : u≤1)
    (ht : u*v ≤ 1-u) (ha : a ≤ 271/100 + v/2)
    (hf : f ≤ 1/10 + (2000/999)*u*a) (hu' : 0≤u) : f<6 := by
  linarith [mul_le_mul_of_nonneg_left ha hu']

theorem record_bound {v z p L : ℝ} (hv : 1 ≤ v)
    (labels : z ≤ 1121*L/2000 + 44*v) (packing : p ≤ 6*v) :
    z+2*p+1 ≤ 1121*L/2000+57*v := by linarith

theorem saving : (281:ℚ)/500-1121/2000=3/2000 ∧
    (1121:ℚ)/2000+57/10^10=5605000057/10^10 := by norm_num

#print axioms two_roots
#print axioms pattern
#print axioms circle
#print axioms scaling
#print axioms arc_formula
#print axioms arc_distinct
#print axioms arc_gap
#print axioms shape
#print axioms small_profile
#print axioms signed_moduli
#print axioms lift12
#print axioms joint12
#print axioms profile
#print axioms window
#print axioms budget
#print axioms gaps
#print axioms diminished
#print axioms terminal_size
#print axioms lattice_gap
#print axioms heights
#print axioms factor_split
#print axioms graph_resultant
#print axioms packing
#print axioms record_bound
#print axioms saving
end Cuboid.ConicCount
