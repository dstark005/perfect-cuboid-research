import CuboidJointPower

/-!
Arithmetic in the two increment ranges, retaining the weighted
denominator through the length limit. The local jet maps, mixed degree
bounds and arithmetic inputs remain external.
-/
namespace Cuboid.SlotPower
open Cuboid.Explicit Cuboid.WittBound

/-- At most h-1 factors with a large base increment and fewer than
r*h with large positive-slot charge. -/
theorem count_good {n h P r d x y : ℕ} (hx : x*P < h*P)
    (hy : y*(d*P) < (r*h)*(d*P)) (hq : r+(2*n+1)+3=96) :
    (2*n+3)*h+1 ≤ 96*h-(x+y) := by
  have hx' := Nat.lt_of_mul_lt_mul_right hx
  have hy' := Nat.lt_of_mul_lt_mul_right hy
  have hn : 96*h = r*h+(2*n+3)*h+h := by
    rw [← hq]; ring
  omega

private theorem expansion (x y h c : ℕ) (hh : 1 ≤ h) :
    h*(x*h+y)^c + h^c*x^c ≤ h*(x*h)^c + h^c*(x+y)^c := by
  induction c with
  | zero => simp
  | succ c ih =>
    have hn := Nat.pow_le_pow_left (show x*h+y ≤ h*(x+y) by nlinarith) c
    rw [mul_pow] at hn
    simp only [pow_succ]
    linarith only [Nat.mul_le_mul_right (x*h) ih, Nat.mul_le_mul_right (h*y) hn]


/-- Integer comparison retaining a nontrivial denominator A. -/
theorem mixed_limit {A B M x P h y c : ℕ} (hp : 0 < P)
    (hh : B*(x*P+y)^c < h)
    (mixed : M*A*(P*h)^c ≤ B*(x*P*h+y)^c) :
    M*A ≤ B*x^c := by
  have hh0 := Nat.zero_lt_of_lt hh
  have hn := Nat.mul_le_mul_left B (expansion (x*P) y h c hh0)
  have hs : B*(x*P+y)^c < h*P^c :=
    hh.trans_le (Nat.le_mul_of_pos_right h (Nat.pow_pos hp))
  by_contra! hbad
  have hl := Nat.mul_le_mul_right ((P*h)^c) (show B*x^c+1 ≤ M*A from hbad)
  have hm := Nat.mul_le_mul_left h (hl.trans mixed)
  have hk := Nat.mul_lt_mul_of_pos_left hs (Nat.pow_pos (n:=c) hh0)
  simp only [mul_pow] at hn hm
  linarith only [hn,hm,hk,Nat.zero_le (h^c*B*(x^c*P^c))]

theorem product_card {a b i j u v X Y P h : ℕ}
    (hx : (P*h)^b ≤ i*X) (hy : (u*(P*h))^a ≤ j*Y) :
    u^a*(P*h)^(a+b)*v ≤ i*j*v*(X*Y) := by
  have m := Nat.mul_le_mul_right v (Nat.mul_le_mul hx hy)
  rw [pow_add]
  rw [mul_pow u (P*h)] at m
  exact (by simpa only [mul_assoc, mul_left_comm, mul_comm] using m)

