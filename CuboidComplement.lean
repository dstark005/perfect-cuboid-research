import CuboidConicCount
import CuboidOpposite

/-! Plus-sign rotations and an interval bound for projected cuboid rows.
See research/cuboid_complement.md for the counting and arithmetic steps. -/
namespace Cuboid.Complement
open Finset

abbrev I := Fin 10
abbrev Mat := Matrix I I ℤ
def j (a : I) : ℕ := if a.val < 4 then 0 else 1
def i (a : I) : ℕ := if a.val < 4 then a.val else a.val-4

theorem shape : PowerGrid.Shape 1 j i := by
  constructor
  · intro a
    simp only [j]
    split <;> omega
  intro a h k
  simp only [j,i] at h k
  have ha : 6≤a.val := by split_ifs at h k <;> omega
  refine ⟨⟨a.val-1,by omega⟩,⟨a.val-2,by omega⟩,⟨a.val-6,by omega⟩,?_⟩
  simp only [j,i,Fin.lt_def]
  split_ifs <;> omega

theorem small_profile : (∑ a : I, min (j a) (i a/2))=4 ∧
    (∑ a : I, j a)=6 ∧ (∑ a : I, (1-j a))=4 ∧ (∑ a : I, i a)=21 := by
  decide +kernel

def tab (x y t : I → ℤ) : Mat :=
  Matrix.of fun a b => (x a)^(j b)*(y a)^(1-j b)*(t a)^(i b)

theorem signed_moduli {x y t : I → ℤ} {P C d e : ℤ}
    (plus : ∀ a, d ∣ x a*(P-t a)^2+C*y a)
    (minus : ∀ a, e ∣ x a*(P-t a)^2-C*y a) (cop : IsCoprime d e) :
    (d*e)^4 ∣ (tab x y t).det := by
  have h1 := PowerGrid.modulus_power shape x y t P C d plus
  have h2 := PowerGrid.modulus_power shape x y t P (-C) e
    (fun a => by simpa only [neg_mul,← sub_eq_add_neg] using minus a)
  rw [small_profile.1] at h1 h2
  rw [mul_pow]
  exact cop.pow.mul_dvd h1 h2


theorem moments (n : ℕ) (a b c : ℚ) :
    (∑ k ∈ range n, (a*(k:ℚ)^2+b*k+c)) =
      a*n*(n-1:ℚ)*(2*n-1)/6+b*n*(n-1:ℚ)/2+c*n := by
  induction n with
  | zero => simp
  | succ n h =>
    rw [sum_range_succ,h,Nat.cast_succ]
    ring

def len (k : ℕ) : ℚ := 2860+2*(k:ℚ)

theorem profile :
    (∑ k ∈ range 2001, len k)=9724860 ∧
    (∑ k ∈ range 2001, (k:ℚ)*len k)=11060194000 ∧
    (∑ k ∈ range 2001, (2000-(k:ℚ))*len k)=8389526000 ∧
    (∑ k ∈ range 2001, (len k-1)*len k/2)=24961881370 ∧
    (∑ k ∈ range 2001, (k:ℚ)*(2859+k))=8389526000 := by
  have m (f : ℕ → ℚ) (a b c r : ℚ)
      (hf : ∀ k, f k = a*(k:ℚ)^2+b*k+c)
      (he : a*2001*(2001-1)*(2*2001-1)/6+b*2001*(2001-1)/2+c*2001=r) :
      (∑ k ∈ range 2001, f k)=r := by
    rw [sum_congr rfl (fun k _ => hf k),moments]
    norm_num at he ⊢
    exact he
  refine ⟨?_,?_,?_,?_,?_⟩
  · apply m (fun k => len k) 0 2 2860
    · intro k; unfold len; ring
    · norm_num
  · apply m (fun k => (k:ℚ)*len k) 2 2860 0
    · intro k; unfold len; ring
    · norm_num
  · apply m (fun k => (2000-(k:ℚ))*len k) (-2) 1140 5720000
    · intro k; unfold len; ring
    · norm_num
  · apply m (fun k => (len k-1)*len k/2) 2 5719 (2859*2860/2)
    · intro k; unfold len; ring
    · norm_num
  · apply m (fun k => (k:ℚ)*(2859+k)) 1 2859 0
    · intro k; ring
    · norm_num

theorem full {U v w x y D : ℝ} (hw : 2 ≤ w) (hU : 10^6*w≤U)
    (hv : v≤25734*U/1000000) (hx : x≤4+2584*U/10000-2*v)
    (h : x+y-D≤8-1208*U/10000-2*v) :
    let t := 1+v+10016*U/1000000
    233396640+11060194000*x+8389526000*y+24961881370*t < 8389526000*D ∧
    29+7*x+5*y+31*t < 5*D+66*(10016*U/1000000) := by
  dsimp only
  constructor <;> linarith

