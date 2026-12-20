import CuboidGlobalPower

/-!
Second step with a radical equation. No ideal closure of a null space
is assumed. The power membership certificate and the existence of
the small degree projection are separate geometric inputs.
-/
namespace Cuboid.Amplify
open Cuboid.Explicit Cuboid.WittBound
open Cuboid.PrimeStep (stepSpace)

section
variable {K R : Type} [Field K] [CommRing R] [Algebra K R]

structure Filtered (F : ℕ → Submodule K R) : Prop where
  mono : Monotone F
  one : (1:R) ∈ F 0
  mul : ∀ {i j : ℕ} {x y : R}, x ∈ F i → y ∈ F j → x*y ∈ F (i+j)

variable {F : ℕ → Submodule K R}

theorem fpow (h : Filtered F) {x : R} (hx : x ∈ F 1) (n : ℕ) :
    x^n ∈ F n := by
  induction n with
  | zero => simpa using h.one
  | succ n ih => rw [pow_succ]; exact h.mul ih hx

/-- A high power of x can use one of three bounded multipliers. -/
theorem distribute (h : Filtered F) {x b y t w z : R}
    (eq : x = b*y+t*w+z)
    (hx : x ∈ F 1) (hy : y ∈ F 1) (hw : w ∈ F 1)
    (hby : b*y ∈ F 1) (htw : t*w ∈ F 1) (m g : ℕ) :
    ∃ A B C : R, A ∈ F (m+g) ∧ B ∈ F (m+g) ∧ C ∈ F (m+g) ∧
      x^(m+g-1) = b^m*A+t^g*B+z*C := by
  induction m generalizing g with
  | zero =>
    refine ⟨x^(0+g-1),0,0,h.mono (Nat.sub_le _ _) (fpow h hx _),
      Submodule.zero_mem _,Submodule.zero_mem _,?_⟩
    simp
  | succ m ih =>
    induction g with
    | zero =>
      refine ⟨0,x^(m+1+0-1),0,Submodule.zero_mem _,
        h.mono (Nat.sub_le _ _) (fpow h hx _),Submodule.zero_mem _,?_⟩
      simp
    | succ g jh =>
      obtain ⟨a₁,b₁,c₁,ha₁,hb₁,hc₁,e₁⟩ := ih (g+1)
      obtain ⟨a₂,b₂,c₂,ha₂,hb₂,hc₂,e₂⟩ := jh
      rw [show m+(g+1)-1=m+g by omega] at e₁
      rw [show m+1+g-1=m+g by omega] at e₂
      have left {v u : R} (hv : v ∈ F 1) (hu : u ∈ F (m+(g+1))) :
          v*u ∈ F (m+1+(g+1)) := h.mono (by omega : 1+(m+(g+1)) ≤ _) (h.mul hv hu)
      have right {v u : R} (hv : v ∈ F 1) (hu : u ∈ F (m+1+g)) :
          v*u ∈ F (m+1+(g+1)) := h.mono (by omega : 1+(m+1+g) ≤ _) (h.mul hv hu)
      refine ⟨y*a₁+t*w*a₂,b*y*b₁+w*b₂,b*y*c₁+t*w*c₂+x^(m+g),
        Submodule.add_mem _ (left hy ha₁) (right htw ha₂),
        Submodule.add_mem _ (left hby hb₁) (right hw hb₂),
        Submodule.add_mem _ (Submodule.add_mem _ (left hby hc₁) (right htw hc₂))
          (h.mono (by omega : m+g ≤ _) (fpow h hx _)),?_⟩
      rw [show m+1+(g+1)-1=m+g+1 by omega,pow_succ x]
      calc
        _ = b*y*x^(m+g)+t*w*x^(m+g)+z*x^(m+g) := by
          nth_rw 2 [eq]
          ring
        _ = _ := by
          conv_lhs =>
            lhs
            lhs
            rhs
            rw [e₁]
          conv_lhs =>
            lhs
            rhs
            rhs
            rw [e₂]
          ring

