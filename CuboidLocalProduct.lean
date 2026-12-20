import CuboidJetCount

/-!
Algebra for a local product of certificates and exact numerical checks.
The formal series calculations, geometric steps, arithmetic transfer and
height hypotheses in the accompanying research notes are external.
-/
namespace Cuboid.LocalProduct
open Cuboid.Explicit Cuboid.WittBound Cuboid.Tangent Cuboid.Flag
open Finset

section Moving
variable {R S : Type*} [CommRing R] [CommRing S] (D : R →+ R)
    (hd : ∀ a b, D (a*b) = D a*b+a*D b) (g : R)
include hd

theorem product_rule (n : ℕ) (a : R) :
    D (g^(n+1)*a) = g^n*((n+1 : ℕ) * (D g * a)) + g^(n+1)*D a := by
  have h (k : ℕ) : D (g^(k+1)) = g^k*((k+1 : ℕ) * D g) := by
    induction k with
    | zero => simp
    | succ j ih =>
      rw [pow_succ g (j+1), hd, ih, pow_succ]
      push_cast
      ring
  rw [hd, h]
  ring

/-- The lowest derivative that can detect a moving root, with the
coefficient factor retained even when it is not constant. -/
theorem order_formula (φ : R →+* S) (hg : φ g = 0) (j : ℕ) :
    (∀ a, φ (D^[j] (g^j * a)) = (j.factorial:S) * (φ (D g))^j * φ a) ∧
    (∀ m : ℕ, j < m → ∀ a, φ (D^[j] (g^m * a)) = 0) := by
  have plus (l : ℕ) (x y : R) : D^[l] (x+y) = D^[l] x + D^[l] y := by
    induction l with
    | zero => simp
    | succ l ih => simp only [Function.iterate_succ_apply', ih, map_add]
  induction j with
  | zero =>
    constructor
    · intro a
      simp
    · intro m hm a
      simp [hg,zero_pow (Nat.ne_of_gt hm)]
  | succ j ih =>
    constructor
    · intro a
      rw [Function.iterate_succ_apply, product_rule D hd, plus, map_add,
        ih.1, ih.2 _ (by omega), Nat.factorial_succ, pow_succ]
      simp only [map_mul, map_natCast, Nat.cast_mul]
      ring
    · intro m hm a
      cases m with
      | zero => omega
      | succ m =>
        rw [Function.iterate_succ_apply, product_rule D hd, plus, map_add,
          ih.2 m (by omega), ih.2 (m+1) (by omega), add_zero]

/-- A tangent root gives an invariant principal ideal. -/
theorem stable_error (q : R) (h : D g = g*q) (n : ℕ) (w : R) :
    g ∣ D^[n] (g*w) := by
  induction n with
  | zero => exact dvd_mul_right _ _
  | succ n ih =>
    obtain ⟨v,hv⟩ := ih
    rw [Function.iterate_succ_apply', hv, hd, h, mul_assoc]
    exact dvd_add (dvd_mul_right _ _) (dvd_mul_right _ _)
end Moving

/-- The normalization only needs an inverse where the raw coefficient
is nonzero. A single polynomial relation tests this in any extension. -/
theorem normalize_at {R S : Type*} [CommRing R] [Field S] (φ : R →+* S)
    (f q a c t : R) (hf : φ f = 0) (ha : φ a ≠ 0)
    (h : a*(q*a-c)=f*t) : φ q*φ a = φ c := by
  have h' := congrArg φ h
  simp only [map_mul, map_sub, hf, zero_mul] at h'
  exact sub_eq_zero.mp ((mul_eq_zero.mp h').resolve_left ha)

/-- A product with repeated entries handles repeated roots.
The first certificate is only needed for the final error. -/
theorem scalar_product {R : Type*} [CommRing R] (I : Ideal R)
    {ι : Type*} (A : List ι) (c w : ι → R) (σ B Q : R)
    (h : ∀ i ∈ A, c i - w i ∈ I) (hb : σ * B ∈ I)
    (hq : (A.map w).prod = B * Q) : σ * (A.map c).prod ∈ I := by
  have diff (T : List ι) (hh : ∀ i ∈ T, c i - w i ∈ I) :
      (T.map c).prod - (T.map w).prod ∈ I := by
    induction T with
    | nil => simp
    | cons a T ih =>
      have h1 := hh a (by simp)
      have h2 := ih (fun i hi => hh i (by simp [hi]))
      simp only [List.map_cons, List.prod_cons]
      rw [show c a * (T.map c).prod - w a * (T.map w).prod =
          (T.map c).prod * (c a - w a) +
          w a * ((T.map c).prod - (T.map w).prod) by ring]
      exact I.add_mem (I.mul_mem_left _ h1) (I.mul_mem_left _ h2)
  have he := I.mul_mem_left σ (diff A h)
  rw [mul_sub,hq,← mul_assoc] at he
  simpa using I.add_mem he (I.mul_mem_right Q hb)

/-- Multiply local divisibilities, retaining repetitions in the list. -/
theorem root_product {R ι : Type*} [CommRing R] (A : List ι) (w t : ι → R)
    (h : ∀ i ∈ A, t i ∣ w i) : (A.map t).prod ∣ (A.map w).prod := by
  induction A with
  | nil => simp
  | cons a A ih =>
    simp only [List.map_cons, List.prod_cons]
    exact mul_dvd_mul (h a (by simp)) (ih (fun i hi => h i (by simp [hi])))

/-- Weight cost for the two reductions before changing basis, in units
of the current slot. Q is large compared with any fixed polynomial in D. -/
theorem two_reductions {D h Q : ℕ} (hd : 1 ≤ D) (hh : 1 ≤ h) (hq : D^2 ≤ Q) :
    2*D*Q*(h*D) + D*(4*h^2*D^2) +
    D*(2*D*(h*D) + D*(4*h^2*D^2)) ≤ 12*h^2*D^2*Q := by
  have h1 : h ≤ h^2 := by nlinarith
  have h2 : D ≤ Q := le_trans (by nlinarith : D ≤ D^2) hq
  calc
    _ ≤ 2*D*Q*(h^2*D) + Q*(4*h^2*D^2) +
        Q*(2*D*(h^2*D)) + Q*(4*h^2*D^2) := by
          rw [mul_add D (2*D*(h*D)), ← mul_assoc D D, ← sq D]
          rw [← add_assoc]
          gcongr
    _ = _ := by ring

/-- Passing from the thickened inequalities to their leading terms. -/
theorem leading_bound (L B : ℝ) (c : ℕ)
    (h : ∀ n : ℕ, L ≤ B * (1 + c / (↑n + 1 : ℝ))^c) :
    L ≤ B := by
  have lim : Filter.Tendsto (fun n : ℕ => (n : ℝ) + 1)
      Filter.atTop Filter.atTop :=
    Filter.tendsto_atTop_mono (f := fun n : ℕ => (n:ℝ))
      (fun n => by dsimp; linarith) tendsto_natCast_atTop_atTop
  have hr := tendsto_const_nhds (x := B) |>.mul
    (((tendsto_const_nhds (x := (1:ℝ))).add
      (tendsto_const_nhds (x := (c:ℝ)) |>.div_atTop lim)).pow c)
  simpa using ge_of_tendsto hr (Filter.Eventually.of_forall h)

/-- If p-power difference roots at a tame orbit are regular, their
trace telescopes. Nonzero residue contradicts a nonzero orbit length. -/
theorem tame_trace {S : Type*} [Field S] (v : ℕ → S) (d : S) (e : ℕ)
    (he : (e:S) ≠ 0) (h : ∀ j < e, v (j+1) - v j = d)
    (h0 : v e = v 0) : d = 0 := by
  have step (n : ℕ) (hn : n ≤ e) : v n = v 0 + (n:S)*d := by
    induction n with
    | zero => simp
    | succ j ih =>
      rw [sub_eq_iff_eq_add.mp (h j hn), ih (by omega), Nat.cast_succ]
      ring
  have z := step e le_rfl
  rw [h0] at z
  exact (mul_eq_zero.mp (add_left_cancel (show v 0 + (e:S)*d = v 0 + 0
    by simpa using z.symm))).resolve_left he

/-- Accounting for ordered pairs in one inertia orbit. -/
theorem orbit_charge {l e n a : ℕ} (hl : 1 ≤ l) (h : e ≤ l*a) :
    n*e*(l-1) ≤ n*(l*(l-1))*a ∧ l ≤ 2*(l-1)+1 := by
  constructor
  · calc
      _ ≤ n*(l*a)*(l-1) := by gcongr
      _ = _ := by ring
  · omega

theorem branch_bounds {r C g R : ℕ} (hr : 1 ≤ r) (hc : r ≤ C)
    (h : R ≤ 4*C*(r-1)) (hu : 2*g+2*r = R+2) :
    g+r ≤ 1+2*C*(r-1) ∧ R+C+r ≤ 4*C^2 := by
  constructor
  · nlinarith
  · have he : 4*C*(r-1)+4*C = 4*C*r := by
      rw [← Nat.mul_succ, Nat.succ_eq_add_one, Nat.sub_add_cancel hr]
    nlinarith

def gaps11 : List ℕ := [1,1,2,4,7,14,28,56,112,224,448]
def gaps12 : List ℕ := (List.range 12).map (fun i => 2^(27+i))
def halfGaps (S : List ℕ) := S.map (fun g => (g+1)/2)
def estimate (u N : ℕ) (S : List ℕ) : ℕ :=
  ((List.range S.length).map (fun i =>
    let g := S[i]!
    let c := i+1
    let m := if N = 0 then 1 else N.choose c
    m*((u+g-1)/g)^c)).sum

def charges (s u R k l t : ℕ) (S : List ℕ) : Prop :=
  let A := halfGaps S
  S.length = s ∧ S.sum ≤ R ∧ A.sum*2 ≤ R ∧
  estimate u 0 S < 2^k ∧ estimate u 0 A < 2^l ∧
  estimate u (2*s) (A++A) < 2^t

set_option exponentiation.threshold 2048
set_option maxRecDepth 5000
set_option maxHeartbeats 1000000 in
theorem schedules :
    charges 11 6999950000 928 263 274 550 gaps11 ∧
    charges 12 447968000000000000 (2^39) 248 260 530 gaps12 ∧
    (2^274 + 2^275 + 2^274 : ℕ) ≤ 2^276 ∧
    (2^260 + 2^265 + 2^264 : ℕ) < 2^266 ∧
    2*2^550 < (2^275+2^274 : ℕ)^2 ∧
    2*2^530 < (2^265+2^264 : ℕ)^2 := by
  unfold charges
  decide +kernel

def allowed (s r t loss R : ℕ) : Prop :=
  (s+2)*(R+4*(s-1)+3+1) < loss ∧
  198*t*10^12 > 100*((7*loss+2)*10^12+7*r) ∧ loss < 2*r ∧
  92*6*r < 2^1024 ∧ 2^(4*s^2) < 2^1024

theorem contacts :
    allowed 11 1000000000 50000 13000 928 ∧
    allowed 12 (64*10^15) (32*10^12) (8*10^12) (2^39) := by
  unfold allowed
  decide

def logBudget (d m : ℕ) : ℕ :=
  (3*d+40)*5^(m-1)+256*((5^(m-1)-1)/4)+160*d*3^m+30

def plan (d s k b n w M M' a v j : ℕ) : Prop :=
  logBudget d (s-1) ≤ b ∧
  (k+10)*2000000000+16*k+10 < b*n ∧ (k+10)*40000000000000000+10 < b*10^17 ∧
  4*w*1001*b*(n+300)+10 < M ∧ 18*b*(n+300)+9 < M' ∧
  d*3^(s-1)+10 ≤ a ∧ 4000000000*j+4 < a*v ∧
  4*w*1001*a*(v+300)+10+j < M ∧ 18*a*(v+300)+9+j < M'

theorem parameters :
    plan 33 11 263 710000000 771 286 880000000000000000 14000000000000
      1950000 380000 180 ∧
    plan 59 12 248 4500000000 116 364 2800000000000000000 34000000000000
      10500000 175000 450 := by
  unfold plan logBudget
  decide

theorem proposals :
    fullConclusion 710000000 771 263 286 880000000000000000 14000000000000 ∧
    fullConclusion 4500000000 116 248 364 2800000000000000000 34000000000000 := by
  unfold fullConclusion
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩
  all_goals
    exact Cuboid.Tangent.conditional (by decide) (by decide) (by decide)
      (by decide) (by decide)

#print axioms product_rule
#print axioms order_formula
#print axioms stable_error
#print axioms normalize_at
#print axioms scalar_product
#print axioms root_product
#print axioms two_reductions
#print axioms leading_bound
#print axioms tame_trace
#print axioms orbit_charge
#print axioms branch_bounds
#print axioms schedules
#print axioms contacts
#print axioms parameters
#print axioms proposals
end Cuboid.LocalProduct
