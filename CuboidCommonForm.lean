import CuboidWittCover
import Mathlib.LinearAlgebra.Matrix.ToLinearEquiv
import Mathlib.Data.ZMod.Basic

/-! Auxiliary implications in the proposed common form argument.
No existence of a Witt polynomial or lattice minima is asserted here. -/
namespace Cuboid.CommonForm
open Finset Matrix

/-- Each paired minimum is at least one. The product upper bound
therefore controls any particular pair, even at intermediate ranks. -/
theorem paired_minimum {ι : Type*} [Fintype ι] (f : ι → ℝ)
    (h : ∀ i, 1 ≤ f i) {B : ℝ} (hp : ∏ i, f i ≤ B) (i : ι) :
    f i ≤ B := by
  classical
  have he : ∏ j ∈ ({i} : Finset ι), f j ≤ ∏ j, f j :=
    prod_le_prod_of_subset_of_one_le (subset_univ _) (fun j _ => le_trans zero_le_one (h j))
      (fun j _ _ => h j)
  simpa using he.trans hp

theorem dual_cut {a b U V R : ℝ} (hb : 0≤b) (hu : 0<U)
    (ha : U<a) (hc : a*b≤R) (hd : R≤U*V) : b≤V := by
  exact le_of_mul_le_mul_left ((mul_le_mul_of_nonneg_right ha.le hb).trans
    (hc.trans hd)) hu

theorem minor_dvd {ι K : Type*} [Fintype ι] [DecidableEq ι]
    [Field K] {p : ℕ} [CharP K p] (M : Matrix ι ι ℤ)
    {v : ι → K} (hn : v≠0) (hk : ((Int.castRingHom K).mapMatrix M).mulVec v=0) :
    (p:ℤ) ∣ M.det := by
  have h : ((Int.castRingHom K).mapMatrix M).det=0 :=
    Matrix.exists_mulVec_eq_zero_iff.mp ⟨v,hn,hk⟩
  rw [← RingHom.map_det] at h
  exact (CharP.intCast_eq_zero_iff K p M.det).mp h

theorem common_minor {ι : Type*} [Fintype ι] [DecidableEq ι]
    (M : Matrix ι ι ℤ) (h : ∀ B : ℕ, ∃ p : ℕ, B<p ∧ (p:ℤ) ∣ M.det) :
    ∃ v : ι → ℤ, v ≠ 0 ∧ M.mulVec v=0 := by
  apply Matrix.exists_mulVec_eq_zero_iff.mpr
  obtain ⟨p,hp,hdiv⟩ := h M.det.natAbs
  exact Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hdiv (by simpa using hp)

theorem weights {s P w k : ℕ} (hw : w≤3*s*P) (hk : k≤3*s) :
    w+k*P≤6*s*P := by
  nlinarith [Nat.mul_le_mul_right P hk]

theorem order_budget {s e d n L : ℕ} (hd : e<d)
    (h : n*((3*s+1)*d)≤L) : n*((3*s+1)*(e+1))≤L :=
  (Nat.mul_le_mul_left n (Nat.mul_le_mul_left (3*s+1) hd)).trans h

/-- An elimination determinant containing a degree d branch to
order 37 must have degree at least 37d. -/
theorem forbids {d B : ℕ} (h : 2^48<d) (hc : B<37*(2^48+1)) (hm : 37*d≤B) :
    False := by omega

/-- For a coefficient vector vanishing at m, pairing it with a lattice
row gives an exact multiple of the row modulus. -/
theorem exact_row {ι : Type*} [Fintype ι] {m w v c : ι → ℤ} {u t : ℤ}
    (hrow : ∀ i, v i = u*m i+t*w i)
    (hc : ∑ i, c i*m i = 0)
    (hs : |∑ i, c i*v i| < |t|) :
    ∑ i, c i*v i = 0 := by
  have hv : ∑ i, c i*v i = t*(∑ i, c i*w i) := by
    calc
      ∑ i, c i*v i = ∑ i, (u*(c i*m i)+t*(c i*w i)) := by
        apply sum_congr rfl
        intro i _
        rw [hrow]
        ring
      _ = _ := by rw [sum_add_distrib, ← mul_sum, ← mul_sum, hc, mul_zero, zero_add]
  have hd : t ∣ ∑ i, c i*v i := ⟨_, hv⟩
  rw [← Int.natCast_natAbs, ← Int.natCast_natAbs] at hs
  exact Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hd (by exact_mod_cast hs)

/-- Optional wider translation budget at s = 12 and t = 10^12. -/
theorem wide_weights {P w k : ℕ} (hw : w ≤ 36*P) (hk : k ≤ 70000000000)
    (hp : 0 < P) :
    14 * (w + k*P + P) < 10^12 * P := by
  have := Nat.mul_le_mul_right P hk
  omega

theorem wide_forbids {d B : ℕ} (h : 2^48 < d)
    (hc : B < 70000000001*(2^48+1)) (hm : 70000000001*d ≤ B) :
    False := by omega

#print axioms paired_minimum
#print axioms dual_cut
#print axioms minor_dvd
#print axioms common_minor
#print axioms weights
#print axioms order_budget
#print axioms forbids
#print axioms exact_row
#print axioms wide_weights
#print axioms wide_forbids
end Cuboid.CommonForm