/-- Use the controlled multipliers in the actual submodule product.
The relation z is multiplied exactly once in the space E*A. -/
theorem power_step {ι φ : Type} [Fintype ι] {A W E N : Submodule K R}
    {U : φ → R} {x b y t w z : R} (h : Filtered F)
    (eq : x = b*y+t*w+z)
    (hx : x ∈ F 1) (hy : y ∈ F 1) (hw : w ∈ F 1)
    (hby : b*y ∈ F 1) (htw : t*w ∈ F 1) (hz : z ∈ E)
    (m g : ℕ) (hb : ∀ i, U i = t^g ∨ U i = 1)
    (d r : ι → R) (hd : ∀ i, d i ∈ N) (hr : ∀ i, r i ∈ F m)
    (hc : b^m = ∑ i, d i*r i) (hbnd : F (m+(m+g)) ≤ A)
    (hwt : x^(m+g-1) ∈ W) :
    x^(m+g-1) ∈ stepSpace A W E N U := by
  obtain ⟨P,Q,S,hP,hQ,hS,he⟩ := distribute h eq hx hy hw hby htw m g
  have hl : F (m+g) ≤ A := le_trans (h.mono (by omega)) hbnd
  have ha : x^(m+g-1) ∈ A := hl (h.mono (by omega : m+g-1 ≤ m+g) (fpow h hx _))
  refine Submodule.mem_sup_right ⟨⟨ha,hwt⟩, (Submodule.mem_iInf _).2 fun f => ?_⟩
  have ht : U f ∈ Submodule.span K {U f} ⊔ E ⊔ N :=
    Submodule.mem_sup_left (Submodule.mem_sup_left
      (Submodule.subset_span (Set.mem_singleton _)))
  rcases hb f with h₁|h₁
  · nth_rw 2 [h₁] at ht
    rw [he,hc,Finset.sum_mul]
    simp_rw [mul_assoc (d _)]
    exact Submodule.add_mem _
      (Submodule.add_mem _
        (Submodule.sum_mem _ fun i _ =>
          Submodule.mul_mem_mul (Submodule.mem_sup_right (hd i)) (hbnd (h.mul (hr i) hP)))
        (Submodule.mul_mem_mul ht (hl hQ)))
      (Submodule.mul_mem_mul (Submodule.mem_sup_left
        (T := N) (Submodule.mem_sup_right hz)) (hl hS))
  · nth_rw 2 [h₁] at ht
    simpa using Submodule.mul_mem_mul ht ha

theorem amplified_detect {ι : Type} [Fintype ι] [DecidableEq ι] {p : ℕ} [CharP K p]
    (H : Matrix ι ι ℤ) (hp : ¬ (p:ℤ) ∣ H.det) (b : ι → K) (hb : b ≠ 0)
    (ev : R →ₐ[K] K) (N : Submodule K R) (v : ι → ι → R)
    (hvan : ∀ x ∈ N, ev x = 0) (e : ℕ)
    (hrow : ∀ i, (∑ j, b j • v i j)^e ∈ N)
    (he : ∀ i j, ev (v i j) = H i j) : False := by
  obtain ⟨i, hi⟩ := PrimeStep.detect H hp b hb
  have hz := hvan _ (hrow i)
  apply pow_ne_zero e hi
  simpa only [map_pow,map_sum,map_smul,he,smul_eq_mul,mul_comm] using hz
end

theorem margin {L M g χ : ℝ} (hl : 1 ≤ L) (hm : 1 ≤ M)
    (hc : 0 ≤ χ) (hg : 16*L*M ≤ g*χ) :
    (M+g-1)*(8*L-χ)+1 ≤ g*(8*L) := by
  have aux := mul_le_mul_of_nonneg_right hm hc
  nlinarith only [hl,hm,aux,hg,mul_le_mul_of_nonneg_left hm (by linarith : 0 ≤ L)]

theorem budget {L l n : ℕ} (hl : 4 ≤ L) (h : l = 2*L) :
    3*L*(L^16+(L^16+l^(n+18))) ≤ l^(n+24) ∧
    16*L*L^16 ≤ l^(n+18)/l^n := by
  have hv : 2 ≤ l := by omega
  have hh : L^16 ≤ l^16 := Nat.pow_le_pow_left (by omega) _
  have hsub : l^16 ≤ l^(n+18) := Nat.pow_le_pow_right (by omega) (by omega)
  constructor
  · have hj : 9*L ≤ l^6 := by
      have hsmall := Nat.pow_le_pow_left hv 5
      rw [show 6=5+1 by decide,pow_succ]
      nlinarith
    calc
      _ ≤ 9*L*l^(n+18) := by nlinarith only [hh,hsub,Nat.mul_le_mul_left L (hh.trans hsub)]
      _ ≤ l^6*l^(n+18) := Nat.mul_le_mul_right _ hj
      _ = _ := by rw [← pow_add]; congr 1; omega
  · rw [pow_add l n 18, Nat.mul_div_cancel_left _ (by positivity)]
    have hs : 16*L ≤ l^2 := by
      nlinarith
    exact Nat.mul_le_mul hs hh |>.trans (by rw [← pow_add])

