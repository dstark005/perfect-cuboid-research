import CuboidJointDet
import Mathlib.Algebra.Polynomial.Degree.Lemmas

/-! Use both highest coefficients of a rational graph. See the written
argument in research/cuboid_next_coeff.md for the counting theorem. -/
namespace Cuboid.NextCoeff
open Polynomial

/-- The second coefficient is encoded using X * F so the statement
includes a constant F or a missing leading coefficient. -/
theorem pair_coeff (F G : ℤ[X]) (P c : ℤ) (n : ℕ) (hf : F.natDegree ≤ n) :
    let T := (C P - X)^2*F + C c*G
    T.coeff (n+2) = F.coeff n + c*G.coeff (n+2) ∧
    T.coeff (n+1) = (X*F).coeff n - 2*P*F.coeff n + c*G.coeff (n+1) := by
  have f1 := coeff_eq_zero_of_natDegree_lt (p:=F) (show F.natDegree < n+1 by omega)
  have f2 := coeff_eq_zero_of_natDegree_lt (p:=F) (show F.natDegree < n+2 by omega)
  have eq : (C P - X)^2*F = C P*(C P*F) - C (2*P)*(X*F) + X*(X*F) := by
    rw [map_mul,map_ofNat]
    ring
  dsimp only
  rw [eq]
  simp only [coeff_add,coeff_sub,coeff_C_mul,coeff_X_mul,f1,f2]
  constructor <;> ring

def InLine (d e c u v : ℤ) := d ∣ u+c*v ∧ e ∣ u-c*v

theorem det_dvd {d e c a b u v : ℤ} (cop : IsCoprime d e)
    (h : InLine d e c a b) (g : InLine d e c u v) :
    d*e ∣ u*b-a*v := by
  apply cop.mul_dvd
  · rw [show u*b-a*v=(u+c*v)*b-(a+c*b)*v by ring]
    exact dvd_sub (dvd_mul_of_dvd_left g.1 _) (dvd_mul_of_dvd_left h.1 _)
  · rw [show u*b-a*v=(u-c*v)*b-(a-c*b)*v by ring]
    exact dvd_sub (dvd_mul_of_dvd_left g.2 _) (dvd_mul_of_dvd_left h.2 _)

theorem small_zero {m x : ℤ} (h : m ∣ x) (hx : |x|<m) : x=0 := by
  by_contra hn
  have hd : m ∣ |x| := by
    rcases le_total 0 x with ha|ha
    · rwa [abs_of_nonneg ha]
    · rwa [abs_of_nonpos ha,dvd_neg]
  exact (not_lt_of_ge (Int.le_of_dvd (abs_pos.mpr hn) hd)) hx

theorem both_nonzero {d e c u v : ℤ}
    (cop : IsCoprime d e) (unit : IsCoprime (d*e) c)
    (h : InLine d e c u v) (hu : |u|<d*e) (hv : |v|<d*e)
    (nz : u≠0 ∨ v≠0) : u≠0 ∧ v≠0 := by
  rcases h with ⟨h₁,h₂⟩
  constructor
  · intro he
    rw [he,zero_add] at h₁
    rw [he,zero_sub,dvd_neg] at h₂
    have ev := small_zero (unit.dvd_of_dvd_mul_left (cop.mul_dvd h₁ h₂)) hv
    exact (nz.resolve_left (not_not.mpr he)) ev
  · intro he
    rw [he,mul_zero,add_zero] at h₁
    rw [he,mul_zero,sub_zero] at h₂
    have eu := small_zero (cop.mul_dvd h₁ h₂) hu
    exact (nz.resolve_right (not_not.mpr he)) eu

theorem unique_line {d e c a b u v U V : ℤ}
    (cop : IsCoprime d e) (h : InLine d e c a b) (g : InLine d e c u v)
    (ha : |a|≤U) (hb : |b|≤V) (hu : |u|≤U) (hv : |v|≤V)
    (gap : 2*U*V<d*e) : u*b=a*v := by
  apply sub_eq_zero.mp
  apply small_zero (det_dvd cop h g)
  have l := mul_le_mul hu hb (abs_nonneg _) ((abs_nonneg a).trans ha)
  have r := mul_le_mul ha hv (abs_nonneg _) ((abs_nonneg a).trans ha)
  have e' := abs_sub (u*b) (a*v)
  rw [abs_mul,abs_mul] at e'
  linarith

