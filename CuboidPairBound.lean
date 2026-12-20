import CuboidPairedHalves

namespace Cuboid.PairBound

/-- The scalar form of the vanishing determinant test. -/
noncomputable def h (a b : ℝ) := a*b/(a+b)

theorem rank_det {a b w e F G t : ℝ}
    (ha : 0 < a) (hb : 0 < b) (hw : 0 ≤ w)
    (hf : a-e ≤ F) (hg : b-e ≤ G)
    (ht : t^2 ≤ (w+e)^2) (hd : F*G=t^2) :
    h (a+w) (b+w) ≤ w+e := by
  unfold h
  apply (div_le_iff₀ (by linarith : 0 < a+w+(b+w))).mpr
  by_cases hx : a ≤ e
  · nlinarith only [mul_nonneg (by linarith : 0 ≤ e-a) (by linarith : 0 ≤ b+w),
      mul_nonneg (by linarith : 0 ≤ w+e) (by linarith : 0 ≤ a+w)]
  by_cases hy : b ≤ e
  · nlinarith only [mul_nonneg (by linarith : 0 ≤ e-b) (by linarith : 0 ≤ a+w),
      mul_nonneg (by linarith : 0 ≤ w+e) (by linarith : 0 ≤ b+w)]
  have hv := mul_le_mul hf hg (by linarith) (by linarith)
  nlinarith only [hd,ht,hv]

theorem monotone_h {a b c d : ℝ} (ha : 0 < a) (hb : 0 < b)
    (hs : a ≤ c) (ht : b ≤ d) : h a b ≤ h c d := by
  unfold h
  rw [div_le_div_iff₀ (by linarith : 0 < a+b) (by linarith : 0 < c+d)]
  have hc : 0 < c := by linarith
  have hd : 0 < d := by linarith
  nlinarith only [mul_nonneg (by positivity : 0 ≤ a*c) (sub_nonneg.mpr ht),
    mul_nonneg (by positivity : 0 ≤ b*d) (sub_nonneg.mpr hs)]

theorem raise_h {a b u : ℝ} (ha : 0 < a) (hb : 0 < b) (hu : 0 ≤ u) :
    h (a+u) (b+u) ≤ h a b + 2*u := by
  unfold h
  have hs : 0 < a+b := by linarith
  have ht : 0 < a+u+(b+u) := by linarith
  rw [div_le_iff₀ ht,add_mul (a*b/(a+b)) (2*u),div_mul_eq_mul_div,← sub_le_iff_le_add,le_div_iff₀ hs]
  nlinarith only [mul_nonneg (sq_nonneg (a+b)) hu,
    mul_nonneg (show 0 ≤ a*b by positivity) hu,
    mul_nonneg (sq_nonneg u) hs.le]

theorem min_h {a b : ℝ} (ha : 0 < a) (hb : 0 < b) :
    min a b/2 ≤ h a b := by
  unfold h
  rw [le_div_iff₀ (by linarith : 0 < a+b)]
  rcases le_total a b with k|k
  · rw [min_eq_left k]; nlinarith only [mul_nonneg ha.le (sub_nonneg.mpr k)]
  · rw [min_eq_right k]; nlinarith only [mul_nonneg hb.le (sub_nonneg.mpr k)]

theorem min_test {a b w δ e : ℝ} (ha : 0 < a) (hb : 0 < b) (hw : 0 ≤ w)
    (hi : h (a+w) (b+w) ≤ w+δ+e) : min a b ≤ w+2*δ+2*e := by
  have k := min_h (by linarith : 0 < a+w) (by linarith : 0 < b+w)
  rcases le_total a b with q|q
  · rw [min_eq_left (by linarith : a+w ≤ b+w)] at k
    rw [min_eq_left q]; linarith
  · rw [min_eq_right (by linarith : b+w ≤ a+w)] at k
    rw [min_eq_right q]; linarith