theorem interpolation {L C M : ℕ} (hl : 0 < L)
    (hc : 32*C ≤ 12*L) (hm : 128*M ≤ 24*L^2) :
    C+1 ≤ L ∧ 2*M < (L-C)*(L-C+1) := by
  have h₁ : 5*L ≤ 8*(L-C) := by omega
  have h₂ := Nat.pow_le_pow_left h₁ 2
  constructor
  · omega
  · nlinarith only [hm,h₂, Nat.zero_lt_of_lt hl, Nat.zero_le (L-C)]

/-- Coefficients of a product with two slots at every depth, starting at 0. -/
def packed (n : ℕ) : ℕ → ℕ
  | 0 => 1
  | i+1 => packed n i * (1+28*i+(n+1-i)*2^256)^2

def coeff (n c : ℕ) := packed n n / 2^(256*c) % 2^256
def top (n : ℕ) : ℕ → ℕ
  | 0 => 1
  | i+1 => top n i * (n+1-i)
def bot : ℕ → ℕ
  | 0 => 1
  | i+1 => bot i * (1+28*i)

def leaves (n V L c : ℕ) : List ℕ → Bool
  | [] => decide (c=2*n+1)
  | g::gs => decide (0 < g) &&
    decide (128*V^c*coeff n c ≤ L^2*g^c*coeff n 0) &&
    decide (n < c ∨ 32*V^c*top n c ≤ L*g^c*bot c) &&
    leaves n V L (c+1) gs

def check (n r δ b : ℕ) (gs : List ℕ) : Bool :=
  let L := 2^b
  let V := 7*r-δ+28*r
  let loss := 282*δ/1000
  leaves n V L 1 gs &&
  decide (gs.sum+(3*n+1)*(n+1) ≤ loss ∧ 198*δ > 100*(7*loss+1)) &&
  decide (GlobalPower.rise (3*n+3) (7*r-δ) (3*n) ≤ L^16)

set_option exponentiation.threshold 7000
set_option maxRecDepth 20000
set_option maxHeartbeats 2400000

theorem schedules :
    check 12 64000000000000000 32000000000000 200
     [1,1,1,2798,1613132,105619400,2001780595,17497671961,91221420162,330373553537,913675064053,2045668395089,708055437,2676736501,8344206543,22233967245,52042010366,109273695676,209206267271,369839999321,609537977922,942910193322,1373528216766,1875886189353] = true ∧
    check 11 1000000000 50000 219
     [1,1,1,1,1,1,5,47,290,1195,3638,1,2,6,20,57,144,325,662,1231,2107,3310] = true ∧
    check 12 40000000 18000 204
     [1,1,1,1,1,1,1,8,42,157,444,1015,1,2,4,10,24,51,98,176,293,459,675,931] = true ∧
    check 11 40000000 20000 185
     [1,1,1,1,1,1,5,36,159,505,1240,1,2,7,18,43,92,179,317,520,795,1128] = true := by decide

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
    weight e ≤ 4*H/l^2200000000 + 3*Real.log l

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

theorem cutoff {b : ℕ} (hb : 160 ≤ b)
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
    have h₁ := coefficient (b:=b+1) (i:=2000000000) (t:=140000000) (by omega)
    have h₂ := coefficient (b:=b+1) (i:=40000000000000000) (t:=20000000000000000) (by omega)
    have he := (plane p e).trans (mul_le_mul_of_nonneg_left
      (add_le_add (scale (by linarith only [hl] : (2:ℝ)≤2^(b+1)) hw h₁) h₂) (by norm_num))
    have hy := hs.trans (add_le_add le_rfl
      (mul_le_mul_of_nonneg_left (Real.log_le_self (by positivity)) (by norm_num)))
    have hn := absorb (p:=2140000017) (q:=60000000000000000) (n:=2200000000) (g:=10^17) hl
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
    claim 200 496 ∧ claim 219 534 ∧ claim 204 504 ∧ claim 185 466 := by
  exact ⟨cutoff (b:=200) (by decide), cutoff (b:=219) (by decide),
    cutoff (b:=204) (by decide), cutoff (b:=185) (by decide)⟩

#print axioms fpow
#print axioms distribute
#print axioms power_step
#print axioms amplified_detect
#print axioms margin
#print axioms budget
#print axioms interpolation
#print axioms schedules
#print axioms trigger
#print axioms root_margin
#print axioms cutoff
#print axioms endpoints
end Cuboid.Amplify