theorem full_second {U v w x y D : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤25734*U/1000000) (hx : x≤4+2584*U/10000-2*v+128*w)
    (h : x+y-D≤8-2416*U/10000+256*w) :
    22+6*x+4*y+21*v < 4*D := by linarith

theorem trim {U v w x y D : ℝ} (hw : 2 ≤ w) (hU : 10^6*w≤U)
    (hv : v≤25100*U/1000000) (hx : x≤4+2593*U/10000-2*v)
    (h : x+y-D≤8-1204*U/10000-2*v) :
    let t := 1+v+9840*U/1000000
    233396640+11060194000*x+8389526000*y+24961881370*t < 8389526000*D ∧
    29+7*x+5*y+31*t < 5*D+66*(9840*U/1000000) := by
  dsimp only
  constructor <;> linarith

theorem trim_second {U v w x y D : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤25100*U/1000000) (hx : x≤4+2593*U/10000-2*v+128*w)
    (h : x+y-D≤8-2408*U/10000+256*w) :
    22+6*x+4*y+21*v < 4*D := by linarith


theorem height_costs {U v w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤25734*U/1000000) :
    6859*(1+v+10016*U/1000000)+2000*(26*U/100) < 1000*U ∧
    14000000*(24+1000*U) < 20000000000*U ∧
    4+2593*U/10000+128*w < 26*U/100 ∧
    13*4+13*26*U/100+42*v < 9*U/2 ∧
    10-1204*U/10000+256*w+2*v<0 ∧
    5+2593*U/10000+256*w<5603*U/20000 ∧
    5+1389*U/10000+256*w<2408*U/10000 := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_⟩ <;> linarith

theorem slots {r w s t l g k y z : ℤ}
    (a : g+z=l*r*s) (b : g-z=l*w*t) (c : k+y=l*w*s) (d : k-y=l*r*t) :
    2*(g*k-y*z)=l^2*(r^2+w^2)*s*t ∧
    2*(g*k+y*z)=l^2*(s^2+t^2)*r*w ∧
    g^2-z^2=l^2*r*w*s*t ∧
    2*(g^2+z^2+k^2+y^2)=l^2*(r^2+w^2)*(s^2+t^2) := by
  refine ⟨?_,?_,?_,?_⟩
  · linear_combination (k-y)*a+(k+y)*b+(l*w*t)*c+(l*r*s)*d
  · linear_combination (k+y)*a+(k-y)*b+(l*r*s)*c+(l*w*t)*d
  · linear_combination (g-z)*a+(l*r*s)*b
  · linear_combination (g+z+l*r*s)*a+(g-z+l*w*t)*b+
      (k+y+l*w*s)*c+(k-y+l*r*t)*d

theorem label_square {r w s t l x V : ℤ}
    (a : x^2=l^2*r*w*s*t) (b : 2*V=l^2*(r^2+w^2)*s*t) :
    2*V*(r*w)^2 = x^2*(r*w*(r^2+w^2)) := by
  linear_combination (r*w)^2*b-r*w*(r^2+w^2)*a

theorem root_gap {r w p q m c : ℤ} (h : m ∣ r-c*w) (k : m ∣ p-c*q) :
    m ∣ r*q-p*w := by
  rw [show r*q-p*w=(r-c*w)*q-(p-c*q)*w by ring]
  exact dvd_sub (dvd_mul_of_dvd_left h _) (dvd_mul_of_dvd_left k _)

theorem window {U j p q s : ℝ} (u : 0<U) (hj : 5854*U/10000<j)
    (hk : 3*j<4*(4399*U/10000)) (hp : j-4399*U/10000<p)
    (hd : q+2*(j-4399*U/10000)<4399*U/10000)
    (hs : s < j-4*(j-4399*U/10000)) :
    2*(j-5603*U/10000)<j-4399*U/10000 ∧ 1455*U/10000<p ∧
    q<1489*U/10000 ∧ s<34*U/10000 := by
  refine ⟨?_,?_,?_,?_⟩ <;> linarith

theorem one_impossible {U a b : ℝ} (hu : 1000000≤U)
    (a1 : 1455*U/10000≤a) (b1 : b≤34*U/10000)
    (h : 2012*U/10000≤3+2091*U/10000-a+b) : False := by linarith

theorem labels {U p x y z : ℝ} (hu : 1000000≤U)
    (hp : p≤14397*U/10000) (hx : 8048*U/10000-4≤x)
    (hy : 11206*U/10000≤y) (hz : 11206*U/10000≤z)
    (h : x+y+z ≤ 1+2*p) : False := by linarith

