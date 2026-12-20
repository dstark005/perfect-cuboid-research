import CuboidWittBound

/-!
Arithmetic steps for the proposed length-eleven section.
The curve configuration, sheaf filtration, slope argument, moment
evaluations and arithmetic transfer are not assumed as Lean facts.
The final implications take explicit hypotheses. See research/cuboid_eleven.md.
-/
namespace Cuboid.Eleven
open Cuboid.Explicit Cuboid.WittBound

theorem node_sum (a u v : ℝ) :
    -(a-u)*(a+u-2*v)=(a-u)*(2*v-a-u) := by ring

theorem conic_sum (b u v t : ℝ) :
    -(b-u)*(2*(b+u)-2*v-2*t-1) =
    2*v*(b-u)+2*(b-u)^2+(2*t-4*b)*(b-u)+(b-u) := by ring

/-- Line degrees for the four possibilities left by tangency in the plane. -/
theorem invariant_line {d e c θ : ℝ} (ht : 0≤θ) (hu : θ≤1)
    (cases : (d=2 ∧ e≤3 ∧ c≤2) ∨ (d=3 ∧ e≤4 ∧ c≤4) ∨
      (d=4 ∧ e≤6 ∧ c≤4) ∨ (5≤d ∧ e≤7 ∧ c≤4)) :
    -2*d+e-1+c*θ ≤ -(1/2)+2*θ := by
  rcases cases with ⟨rfl,h1,h2⟩|⟨rfl,h1,h2⟩|⟨rfl,h1,h2⟩|⟨h0,h1,h2⟩ <;>
    linarith [mul_le_mul_of_nonneg_right h2 ht]

theorem wedge {m n b c θ : ℝ} (h : m+n+min b c ≤ -1) (hb : b≤4*θ)
    (hc : c≤4*θ) : m+b+n+c ≤ -1+4*θ := by
  rcases le_total b c with g|g
  · rw [min_eq_left g] at h
    linarith
  · rw [min_eq_right g] at h
    linarith

theorem frobenius {m b θ P p : ℝ} (hp : 0<p) (hP : p≤P)
    (hb : b ≤ 4*θ*P) (h : 2*m ≤ -P+1/2-b+4) :
    m+b ≤ (-1/2+2*θ+9/(4*p))*P := by
  have he : 9/4 ≤ 9/(4*p)*P := by
    have hx : 9/4 = 9/(4*p)*p := by field_simp
    rw [hx]
    exact mul_le_mul_of_nonneg_left hP (by positivity)
  linarith

theorem pole_chord {M h θ j : ℝ} (ht : 0≤θ) (hu : θ≤1)
    (hj : 0≤j) (hb : j≤h) (hs : θ*h≤M) :
    max 0 (M-j) ≤ M-θ*j := by
  rw [max_le_iff]
  constructor
  · linarith [mul_le_mul_of_nonneg_left hb ht]
  · linarith [mul_le_mul_of_nonneg_right hu hj]

/-- The extra determinants in a tensor product cancel in the parabolic bound. -/
theorem tensor_cost (k r i j A θ : ℝ) :
    -(k*i+j)+(-1/2+2*θ)*(k*r-2*j)+4*(k*A-θ*j-θ*(k*r-2*j)) =
    k*(-(r+2*i)/2+4*A-2*θ*r) := by ring

theorem slope_cases {q i μ : ℝ} (hi : 2*i≤q) :
    -q/2+4*max 0 (μ-i)-2*min (max 0 (μ-i)) (q-2*i) =
    max (-q/2) (max (2*μ-2*i-q/2) (4*μ-5*q/2)) := by
  rcases le_total μ i with h|h
  · rw [max_eq_left (sub_nonpos.mpr h), min_eq_left (by linarith),
      max_eq_left (by rw [max_le_iff]; constructor <;> linarith)]
    ring
  · rw [max_eq_right (sub_nonneg.mpr h), max_eq_right
        (le_max_of_le_left (by linarith : -q/2≤2*μ-2*i-q/2))]
    rcases le_total (μ-i) (q-2*i) with e|e
    · rw [min_eq_left e, max_eq_left (by linarith)]
      ring
    · rw [min_eq_right e, max_eq_right (by linarith)]
      ring

theorem restriction_sum {s n : ℝ} (hn : 0≤n) :
    (n+1)*(16*s+1-8*n) ≤ 8*(s+1)^2 := by
  nlinarith [sq_nonneg (s-n)]

