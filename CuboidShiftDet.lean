import CuboidMomentCover
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic

/-! The 26-column determinant and the arithmetic thresholds used
in the stronger unrestricted bound of research/cuboid_moment_cover.md. -/
namespace Cuboid.ShiftDet
open Finset

abbrev I := Fin 26
abbrev Mat := Matrix I I ℤ

theorem dropTerm (M : Mat) (i j : I) (v : I → ℤ) (c : ℤ) (h : j ≠ i) :
    (M.updateCol i (v + c • (fun l => M l j))).det = (M.updateCol i v).det := by
  rw [Matrix.det_updateCol_add,Matrix.det_updateCol_smul,Matrix.det_updateCol_eq_zero h]
  ring

/-- In descending order remove one modulus from each column of
the first block of degree at least two. -/
theorem strip {a b z : I → ℤ} {r s modulus sign : ℤ}
    (cond : ∀ i, modulus ∣ a i*(r-z i)^2 + sign*(b i*(s-z i)^2))
    (k : ℕ) (hk : k ≤ 11) (M : Mat)
    (ha : ∀ i j, ∀ h : j < k+2, M i ⟨j,by omega⟩ = a i*z i^j)
    (hb : ∀ i j, ∀ h : j < 13, M i ⟨13+j,by omega⟩ = b i*z i^j) :
    modulus^k ∣ M.det := by
  induction k generalizing M with
  | zero => simp
  | succ k ih =>
    let j : I := ⟨k+2,by omega⟩
    let u : I := ⟨k+1,by omega⟩
    let v : I := ⟨k,by omega⟩
    let l : I := ⟨13+(k+2),by omega⟩
    let p : I := ⟨13+(k+1),by omega⟩
    let q : I := ⟨13+k,by omega⟩
    have hu : u ≠ j := by simp [u,j]
    have hv : v ≠ j := by simp [v,j]
    have hl : l ≠ j := by simp [l,j]
    have hp : p ≠ j := by simp [p,j]; omega
    have hq : q ≠ j := by simp [q,j]; omega
    let col := fun t i => M i t
    let w := col j + (-2*r) • col u + r^2 • col v + sign • col l +
        (-2*sign*s) • col p + (sign*s^2) • col q
    have hw (i : I) : modulus ∣ w i := by
      have h : w i = z i^k*(a i*(r-z i)^2 + sign*(b i*(s-z i)^2)) := by
        simp only [w,col,j,u,v,l,p,q,Pi.add_apply,Pi.smul_apply,smul_eq_mul]
        rw [ha i (k+2) (by omega),ha i (k+1) (by omega),ha i k (by omega),
            hb i (k+2) (by omega),hb i (k+1) (by omega),hb i k (by omega)]
        ring
      rw [h]
      exact dvd_mul_of_dvd_right (cond i) _
    choose w' hw' using hw
    have ed : (M.updateCol j w).det = M.det := by
      unfold w col
      rw [dropTerm _ _ _ _ _ hq,dropTerm _ _ _ _ _ hp,dropTerm _ _ _ _ _ hl,
          dropTerm _ _ _ _ _ hv,dropTerm _ _ _ _ _ hu,Matrix.updateCol_eq_self]
    have eq : w = modulus • w' := funext hw'
    rw [eq,Matrix.det_updateCol_smul] at ed
    rw [← ed,pow_succ']
    apply mul_dvd_mul_left
    apply ih (by omega)
    · intro i t ht
      rw [Matrix.updateCol_ne (show (⟨t,by omega⟩:I) ≠ j by simp [j]; omega)]
      exact ha i t (by omega)
    · intro i t ht
      rw [Matrix.updateCol_ne (show (⟨13+t,by omega⟩:I) ≠ j by simp [j]; omega)]
      exact hb i t ht

theorem divisible {a b z : I → ℤ} {r s d e : ℤ} (M : Mat)
    (ha : ∀ i j, ∀ h : j < 13, M i ⟨j,by omega⟩ = a i*z i^j)
    (hb : ∀ i j, ∀ h : j < 13, M i ⟨13+j,by omega⟩ = b i*z i^j)
    (plus : ∀ i, d ∣ a i*(r-z i)^2 + b i*(s-z i)^2)
    (minus : ∀ i, e ∣ a i*(r-z i)^2 - b i*(s-z i)^2)
    (cop : IsCoprime d e) : d^11*e^11 ∣ M.det := by
  apply cop.pow.mul_dvd
  · exact strip (sign:=1) (r:=r) (s:=s) (by simpa using plus) 11 (by decide) M ha hb
  · exact strip (sign:= -1) (r:=r) (s:=s) (by simpa [sub_eq_add_neg] using minus)
      11 (by decide) M ha hb

theorem total_degree : ∑ i : I, i.val % 13 = 156 := by
  rw [Fin.sum_univ_eq_sum_range (fun i => i%13) 26]
  decide

theorem det_size (M : Mat) {A R : ℤ}
    (h : ∀ i j, |M i j| ≤ A*R^(j.val%13)) :
    |M.det| ≤ (Nat.factorial 26:ℤ)*A^26*R^156 := by
  rw [Matrix.det_apply]
  apply (abs_sum_le_sum_abs _ _).trans
  calc
    _ ≤ ∑ _σ : Equiv.Perm I, A^26*R^156 := by
      apply sum_le_sum
      intro σ _
      rw [Units.smul_def,smul_eq_mul,abs_mul,
        show |(↑(Equiv.Perm.sign σ):ℤ)|=1 by
          rcases Int.units_eq_one_or (Equiv.Perm.sign σ) with e|e <;> simp [e],
        one_mul,Finset.abs_prod]
      calc
        _ ≤ ∏ i : I, A*R^(i.val%13) := prod_le_prod (fun _ _ => abs_nonneg _)
          (fun i _ => h (σ i) i)
        _ = _ := by
          rw [prod_mul_distrib,prod_const,prod_pow_eq_pow_sum,total_degree]
          simp [I]
    _ = _ := by simp [Fintype.card_perm,I]; ring

/-- Logarithms to base two. U=log₂ H and v=log₂ R. -/
theorem det_gap {U v : ℝ} (hu : 4096 ≤ U) (hv : 216*v ≤ U) :
    89 + 26*(1+2*U/9-2*v)+156*v < 22*(5*U/18+2*v) := by linarith

theorem constant_check : Nat.factorial 26 < 2^89 ∧
    Nat.factorial 25 < 2^84 ∧ Nat.factorial 24 < 2^80 := by norm_num [Nat.factorial]

theorem minor_size {U v : ℝ} (hu : 4096 ≤ U) (hv : 216*v ≤ U) :
    84 + 25*(1+2*U/9+10*v) ≤ 7*U ∧ 80+24*(7*U) ≤ 169*U := by
  constructor <;> linarith

theorem leading_gap {U v : ℝ} (hu : 4096 ≤ U) (hv : 216*v ≤ U) :
    6 + 2*U/9-2*v < 5*U/18+2*v-15*v := by linarith

theorem content_gap {l r t : ℝ} (hr : 0 ≤ r)
    (val : 14*(∑ i ∈ Finset.range 15, (i:ℝ))*t ≤ (210*209/2)*r)
    (le : l ≤ t) : l ≤ 15*r := by
  have h : (∑ i ∈ Finset.range 15, (i:ℝ)) = 105 := by
    norm_num [Finset.sum_range_succ]
  rw [h] at val
  linarith

theorem scale_window {U d j v : ℝ} (ht : j-d < 31*U/72)
    (least : 4*d ≤ j) (low : 41*U/72+v ≤ j) :
    v ≤ U/216 ∧ 5*U/36+v < d := by constructor <;> linarith

theorem record_bound {k v R z p L : ℝ} (hr : 1 ≤ R)
    (u : k ≤ 16*R) (w : k*v ≤ 16*R)
    (labels : z ≤ 41*L/72 + (80+236)*R) (packing : p ≤ 3+4*k*(3+v)) :
    z+2*p+2 ≤ 41*L/72+836*R := by linarith

theorem tower_rate {L e : ℝ} (hL : 0 ≤ L) (he : 10^10 ≤ e) :
    41*L/72+836*L/e < (569445/1000000:ℝ)*L ∨ L=0 := by
  rcases eq_or_lt_of_le hL with h|h
  · exact Or.inr h.symm
  left
  rw [← lt_sub_iff_add_lt', div_lt_iff₀ (by linarith : 0 < e)]
  nlinarith [mul_le_mul_of_nonneg_left he h.le]

#print axioms strip
#print axioms divisible
#print axioms det_size
#print axioms det_gap
#print axioms content_gap
#print axioms leading_gap
#print axioms scale_window
#print axioms record_bound
#print axioms tower_rate
end Cuboid.ShiftDet