/-- With the common denominator edge largest, choose the smaller gcd as B. -/
theorem central {A B e : ℝ} (he : 0 ≤ e) (hle : B ≤ A)
    (ht : (1+B)/2-e ≤ e/2+2*(B-B^2/2)+2*e) :
    1/2-8*e ≤ B ∧ 1/2-8*e ≤ A := by
  have k : 1/2-8*e ≤ B := by nlinarith only [ht,he,sq_nonneg (1/2-B)]
  exact ⟨k, k.trans hle⟩

/-- One of the low rows has the largest edge. -/
theorem largest {A B C p e : ℝ} (hp : 0 < p) (hp' : p ≤ 1)
    (ha : A+B ≤ p) (hc : C+B ≤ p)
    (ht : (1+B)/2-e ≤ (1-p)/2+2*(B-B^2/(2*p))+2*e) :
    p/2-6*e ≤ B ∧ A ≤ 1/2+6*e ∧ C ≤ 1/2+6*e ∧ A ≤ B+12*e := by
  have hw : p/2-6*e ≤ B := by
    have h1 := mul_le_mul_of_nonneg_right ht hp.le
    have key : B^2/(2*p)*p = B^2/2 := by field_simp
    have h2 : 0 ≤ (B-p/2+6*e)*p := by nlinarith only [h1,key,sq_nonneg (B-p/2)]
    exact sub_le_iff_le_add.mpr (by linarith [nonneg_of_mul_nonneg_left h2 hp])
  exact ⟨hw,by linarith,by linarith,by linarith⟩

theorem given_sum {a b v : ℝ} (ha : v ≤ a) (hb : v ≤ b)
    (hs : 3/2 ≤ a+b) : v*(1-2*v/3) ≤ h a b := by
  unfold h
  rw [le_div_iff₀ (by linarith : 0 < a+b)]
  nlinarith only [mul_nonneg (sub_nonneg.mpr ha) (sub_nonneg.mpr hb),
    mul_nonneg (sq_nonneg v) (sub_nonneg.mpr hs)]

theorem other_row {d e a b : ℝ} (he : 0 ≤ e)
    (hl : d ≤ 1/2)
    (ha : 0 < a) (hb : 0 < b)
    (h1 : max (1/2) (3*d/2) ≤ a+6*e)
    (h2 : max (1/2) (3*d/2) ≤ b+6*e)
    (hs : 3/2-2*e ≤ a+b) (hc : h a b ≤ d-d^2/2+8*e) :
    1/2-60*e ≤ d := by
  have k := given_sum h1 h2
    (by linarith : 3/2 ≤ a+6*e+(b+6*e))
  have k' := raise_h ha hb (by linarith : 0 ≤ 6*e)
  rcases le_total (3*d/2) (1/2) with hh|hh
  · rw [max_eq_left hh] at k
    nlinarith only [k,k',hc,hh,sq_nonneg (d-1/3)]
  · rw [max_eq_right hh] at k
    nlinarith only [k,k',hc,mul_nonneg (show 0 ≤ d-1/3 by linarith) (sub_nonneg.mpr hl)]

theorem tight {a b X δ e : ℝ} (he : 0 ≤ e)
    (ha : 0 < a) (hb : 0 < b)
    (hx : 0 ≤ X) (hx' : X ≤ 1)
    (h1 : 3/4-200*e ≤ a) (h2 : 3/4+X/2-200*e ≤ b)
    (hu : h a b ≤ δ+81*e) (hd : δ ≤ 3/8+80*e) :
    X ≤ 6000*e ∧ 3/8-481*e ≤ δ := by
  have hm := monotone_h (by norm_num : (0:ℝ) < 3/4) (by linarith : 0 < 3/4+X/2)
    (by linarith : 3/4 ≤ a+200*e) (by linarith : 3/4+X/2 ≤ b+200*e)
  have hr := raise_h ha hb (by linarith : 0 ≤ 200*e)
  have ht : 3/8+3*X/32 ≤ h (3/4) (3/4+X/2) := by
    unfold h
    rw [le_div_iff₀ (by linarith : 0 < 3/4+(3/4+X/2))]
    nlinarith only [mul_nonneg hx (sub_nonneg.mpr hx')]
  constructor <;> linarith

theorem variance (a t : ℝ) (ht : 0 < t) :
    (a-t/2)^2/t = a-2*(a-a^2/(2*t))+t/4 := by field_simp; ring

theorem eliminate {r s A B C X Z V : ℚ}
    (hf : B^2*r^2=A^2*V^2+C^2*Z^2) (hk : A^2*s^2=B^2*V^2+C^2*X^2) :
    B^2*(r^2*X^2+V^2*Z^2)=A^2*(s^2*Z^2+V^2*X^2) := by
  linear_combination X^2*hf-Z^2*hk

theorem final_gap {L e t : ℝ} (hl : 10^9 ≤ L) (he : e ≤ 4/10^6) (ht : t^2=e)
    (hh : (1-160*e)*L ≤ (260*t+48640*e)*L+2) : False := by
  have hh' : t ≤ 2/1000 := by nlinarith only [he,ht]
  nlinarith only [hl,hh,mul_le_mul_of_nonneg_right hh' (by linarith : 0 ≤ L),
    mul_le_mul_of_nonneg_right he (by linarith : 0 ≤ L)]

theorem tate_difference (s t : ℚ) :
    t*(1-s)^2-s*(1-t)^2=(t-s)*(1-t*s) := by ring

theorem compare_squares (m n r s x z : ℤ) :
    x^2*((m*s)^2+(r*n)^2) =
      (m*s*x-r*n*z)*(m*s*x+r*n*z)+(r*n)^2*(x^2+z^2) := by ring

theorem compare_exponents {a r i i' n n' : ℤ} (ha : 0 < a)
    (h1 : 4*a*i=r*n) (h2 : 4*a*i'=r*n') : i*n'=i'*n := by
  apply mul_left_cancel₀ (show 4*a ≠ 0 by positivity)
  linear_combination n'*h1-n*h2

theorem residual (m n r s x y z D : ℤ) (hb : D^2=x^2+y^2+z^2) :
    D^2*((m*s)^2+(r*n)^2-(n*s)^2) =
      s^2*(m*D-n*x)*(m*D+n*x)+n^2*(r*D-s*z)*(r*D+s*z)-(n*s*y)^2 := by
  linear_combination -(n*s)^2*hb

theorem residual_odd (m n r s : ZMod 2) (hm : m=1) (hn : n=1) (hr : r=1) :
    (m*s)^2+(r*n)^2-(n*s)^2=1 := by
  rw [hm,hn,hr]; ring

theorem scaled_real (s t q : ℝ) :
    (s^2-q*t^2)^2+4*s*t*(s+q*t)*(s+t)=(s^2+2*s*t+q*t^2)^2 ∧
    (s^2-q*t^2)^2+q*(4*s*t*(s+q*t)*(s+t))=(s^2+2*q*s*t+q*t^2)^2 := by
  constructor <;> ring

theorem fold (r d : ℝ) (hd : 0 < d) :
    let t := min (4*r) (2*d)-2*r;
    -r-(t/2-t^2/(4*d))=4*(-(r/2-r^2/(4*d))) := by
  dsimp
  rcases le_total (4*r) (2*d) with k|k
  · rw [min_eq_left k]; field_simp; ring
  · rw [min_eq_right k]; field_simp; ring

theorem ceiling_constants :
    2*10^15*9^6*(104613*9^2)^2 < (10:ℕ)^36 ∧
    4*1042 ≤ (65:ℕ)^2 ∧ 100*21*10^6 ≤ 4*(10:ℕ)^9 := by decide

#print axioms rank_det
#print axioms monotone_h
#print axioms raise_h
#print axioms min_h
#print axioms min_test
#print axioms central
#print axioms largest
#print axioms given_sum
#print axioms other_row
#print axioms tight
#print axioms variance
#print axioms eliminate
#print axioms final_gap
#print axioms tate_difference
#print axioms compare_squares
#print axioms compare_exponents
#print axioms residual
#print axioms residual_odd
#print axioms scaled_real
#print axioms fold
#print axioms ceiling_constants
/-- Row in section 5. H,K include the common archimedean shift w.
Using separate lower bounds avoids choosing either side of a max. -/
structure Row (e a b c A B C p δ H K : ℝ) : Prop where
  scale : A+C ≤ a
  scale' : B+C ≤ c
  common : A+B ≤ b
  gp : 0 < p
  gp' : p ≤ 1
  face : b ≤ p
  face' : c ≤ p
  hp : 0 < H
  kp : 0 < K
  hy : b-A/2+(1-p)/2 ≤ H
  hx : (a+1-A)/2 ≤ H
  kz : c-C/2+(1-p)/2 ≤ K
  kx : (a+1-C)/2 ≤ K
  loss : δ ≤ B-B^2/(2*p)
  det : h H K ≤ (1-p)/2+δ+e

variable {e a b c A B C p δ H K q η S T : ℝ}

theorem Row.crude (u : Row e a b c A B C p δ H K) : δ ≤ B-B^2/2 := by
  have hp := u.gp
  have ht : B^2/2 ≤ B^2/(2*p) := by
    rw [le_div_iff₀ (by positivity : (0:ℝ)<2*p)]
    nlinarith only [mul_le_mul_of_nonneg_left u.gp' (sq_nonneg B)]
  linarith only [u.loss, ht]

theorem Row.balanced_middle (u : Row e a b c A B C p δ H K)
    (he : 0 ≤ e) (hy : 1-e ≤ b) (hle : B ≤ A) :
    1/2-80*e ≤ B ∧ 1/2-80*e ≤ A := by
  have hm := min_h u.hp u.kp
  have h0 : (1+B)/2-e+(1-p)/2 ≤ min H K := by
    apply le_min
    · linarith only [u.hy,u.common,u.gp',u.face,hy]
    · linarith only [u.kx,u.scale,hle,he,u.face,hy]
  have h1 := central he hle
    (by linarith only [hm,h0,u.det,u.face,u.crude,hy] :
       (1+B)/2-e ≤ e/2+2*(B-B^2/2)+2*e)
  constructor <;> linarith

theorem outside (u : Row e a b c A B C p δ H K)
    (v : Row e c b a B A C q η S T)
    (he : 0 ≤ e) (hcn : 0 ≤ C) (hx : 1-e ≤ a) :
    1/2-80*e ≤ A ∧ 1/2-80*e ≤ B := by
  have hm := min_h u.hp u.kp
  have h0 : (1+B)/2-e+(1-p)/2 ≤ min H K := by
    apply le_min
    · linarith only [u.hx,u.common,u.face,hx,he]
    · linarith only [u.kx,u.scale',u.face',hx,he]
  obtain ⟨_,hA,hC,hAB⟩ := largest u.gp u.gp'
    (by linarith only [u.face,u.common] : A+B ≤ p)
    (by linarith only [u.face',u.scale'] : C+B ≤ p)
    (by linarith only [hm,h0,u.det,u.loss] :
      (1+B)/2-e ≤ (1-p)/2+2*(B-B^2/(2*p))+2*e)
  let d := min (1/2) A
  have hd : d ≤ 1/2 := min_le_left _ _
  have hda : d ≤ A := min_le_right _ _
  have had : A ≤ d+6*e := by
    dsimp [d]
    rcases le_total (1/2 : ℝ) A with z|z
    · rw [min_eq_left z]; exact hA
    · rw [min_eq_right z]; linarith
  have hs : max (1/2) (3*d/2) ≤ S+6*e := by
    apply max_le
    · linarith only [v.hx,v.scale,hcn,he]
    · linarith only [v.hy,v.gp',u.common,hAB,hda]
  have ht : max (1/2) (3*d/2) ≤ T+6*e := by
    apply max_le <;> linarith only [v.kz,hC,v.gp',hx,he,hd]
  have hsum : 3/2-2*e ≤ S+T := by
    linarith only [v.hx,v.scale,v.kz,v.gp',hx,he]
  have hcap : h S T ≤ d-d^2/2+8*e := by
    have hd2 : d^2 ≤ A^2 := by
      dsimp [d]
      rcases le_total (1/2 : ℝ) A with z|z
      · rw [min_eq_left z]; nlinarith only [z,sq_nonneg (A-1/2)]
      · rw [min_eq_right z]
    linarith only [v.det,v.face',hx,v.crude,had,hd2,he]
  have hlast := other_row he hd v.hp v.kp hs ht hsum hcap
  constructor <;> linarith

theorem Row.concentrate (u : Row e a b c A B C p δ H K)
    (he : 0 ≤ e) (ha : 1/2-80*e ≤ A) (hb : 1/2-80*e ≤ B)
    (hX : a-A-C ≤ 1) :
    a-A-C ≤ 6000*e ∧ 3/8-481*e ≤ δ ∧ B-2*δ+p/4 ≤ 1042*e := by
  have hA : A ≤ 1/2+80*e := by linarith only [u.common,u.face,u.gp',hb]
  have hB : B ≤ 1/2+80*e := by linarith only [u.common,u.face,u.gp',ha]
  have h0 : 1-160*e ≤ b := by linarith only [u.common,ha,hb]
  have h1 : 3/4-200*e ≤ H := by linarith only [u.hy,u.gp',h0,hA]
  have h2 : 3/4+(a-A-C)/2-200*e ≤ K := by linarith only [u.kx,ha,he]
  have hd : δ ≤ 3/8+80*e := by nlinarith only [u.crude,hB,sq_nonneg (B-1/2),he]
  have hh := tight he u.hp u.kp (by linarith only [u.scale] : 0 ≤ a-A-C) hX
    h1 h2 (by linarith only [u.det,u.face,h0] : h H K ≤ δ+81*e) hd
  exact ⟨hh.1,hh.2,by linarith only [hh.2,hB,u.gp']⟩

#print axioms Row.crude
#print axioms Row.balanced_middle
#print axioms outside
#print axioms Row.concentrate

/-- Negative first-curve points after normalization by -x² and
translation by the root -1. -/
theorem first_translate {x D z g k : ℚ} (hx : x ≠ 0) (hd : D ≠ 0)
    (hg : g ≠ 0) (h1 : g^2=x^2+z^2) (h2 : k^2+z^2=D^2) :
    -1+(1+(D/x)^2)/(D/x)^2=(x/D)^2 ∧
    -1+(1+(D/x)^2)/((z/x)^2+1)=(k/g)^2 := by
  constructor
  · field_simp; ring
  · rw [show (z/x)^2+1=(g/x)^2 by field_simp; linear_combination -h1]
    field_simp
    linear_combination -h1-h2

/-- Cancellation of the second term in the Tate series on the two curves. -/
theorem annulus (t u q s : ℚ) (ht : t ≠ 0) (hu : u ≠ 0) :
    (t+q/t+u+s/u)*t*u=(t+u)*(t*u+q)+(s-q)*t := by
  field_simp; ring

theorem first_norm (n m r s f k : ℤ) :
    f^2*((r*m)^2+(s*n)^2) =
      (r*m*f-s*n*k)*(r*m*f+s*n*k)+(s*n)^2*(f^2+k^2) := by ring

/-- With two nontrivial relation rows the sum of squares can vanish
only on one of the two coordinate axes. -/
theorem exceptional {r n s m : ℤ} (hp : r ≠ 0 ∨ n ≠ 0)
    (hq : s ≠ 0 ∨ m ≠ 0) (hz : (r*m)^2+(s*n)^2=0) :
    (r=0 ∧ s=0) ∨ (n=0 ∧ m=0) := by
  have hr : r*m=0 := by nlinarith [sq_nonneg (s*n)]
  have hs : s*n=0 := by nlinarith [sq_nonneg (r*m)]
  rcases mul_eq_zero.mp hr with hr|hr <;>
    rcases mul_eq_zero.mp hs with hs|hs <;> tauto

#print axioms first_translate
#print axioms annulus
#print axioms first_norm
#print axioms exceptional

end Cuboid.PairBound
