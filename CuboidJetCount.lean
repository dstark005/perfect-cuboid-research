import CuboidFlag
import CuboidCommonForm

/-!
Algebraic and numerical checks for research/cuboid_jet_count.md.
No axioms for the transfer, section, Bezout or jet geometry are introduced.
-/
namespace Cuboid.JetCount
open Cuboid.Explicit Cuboid.WittBound Cuboid.Tangent Cuboid.Flag
open Finset Matrix

/-- Take the first index where the codimension does not exceed the index.
This determines the two levels to use for each codimension. -/
theorem stationary (c : ℕ → ℕ) (N : ℕ) (h0 : 1 ≤ c 0)
    (hc : Monotone c) (hn : c N ≤ N) :
    ∃ j, j < N ∧ c j = j+1 ∧ c (j+1) = j+1 := by
  have first : ∃ k, c k ≤ k := ⟨N, hn⟩
  have ha := Nat.find_spec first
  have hb := Nat.find_min' first hn
  generalize h : Nat.find first = k at ha hb
  cases k with
  | zero => omega
  | succ j =>
    have ht := Nat.find_min first (show j < Nat.find first by omega)
    have hm : c j ≤ c (j+1) := hc (Nat.le_succ j)
    change c (j+1) ≤ j+1 at ha
    exact ⟨j, by omega, by omega, by omega⟩

/-- If A is the tangent differential and L the triangular increment
differential, Au=Lv with v zero in the greedy rows forces u=v=0.
The triangular condition is stated on vectors whose earlier entries vanish.
The greedy condition states the consequence of dependence of a skipped row. -/
theorem transverse {R U : Type*} [Zero R] [Zero U] (N : ℕ)
    (A : U → Fin N → R) (L : (Fin N → R) → Fin N → R) (I : Set (Fin N))
    (hinj : ∀ u, A u = 0 → u = 0)
    (hL : ∀ v i, (∀ j < i, v j = 0) → L v i = v i)
    (hscan : ∀ u i, i ∉ I → (∀ j < i, A u j = 0) → A u i = 0)
    (u : U) (v : Fin N → R) (he : A u = L v) (hv : ∀ i ∈ I, v i = 0) :
    u = 0 ∧ v = 0 := by
  have all (i : Fin N) : v i = 0 ∧ A u i = 0 := by
    induction i using WellFoundedLT.induction with
    | ind i ih =>
      have h : A u i = v i := by
        rw [he, hL v i (fun j hj => (ih j hj).1)]
      by_cases hi : i ∈ I
      · exact ⟨hv i hi, h.trans (hv i hi)⟩
      · have ht := hscan u i hi (fun j hj => (ih j hj).2)
        exact ⟨h.symm.trans ht,ht⟩
  exact ⟨hinj u (funext fun i => (all i).2), funext fun i => (all i).1⟩

/-- Sorting c entries below P and taking consecutive gaps puts the
coordinatewise quotients in the weighted simplex. -/
theorem simplex {ι : Type*} [Fintype ι] (a w : ι → ℕ) (P : ℕ)
    (h : ∑ i, a i ≤ P) : ∑ i, w i * (a i / w i) ≤ P := by
  refine (Finset.sum_le_sum ?_).trans h
  intro i _
  rw [Nat.mul_comm]
  exact Nat.div_mul_le_self _ _

/-- Cancel the inseparable substitution degree and jet volume in Bezout.
The assumptions are the upper bound and the local length lower bound. -/
theorem count_class {ι : Type*} [Fintype ι] (d P u c : ℕ) (l : ι → ℕ)
    (hp : 0 < P) (hbig : ∑ i, d * l i ≤ (u*P)^c)
    (hl : ∀ i, P^c ≤ c.factorial*(d*l i)) :
    Fintype.card ι ≤ c.factorial*u^c := by
  apply Nat.le_of_mul_le_mul_right _ (pow_pos hp c)
  calc
    _ = ∑ _i : ι, P^c := by simp
    _ ≤ ∑ i, c.factorial*(d*l i) := Finset.sum_le_sum fun i _ => hl i
    _ = c.factorial * ∑ i, d*l i := by rw [Finset.mul_sum]
    _ ≤ c.factorial*(u*P)^c := Nat.mul_le_mul_left _ hbig
    _ = _ := by rw [mul_pow,mul_assoc]