/-- A normalized weight string is no farther to the right than the uniform
grid plus two top-slot steps. Here j is the zero-based position. -/
theorem string_step {b P w m j : ℝ} (hb : 0<b) (hp : 0≤P) (hw : w≤P)
    (hm : 1≤m) (hl : (m-1)*P≤b) (hj : 0≤j) (he : j≤m) :
    (w+j*P)/b ≤ j/m+2*P/b := by
  rw [← sub_le_iff_le_add, ← sub_div,div_le_div_iff₀ hb (by linarith)]
  nlinarith only [mul_le_mul_of_nonneg_right hw (by linarith : 0≤m),
    mul_le_mul_of_nonneg_left hl hj, mul_le_mul_of_nonneg_right he hp]

theorem budget {E U V : ℝ} (hE : 238/100000<E) (hU : U<47/100000)
    (hV : V<8/10000) : 1/1000<E-U-V := by linarith

def b : ℕ := 1950000
def n0 : ℕ := 2000020000
def rb := b*(n0+300)
def jb := rb*286*1001
def standardN := 4500000000000000000000
def alternateN := 71000000000000000
def coverN := 4000000000000

theorem constants :
    7*(2*500000000)-50000=6999950000 ∧ 6999950000<2^33 ∧
    13*67<1562 ∧ 2*50000*99-7*1562*100-100>40*1562*100 ∧
    33*3^10+10≤b ∧ 10*2000000000≤b*19000 ∧
    4*jb+1+9≤standardN ∧ 18*rb+9≤alternateN ∧ alternateN<2^56 ∧
    48*4000000000+4≤b*100000 ∧ 18*(b*100300)+56≤coverN := by decide

theorem interval_parameters :
    let r := b*(1900000000+300)
    900000*4000000000+4≤b*1900000000 ∧
    4*(r*286*1001)+10+900000≤standardN ∧
    18*r+9+900000≤alternateN ∧
    b*31300*286*1001*4+10+48 < 70000000000000000 ∧
    30*2000000000+20*16+10 < b*31000 := by decide

theorem trial_power {Y H n a : ℕ} (hy : 0<Y) (ha : 5≤a)
    (hn : n≤Y^24) (hh : Y^(2^a)≤H) :
    n^(2^(a-5))≤H := by
  have hi : 24*2^(a-5)≤2^a := by
    calc
      _ ≤ 2^5*2^(a-5) := Nat.mul_le_mul_right _ (by decide)
      _ = _ := by rw [← pow_add, Nat.add_sub_of_le ha]
  have he := Nat.pow_le_pow_left hn (2^(a-5))
  rw [← pow_mul] at he
  exact (he.trans (Nat.pow_le_pow_right hy hi)).trans hh

