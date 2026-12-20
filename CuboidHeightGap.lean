import CuboidRankFork
import Mathlib.Data.Real.Basic

namespace Cuboid.HeightGap

/-- Paired chord identity on Y²=X(X-x²)(X+D²). -/
theorem chords {x y z D f g h : ℤ} (hf : f^2-y^2=z^2)
    (hgh : (g*h)^2-(x*D)^2=(y*z)^2) :
    (x*D*f+y*g*h)^2+y^2*z^4=(f*g*h+x*D*y)^2 := by
  linear_combination -( (g*h)^2-(x*D)^2 )*hf-z^2*hgh

theorem majorant {x y z D f g h : ℤ} (hh : D^2-h^2=z^2)
    (hfg : (f*g)^2-(x*y)^2=(D*z)^2) :
    (f*g*h+x*D*y)^2+D^2*z^4=(D*f*g+x*y*h)^2 := by
  linear_combination -((f*g)^2-(x*y)^2)*hh-z^2*hfg

theorem product {x y z D g h : ℤ} (hg : g^2=x^2+z^2)
    (hh : h^2=x^2+y^2) (hb : D^2=x^2+y^2+z^2) :
    (g*h)^2-(x*D)^2=(y*z)^2 := by
  rw [mul_pow,mul_pow,hg,hh,hb]; ring

theorem complementary {x y z D f g : ℤ} (hf : f^2=y^2+z^2)
    (hg : g^2=x^2+z^2) (hb : D^2=x^2+y^2+z^2) :
    (f*g)^2-(x*y)^2=(D*z)^2 ∧
    (D^2-x*y)^2-(f*g)^2=D^2*(x-y)^2 := by
  constructor
  · rw [mul_pow,mul_pow,mul_pow,hf,hg,hb]; ring
  · rw [mul_pow f,hf,hg,hb]; ring

theorem arch_square (s t x D : ℝ) :
    (s^2+x^2*D^2*t^2)^2 + D^2*(4*s*t*(s-x^2*t)*(s+D^2*t)) =
    (s^2+2*D^2*s*t-x^2*D^2*t^2)^2 := by ring

theorem arch_upper {s t x D : ℝ} (hs : 0 ≤ s) (ht : 0 ≤ t)
    (hx : x^2 ≤ D^2) :
    (s^2+2*D^2*s*t-x^2*D^2*t^2)^2 ≤ (s+D^2*t)^4 := by
  have h₁ : 0 ≤ (D^2+x^2)*(D^2*t^2) := by positivity
  have h₂ : 0 ≤ (D^2-x^2)*(D^2*t^2) :=
    mul_nonneg (sub_nonneg.mpr hx) (by positivity)
  have h₃ : 0 ≤ 4*D^2*s*t := by positivity
  have ha : 0 ≤ (s+D^2*t)^2-(s^2+2*D^2*s*t-x^2*D^2*t^2) := by
    nlinarith only [h₁]
  have hb : 0 ≤ (s+D^2*t)^2+(s^2+2*D^2*s*t-x^2*D^2*t^2) := by
    nlinarith only [h₂,h₃,sq_nonneg s]
  nlinarith only [mul_nonneg ha hb]

theorem arch_lower (s t x D : ℝ) :
    s^4 ≤ (s^2+x^2*D^2*t^2)^2 ∧ (x*D*t)^4 ≤ (s^2+x^2*D^2*t^2)^2 := by
  have h : 0 ≤ 2*s^2*x^2*D^2*t^2 := by positivity
  constructor
  · nlinarith only [h,sq_nonneg (x^2*D^2*t^2)]
  · nlinarith only [h,sq_nonneg (s^2)]

theorem shift (s t x D : ℤ) :
    (s^2+x^2*D^2*t^2)^2-x^2*(4*s*t*(s-x^2*t)*(s+D^2*t)) =
    ((s-x^2*t)^2-x^2*(D^2+x^2)*t^2)^2 := by ring