theorem aggregate {ι : Type} (S : Finset ι) (D T m : ι → ℕ)
    {A B w c h x P y : ℕ}
    (hp : 0 < P) (hh : B*(x*P+y)^c < h)
    (hi : w*(∑ i ∈ S,D i) ≤ (x*P*h+y)^c)
    (ht : ∀ i ∈ S,A*(P*h)^c ≤ B*(w*T i))
    (hm : ∀ i ∈ S,m i*T i ≤ D i) :
    (∑ i ∈ S,m i)*A ≤ B*x^c := by
  apply mixed_limit hp hh
  apply le_trans _ (Nat.mul_le_mul_left B hi)
  rw [Finset.sum_mul, Finset.sum_mul, Finset.mul_sum, Finset.mul_sum]
  apply Finset.sum_le_sum
  intro i hi'
  rw [mul_assoc]
  refine (Nat.mul_le_mul_left _ (ht i hi')).trans ?_
  rw [mul_left_comm (m i) B, mul_left_comm (m i) w]
  exact Nat.mul_le_mul_left B (Nat.mul_le_mul_left w (hm i hi'))

def loss (δ : ℕ) := 282*δ/1000
def pool (n δ : ℕ) := loss δ - ((3*n+(2*n+1)+1)*(n+1)+(2*n+1))
def gap (n δ c : ℕ) :=
  let j := 2*n+1-c
  1+pool n δ * 3^j / 4^(j+1)

def gapSum (n δ : ℕ) : ℕ → ℕ
  | 0 => 0
  | j+1 => gapSum n δ j + gap n δ (j+1)

def fits (n δ : ℕ) : Prop :=
  (3*n+(2*n+1)+1)*(n+1) + gapSum n δ (2*n+1) ≤ loss δ ∧
    198*δ > 100*(7*loss δ+1)

def shape (n : ℕ) : ℕ → ℕ
  | 0 => 1
  | i+1 => shape n i * (1+28*(i+1)+(n+1-(i+1))*2^256)^2
def K (n a : ℕ) := shape n (n-1) / 2^(256*a) % 2^256

def binom (c : ℕ) : ℕ → ℕ
  | 0 => 1
  | b+1 => binom c b * (c-b)/(b+1)

def term (n r δ c b : ℕ) :=
  if b ≤ c ∧ c-b ≤ 2*(n-1) then
    let a := c-b
    let v := 7*r-δ+28*r
    (96*v)^c*(binom 3 b+binom 1 b)*K n a /
      (K n 0*binom c b*((96-(2*n+1)-3)*gap n δ c)^a) + 1
  else 0

def step (n r δ c : ℕ) :=
  1+term n r δ c 0+term n r δ c 1+term n r δ c 2+term n r δ c 3
def rise (n r δ : ℕ) : ℕ → ℕ
  | 0 => 0
  | j+1 => 96*rise n r δ j + step n r δ (j+1)
def deg (n r δ : ℕ) := n*rise n r δ (2*n+1)+(7*r-δ)

theorem iterate (P : ℕ → ℕ → Prop) (n r δ : ℕ) (h0 : P 0 0)
    (hs : ∀ c a, P c a → P (c+1) (96*a+step n r δ (c+1))) (c : ℕ) :
    P c (rise n r δ c) := by
  induction c with
  | zero => exact h0
  | succ c ih => exact hs c _ ih

set_option exponentiation.threshold 7000
set_option maxRecDepth 16000
set_option maxHeartbeats 1600000

theorem degrees :
    deg 12 64000000000000000 32000000000000 < 2^557 ∧
    deg 11 1000000000 50000 < 2^506 ∧
    deg 12 40000000 18000 < 2^473 ∧
    deg 11 40000000 20000 < 2^433 := by decide

theorem contacts :
    fits 12 32000000000000 ∧ fits 11 50000 ∧
    fits 12 18000 ∧ fits 11 20000 := by
  unfold fits
  decide

def m (b : ℕ) := 2^(2*b+92)
def seed (b : ℕ) := 2*b+96

theorem trigger {D : ℤ} {b : ℕ} (hd : (tower 3 (seed b) : ℤ) ≤ D) :
    (2:ℝ)^(m b) < Real.log D := by
  have h₂ : (1:ℝ)/2 ≤ Real.log 2 := by
    have hh := Real.log_le_sub_one_of_pos (show (0:ℝ) < (2:ℝ)⁻¹ by norm_num)
    rw [Real.log_inv] at hh
    linarith
  have hD : (2:ℝ)^(tower 2 (seed b)) ≤ D := by
    change ((2^(tower 2 (seed b)) : ℕ) : ℤ) ≤ D at hd
    exact_mod_cast hd
  have hl := Real.log_le_log (by positivity) hD
  rw [Real.log_pow] at hl
  have hd' : m b+2 ≤ 2^(seed b) := by
    rw [seed, show 2*b+96 = (2*b+92)+4 by omega, pow_add, m]
    have hn : 0 < 2^(2*b+92) := by positivity
    omega
  have h₃ : (2:ℝ)^(m b+2) ≤ (tower 2 (seed b) : ℝ) := by
    change _ ≤ ((2^(2^seed b) : ℕ) : ℝ)
    rw [Nat.cast_pow, Nat.cast_ofNat]
    exact pow_le_pow_right₀ (by norm_num) hd'
  rw [pow_add] at h₃
  have h₄ := mul_le_mul h₃ h₂ (by norm_num) (Nat.cast_nonneg (tower 2 (seed b)))
  have pos : (0:ℝ) < 2^(m b) := pow_pos (show (0:ℝ) < 2 by norm_num) (m b)
  linarith only [hl, h₄, pos]


/-- Power comparison at the lower end of the interval search. -/
theorem root_margin (b : ℕ) :
    (10000:ℕ)*2^(m b+1) < tower 2 (seed b) := by
  have e : m b + 1 + 14 ≤ 2^(seed b) := by
    rw [seed, show 2*b+96 = (2*b+92)+4 by omega, pow_add, m]
    have hn : 0 < 2^(2*b+92) := by positivity
    omega
  calc
    _ < 2^14*2^(m b+1) := Nat.mul_lt_mul_of_pos_right (by decide) (Nat.pow_pos (by decide))
    _ ≤ tower 2 (seed b) := by
      rw [mul_comm, ← pow_add]
      exact Nat.pow_le_pow_right (by decide) e

theorem dominant' (b : ℕ) :
    2*((2:ℝ)^(b+1))^(10^17) ≤ 2^(m b) := by
  rw [← pow_mul, mul_comm, ← pow_succ]
  apply pow_le_pow_right₀ (by norm_num)
  apply le_trans _ (show 2^(b+60) ≤ m b from Nat.pow_le_pow_right (by decide) (by omega))
  rw [pow_add]
  have h : b+1 ≤ 2^b := Nat.lt_two_pow_self
  change (b+1)*100000000000000000+1 ≤ _
  omega

def newInput (b : ℕ) : Prop := ∀ p : PrimitiveBox,
  let H := Real.log (p.D : ℝ)
  let l := (2:ℝ)^(b+1)
  (2:ℝ)^(m b) < H → ∃ e : Equation p (2^(b+1)),
    weight e ≤ 4*H/l^2100000000 + 3*Real.log l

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

theorem cutoff {b : ℕ} (hb : 384 ≤ b)
    (arith : newInput b) (plane : Plane (b+1)) :
    (∀ p : PrimitiveBox, p.D < (tower 3 (seed b) : ℤ)) ∧
    (BoundedWitness (tower 3 (seed b)) ↔ ExistsPerfect) := by
  have bound (p : PrimitiveBox) : p.D < (tower 3 (seed b) : ℤ) := by
    by_contra! hd
    have hh := trigger hd
    obtain ⟨e,hs⟩ := arith p hh
    have hw : 0 ≤ weight e := Real.log_nonneg (le_max_left _ _)
    have hl : (100:ℝ) ≤ 2^(b+1) := by
      exact (show (100:ℝ) ≤ 2^7 by norm_num).trans
        (pow_le_pow_right₀ (by norm_num) (by omega))
    have h₁ := coefficient (b:=b+1) (i:=2000000000) (t:=60000000) (by omega)
    have h₂ := coefficient (b:=b+1) (i:=40000000000000000) (t:=20000000000000000) (by omega)
    have he := (plane p e).trans (mul_le_mul_of_nonneg_left
      (add_le_add (scale (by linarith only [hl] : (2:ℝ)≤2^(b+1)) hw h₁) h₂) (by norm_num))
    have hy := hs.trans (add_le_add le_rfl
      (mul_le_mul_of_nonneg_left (Real.log_le_self (by positivity)) (by norm_num)))
    have hn := absorb (p:=2060000017) (q:=60000000000000000) (n:=2100000000) (g:=10^17) hl
      ((by positivity : (0:ℝ) < 2^(m b)).le.trans hh.le)
      (by decide) (by decide) (by decide) hy he
    exact hh.not_ge (hn.trans (dominant' b))
  exact ⟨bound, finite_search_of_primitive_body_bound _
    (fun x y z a b c d h hp => (bound ⟨x,y,z,a,b,c,d,h,hp⟩).le)⟩


def claim (b N : ℕ) : Prop :=
  newInput b → Plane (b+1) →
    (∀ p : PrimitiveBox, p.D < (tower 3 N : ℤ)) ∧
    (BoundedWitness (tower 3 N) ↔ ExistsPerfect)

theorem endpoints :
    claim 557 1210 ∧ claim 506 1108 ∧ claim 473 1042 ∧ claim 433 962 := by
  exact ⟨cutoff (b:=557) (by decide), cutoff (b:=506) (by decide),
    cutoff (b:=473) (by decide), cutoff (b:=433) (by decide)⟩

#print axioms count_good
#print axioms mixed_limit
#print axioms product_card
#print axioms aggregate
#print axioms iterate
#print axioms degrees
#print axioms contacts
#print axioms trigger
#print axioms root_margin
#print axioms cutoff
#print axioms endpoints
end Cuboid.SlotPower
