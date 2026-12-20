import CuboidShiftDet
import Mathlib.Data.Finset.Powerset
import Mathlib.Data.Finset.Max

/-! A rectangular determinant for one moving square, applied successively
in two coordinates.  See research/cuboid_grid_cover.md for the geometric
and interpolation arguments and the exact scope of the formalization. -/
namespace Cuboid.GridCover
open Finset

abbrev I := Fin 16
abbrev Mat := Matrix I I ℤ

theorem dropTerm (M : Mat) (i j : I) (v : I → ℤ) (c : ℤ) (h : j ≠ i) :
    (M.updateCol i (v + c • (fun l => M l j))).det = (M.updateCol i v).det := by
  rw [Matrix.det_updateCol_add,Matrix.det_updateCol_smul,Matrix.det_updateCol_eq_zero h]
  ring

/-- In descending order remove one modulus from each column of
the first block of degree at least two. -/
theorem strip {a b z : I → ℤ} {r modulus zeta : ℤ}
    (cond : ∀ i, modulus ∣ a i*(r-z i)^2 + zeta*b i)
    (k : ℕ) (hk : k ≤ 7) (M : Mat)
    (ha : ∀ i j, ∀ h : j < k+2, M i ⟨j,by omega⟩ = a i*z i^j)
    (hb : ∀ i j, ∀ h : j < 7, M i ⟨9+j,by omega⟩ = b i*z i^j) :
    modulus^k ∣ M.det := by
  induction k generalizing M with
  | zero => simp
  | succ k ih =>
    let j : I := ⟨k+2,by omega⟩
    let u : I := ⟨k+1,by omega⟩
    let v : I := ⟨k,by omega⟩
    let q : I := ⟨9+k,by omega⟩
    have hu : u ≠ j := by simp [u,j]
    have hv : v ≠ j := by simp [v,j]
    have hq : q ≠ j := by simp [q,j]; omega
    let col := fun t i => M i t
    let w := col j + (-2*r) • col u + r^2 • col v + zeta • col q
    have hw (i : I) : modulus ∣ w i := by
      have h : w i = z i^k*(a i*(r-z i)^2 + zeta*b i) := by
        simp only [w,col,j,u,v,q,Pi.add_apply,Pi.smul_apply,smul_eq_mul]
        rw [ha i (k+2) (by omega),ha i (k+1) (by omega),ha i k (by omega),
            hb i k (by omega)]
        ring
      rw [h]
      exact dvd_mul_of_dvd_right (cond i) _
    choose w' hw' using hw
    have ed : (M.updateCol j w).det = M.det := by
      unfold w col
      rw [dropTerm _ _ _ _ _ hq,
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
      rw [Matrix.updateCol_ne (show (⟨9+t,by omega⟩:I) ≠ j by simp [j]; omega)]
      exact hb i t ht

theorem divisible {a b z : I → ℤ} {r s d e : ℤ} (M : Mat)
    (ha : ∀ i j, ∀ h : j < 9, M i ⟨j,by omega⟩ = a i*z i^j)
    (hb : ∀ i j, ∀ h : j < 7, M i ⟨9+j,by omega⟩ = b i*z i^j)
    (plus : ∀ i, d ∣ a i*(r-z i)^2 + s*b i)
    (minus : ∀ i, e ∣ a i*(r-z i)^2 - s*b i)
    (cop : IsCoprime d e) : d^7*e^7 ∣ M.det := by
  apply cop.pow.mul_dvd
  · exact strip (zeta:=s) (r:=r) (by simpa using plus) 7 (by decide) M ha hb
  · exact strip (zeta:= -s) (r:=r) (by simpa [sub_eq_add_neg] using minus)
      7 (by decide) M ha hb

theorem total_degree : ∑ i : I, i.val % 9 = 57 := by
  rw [Fin.sum_univ_eq_sum_range (fun i => i%9) 16]
  decide

theorem last_seven : ∑ i : I, i.val / 9 = 7 := by
  rw [Fin.sum_univ_eq_sum_range (fun i => i/9) 16]
  decide

theorem det_size (M : Mat) {A R C : ℤ}
    (h : ∀ i j, |M i j| ≤ A*R^(j.val%9)*C^(j.val/9)) :
    |M.det| ≤ (Nat.factorial 16:ℤ)*A^16*R^57*C^7 := by
  rw [Matrix.det_apply]
  apply (abs_sum_le_sum_abs _ _).trans
  calc
    _ ≤ ∑ _σ : Equiv.Perm I, A^16*R^57*C^7 := by
      apply sum_le_sum
      intro σ _
      rw [Units.smul_def,smul_eq_mul,abs_mul,
        show |(↑(Equiv.Perm.sign σ):ℤ)|=1 by
          rcases Int.units_eq_one_or (Equiv.Perm.sign σ) with e|e <;> simp [e],
        one_mul,Finset.abs_prod]
      calc
        _ ≤ ∏ i : I, A*R^(i.val%9)*C^(i.val/9) := prod_le_prod (fun _ _ => abs_nonneg _)
          (fun i _ => h (σ i) i)
        _ = _ := by
          rw [prod_mul_distrib,prod_mul_distrib,prod_const,prod_pow_eq_pow_sum,
            prod_pow_eq_pow_sum,total_degree,last_seven]
          simp [I]
    _ = _ := by simp [Fintype.card_perm,I]; ring

/-- Log height parameters U = log₂ H, v = log₂ R, w = U / ln ln H. -/
theorem window {U j t v : ℝ} (ht : j-t < 189*U/437)
    (hl : 4*t ≤ j) (hs : 248*U/437+v ≤ j) :
    437*v ≤ 4*U ∧ 59*U/437+v < t := by
  constructor <;> linarith

theorem det_gap {U v w : ℝ} (hw : 2 ≤ w) (hv : 437*v ≤ 4*U) :
    45+16*(1+201*U/874-2*v+11*w)+57*(v-4*w)+7*(2*v)
        < 14*(118*U/437+2*v) := by linarith

theorem factorial_bound :
    Nat.factorial 16 < 2^45 ∧ Nat.factorial 15 < 2^41 := by norm_num [Nat.factorial]

theorem final_gap {U v w : ℝ} (hw : 2 ≤ w) (hu : 1000*w ≤ U) (hv : 0 ≤ v) :
    2+201*U/874+22*w < 118*U/437+2*v := by linarith

theorem minor_bounds {U v w : ℝ} (hw : 2 ≤ w) (hu : 1000*w ≤ U)
    (hv : 437*v ≤ 4*U) :
    41+15*(1+201*U/874+11*w+8*v) ≤ 5*U ∧
    45+16*(5*U) ≤ 81*U := by constructor <;> linarith

/-- A drop in degree is allowed in either coordinate. -/
theorem terminal {a b d e : ℤ}
    (hd : d ∣ a+b) (he : e ∣ a-b)
    (ha : |a|+|b| < d) (hb : |a|+|b| < e) :
    a=0 ∧ b=0 := by
  have e₁ : a+b=0 := by
    by_contra h
    have hdiv : d ∣ |a+b| := by
      rcases le_total 0 (a+b) with hl|hl
      · rwa [abs_of_nonneg hl]
      · rwa [abs_of_nonpos hl, dvd_neg]
    have h' := Int.le_of_dvd (abs_pos.mpr h) hdiv
    linarith [abs_add_le a b]
  have e₂ : a-b=0 := by
    by_contra h
    have hdiv : e ∣ |a-b| := by
      rcases le_total 0 (a-b) with hl|hl
      · rwa [abs_of_nonneg hl]
      · rwa [abs_of_nonpos hl, dvd_neg]
    have h' := Int.le_of_dvd (abs_pos.mpr h) hdiv
    linarith [abs_sub a b]
  omega

/-- The exponent from taking groups of k arguments at a time.
n is a multiple of all the possible degrees in the application. -/
theorem group_bound {k n ell : ℝ} (hk : 1 ≤ k) (hk' : k ≤ 8)
    (he : 1000 ≤ ell) (hn : 840*ell ≤ n) :
    k*(n-1)/(n-k) ≤ k+1/ell := by
  have hp : 0 < n-k := by linarith
  rw [div_le_iff₀ hp,add_mul,div_mul_eq_mul_div,one_mul,← sub_le_iff_le_add']
  rw [le_div_iff₀ (by linarith : 0 < ell)]
  have h : k*(n-1)-k*(n-k) ≤ 56 := by nlinarith
  linarith [mul_le_mul_of_nonneg_right h (show 0 ≤ ell by linarith)]

theorem diameter_loss {k U w l : ℝ} (hk : k ≤ 8)
    (hw : 0 ≤ w) (hu : 0 < U) (hl : l+w ≤ U) :
    (k+w/U)*(l+w) ≤ k*l+10*w := by
  have h := mul_le_mul_of_nonneg_left hl (show 0 ≤ w/U by positivity)
  rw [div_mul_cancel₀ _ hu.ne'] at h
  nlinarith [mul_le_mul_of_nonneg_right hk hw]

/-- At most E columns have more than E entries, even if every one
of those columns is filled. -/
theorem grid_bound {ι : Type*} (C T : Finset ι) (f : ι → ℕ) {s E : ℕ}
    (hc : C.card ≤ s) (ht : T.card ≤ E) (hs : T ⊆ C)
    (small : ∀ i ∈ C, i ∉ T → f i ≤ E)
    (all : ∀ i ∈ C, f i ≤ s) :
    ∑ i ∈ C, f i ≤ 2*s*E := by
  classical
  rw [← sum_sdiff hs]
  have h₁ : ∑ i ∈ C \ T, f i ≤ s*E := by
    calc
      _ ≤ ∑ _i ∈ C \ T, E := by
        apply sum_le_sum
        intro i hi
        exact small i (mem_sdiff.mp hi).1 (mem_sdiff.mp hi).2
      _ ≤ s*E := by
        rw [sum_const,smul_eq_mul]
        exact Nat.mul_le_mul_right _ (le_trans (card_le_card sdiff_subset) hc)
  have h₂ : ∑ i ∈ T, f i ≤ E*s := by
    calc
      _ ≤ ∑ _i ∈ T, s := sum_le_sum fun i hi => all i (hs hi)
      _ ≤ E*s := by rw [sum_const,smul_eq_mul]; exact Nat.mul_le_mul_right _ ht
  nlinarith

theorem record_bound {v z p L : ℝ} (hv : 1 ≤ v)
    (labels : z ≤ 248*L/437 + 330*v) (packing : p ≤ 259*v) :
    z+2*p+2 ≤ 248*L/437+850*v := by linarith

theorem ceiling_rate {L e : ℝ} (hL : 0 < L) (he : 10^10 ≤ e) :
    248*L/437+850*L/e < (567506/1000000:ℝ)*L := by
  rw [← lt_sub_iff_add_lt', div_lt_iff₀ (by linarith : 0 < e)]
  nlinarith [mul_le_mul_of_nonneg_left he hL.le]


section Mass
variable {ι : Type*} [DecidableEq ι]

/-- Ordered total of a nonnegative symmetric weight. -/
def mass (w : ι → ι → ℕ) (s : Finset ι) : ℕ :=
  ∑ i ∈ s, ∑ j ∈ s, w i j

theorem split_mass (w : ι → ι → ℕ) (symm : ∀ i j, w i j = w j i)
    (s t : Finset ι) (hd : Disjoint s t) :
    mass w (s ∪ t) = mass w s + mass w t + 2 * ∑ i ∈ t, ∑ j ∈ s, w i j := by
  have cross : ∑ i ∈ s, ∑ j ∈ t, w i j = ∑ i ∈ t, ∑ j ∈ s, w i j := by
    rw [sum_comm]
    exact sum_congr rfl fun i _ => sum_congr rfl fun j _ => symm _ _
  unfold mass
  simp only [sum_union hd, sum_add_distrib]
  rw [cross]
  omega

/-- For each prime separately, a minimizing (k+1)-set gives a k-set
that costs at least the same valuation against every remaining argument. -/
theorem choose_group {w : ι → ι → ℕ} (symm : ∀ i j, w i j = w j i)
    (diag : ∀ i, w i i = 0) (s : Finset ι) (k e : ℕ)
    (hs : k+1 ≤ s.card)
    (local_bound : ∀ t ⊆ s, t.card = k+1 → ∃ i ∈ t, e ≤ ∑ j ∈ t, w i j) :
    ∃ a ⊆ s, a.card=k ∧ ∀ i ∈ s \ a, e ≤ ∑ j ∈ a, w i j := by
  obtain ⟨u,hu,hmin⟩ := exists_min_image (s.powersetCard (k+1)) (mass w)
    (powersetCard_nonempty.mpr hs)
  obtain ⟨hus,huc⟩ := mem_powersetCard.mp hu
  obtain ⟨z,hz,hcost⟩ := local_bound u hus huc
  let a := u.erase z
  have ha : a ⊆ s := (erase_subset z u).trans hus
  have hc : a.card = k := by simp [a,card_erase_of_mem hz,huc]
  have hza : z ∉ a := notMem_erase _ _
  have eqz : a ∪ {z} = u := by simp [a,insert_erase hz]
  have hbase : e ≤ ∑ j ∈ a, w z j := by
    rw [← eqz, sum_union (by simpa using hza), sum_singleton,diag,add_zero] at hcost
    exact hcost
  refine ⟨a,ha,hc,?_⟩
  intro i hi
  obtain ⟨his,hia⟩ := mem_sdiff.mp hi
  have hi' : a ∪ {i} ∈ s.powersetCard (k+1) := by
    apply mem_powersetCard.mpr
    exact ⟨union_subset ha (singleton_subset_iff.mpr his),
      by rw [card_union_of_disjoint (by simpa using hia),hc,card_singleton]⟩
  have hle := hmin _ hi'
  rw [← eqz,split_mass w symm _ _ (by simpa using hza),
    split_mass w symm _ _ (by simpa using hia)] at hle
  have singleton_zero (j : ι) : mass w {j} = 0 := by simp [mass,diag]
  simp only [singleton_zero,sum_singleton] at hle
  omega

theorem group_mass {w : ι → ι → ℕ} (symm : ∀ i j, w i j = w j i)
    (diag : ∀ i, w i i = 0) (k e : ℕ) (hk : 0 < k) (m : ℕ)
    (s : Finset ι) (hc : s.card = (m+1)*k)
    (local_bound : ∀ t ⊆ s, t.card = k+1 → ∃ i ∈ t, e ≤ ∑ j ∈ t, w i j) :
    (m+1)*m*k*e ≤ mass w s := by
  induction m generalizing s with
  | zero => simp
  | succ m ih =>
    have hsize : k+1 ≤ s.card := by rw [hc]; nlinarith
    obtain ⟨a,ha,hac,hcost⟩ := choose_group symm diag s k e hsize local_bound
    have hs : (s \ a).card = (m+1)*k := by
      rw [card_sdiff_of_subset ha,hc,hac,add_mul,one_mul,Nat.add_sub_cancel]
    have hrec := ih (s \ a) hs (fun t ht => local_bound t (ht.trans sdiff_subset))
    have hcross : (m+1)*k*e ≤ ∑ i ∈ s \ a, ∑ j ∈ a, w i j := by
      have hh := sum_le_sum hcost
      simpa [sum_const,smul_eq_mul,hs] using hh
    have hsplit := split_mass w symm a (s \ a) disjoint_sdiff
    rw [union_sdiff_of_subset ha] at hsplit
    nlinarith [Nat.zero_le (mass w a)]
end Mass
#print axioms choose_group
#print axioms group_mass

#print axioms strip
#print axioms divisible
#print axioms det_size
#print axioms window
#print axioms det_gap
#print axioms final_gap
#print axioms minor_bounds
#print axioms terminal
#print axioms group_bound
#print axioms diameter_loss
#print axioms grid_bound
#print axioms record_bound
#print axioms ceiling_rate
end Cuboid.GridCover