/-- Over an odd prime with colliding roots separated by valuation c,
the local loss is r/2-r²/(4c). This is the cleared recurrence. -/
theorem loss_rec (r c : ℝ) :
    let d := min (2*r) (2*c-2*r)
    4*(2*c*r-r^2) = 4*c*r+(2*c*d-d^2) := by
  dsimp
  rcases le_total (2*r) (2*c-2*r) with h|h
  · rw [min_eq_left h]; ring
  · rw [min_eq_right h]; ring

/-- Cauchy inequality for the sum of finite corrections. -/
theorem aggregate (a b u v : ℝ) :
    (a*v-b*u)^2 = (a^2*v+b^2*u)*(u+v)-(a+b)^2*u*v := by ring

/-- Worst case in the archimedean versus finite-place tradeoff.
The breakpoint is r=3t/4+1/4. -/
theorem bound_loss {L t r w e : ℝ} (ht : 5/2 ≤ t) (hL : 2*t ≤ L)
    (hw : 0 ≤ w) (hw' : min t r - 35/100 ≤ w)
    (he : e ≤ t/2) (he' : e ≤ t/8+r/2-1/8) :
    2*L*e-w^2 ≤ L*t-(3*t/4-1/10)^2 := by
  have hpos : 0 ≤ L := by linarith
  by_cases h : 3*t/4+1/4 ≤ r
  · have h1 : 3*t/4-1/10 ≤ w := by
      rcases le_total t r with ha|ha
      · rw [min_eq_left ha] at hw'; linarith
      · rw [min_eq_right ha] at hw'; linarith
    have h2 : 0 ≤ 3*t/4-1/10 := by linarith
    nlinarith only [mul_nonneg hpos (sub_nonneg.mpr he),
      mul_nonneg (sub_nonneg.mpr h1) (add_nonneg hw h2)]
  · have h1 : r ≤ t := by linarith
    rw [min_eq_right h1] at hw'
    have h2 : 0 ≤ 3*t/4+1/4-r := by linarith
    have h3 : 0 ≤ 3*t/4-1/10 := by linarith
    nlinarith only [sq_nonneg (w-(3*t/4-1/10)),
      mul_nonneg h3 (sub_nonneg.mpr hw'),
      mul_nonneg h2 (show 0 ≤ L-2*(3*t/4-1/10) by linarith),
      mul_nonneg hpos (sub_nonneg.mpr he')]

theorem worst_x {L t : ℝ} (ht : 5/2 ≤ t) (hL : 2*t+6/10 ≤ L) :
    L*t-(3*t/4-1/10)^2 ≤ (23/64)*L^2-(4/100)*L := by
  nlinarith only [mul_nonneg (show 0 ≤ L/2-3/10-t by linarith)
                    (show 0 ≤ L-3/4*(3/4*(L/2-3/10+t)-2/10) by linarith),
                  show 0 ≤ L by linarith]

theorem determinant {L F Y C G : ℝ} (hl : 10 ≤ L)
    (hf : L-1/200 ≤ F) (hy : 41/128*L+1/100 ≤ Y+G)
    (hp : C^2 ≤ (9/16*L)^2) (hr : F*Y=C^2) : L/256 ≤ G := by
  by_contra! h
  have hh : 81/256*L+1/100 < Y := by linarith
  have h1 : 0 ≤ Y := by linarith
  have h2 : 0 ≤ L-1/200 := by linarith
  nlinarith only [hl,hp,hr,mul_nonneg h1 (sub_nonneg.mpr hf),
    mul_nonneg h2 (sub_nonneg.mpr (le_of_lt hh))]

theorem close_case {L F Y C G : ℝ} (hl : 10 ≤ L)
    (hf : L-35/100 ≤ F) (hy : 3/8*L-18/100 ≤ Y+G)
    (hp : C^2 ≤ (9/16*L)^2) (hr : F*Y=C^2) : L/256 ≤ G := by
  by_contra! h
  have hh : 95/256*L-18/100 < Y := by linarith
  have h1 : 0 ≤ Y := by linarith
  have h2 : 0 ≤ L-35/100 := by linarith
  nlinarith only [hl,hp,hr,mul_nonneg h1 (sub_nonneg.mpr hf),
    mul_nonneg h2 (sub_nonneg.mpr (le_of_lt hh)),
    mul_nonneg (show 0 ≤ L-10 by linarith) (show 0 ≤ L by linarith)]

/-- The height inputs are isolated here. The underlying elliptic-curve
and valuation arguments are supplied in the accompanying research note. -/
theorem large_case {L F Y C G t r w e : ℝ} (hl : 10 ≤ L)
    (hf : L-1/200 ≤ F) (hp : C^2 ≤ (9/16*L)^2) (hr : F*Y=C^2)
    (ht : L/4 ≤ t) (hL : 2*t+6/10 ≤ L)
    (hw : 0 ≤ w) (hw' : min t r - 35/100 ≤ w)
    (hy : L^2-L/100-2*L*e+w^2 ≤ 2*L*(Y+G))
    (he : e ≤ t/2) (he' : e ≤ t/8+r/2-1/8 ∨ e ≤ 1) :
    L/256 ≤ G := by
  apply determinant hl hf _ hp hr
  have ht' : 5/2 ≤ t := by linarith
  apply le_of_mul_le_mul_left _ (show 0 < 2*L by linarith)
  rcases he' with he'|he'
  · have hb := bound_loss ht' (show 2*t ≤ L by linarith) hw hw' he he'
    nlinarith only [hl,hy,hb,worst_x ht' hL]
  · nlinarith only [hl,hy,sq_nonneg w,
      mul_nonneg (show 0 ≤ L by linarith) (sub_nonneg.mpr he'),
      mul_nonneg (show 0 ≤ L-10 by linarith) (show 0 ≤ L by linarith)]

#print axioms close_case
#print axioms large_case
#print axioms chords
#print axioms majorant
#print axioms product
#print axioms complementary
#print axioms arch_square
#print axioms arch_upper
#print axioms arch_lower
#print axioms shift
#print axioms loss_rec
#print axioms aggregate
#print axioms bound_loss
#print axioms worst_x
#print axioms determinant
/-- The finiteness of the edge differences saves a factor over
the height estimate that also allows a missing irrational edge. -/
theorem gap_product (x y z D f g : ℤ)
    (hf : f^2+x^2=D^2) (hg : g^2+y^2=D^2) (hb : x^2+y^2+z^2=D^2) :
    (f+g-D-z)*(f+g+D+z)*(f*g+D*z)=2*x^2*y^2 := by
  linear_combination (f*g+D*z + 2*g^2)*hf +
    (f*g+D*z+2*(D^2-x^2))*hg - (2*D^2+(f*g+D*z))*hb

theorem far_leg (X Y D : ℝ) (hd : 16 ≤ D)
    (hx : 2*D-1 ≤ X) (hy : 2*D-1 ≤ Y) (hz : 3*D^2/4 ≤ X+Y) :
    D^3 ≤ X*Y := by
  have h1 := mul_nonneg (sub_nonneg.mpr hx) (sub_nonneg.mpr hy)
  have h2 := mul_nonneg (sub_nonneg.mpr hz) (show 0 ≤ 2*D-1 by linarith)
  have h3 : 0 ≤ (D-16)*D^2 := mul_nonneg (by linarith) (sq_nonneg _)
  nlinarith only [h1,h2,h3,hd,sq_nonneg D]

theorem near_leg (F G Z D X Y : ℝ) (hd : 0 < D) (hz : D/2 ≤ Z)
    (h1 : 1 ≤ F+G-D-Z) (h2 : D*Z ≤ F*G)
    (he : (F+G-D-Z)*(F+G+D+Z)*(F*G+D*Z)=2*X*Y) :
    D^3 ≤ X*Y := by
  have hfg : D^2 ≤ F*G+D*Z := by nlinarith
  have hs : 2*D ≤ F+G+D+Z := by linarith
  have h3 : 2*D ≤ (F+G-D-Z)*(F+G+D+Z) := by nlinarith
  nlinarith only [he,mul_le_mul h3 hfg (sq_nonneg _) (show 0 ≤ (F+G-D-Z)*(F+G+D+Z) by linarith)]

theorem pairing_cap {L t : ℝ} (ht : 0 ≤ t) (hu : 2*t ≤ L) :
    (L/2+t/8)^2 ≤ L^2/4+17/128*L*t := by
  nlinarith only [mul_nonneg ht (sub_nonneg.mpr hu)]

/-- Quantitative consequence of collinearity in the actual box,
now using that the third edge is an integer. -/
theorem rank_one_gap {L t r F Y C G e : ℝ}
    (hl : 10 ≤ L) (ht : 0 ≤ t) (hr : 0 ≤ r) (hs : t+r ≤ L/2)
    (hp : C^2 ≤ (L/2+t/8)^2) (hdet : F*Y=C^2)
    (he : e ≤ t/2) (he' : e ≤ t/8+r/2-1/8 ∨ e ≤ 1)
    (close : F ≥ L-35/100 ∧ Y+G ≥ L/2-175/1000-e)
    (far : L/4 ≤ t → F ≥ L-5/1000 ∧ Y+G ≥ L/2-5/1000-e) :
    L/16 ≤ G := by
  have hc := pairing_cap ht (show 2*t ≤ L by linarith)
  by_cases h : L/4 ≤ t
  · obtain ⟨hF,hY⟩ := far h
    have hu : Y ≤ 251/1000*L+133/1000*t := by
      by_contra! hn
      have ha := mul_pos (show 0 < F by linarith) (sub_pos.mpr hn)
      have hb := mul_nonneg (sub_nonneg.mpr hF)
        (show 0 ≤ 251/1000*L+133/1000*t by linarith)
      nlinarith only [ha,hb,hp,hdet,hc,ht,hl,
        mul_nonneg (show 0 ≤ L-10 by linarith) ht,
        mul_nonneg (show 0 ≤ L-10 by linarith) (show 0 ≤ L by linarith)]
    rcases he' with he'|he' <;> linarith
  · obtain ⟨hF,hY⟩ := close
    have hu : Y ≤ 26/100*L+138/1000*t := by
      by_contra! hn
      have ha := mul_pos (show 0 < F by linarith) (sub_pos.mpr hn)
      have hb := mul_nonneg (sub_nonneg.mpr hF)
        (show 0 ≤ 26/100*L+138/1000*t by linarith)
      nlinarith only [ha,hb,hp,hdet,hc,ht,hl,
        mul_nonneg (show 0 ≤ L-10 by linarith) ht,
        mul_nonneg (show 0 ≤ L-10 by linarith) (show 0 ≤ L by linarith)]
    linarith

/-- If one other leg is deeper than the row edge at an odd prime of
their gcd, the free coefficient of S absorbs the whole row exponent. -/
theorem absorb {x y m n : ℕ} (hy : y < x) (h : n+(x-y)=m+x) :
    n=m+y := by omega

theorem plus_upper (s t x D : ℝ) :
    (s^2-x^2*D^2*t^2)^2 + D^2*(4*s*t*(s+x^2*t)*(s+D^2*t)) =
    (s^2+2*D^2*s*t+x^2*D^2*t^2)^2 := by ring

#print axioms gap_product
#print axioms far_leg
#print axioms near_leg
#print axioms pairing_cap
#print axioms rank_one_gap
#print axioms absorb
#print axioms plus_upper

/-- At 768 the exponential is already larger than the coefficient
upper bound. Integer comparisons avoid evaluating floating logarithms. -/
theorem endpoint :
    104613*(9*768)^2*100^30 < (271:ℕ)^30 ∧
    2*10^15*(9*768)^6*30^2*100^96 < (271:ℕ)^96 ∧
    (2719:ℕ)^768 < 10^334*1000^768 := by
  set_option exponentiation.threshold 4096 in decide

theorem increasing {L W : ℝ} (hl : 768 ≤ L) (hw : 1 ≤ W) :
    0 < L*W-8*(6*W+4) := by
  nlinarith only [hl,hw,mul_nonneg (sub_nonneg.mpr hl) (sub_nonneg.mpr hw)]

theorem gap_forces_scale {L c F B : ℝ}
    (hg : L/16 ≤ c) (hc : c ≤ F) (hb : F ≤ B) : L/16 ≤ B := by linarith

theorem coefficient_bound {L R M H : ℝ} (hm : 0 < M) (hl : 0 < L)
    (hlo : 4*L ≤ 2*M*H) (hhi : R^2*H ≤ 3*L) : R^2 ≤ 2*M := by
  have hr := mul_le_mul_of_nonneg_left hlo (sq_nonneg R)
  have hz := mul_le_mul_of_nonneg_left hhi (le_of_lt hm)
  by_contra! hh
  nlinarith only [hr,hz,mul_pos hl hm,mul_pos hl (sub_pos.mpr hh)]

#print axioms endpoint
#print axioms increasing
#print axioms gap_forces_scale
#print axioms coefficient_bound

theorem plus_lower (s t x D : ℝ) :
    (s^2-x^2*D^2*t^2)^2 + x^2*(4*s*t*(s+x^2*t)*(s+D^2*t)) =
    ((s+x^2*t)^2+x^2*(D^2-x^2)*t^2)^2 := by ring

theorem plus_weight (s t x D : ℝ) :
    (s^2-x^2*D^2*t^2)^2 + x*D*(4*s*t*(s+x^2*t)*(s+D^2*t)) =
    (s+x*D*t)^4 + 4*x*D*(D-x)^2*s^2*t^2 := by ring

/-- x is the odd edge and c=gcd(x,z).  The small common factor c
forces a large x through the primitive triangle for x and y. -/
theorem small_class {L a b u c d : ℝ} (hl : 768 ≤ L)
    (hxy : 3*L/2 ≤ a+u) (hu : u ≤ a+c)
    (hge : a-c ≤ u) (hf : u ≤ b)
    (hmax : L-35/100 ≤ max a b)
    (hc : c ≤ L/16) (hd : d ≤ 2*c) :
    937/1000*L ≤ b ∧ 1718/1000*L ≤ a+b ∧ d ≤ L/8 := by
  rcases le_total a b with h|h
  · rw [max_eq_right h] at hmax
    constructor
    · linarith
    constructor <;> linarith
  · rw [max_eq_left h] at hmax
    constructor
    · linarith
    constructor <;> linarith

theorem second_determinant {L a b c d H K T : ℝ} (hl : 768 ≤ L)
    (hb : 937/1000*L ≤ b) (hs : 1718/1000*L ≤ a+b)
    (hc : c ≤ L/16) (hd : d ≤ 2*c)
    (hh : (b+c)/2-d ≤ H) (hk : (a+b-L-c)/2-d ≤ K)
    (ht : |T| ≤ L+35/100-(a+b)/2+d) : T^2 < H*K := by
  have hH : 374/1000*L ≤ H := by linarith
  have hK : 202/1000*L ≤ K := by linarith
  have ht' : |T| ≤ 267/1000*L := by linarith
  have h1 := mul_le_mul hH hK (show 0 ≤ 202/1000*L by linarith)
    (show 0 ≤ H by linarith)
  have h2 := mul_self_le_mul_self (abs_nonneg T) ht'
  rw [← sq, sq_abs] at h2
  nlinarith only [h1,h2,sq_pos_of_pos (show 0 < L by linarith)]

#print axioms plus_lower
#print axioms plus_weight
#print axioms small_class
#print axioms second_determinant

/-- It suffices to restrict to F and F+H_z. Their ordinary classes
coincide and are nontrivial, whereas the component test separates them.
The two-bit target vanishes on doubles. -/
theorem restricted_pair {A : Type*} [AddCommGroup A] (P Q : A)
    (a b : A →+ ZMod 2) (ap : a P = 1) (aq : a Q = 1)
    (bp : b P = 1) (bq : b Q = 0)
    (m n : ℤ) (h : m • P + n • Q = 0) :
    (m : ZMod 2) = 0 ∧ (n : ZMod 2) = 0 := by
  have ha := congrArg a h
  have hb := congrArg b h
  simp only [map_add, map_zsmul, map_zero, ap, aq, bp, bq,
    zsmul_eq_mul, mul_one, mul_zero, add_zero] at ha hb
  exact ⟨hb, by simpa [hb] using ha⟩

/-- Using only the coarse bounds at infinity, the determinant
is strictly positive as soon as the unselected gcd is one. -/
theorem coprime_gap {L t r F Y C : ℝ}
    (hl : 4 ≤ L) (ht : 0 ≤ t) (hr : 0 ≤ r) (hs : t+r ≤ L/2)
    (hp : C^2 ≤ (L/2+t/8)^2)
    (close : F ≥ L-35/100 ∧ Y ≥ L/2-175/1000-t/2)
    (far : L/4 ≤ t → F ≥ L-75/1000 ∧ Y ≥ L/2-35/1000-min (t/2) r) :
    C^2 < F*Y := by
  by_cases h : L/4 ≤ t
  · obtain ⟨hf,hy⟩ := far h
    have hw : min (t/2) r ≤ L/6 := by
      rcases le_total (t/2) r with k|k
      · rw [min_eq_left k]; linarith
      · rw [min_eq_right k]; linarith
    have h1 : 157/160*L ≤ F := by linarith
    have h2 : 779/2400*L ≤ Y := by linarith
    have h3 := mul_le_mul h1 h2 (by linarith) (by linarith)
    have h4 := mul_self_le_mul_self (show 0 ≤ L/2+t/8 by linarith)
      (show L/2+t/8 ≤ 9/16*L by linarith)
    nlinarith only [h3,h4,hp,sq_pos_of_pos (show 0 < L by linarith)]
  · obtain ⟨hf,hy⟩ := close
    have h1 : 73/80*L ≤ F := by linarith
    have h2 : 53/160*L ≤ Y := by linarith
    have h3 := mul_le_mul h1 h2 (by linarith) (by linarith)
    have h4 := mul_self_le_mul_self (show 0 ≤ L/2+t/8 by linarith)
      (show L/2+t/8 ≤ 17/32*L by linarith)
    nlinarith only [h3,h4,hp,sq_pos_of_pos (show 0 < L by linarith)]

#print axioms restricted_pair
#print axioms coprime_gap

/-- Change of model on the most even second curve. The scaled
constant a₁ is 1, so the reduction has a node even at two. -/
theorem node_model (u v x D : ℚ) :
    (8*v+4*u)^2-(4*u)*(4*u+x^2)*(4*u+D^2) =
    64*(v^2+u*v-u^3-((D^2+x^2-1)/4)*u^2-(x^2*D^2/16)*u) := by ring

theorem node_dup (u x D : ℚ) :
    ((4*u)^2-x^2*D^2)^2=256*(u^2-x^2*D^2/16)^2 ∧
    (4*u)*(4*u+x^2)*(4*u+D^2) =
      16*(4*u^3+(D^2+x^2)*u^2+4*(x^2*D^2/16)*u) := by
  constructor <;> ring

theorem node_interior {j J : ℕ} (hj : 2 ≤ j) (hJ : j+2 ≤ J) :
    0 < 2*(J-j-1) ∧ 2*(J-j-1) < 2*(J-2) ∧
    (J-2)-(J-j-1)=j-1 := by omega

theorem node_parity {j J : ℕ} (hJ : j+2 ≤ J)
    (he : (J-j-1)%2=0) : J%2 ≠ j%2 := by omega

#print axioms node_model
#print axioms node_dup
#print axioms node_interior
#print axioms node_parity
end Cuboid.HeightGap
