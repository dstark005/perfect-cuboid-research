import CuboidWittBound
import CuboidCurveCover

/-! Relative coefficient cover. This file keeps the two external
hypotheses separate and only uses the plane input at small degrees.
See research/cuboid_witt_cover.md. -/
namespace Cuboid.WittCover
open Cuboid.Explicit Cuboid.WittBound

def b0 : ℕ := 33554432
def j0 := b0 * 6300 * 364 * 1001
def u0 := 5*j0
def onset := 386000000000000000
def start := 390000000000000000
def degree := 2^48

theorem parameters :
    j0 = 77023970485862400 ∧ u0 = 385119852429312000 ∧
    j0 ≤ u0 ∧ b0+60≤u0 ∧ u0+9≤onset ∧ onset+47≤start ∧
    start < auditSeed ∧ 48*4000000000 + 4 ≤ b0*6000 := by decide

theorem trigger {D : ℤ} (h : (tower 4 onset:ℤ)≤D) :
    (2:ℝ)^(size j0 u0 ^ 3) < Real.log D := by
  exact height_trigger h (obstruction_margin (by decide) (by decide))

theorem scalar_gap {p q : ℕ} (h : p+4≤q) :
    10*((2:ℝ)^p) ≤ (2:ℝ)^q := by
  have ha := pow_le_pow_right₀ (a:=(2:ℝ)) (by norm_num) h
  rw [pow_add] at ha
  rw [mul_comm]
  apply le_trans _ ha
  exact mul_le_mul_of_nonneg_left (by norm_num) (by positivity)

theorem small_degree_gap {X h M K A : ℝ} (hX : 2*A<X) (hpos : 0<X)
    (hm : 0<M) (hk : 0≤K) (hg : 10*K≤M)
    (hc : h≤5*X/M) (hp : X≤A+K*h) : False := by
  have he : K*(5*X/M)≤X/2 := by
    rw [← mul_div_assoc,div_le_div_iff₀ hm (by norm_num)]
    nlinarith only [mul_le_mul_of_nonneg_right hg hpos.le]
  linarith only [mul_le_mul_of_nonneg_left hc hk,he,hX,hp]

/-- Inputs are a version of the transfer with the small coefficient
budget after taking a factor, and the low-degree plane estimate. -/
def RelativeFactor : Prop := ∀ p : PrimitiveBox,
  let X := Real.log (p.D : ℝ)
  (2:ℝ)^(size j0 u0 ^ 3)<X → ∃ e : Equation p (2^b0),
    Irreducible e.f ∧ weight e ≤ 5*X/(2:ℝ)^(b0*6000)

def LowPlane : Prop := ∀ (p : PrimitiveBox) (e : Equation p (2^b0)),
  e.deg≤degree → Real.log (p.D:ℝ) ≤ ((2:ℝ)^48)^(10^17) +
    (2:ℝ)^(48*4000000000)*weight e

theorem large_factor (hf : RelativeFactor) (hp : LowPlane) (p : PrimitiveBox)
    (hd : (tower 4 onset:ℤ)≤p.D) :
    ∃ e : Equation p (2^b0), degree<e.deg ∧ Irreducible e.f ∧
      weight e ≤ 5*Real.log (p.D:ℝ)/(2:ℝ)^(b0*6000) := by
  have hX := trigger hd
  obtain ⟨e,hi,hc⟩ := hf p hX
  refine ⟨e,?_,hi,hc⟩
  by_contra! hs
  have hdom := dominant (j:=j0) (b:=48) (u:=u0) (by decide)
  have hpos : 0 < (2:ℝ)^(size j0 u0 ^ 3) := pow_pos (by norm_num) _
  have hgap := scalar_gap (p:=48*4000000000) (q:=b0*6000) (by decide)
  exact small_degree_gap (hdom.trans_lt hX) (hpos.trans hX)
    (pow_pos (by norm_num) _) (pow_nonneg (by norm_num) _) hgap hc (hp p e hs)

/-- The lower part of the search reaches the transfer threshold. -/
private theorem grow {a b : ℕ} (h : a+47≤b) (i : ℕ) :
    tower i a +47≤tower i b := by
  induction i with
  | zero => exact h
  | succ i ih =>
    have h₁ := Nat.pow_le_pow_right (n:=2) (by decide) ih
    rw [pow_add] at h₁
    have h₂ : 0 < 2^tower i a := by positivity
    rw [tower, tower]
    omega

theorem root_reaches {a b H Y : ℕ} (h : a+47≤b) (hb : tower 4 b ≤ H)
    (hy : H < (Y+1)^(2^46)) : tower 4 a ≤ Y := by
  have h₂ : tower 3 a * 2^46 ≤ tower 3 b := by
    change 2^(tower 2 a)*2^46 ≤ 2^(tower 2 b)
    rw [← pow_add]
    exact Nat.pow_le_pow_right (by decide)
      (le_trans (Nat.add_le_add_left (show 46≤47 by decide) _) (grow h 2))
  have h₃ : (tower 4 a)^(2^46) ≤ tower 4 b := by
    change (2^(tower 3 a))^(2^46) ≤ 2^(tower 3 b)
    rw [← pow_mul]
    exact Nat.pow_le_pow_right (by decide) h₂
  by_contra! hn
  have he := Nat.pow_le_pow_left (show Y+1≤tower 4 a by omega) (2^46)
  exact (not_lt_of_ge (he.trans (h₃.trans hb))) hy