theorem side_bounds {U u g : ℝ} (hu : 1000000≤U)
    (hg' : g≤3012*U/10000)
    (lo : 4024*U/10000-2≤u+g)
    (hi : u ≤ 2*(2+2091*U/10000-1455*U/10000)) :
    1011*U/10000≤u ∧ u≤1273*U/10000 := by constructor <;> linarith

/-- Valuations at odd common primes of the selected edge and body.
The row's other edges and both incident faces are units there.
The opposing products give two vanishing slots and two units, so
only one coordinate among r,w,s,t has positive valuation. -/
theorem common_scale {r w s t x d n m : ℕ}
    (hx : r+w+s+t=2*x) (hd : n+m=2*d)
    (h1 : min (r+s) (w+t)=0) (h2 : min (w+s) (r+t)=0)
    (hr : 0<r+w → n=0) (hs : 0<s+t → m=0) (hp : 0<x) :
    (r+w=0 ∨ s+t=0) ∧ 2*min x d ≤ r+w+n ∧ 2*min x d ≤ s+t+m := by omega

theorem linear_ratio {r w s t h k x D l : ℝ}
    (b : 0<r*w) (c : 2*s*t ≤ k)
    (he : x^2=l^2*r*w*s*t) (hn : 4*D^2=l^2*h*k) :
    h*x^2 ≤ 2*D^2*(r*w) := by
  by_cases hh : 0≤h
  · have hq := mul_le_mul_of_nonneg_left c
      (show 0≤h*(l^2*(r*w)) from mul_nonneg hh (mul_nonneg (sq_nonneg _) b.le))
    rw [he]
    linear_combination hq/2 - (r*w/2)*hn
  · exact le_trans (mul_nonpos_of_nonpos_of_nonneg (le_of_not_ge hh) (sq_nonneg _))
      (mul_nonneg (by positivity) b.le)

theorem gap_divisor {U s j m e c : ℝ} (hu : 1000000≤U)
    (hs : s ≤ U+1) (hc : -4*U/1000-3 ≤ c) (hc' : c≤0)
    (h : 2*j=2*s+c-m)
    (hm : 8048*U/10000-3 ≤ m) (hm' : m≤8296*U/10000+9)
    (lo : 374*U/10000 ≤ e) (hi : e ≤ 1434*U/10000) :
    s-5603*U/10000 < j-e ∧ j-e < 5603*U/10000 := by
  constructor <;> linarith

theorem all_low_blocked {U u : ℝ} (hu : 0<U)
    (lo : 1011*U/10000≤u) (hi : u≤1273*U/10000)
    (gap : u<374*U/10000 ∨ 1434*U/10000<u) : False := by
  rcases gap with h|h <;> linarith

theorem two_pieces {U a b : ℝ} (hu : 1000000≤U)
    (ha : a < 1592*U/10000) (hb : 2012*U/10000-1≤a+b)
    (hc : b ≤ 2091*U/10000+2)
    (gap : b<374*U/10000 ∨ 1434*U/10000<b) :
    1434*U/10000<b ∧ b<2*(1434*U/10000) := by
  rcases gap with h|h <;> constructor <;> linarith

theorem residual {U a x y z p b c : ℝ} (hu : 1000000≤U)
    (hx : 2868*U/10000<x) (hy : 2868*U/10000<y)
    (hz : 1011*U/10000≤z) (ha : x+a≤4182*U/10000+4)
    (h1 : 4024*U/10000-2≤x+a) (h2 : 4024*U/10000-2≤y+a)
    (h3 : 4024*U/10000-2≤z+b) (h4 : 2910*U/10000≤c)
    (cost : x+y+z+a+b+c≤p) (hp : p≤14397*U/10000) :
    584*U/10000<a ∧ a<1315*U/10000 ∧ 6747*U/10000<x+y+z := by
  refine ⟨?_,?_,?_⟩ <;> linarith

theorem two_high_bounds {U a p b c x y z : ℝ} (hu : 1000000≤U)
    (hp : p≤14397*U/10000) (hb : 2910*U/10000≤b) (hc : 2910*U/10000≤c)
    (hx : 4024*U/10000-2≤x+a) (hy : 4024*U/10000-2≤y+a)
    (hz : 1011*U/10000≤z) (cost : x+y+z+a+b+c≤p)
    (mx : x+a≤4182*U/10000+4) (my : y+a≤4182*U/10000+4)
    (large : 11206*U/10000<x+y+b+c+1)
    (h1 : b≤3012*U/10000) (h2 : c≤3012*U/10000) :
    481*U/10000 < a ∧ a < 1592*U/10000 := by
  constructor <;> linarith

theorem improve : (5604:ℚ)/10000*9998/10000 < 5603/10000 ∧
    (5604:ℚ)/10000+57/10^10=5604000057/10^10 ∧
    (5605:ℚ)/10000-5604/10000=1/10000 := by norm_num

/-- At a body prime off the selected edge, the norm valuations add to twice
the body valuation.  Their common minimum gives the odd square class. -/
theorem norm_roots {a b d k : ℕ} (total : a+b=2*d) (common : min a b=k) :
    a%2=k%2 ∧ b%2=k%2 ∧ a/2+b/2+k%2=d := by omega

theorem both_windows {U j s m c : ℝ} (hu : 1000000≤U)
    (hs : s ≤ 10271*U/10000) (hc : -4*U/1000-3 ≤ c) (hc' : c≤0)
    (h : 2*j=2*s+c-m)
    (hm : 8255*U/10000 ≤ m) (hm' : m≤8296*U/10000+9) :
    j-5603*U/10000 < 541*U/10000 ∧
    1434*U/10000 < j+5603*U/10000-s ∧
    2*(541*U/10000)<1434*U/10000 := by
  refine ⟨?_,?_,?_⟩ <;> linarith

theorem both_sizes {U m r j s t : ℝ} (hu : 1000000≤U)
    (hr : 19987*U/10000≤r) (hj : 3*j ≤ 4*(4399*U/10000))
    (hm : r-2*j-3 ≤ m)
    (hn : m+2*(5603*U/10000) ≤ 2*s)
    (ht : s+t≤2*U+2) :
    8255*U/10000 < m ∧ 9730*U/10000 < s ∧ t < 10271*U/10000 := by
  refine ⟨?_,?_,?_⟩ <;> linarith

theorem norm_sizes {U s h y z : ℝ} (hu : 1000000≤U)
    (hs : 9730*U/10000≤s) (hs' : s≤10271*U/10000)
    (hy : 2868*U/10000≤y) (hy' : y≤3599*U/10000)
    (hz : 1011*U/10000≤z) (hz' : z≤1273*U/10000)
    (lower : s-1≤2*h+y+z) (upper : 2*h+y+z≤s) :
    2427*U/10000<h ∧ h<3200*U/10000 := by
  constructor <;> linarith

theorem small_body_piece {U a b c v : ℝ} (hu : 1000000≤U)
    (ha : 584*U/10000≤a) (hb : a=b+c)
    (hc : c-b≤3+79*U/10000) (hv : v+b≤2+2091*U/10000) :
    252*U/10000<b ∧ v<1840*U/10000 := by
  constructor <;> linarith

theorem residual_class {U n w x y z : ℝ} (hu : 1000000≤U)
    (hn : 11206*U/10000<n) (hw : n≤1+w+x+y+z)
    (hx : x≤2+3066*U/10000) (hy : y≤2+3066*U/10000)
    (hz : z≤2+3066*U/10000) :
    2007*U/10000<w ∧ 3253*U/10000-w<2*(1434*U/10000) := by
  constructor <;> linarith

theorem prime_limits {U : ℝ} (hu : 0<U) :
    1840*U/10000+541*U/10000<2427*U/10000 ∧
    2427*U/10000-541*U/10000=1886*U/10000 ∧
    3*(1434*U/10000)>3253*U/10000 ∧
    2*(1886*U/10000)>3253*U/10000 ∧
    4*(1434*U/10000)>10271*U/20000 := by
  refine ⟨?_,?_,?_,?_,?_⟩ <;> linarith

/-- Counts include multiplicity. If there is only one large residual prime,
both large common primes must be on the other norm. -/
theorem allocation {a b c d : ℕ}
    (u : a+b=2) (w : c+d≤2)
    (h : a+c≤2) (k : b+d≤2)
    (f : c=0 → a=2) (g : d=0 → b=2) :
    (c+d=1 ∧ ((a=2 ∧ d=1) ∨ (b=2 ∧ c=1))) ∨
    (c+d=2 ∧ a+c=2 ∧ b+d=2) := by omega

#print axioms norm_roots
#print axioms both_windows
#print axioms both_sizes
#print axioms norm_sizes
#print axioms small_body_piece
#print axioms residual_class
#print axioms prime_limits
#print axioms allocation
#print axioms shape
#print axioms small_profile
#print axioms signed_moduli
#print axioms moments
#print axioms profile
#print axioms full
#print axioms full_second
#print axioms trim
#print axioms trim_second
#print axioms height_costs
#print axioms slots
#print axioms label_square
#print axioms root_gap
#print axioms window
#print axioms one_impossible
#print axioms labels
#print axioms side_bounds
#print axioms common_scale
#print axioms linear_ratio
#print axioms gap_divisor
#print axioms all_low_blocked
#print axioms two_pieces
#print axioms residual
#print axioms two_high_bounds
#print axioms improve
end Cuboid.Complement