/-- Take a generator of the intersection with the congruence lattice,
which need not be primitive in the ambient integer lattice. -/
theorem centre_equation {d e c a b u v u' v' P n : ℤ}
    (cop : IsCoprime d e) (h : InLine d e c a b)
    (g : InLine d e c (u'-2*P*u) v')
    (hu : u=n*a) (hv : v=n*b) :
    ∃ k : ℤ, n*(d*e)*k+2*P*(u*v)=u'*v-u*v' := by
  obtain ⟨k,hk⟩ := det_dvd cop h g
  refine ⟨k,?_⟩
  rw [mul_assoc,← hk,hu,hv]
  ring

theorem bounded_error {u v u' v' R U V : ℝ} (hr : 0≤R)
    (ha : |u|≤U) (hb : |v|≤V) (hc : |u'|≤R*U) (hd : |v'|≤R*V) :
    |u'*v-u*v'|≤2*R*(U*V) := by
  have vv := (abs_nonneg v).trans hb
  have uu := (abs_nonneg u).trans ha
  apply le_trans (abs_sub _ _)
  rw [abs_mul,abs_mul]
  nlinarith [mul_le_mul hc hb (abs_nonneg _) (mul_nonneg hr uu),
    mul_le_mul ha hd (abs_nonneg _) uu]

theorem zero_case {u v u' v' P R U V : ℝ}
    (hc : |u'|≤R*U) (hd : |v'|≤R*V) (h : 2*P*(u*v)=u'*v-u*v') :
    P*|u|≤R*U ∨ P*|v|≤R*V := by
  by_contra! no
  have hpu := (abs_nonneg u').trans_lt (hc.trans_lt no.1)
  have hp : 0<P := pos_of_mul_pos_left hpu (abs_nonneg _)
  have hu : 0 < |u| := pos_of_mul_pos_right hpu hp.le
  have hv : 0 < |v| := pos_of_mul_pos_right
    ((abs_nonneg v').trans_lt (hd.trans_lt no.2)) hp.le
  have he := abs_sub (u'*v) (u*v')
  rw [← h,abs_mul,abs_of_pos (by positivity : 0<2*P),abs_mul,abs_mul,abs_mul] at he
  nlinarith [mul_lt_mul_of_pos_right (hc.trans_lt no.1) hv,
     mul_lt_mul_of_pos_right (hd.trans_lt no.2) hu]

/-- The quotient range decreases with the multiplier n. -/
theorem quotient_range {n D k P A w E : ℝ}
    (hn : 0<n) (hd : 0<D) (hw : 0≤w) (hp : 0≤P) (hp' : P≤A)
    (he : 2*E≤D) (hn' : 1≤n) (hk : 1≤|k|)
    (h : |n*D*k+2*P*w|≤E) : |k|≤4*A*w/(n*D) := by
  have h1 := abs_sub (n*D*k+2*P*w) (2*P*w)
  rw [add_sub_cancel_right,abs_mul,abs_of_pos (mul_pos hn hd),abs_of_nonneg
    (by positivity : 0≤2*P*w)] at h1
  have dn : D≤n*D*|k| := by
    nlinarith [mul_le_mul_of_nonneg_left hk (mul_pos hn hd).le]
  rw [le_div_iff₀ (by positivity)]
  nlinarith [mul_le_mul_of_nonneg_right hp' hw]

theorem narrow {n D k P P' w E : ℝ} (hw : 0<w)
    (h : |n*D*k+2*P*w|≤E) (h' : |n*D*k+2*P'*w|≤E) :
    |P-P'|≤E/w := by
  rw [abs_le] at h h'
  rw [le_div_iff₀ hw,← abs_of_pos hw,← abs_mul,abs_le]
  constructor <;> linarith

theorem swap_axis {u v d e q P t : ℤ}
    (qform : q=(P-t)^2) (h : InLine d e q u v) :
    d ∣ v*(P-t)^2+u ∧ e ∣ v*(P-t)^2-u := by
  rcases h with ⟨h₁,h₂⟩
  rw [qform,mul_comm] at h₁ h₂
  rw [add_comm,← neg_sub u _,dvd_neg]
  exact ⟨h₁,h₂⟩

theorem harmonic {A w n D R F : ℝ} (hw : 0<w) (hn : 0<n) (hd : 0<D) :
    (8*A*w/(n*D))*(6*R*F/w)=48*A*R*F/(n*D) := by field_simp; ring

theorem terminal {u v d e : ℤ} (h : InLine d e 1 u v)
    (ha : |u|+|v|<d) (hb : 2*|u|<e ∨ 2*|v|<e) :
    u=0 ∧ v=0 := by
  obtain ⟨h1,h2⟩ := h
  rw [one_mul] at h1 h2
  have h3 := small_zero h1 (lt_of_le_of_lt (abs_add_le _ _) ha)
  have hu : u = -v := by omega
  have he : |u|=|v| := by rw [hu,abs_neg]
  have h4 := small_zero h2 (lt_of_le_of_lt (abs_sub _ _) (by omega))
  omega

section Exponents

theorem window {U j a v : ℝ} (ht : j-a < 219*U/500)
    (hv : 281*U/500+v ≤ j) (ha : 4*a ≤ j) :
    v ≤ 11*U/500 ∧ 31*U/250+v < a := by constructor <;> linarith

theorem budget {U p q D v x y : ℝ} (h : 281*U/500+v≤p+q+D/2+2)
    (a : 31*U/250+v-1≤p) (b : 31*U/250+v-1≤q)
    (hx : x≤2+U/2-2*p) (hy : y≤2+U/2-2*q) :
    x≤4+63*U/250-2*v ∧ y≤4+63*U/250-2*v ∧
    x+y-D≤8-31*U/250-2*v := by refine ⟨?_,?_,?_⟩ <;> linarith

theorem gaps {U v w x y D : ℝ} (hw : 2 ≤ w) (hU : 10^6*w≤U)
    (hv : v≤11*U/500) (hx : x≤4+63*U/250-2*v)
    (h : x+y-D≤8-31*U/250-2*v) :
    let t := 1+v+9*U/1000
    34224 +47740*x+37820*y+134726*t < 37820*D ∧
    45 +9*x+7*y+57*t < 7*D+120*(9*U/1000) := by
  dsimp only
  constructor <;> linarith

theorem diminished {U v w x y D : ℝ} (hw : 2 ≤ w) (hU : 10^6*w≤U)
    (hv : v≤11*U/500) (hx : x≤4+63*U/250-2*v+128*w)
    (h : x+y-D≤8-62*U/250+256*w) :
    45+9*x+7*y+57*v<7*D := by linarith

theorem three_gap {U v w x y D : ℝ} (hw : 2 ≤ w) (hU : 10^6*w≤U)
    (hv : v≤U/1250) (hx : x≤3+16*U/125) (hy : y≤3+16*U/125)
    (hd : 93*U/250≤D) :
    45+9*x+7*y+57*v<7*D ∧ 3+16*U/125+2*v+128*w<93*U/500 := by
  constructor <;> linarith

theorem terminal_size {U w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U) :
    5+63*U/250+256*w<281*U/1000 ∧ 5+32*U/250+256*w<62*U/250 := by
  constructor <;> linarith

theorem lattice_gap {U v w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U)
    (hv : v≤11*U/500) :
    10-31*U/250+256*w+2*v<0 ∧ 10-57*U/500+256*w+2*v<0 := by
  constructor <;> linarith

theorem heights {U w : ℝ} (hw : 2≤w) (hU : 10^6*w≤U) :
    121*(1+31*U/1000)+30*(253*U/1000) < 12*U ∧
    243*8+243*253*U/1000+14762*(11*U/500)<400*U := by
  constructor <;> linarith

theorem record_bound {v z p L : ℝ} (hv : 1 ≤ v)
    (labels : z ≤ 281*L/500 + 171400*v) (packing : p ≤ 259*v) :
    z+2*p+2 ≤ 281*L/500+172000*v := by linarith

theorem saving : (113:ℚ)/200-281/500=3/1000 ∧
    (281:ℚ)/500+172000/10^10=1405043/2500000 := by norm_num

end Exponents

#print axioms pair_coeff
#print axioms det_dvd
#print axioms both_nonzero
#print axioms swap_axis
#print axioms unique_line
#print axioms centre_equation
#print axioms bounded_error
#print axioms zero_case
#print axioms quotient_range
#print axioms narrow
#print axioms harmonic
#print axioms terminal
#print axioms window
#print axioms budget
#print axioms gaps
#print axioms diminished
#print axioms three_gap
#print axioms terminal_size
#print axioms lattice_gap
#print axioms heights
#print axioms record_bound
#print axioms saving
end Cuboid.NextCoeff
