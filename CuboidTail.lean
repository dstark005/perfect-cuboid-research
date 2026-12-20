import CuboidLengthLattice
import Mathlib.LinearAlgebra.FiniteDimensional.Basic
import Mathlib.LinearAlgebra.Dimension.Constructions

/-!
The differential span, a second bound for the normal degree in the
elimination, and threshold arithmetic. The transfer and the lift of the
local identities into polynomial identities remain external.
-/
namespace Cuboid.Tail
open Cuboid.Explicit Cuboid.WittBound Cuboid.Tangent
set_option maxRecDepth 6000
set_option exponentiation.threshold 2000
set_option maxHeartbeats 1200000

section Differential
variable (K : Type*) [Field K] {V : Type*} [AddCommGroup V] [Module K V]

def jets (D : V →+ V) (x : V) (n : ℕ) : Submodule K V :=
  Submodule.span K {v | ∃ i : ℕ, i < n ∧ D^[i] x = v}

theorem nested (D : V →+ V) (x : V) : Monotone (jets K D x) := by
  intro a b hab
  apply Submodule.span_mono
  rintro _ ⟨i, hi, rfl⟩
  exact ⟨i, lt_of_lt_of_le hi hab, rfl⟩

/-- Stabilization for a connection, which need not be linear over K. -/
theorem span_closed (D : V →+ V) (x : V) (d : K → K)
    (hd : ∀ c v, D (c • v) = c • D v + d c • v)
    (n : ℕ) (he : jets K D x n = jets K D x (n+1)) :
    ∀ v ∈ jets K D x n, D v ∈ jets K D x n := by
  intro v hv
  refine Submodule.span_induction (p := fun y _ => D y ∈ jets K D x n)
    ?_ ?_ ?_ ?_ hv
  · rintro _ ⟨j, hj, rfl⟩
    rw [he]
    exact Submodule.subset_span ⟨j+1, by omega, Function.iterate_succ_apply' _ _ _⟩
  · change D 0 ∈ jets K D x n
    rw [map_zero]
    exact Submodule.zero_mem _
  · intro u w _ _ hu hw
    rw [map_add]
    exact Submodule.add_mem _ hu hw
  · intro c w hw ih
    rw [hd]
    exact Submodule.add_mem _ (Submodule.smul_mem _ c ih) (Submodule.smul_mem _ (d c) hw)

theorem stop [FiniteDimensional K V] (D : V →+ V) (x : V) :
    ∃ n ≤ Module.finrank K V, jets K D x n = jets K D x (n+1) := by
  let N := Module.finrank K V
  by_contra! bad
  have grow (j : ℕ) (hj : j ≤ N+1) : j ≤ Module.finrank K (jets K D x j) := by
    induction j with
    | zero => exact Nat.zero_le _
    | succ i ih =>
      have gt : Module.finrank K (jets K D x i) < Module.finrank K (jets K D x (i+1)) := by
        by_contra! hle
        exact bad i (by change i ≤ N; omega)
          (Submodule.eq_of_le_of_finrank_le (nested K D x (Nat.le_succ i)) hle)
      exact lt_of_le_of_lt (ih (by omega)) gt
  have h : N+1 ≤ N := (grow _ le_rfl).trans (Submodule.finrank_le _)
  omega

/-- A rectangle of coefficient positions suffices even if p is much
larger than the number of rows used. -/
theorem rectangle (a b : ℕ)
    (D : (Fin (a+1) × Fin (b+1) → K) →+ (Fin (a+1) × Fin (b+1) → K))
    (x : Fin (a+1) × Fin (b+1) → K) (d : K → K)
    (hd : ∀ c v, D (c • v) = c • D v + d c • v)
    (p : ℕ) (du : (Fin (a+1) × Fin (b+1) → K) → (Fin (a+1) × Fin (b+1) → K))
    (hp : D^[p] = du) (j : ℕ) :
    du^[j] x ∈ jets K D x ((a+1)*(b+1)) := by
  obtain ⟨n, hn, he⟩ := stop K D x
  rw [Module.finrank_pi, Fintype.card_prod, Fintype.card_fin, Fintype.card_fin] at hn
  have hx : x ∈ jets K D x n := by
    rw [he]
    exact Submodule.subset_span ⟨0, by omega, rfl⟩
  apply nested K D x hn
  exact Cuboid.Flag.stable (jets K D x n : Set _) D du x p hx
    (span_closed K D x d hd n he) hp j
end Differential