theorem degree_iterate11 {a : ℕ} (ha : 4≤a) (hk : a≤2^33) (i : ℕ) :
    4≤step^[i] a ∧ step^[i] a ≤ 2^(33*3^i) := by
  induction i with
  | zero => simpa using And.intro ha hk
  | succ i ih =>
    rw [Function.iterate_succ_apply',pow_succ 3,← Nat.mul_assoc,pow_mul]
    have h := degree_step ih.1
    exact ⟨h.1,h.2.trans (Nat.pow_le_pow_left ih.2 3)⟩

theorem elimination11 {a : ℕ} (ha : 4≤a) (hk : a≤2^33) :
    let u := step^[10] a
    max (11*(11*(u+2))+a) (11*(11*(u+2))+33) < 2^b := by
  have go {d v : ℕ} (h : v ≤ 2^d) (g : a≤2^d) (hd : 6≤d) (he : d+10≤b) :
      max (11*(11*(v+2))+a) (11*(11*(v+2))+33) < 2^b := by
    have h₁ := Nat.pow_le_pow_right (n:=2) (by decide) hd
    have h₂ := Nat.pow_le_pow_right (n:=2) (by decide) he
    rw [pow_add] at h₂
    omega
  exact go (degree_iterate11 ha hk 10).2
    (hk.trans (Nat.pow_le_pow_right (by decide) (by decide))) (by decide) (by decide)

/-- Input includes the length-eleven geometry and the arithmetic transfer. -/
def Equation11 (b j u : ℕ) : Prop := ∀ p : PrimitiveBox,
  let H := Real.log (p.D : ℝ)
  let l := (2:ℝ)^b
  (2:ℝ)^(size j u ^ 3)<H → ∃ e : Equation p (2^b),
    weight e ≤ 4*H/l^n0 + 3*Real.log l

private theorem coefficient {b i t : ℕ} (he : 10*i ≤ b*t) :
    (960*(2:ℝ)^b)^i ≤ ((2:ℝ)^b)^(i+t) := by
  have h : (960:ℝ)^i ≤ ((2:ℝ)^b)^t := by
    rw [← pow_mul]
    calc
      _ ≤ ((2:ℝ)^10)^i := pow_le_pow_left₀ (by norm_num) (by norm_num) i
      _ ≤ _ := by rw [← pow_mul]; exact pow_le_pow_right₀ (by norm_num) he
  rw [mul_pow, pow_add, mul_comm]
  exact mul_le_mul_of_nonneg_left h (by positivity)

private theorem scale {l h C : ℝ} {i : ℕ} (hl : 2 ≤ l) (hh : 0 ≤ h)
    (hc : C ≤ l^i) :
    C*(1+l^16*(1+h)) ≤ l^(i+17)*(1+h) := by
  have h₁ : 1 ≤ l^16*(1+h) := one_le_mul_of_one_le_of_one_le
      (one_le_pow₀ (by linarith)) (by linarith)
  have h₂ : 1+l^16*(1+h) ≤ l^17*(1+h) := by
    rw [show 17 = 16+1 by decide, pow_succ l 16, mul_comm (l^16) l, mul_assoc l]
    linarith only [h₁, mul_le_mul_of_nonneg_right hl (show 0 ≤ l^16*(1+h) by linarith)]
  rw [pow_add, mul_assoc]
  exact mul_le_mul hc h₂ (by positivity) (by positivity)

theorem cutoff {b j u N : ℕ} (hb : 1950000 ≤ b) (hj : j≤u) (hu : b+60≤u) (hN : u+9≤N)
    (arith : Equation11 b j u) (plane : Plane b) :
    (∀ p : PrimitiveBox, p.D < (tower 4 N : ℤ)) ∧
    (BoundedWitness (tower 4 N) ↔ ExistsPerfect) := by
  have bound (p : PrimitiveBox) : p.D < (tower 4 N : ℤ) := by
    by_contra! hd
    have hh := height_trigger hd (obstruction_margin hj hN)
    obtain ⟨e,hs⟩ := arith p hh
    have hw : 0 ≤ weight e := Real.log_nonneg (le_max_left _ _)
    have hl : (100:ℝ) ≤ 2^b := by
      exact (show (100:ℝ) ≤ 2^7 by norm_num).trans
        (pow_le_pow_right₀ (by norm_num) (by omega))
    have h₁ := coefficient (b:=b) (i:=2000000000) (t:=19000) (by omega)
    have h₂ := coefficient (b:=b) (i:=40000000000000000) (t:=20000000000000000) (by omega)
    have he := (plane p e).trans (mul_le_mul_of_nonneg_left
      (add_le_add (scale (by linarith only [hl] : (2:ℝ)≤2^b) hw h₁) h₂) (by norm_num))
    have hy := hs.trans (add_le_add le_rfl
      (mul_le_mul_of_nonneg_left (Real.log_le_self (by positivity)) (by norm_num)))
    have hn := absorb (p:=2000019017) (q:=60000000000000000) (n:=n0) (g:=10^17) hl ((by positivity : (0:ℝ) < 2^(size j u ^ 3)).le.trans hh.le)
      (by decide) (by decide) (by decide) hy he
    exact hh.not_ge (hn.trans (dominant hu))
  exact ⟨bound, finite_search_of_primitive_body_bound _
    (fun x y z a b c d h hp => (bound ⟨x,y,z,a,b,c,d,h,hp⟩).le)⟩

theorem regular (hp : Plane b) (ha : Equation11 b jb (4*jb+1)) :
    (∀ p : PrimitiveBox, p.D < (tower 4 standardN : ℤ)) ∧
    (BoundedWitness (tower 4 standardN) ↔ ExistsPerfect) :=
  cutoff (by decide) (by decide) (by decide) (by decide) ha hp

theorem alternate (hp : Plane b) (ha : Equation11 b (16*rb) (18*rb)) :
    (∀ p : PrimitiveBox, p.D < (tower 4 alternateN : ℤ)) ∧
    (BoundedWitness (tower 4 alternateN) ↔ ExistsPerfect) :=
  cutoff (by decide) (by decide) (by decide) (by decide) ha hp

#print axioms node_sum
#print axioms conic_sum
#print axioms invariant_line
#print axioms wedge
#print axioms frobenius
#print axioms pole_chord
#print axioms tensor_cost
#print axioms slope_cases
#print axioms restriction_sum
#print axioms string_step
#print axioms budget
#print axioms constants
#print axioms interval_parameters
#print axioms trial_power
#print axioms elimination11
#print axioms regular
#print axioms alternate
end Cuboid.Eleven