theorem height_root {H Y : ℕ} (hy : 2≤Y) (h : H < (Y+1)^(2^46)) :
    H^2≤Y^degree := by
  have he : Y+1 ≤ Y^2 := by nlinarith
  have h₁ := Nat.pow_le_pow_left (h.le.trans (Nat.pow_le_pow_left he (2^46))) 2
  rw [← pow_mul,← pow_mul,show 2*(2^46*2)=degree by decide] at h₁
  exact h₁

theorem monomial {H Y k s : ℕ} (hy : 0<Y) (hs : s≤H^2) (h : H^2≤Y^k) :
    s^k≤Y^((k+1)*(k+1-1)) := by
  have he : s^k≤Y^(k*k) := by
    simpa only [pow_mul] using Nat.pow_le_pow_left (hs.trans h) k
  rw [Nat.add_sub_cancel,add_mul,one_mul,pow_add]
  exact he.trans (Nat.le_mul_of_pos_right _ (by positivity))

theorem array_gap {l χ W h : ℝ} (hl : 10≤l) (hc : 0≤χ) (hw : 0≤W)
    (ha : 28*l^3*χ ≤ 1) (hb : h≤7*χ*W) :
    (l+1)^2*h ≤ W/l := by
  rw [le_div_iff₀ (by linarith : 0<l)]
  have h₁ : (l+1)^2*l≤4*l^3 := by
    nlinarith [mul_le_mul_of_nonneg_right (show (l+1)^2≤4*l^2 by nlinarith)
      (show 0≤l by linarith)]
  calc
    _ ≤ (4*l^3)*(7*χ*W) := by
      rw [mul_right_comm]
      exact (mul_le_mul_of_nonneg_left hb
        (mul_nonneg (sq_nonneg _) (by linarith))).trans
        (mul_le_mul_of_nonneg_right h₁ (by positivity))
    _ ≤ W := by nlinarith only [mul_le_mul_of_nonneg_right ha hw]

set_option exponentiation.threshold 800 in
theorem total {Y H records : ℕ} (hy : 8≤Y) (hs : Y^(2^46)≤H)
    (hc : records≤Y^24) :
    records^(2^41)≤H ∧ records^16≤H := by
  constructor
  · have h := Nat.pow_le_pow_left hc (2^41)
    rw [← pow_mul] at h
    exact (h.trans (Nat.pow_le_pow_right (by omega) (by decide))).trans hs
  · have h := Nat.pow_le_pow_left hc 16
    rw [← pow_mul] at h
    exact (h.trans (Nat.pow_le_pow_right (by omega) (by decide))).trans hs

theorem interval_count {Y H polys singular primes pairs residues low high : ℕ}
    (hy : 8 ≤ Y) (hs : Y^(2^46)≤H)
    (hf : polys ≤ Y) (hsc : singular ≤ Y)
    (hp : primes ≤ Y) (hpairs : pairs ≤ Y) (hr : residues ≤ Y^18)
    (hl : low ≤ Y^3)
    (hh : high ≤ polys*(singular + primes*residues*2*pairs)) :
    (3*(low+high))^(2^41)≤H ∧ (3*(low+high))^16≤H :=
  total hy hs (Cuboid.CurveCover.all_rows hy hf hsc hp hpairs hr hl hh)

/-- A lower dimensional alternative. The factor degree is still > 2^48.
We use only 256 as the degree of the local auxiliary polynomial. -/
theorem compact_gap {Z p M : ℕ} (hz : 2≤Z) (hp : Z^20≤p)
    (h : 5*M+4*262656 < 20*(2*M-2)) :
    2^(5*M)*Z^(4*262656) < p^(2*M-2) := by
  calc
    _ ≤ Z^(5*M)*Z^(4*262656) := Nat.mul_le_mul_right _ (Nat.pow_le_pow_left hz _)
    _ < (Z^20)^(2*M-2) := by rw [← pow_add,← pow_mul]; exact Nat.pow_lt_pow_right hz h
    _ ≤ _ := Nat.pow_le_pow_left hp _

theorem compact_params :
    (256+1)*(256+2)/2=33153 ∧ 2*256*513=262656 ∧
    5*33153+4*262656 < 20*(2*33153-2) := by decide

theorem compact_count {Z : ℕ} (hz : 2≤Z) :
    3*(Z^3+Z*(Z+Z*Z^22*2*Z)) ≤ Z^29 := by
  have h1 : 0<Z := by omega
  have h₂ : Z^2 ≤ Z^25 := Nat.pow_le_pow_right h1 (by decide)
  have h₃ : Z^3 ≤ Z^25 := Nat.pow_le_pow_right h1 (by decide)
  have hs : 12*Z^25 ≤ Z^29 := by
    rw [show 29=4+25 by decide,pow_add]
    exact Nat.mul_le_mul_right _ (le_trans (by decide : 12≤2^4) (Nat.pow_le_pow_left hz 4))
  have he : Z*(Z+Z*Z^22*2*Z) = Z^2+2*Z^25 := by ring
  rw [he]
  omega

set_option exponentiation.threshold 600 in
theorem compact_target {Z H n : ℕ} (hz : 2≤Z) (h : Z^512≤H)
    (hn : n≤3*(Z^3+Z*(Z+Z*Z^22*2*Z))) : n^16≤H := by
  have h₁ := Nat.pow_le_pow_left (hn.trans (compact_count hz)) 16
  rw [← pow_mul] at h₁
  exact (h₁.trans (Nat.pow_le_pow_right (by omega) (by decide))).trans h

#print axioms compact_gap
#print axioms compact_params
#print axioms compact_count
#print axioms compact_target
#print axioms parameters
#print axioms trigger
#print axioms large_factor
#print axioms root_reaches
#print axioms height_root
#print axioms monomial
#print axioms array_gap
#print axioms interval_count
end Cuboid.WittCover