/-- Bound the free degree during the ordinary shortening, without
iterating the previous root certificate. -/
theorem fresh {d u : ℕ} (hu : 4 ≤ u) (hd : u ≤ 2^d) (a : ℕ) :
    4 ≤ step^[a] u ∧ step^[a] u ≤ 2^(d*3^a) := by
  induction a with
  | zero => simpa using And.intro hu hd
  | succ a ih =>
    rw [Function.iterate_succ_apply', pow_succ 3, ← Nat.mul_assoc, pow_mul]
    have h := degree_step ih.1
    exact ⟨h.1, h.2.trans (Nat.pow_le_pow_left ih.2 3)⟩

theorem rectangular_cost {D M : ℕ} (hm : 1 ≤ M) (hd : M ≤ D) :
    (D+1)*(M+1) + 2 ≤ 6*D*M ∧ M^2 ≤ D*M := by
  have h : 1 ≤ D := hm.trans hd
  have hh := Nat.mul_le_mul (show D+1 ≤ 2*D by omega) (show M+1 ≤ 2*M by omega)
  constructor
  · nlinarith [Nat.mul_le_mul h hm]
  · simpa [sq] using Nat.mul_le_mul_right M hd

/-- The long reduction pays the ordinary bound M, once per step. -/
theorem two_prices {D M h Q : ℕ} (hd : M ≤ D) (hm : 1 ≤ M)
    (hh : 1 ≤ h) (hq : M^2 ≤ Q) :
    2*D*Q*(h*M) + M*(4*h^2*M^2) +
    M*(2*M*(h*M) + M*(4*h^2*M^2)) ≤ 12*h^2*D*M*Q := by
  have h1 : h ≤ h^2 := by nlinarith
  have h2 : M ≤ Q := le_trans (by nlinarith : M ≤ M^2) hq
  calc
    _ ≤ 2*D*Q*(h^2*M) + Q*(4*h^2*D*M) +
        Q*(2*D*(h^2*M)) + Q*(4*h^2*D*M) := by
          rw [mul_add M (2*M*(h*M)), ← mul_assoc M M, ← sq M, ← add_assoc,
              sq M, ← mul_assoc (4*h^2)]
          gcongr
          simpa [sq] using hq
    _ = _ := by ring

theorem order_price (a P : ℕ) :
    max (3*a*P+2*P+P/2+P/2) (4*a*P+P+2*P+P/2) ≤ 4*(a+1)*P := by
  rw [Nat.mul_add, Nat.mul_one, add_mul]
  have h : 3*a*P ≤ 4*a*P := by gcongr; decide
  omega

/-- With the cost of one local factor, the error product and a
single common clearing power fit inside the next step. -/
theorem join_cost {h D M : ℕ} (hh : 1 ≤ h) (hm : 1 ≤ M) (hd : M ≤ D) :
    M*(2^40*h^4*D^2*M^2) + (100*D*M+1)*(h*M) + h^2*M^3 ≤
      2^180*h^6*D^2*M^3 := by
  have hD := hm.trans hd
  have hd2 := Nat.pow_le_pow_right hD (show 1 ≤ 2 by decide)
  rw [pow_one] at hd2
  have hdm : 1 ≤ D*M := Nat.mul_le_mul hD hm
  have hh2 := Nat.pow_le_pow_right hh (show 2 ≤ 6 by decide)
  have hh1 : h ≤ h^6 := by simpa using Nat.pow_le_pow_right hh (show 1 ≤ 6 by decide)
  have a : M*(2^40*h^4*D^2*M^2) ≤ 2^40*h^6*D^2*M^3 := by
    rw [show M*(2^40*h^4*D^2*M^2) = 2^40*h^4*D^2*M^3 by ring]
    gcongr <;> omega
  have b : (100*D*M+1)*(h*M) ≤ 101*h^6*D^2*M^3 := by
    calc
      _ ≤ (101*D*M)*(h*M) := Nat.mul_le_mul_right _ (by nlinarith)
      _ = 101*h*D*M^2 := by ring
      _ ≤ _ := by gcongr <;> omega
  have c : h^2*M^3 ≤ h^6*D^2*M^3 := by
    rw [show h^2*M^3 = h^2*1*M^3 by ring]
    gcongr
    exact one_le_pow₀ hD
  linarith only [a,b,c,show 0 ≤ h^6*D^2*M^3 from Nat.zero_le _]

/-- In the pinned comparison, binding the inverse ordinate by V² and
all costs by V makes a fifth power sufficient for the last test. -/
theorem functional {V R gap fee : ℝ} (hv : 1 ≤ V) (hr : V ≤ R)
    (hg : 1 ≤ 6*gap*V^4) (hf : fee ≤ V) : fee < 85*gap*(R^5) := by
  have hp : 0 < V := by linarith
  have hg0 : 0 < gap := pos_of_mul_pos_left
    (show 0 < gap*(6*V^4) by linarith) (by positivity)
  have h1 := mul_le_mul_of_nonneg_right hg hp.le
  calc
    _ ≤ V := hf
    _ < 85*gap*V^5 := by nlinarith only [hp, h1]
    _ ≤ _ := by gcongr

def bill (d m : ℕ) : ℕ → ℕ
  | 0 => 0
  | 1 => 3*d+40
  | a+2 =>
    let h := if a+2 = m then 16 + 6*d*3^m else 16
    180 + 6*h + 2*bill d m (a+1) + 3*(10 + d*3^(a+1))

def prices (d m b : ℕ) : Prop :=
  bill d m m + 16*d*3^m + 30 ≤ b ∧
  ((List.range (m-1)).all fun i => decide (10 + d*3^(i+1) ≤ bill d m (i+1))) = true

theorem budgets :
    bill 33 10 10 = 76071533 ∧ bill 59 11 11 = 407606749 ∧
    prices 33 10 108000000 ∧ prices 59 11 575000000 := by
  unfold prices
  decide +kernel

/-- Limitation of the published chain of numerical sufficient tests.
The reciprocal of the free channel fraction is at least A. The tests
force the positive exponent in the target height estimate to grow
at least as the sixth power of A. This says nothing about the true
height of a point or the cost of a different transport. -/
theorem transport_floor {A W G t gap fee B L : ℝ}
    (ha : 0 < A) (hg : A ≤ G)
    (ht : 0 ≤ t) (hu : t*A^2 ≤ 1) (he : 2*gap ≤ t^2)
    (hf : A ≤ fee) (h14 : fee < 85*gap*B) (hb : 0 < B)
    (hl : 2*W*L = G*B) :
    A^6 < 2720*W*(L/32) := by
  have ht2 : t^2*A^4 ≤ 1 := by
    simpa [mul_pow,← pow_mul] using pow_le_pow_left₀ (by positivity) hu 2
  have hem : 2*gap*A^4 ≤ 1 := (mul_le_mul_of_nonneg_right he (by positivity)).trans ht2
  have hb1 : 2*A^5 < 85*B := by
    have hf1 := mul_lt_mul_of_pos_right (lt_of_le_of_lt hf h14)
      (show 0 < 2*A^4 by positivity)
    linarith only [hf1, mul_le_mul_of_nonneg_right hem hb.le]
  have ha1 := mul_lt_mul_of_pos_left hb1 ha
  have ha2 := mul_le_mul_of_nonneg_right hg hb.le
  linarith only [ha1,ha2,hl]

theorem floor_exponent (a : ℕ) (ha : 20 ≤ 6*a) :
    2720 * 364 * (2:ℝ)^(6*a-20) < ((2:ℝ)^a)^6 ∧
    6*(a+256)+9 = 6*a-20+1565 := by
  constructor
  · rw [← pow_mul, mul_comm a]
    have he : (2:ℝ)^(6*a) = 2^(6*a-20)*2^20 := by
      rw [← pow_add,Nat.sub_add_cancel ha]
    rw [he]
    have h : 2720 * (364:ℝ) < 2^20 := by norm_num
    linarith only [mul_lt_mul_of_pos_right h (show (0:ℝ) < 2^(6*a-20) by positivity)]
  · omega

def test (b n k w i j l : ℕ) : Prop :=
  (k+10)*2000000000 + 16*k+10 < b*n ∧
  (k+10)*40000000000000000 + 10 < b*10^17 ∧
  4004*w*b*(n+300)+10=i ∧ 18*b*(n+300)+9=j ∧ 6*(b*(n+210)+256)+9=l

theorem indices :
    test 108000000 4926 256 286 646328434752000010 10159344000009 3328128001545 ∧
    test 575000000 881 243 364 989721933200000010 12223350000009 3763950001545 ∧
    6*(10500000*(2000003000+210)+256)+9=126000202230001545 ∧
    6*(1024*(10+210)+256)+9=1353225 ∧
    6*(10500000*(2286+210)+256)+9+47=157248001592 ∧
    6*(1950000*(12308+210)+256)+9+47=146460601592 := by
  unfold test
  decide

def smaller (b n k N : ℕ) : Prop :=
  let r := b*(n+210)+256
  (LowFactor b k n (5*r) (6*r) → Plane k →
    (∀ p : PrimitiveBox, p.D < (tower 4 N : ℤ)) ∧
    (BoundedWitness (tower 4 N) ↔ ExistsPerfect))

theorem ceilings :
    Cuboid.Flag.fullConclusion 108000000 4926 256 286
      646328434752000010 10159344000009 ∧
    Cuboid.Flag.fullConclusion 575000000 881 243 364
      989721933200000010 12223350000009 ∧
    smaller 108000000 4926 256 3328128001545 ∧
    smaller 575000000 881 243 3763950001545 := by
  unfold Cuboid.Flag.fullConclusion smaller
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩,?_,?_⟩
  all_goals
    exact Cuboid.Tangent.conditional (by decide) (by decide) (by decide)
      (by decide) (by decide)

#print axioms nested
#print axioms span_closed
#print axioms stop
#print axioms rectangle
#print axioms fresh
#print axioms rectangular_cost
#print axioms two_prices
#print axioms order_price
#print axioms budgets
#print axioms join_cost
#print axioms functional
#print axioms transport_floor
#print axioms floor_exponent
#print axioms indices
#print axioms ceilings
end Cuboid.Tail