def total (u : ℕ) : ℕ → ℕ
  | 0 => 0
  | n+1 => (n+1)*u*(1+total u n)

/-- The ordered choices formula counts every codimension once. -/
theorem sum_bound (u n : ℕ) :
    ∑ j ∈ Finset.range n, n.descFactorial (j+1)*u^(j+1) = total u n := by
  induction n with
  | zero => simp [total]
  | succ n ih =>
    rw [Finset.sum_range_succ', total, ← ih]
    simp only [Nat.succ_descFactorial_succ, pow_succ, Nat.descFactorial_zero, pow_zero]
    rw [mul_add, mul_one, Finset.mul_sum, add_comm]
    congr 1
    · ring
    · apply Finset.sum_congr rfl
      intro j _
      ring

/-- A moving extension field and kernel at each prime suffice. -/
theorem reduction {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A : Matrix ι ι ℤ)
    (h : ∀ N : ℕ, ∃ p : ℕ, N < p ∧ ∃ (K : Type) (_ : Field K) (_ : CharP K p),
      ∃ v : ι → K, v ≠ 0 ∧ ((Int.castRingHom K).mapMatrix A).mulVec v = 0) :
    ∃ v : ι → ℤ, v ≠ 0 ∧ A.mulVec v = 0 := by
  apply Cuboid.CommonForm.common_minor
  intro N
  obtain ⟨p,hp,K,inst1,inst2,v,hv,hk⟩ := h N
  exact ⟨p,hp,Cuboid.CommonForm.minor_dvd A hv hk⟩

/-- If each finite set has a test vanishing outside r exceptions,
there is a single such test for the whole domain. For nonzero linear
forms in fixed dimension the zero-exception case is a spanning basis. -/
theorem discard {X T : Type*} (test : T → X → Prop)
    (h0 : ∀ S : Set X, (∀ A : Finset X, (↑A : Set X) ⊆ S →
      ∃ t, ∀ x ∈ A, test t x) → ∃ t, ∀ x ∈ S, test t x)
    (r : ℕ) (S : Set X)
    (h : ∀ A : Finset X, (↑A : Set X) ⊆ S → ∃ t, ∃ B : Finset X, B.card ≤ r ∧
      ∀ x ∈ A, x ∉ B → test t x) :
    ∃ t, ∃ B : Finset X, B.card ≤ r ∧ ∀ x ∈ S, x ∉ B → test t x := by
  classical
  induction r generalizing S with
  | zero =>
    have e : ∃ t, ∀ x ∈ S, test t x := by
      apply h0 S
      intro A hA
      obtain ⟨t,B,hB,ht⟩ := h A hA
      have he : B = ∅ := Finset.card_eq_zero.mp (Nat.eq_zero_of_le_zero hB)
      exact ⟨t,fun x hx => ht x hx (by simp [he])⟩
    obtain ⟨t,ht⟩ := e
    exact ⟨t,∅,by simp,fun x hx _ => ht x hx⟩
  | succ r ih =>
    by_cases ok : ∃ t, ∀ x ∈ S, test t x
    · obtain ⟨t,ht⟩ := ok
      exact ⟨t,∅,by simp,fun x hx _ => ht x hx⟩
    have bad := mt (h0 S) ok
    push Not at bad
    obtain ⟨A,hA,ha⟩ := bad
    by_contra hn
    have miss (x : X) : ∃ C : Finset X, (↑C : Set X) ⊆ S \ {x} ∧
        ∀ t, ∀ B : Finset X, B.card ≤ r → ∃ y ∈ C, y ∉ B ∧ ¬ test t y := by
      by_contra! hbad
      obtain ⟨t,B,hB,ht⟩ := ih (S \ {x}) (by
        intro C hC
        obtain ⟨t,B,hB,ht⟩ := hbad C hC
        exact ⟨t,B,hB,ht⟩)
      apply hn
      refine ⟨t,insert x B, (Finset.card_insert_le _ _).trans (by omega), ?_⟩
      intro y hy hmem
      simp only [Finset.mem_insert,not_or] at hmem
      exact ht y ⟨hy,hmem.1⟩ hmem.2
    choose C hC hfail using miss
    obtain ⟨t,B,hB,ht⟩ := h (A ∪ A.biUnion C) (by
      intro y hy
      rcases Finset.mem_union.mp hy with hy|hy
      · exact hA hy
      · obtain ⟨x,_,hx⟩ := Finset.mem_biUnion.mp hy
        exact (hC x hx).1)
    obtain ⟨x,hx,hxt⟩ := ha t
    have hxb : x ∈ B := by
      by_contra hab
      exact hxt (ht x (Finset.mem_union_left _ hx) hab)
    obtain ⟨y,hy,hyb,hyt⟩ := hfail x t (B.erase x) (by
      rw [Finset.card_erase_of_mem hxb]; omega)
    apply hyt (ht y (Finset.mem_union_right _ (Finset.mem_biUnion.mpr ⟨x,hx,hy⟩)) ?_)
    exact fun hb => hyb (Finset.mem_erase.mpr ⟨(hC x hy).2,hb⟩)

/-- Arbitrary sets of rows. A kernel on every finite subsystem in
unbounded characteristics yields ONE integral solution on all rows.
Eliminate a column by exact cross multiplication. -/
theorem lift_all {X ι : Type*} (s : Finset ι) (A : X → ι → ℤ)
    (h : ∀ (U : Finset X) (N : ℕ), ∃ p : ℕ, N < p ∧
      ∃ (K : Type) (_ : Field K) (_ : CharP K p) (v : ι → K),
        (∃ j ∈ s, v j ≠ 0) ∧ ∀ x ∈ U, ∑ j ∈ s, (A x j : K)*v j = 0) :
    ∃ v : ι → ℤ, (∃ j ∈ s, v j ≠ 0) ∧ ∀ x, ∑ j ∈ s, A x j*v j = 0 := by
  classical
  induction s using Finset.strongInductionOn generalizing A
  · rename_i s ih
    by_cases nz : ∃ x i, i ∈ s ∧ A x i ≠ 0
    · obtain ⟨y,i,hi,hyi⟩ := nz
      let r := s.erase i
      let B : X → ι → ℤ := fun x j => A y i*A x j - A x i*A y j
      have hr : r ⊂ s := Finset.erase_ssubset hi
      have sub : ∀ (U : Finset X) (N : ℕ), ∃ p : ℕ, N < p ∧
          ∃ (K : Type) (_ : Field K) (_ : CharP K p) (v : ι → K),
            (∃ j ∈ r, v j ≠ 0) ∧ ∀ x ∈ U, ∑ j ∈ r, (B x j : K)*v j = 0 := by
        intro U N
        obtain ⟨p,hp,K,instK,instp,v,hv,he⟩ := h (insert y U) (max N (A y i).natAbs)
        have ha : (A y i : K) ≠ 0 := by
          intro hz
          exact hyi (Int.eq_zero_of_dvd_of_natAbs_lt_natAbs
            ((CharP.intCast_eq_zero_iff K p (A y i)).mp hz)
            (by simpa using (lt_of_le_of_lt (le_max_right _ _) hp)))
        have he' (x : X) (hx : x ∈ insert y U) :
            (∑ j ∈ r, (A x j : K)*v j) + (A x i : K)*v i = 0 := by
          rw [← he x hx]
          exact Finset.sum_erase_add _ _ hi
        have hy := he' y (Finset.mem_insert_self _ _)
        refine ⟨p,lt_of_le_of_lt (le_max_left _ _) hp,K,instK,instp,v,?_,?_⟩
        · by_contra! hz
          have hs : (∑ j ∈ r, (A y j : K)*v j) = 0 :=
            Finset.sum_eq_zero fun j hj => by rw [hz j hj, mul_zero]
          rw [hs, zero_add] at hy
          have vi := (mul_eq_zero.mp hy).resolve_left ha
          obtain ⟨j,hj,hne⟩ := hv
          by_cases eq : j = i
          · exact hne (eq.symm ▸ vi)
          · exact hne (hz j (Finset.mem_erase.mpr ⟨eq,hj⟩))
        · intro x hx
          have hx' := he' x (Finset.mem_insert_of_mem hx)
          simp only [B,Int.cast_sub,Int.cast_mul,sub_mul,mul_assoc,
            Finset.sum_sub_distrib,← Finset.mul_sum]
          rw [eq_neg_of_add_eq_zero_left hx',eq_neg_of_add_eq_zero_left hy]
          ring
      obtain ⟨v,hv,he⟩ := ih r hr B sub
      let z : ι → ℤ := fun j => if j = i then -(∑ k ∈ r, A y k*v k) else A y i*v j
      refine ⟨z,?_,?_⟩
      · obtain ⟨j,hj,hn⟩ := hv
        obtain ⟨hj',hs⟩ := Finset.mem_erase.mp hj
        exact ⟨j,hs,by simpa [z,hj'] using mul_ne_zero hyi hn⟩
      · intro x
        rw [← Finset.sum_erase_add _ _ hi]
        have hu : ∑ j ∈ r, A x j*z j = A y i * ∑ j ∈ r, A x j*v j := by
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro j hj
          simp only [z,if_neg (Finset.mem_erase.mp hj).1]
          ring
        have hb := he x
        simp only [B,sub_mul,mul_assoc,Finset.sum_sub_distrib,← Finset.mul_sum] at hb
        rw [hu,show z i = -(∑ k ∈ r, A y k*v k) by simp [z],mul_neg,← sub_eq_add_neg]
        exact hb
    · push Not at nz
      obtain ⟨_,_,_,_,_,_,⟨j,hj,_⟩,_⟩ := h ∅ 0
      refine ⟨fun _ => 1,⟨j,hj,one_ne_zero⟩,fun x => ?_⟩
      exact Finset.sum_eq_zero fun i hi => by rw [nz x i hi,zero_mul]

def direct (s d w k e q z : ℕ) : Prop :=
    total (2^d) s < 2^k ∧
    total (2^d) (2*s-1) + 2^q < 2^e ∧
    2*total (2^d) (2*s) < (2^q)^2 ∧
    2^(4*s^2)<2^1024 ∧ 92*6*2^d<2^1024 ∧
    4*1024*310*w*1001+10 ≤ z ∧ 18*1024*310+9=5713929 ∧
    3*(s-1)+2*s ≤ 6*s ∧ 2*s ≤ 24

set_option maxRecDepth 16384
set_option exponentiation.threshold 6000
theorem simultaneous : direct 11 33 286 389 759 399 363514511370 ∧
    direct 12 59 364 737 1432 749 462654832650 := by
  unfold direct
  decide

def transfer (s d k b n w N M a B n' j : ℕ) : Prop :=
    a*3^(s-10) ≤ d ∧ total (2^d) 10 < 2^k ∧
    54+7*9+6*(s-10) ≤ 12*s ∧
    (3*d+40)*8^8+200*(8^8-1)/7+360*d*3^9+30 < b ∧
    16*(16+16*d*3^9) ≤ (3*d+40)*8^7 ∧
    (k+10)*2000000000+16*k+10 < b*n ∧
    (k+10)*40000000000000000+10 < b*10^17 ∧
    4*b*(n+300)*w*1001+10 ≤ N ∧ 18*b*(n+300)+9 ≤ M ∧
    4*B*(n'+300)*w*1001+10+j ≤ N ∧ 18*B*(n'+300)+9+j ≤ M ∧
    a*3^(s-1)+10 ≤ B ∧ 4000000000*j+4 < B*n'

theorem indices :
    transfer 11 99 1012 7000000000 300 286 4900000000000000000 76000000000000
      33 1950000 2000000 900 ∧
    transfer 12 531 5332 32000000000 340 364 30000000000000000000 370000000000000
      59 10500000 1800000 4500 := by
  unfold transfer
  decide

theorem bounds :
    fullConclusion 7000000000 300 1012 286 4900000000000000000 76000000000000 ∧
    fullConclusion 32000000000 340 5332 364 30000000000000000000 370000000000000 := by
  unfold fullConclusion
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩
  all_goals
    exact Cuboid.Tangent.conditional (by decide) (by decide) (by decide)
      (by decide) (by decide)

/-- The arbitrary-slice bound. Input h is the fiber length and v the
lattice volume count. The two degrees I,J need not arise from the same basis. -/
theorem exchange {h I J v P u c : ℕ} (hp : 0 < P)
    (ha : h*v*I ≤ (u*P)^c) (hb : P^c ≤ c.factorial*J*v) :
    h*I ≤ c.factorial*u^c*J := by
  apply Nat.le_of_mul_le_mul_right _ (pow_pos hp c)
  calc
    _ ≤ h*I*(c.factorial*J*v) := Nat.mul_le_mul_left _ hb
    _ = c.factorial*J*(h*v*I) := by ring
    _ ≤ c.factorial*J*(u*P)^c := Nat.mul_le_mul_left _ ha
    _ = _ := by rw [mul_pow]; ring

/-- Comparing products of slot weights rules out even one lost power. -/
theorem no_drop {p a b h C : ℕ} (hp : 1 < p) (hh : 1 ≤ h)
    (hs : C < p) (hc : h*p^a ≤ C*p^b) : a ≤ b := by
  by_contra! ha
  have ht := Nat.pow_le_pow_right hp.le ha
  rw [pow_succ'] at ht
  have hu := Nat.mul_le_mul_right (p^a) hh
  rw [one_mul] at hu
  exact (not_lt_of_ge (ht.trans (hu.trans hc))) (Nat.mul_lt_mul_of_pos_right hs
    (pow_pos (by omega) _))

/-- A first nonzero additive term has weight p^d. The map obtained
from that increment has length p^d on the complementary slice. -/
theorem no_early_term {p i d c u : ℕ} (hp : 1 < p) (hu : c.factorial*u^c < p)
    (hd : d < i) (h : p^i ≤ c.factorial*u^c*p^d) : False := by
  have h' : 1*p^i ≤ c.factorial*u^c*p^d := by simpa using h
  exact (not_lt_of_ge (no_drop hp le_rfl hu h')) hd

/-- After taking out the lower slots the residual is a p^i-th power.
If it replaces a free positive slot, its fiber is too thick for (2). -/
theorem no_positive_exchange {h p c i j u : ℕ} (hp : 1 < p) (hj : 1 ≤ j)
    (hu : c.factorial*u^c*i < p) (hl : p^i ≤ h)
    (hc : h*p^j ≤ c.factorial*u^c*(i*p^i)) : False := by
  have ht : p ≤ p^j := by simpa using Nat.pow_le_pow_right hp.le hj
  have he : p^i*p ≤ c.factorial*u^c*(i*p^i) :=
    (Nat.mul_le_mul hl ht).trans hc
  rw [Nat.mul_comm, ← mul_assoc (c.factorial*u^c)] at he
  exact (not_lt_of_ge he) (Nat.mul_lt_mul_of_pos_right hu (pow_pos (by omega) _))

theorem positive_energy (p i j : ℕ) :
    (i*p^i)*p^j+(j*p^j)*p^i=(i+j)*p^(i+j) := by rw [pow_add]; ring

/-- A restricted derivation killing f also kills f under all its
positive iterates, without any linearity assumption beyond D 0 = 0. -/
theorem iterates {A : Type*} [Zero A] (D : A → A) (f : A)
    (h0 : D 0 = 0) (hf : D f = 0) {p : ℕ} (hp : 0 < p) (j : ℕ) :
    D^[p^j] f = 0 := by
  have all (k : ℕ) : D^[k+1] f = 0 := by
    induction k with
    | zero => simpa
    | succ n ih => rw [Function.iterate_succ_apply',ih,h0]
  have ht := pow_pos hp j
  simpa [Nat.sub_add_cancel (show 1 ≤ p^j by omega)] using all (p^j-1)

theorem stronger_degree :
    total (2^33) 11 + 2^399 < 2^400 ∧ total (2^59) 12 + 2^749 < 2^750 ∧
    2*11 ≤ 3*(11-1) ∧ 2*12 ≤ 3*(12-1) := by decide

#print axioms exchange
#print axioms no_drop
#print axioms no_early_term
#print axioms no_positive_exchange
#print axioms positive_energy
#print axioms iterates
#print axioms stronger_degree
#print axioms stationary
#print axioms transverse
#print axioms simplex
#print axioms count_class
#print axioms sum_bound
#print axioms reduction
#print axioms discard
#print axioms lift_all
#print axioms simultaneous
#print axioms indices
#print axioms bounds
end Cuboid.JetCount
