import CuboidExplicitCutoff
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Int.ModEq

/-! Degree-sensitive height arithmetic and the local auxiliary polynomial
test in research/cuboid_curve_cover.md. No geometric or LLL axiom is added. -/
namespace Cuboid.CurveCover
open Cuboid.Explicit Finset

def budget (l e : ℕ) := planeHeight (16*e) (coefficientBudget l)
def other (l : ℕ) := 2*projectionRows l*(coefficientBudget l+6*projectionRows l+10)
def stage (l e : ℕ) := max (2*(32*l^2))
  (3*max (coefficientBudget l) (max (budget l e) (other l)))

theorem linear_power {e l c n : ℕ} (h : e ≤ l) (hn : 1 ≤ n) :
    l*(c*e)^n ≤ e*(c*l)^n := by
  obtain ⟨t,rfl⟩ := Nat.exists_eq_add_of_le hn
  rw [add_comm 1, pow_succ, pow_succ]
  calc
    _ = (c*e)^t * (c*l*e) := by ring
    _ ≤ (c*l)^t * (c*l*e) := Nat.mul_le_mul_right _ (Nat.pow_le_pow_left
      (Nat.mul_le_mul_left c h) t)
    _ = _ := by ring

theorem scaled_budget {l e : ℕ} (he : e ≤ l) :
    l * budget l e ≤ e * budget l l := by
  unfold budget planeHeight
  rw [Nat.mul_add l, Nat.mul_add e, ← Nat.mul_assoc l, ← Nat.mul_assoc e,
    ← Nat.mul_assoc 15 16 e, ← Nat.mul_assoc 15 16 l]
  exact Nat.add_le_add (Nat.mul_le_mul_right _ (linear_power he (by decide)))
    (linear_power he (by decide))

theorem dominates {l : ℕ} (hl : 240 ≤ l) :
    l*(2*(32*l^2)) ≤ budget l l ∧ l*coefficientBudget l ≤ budget l l ∧
    l*other l ≤ budget l l := by
  let w := coefficientBudget l
  let r := projectionRows l
  have pos : 0 < l := by omega
  have br : r ≤ l^12 := by
    have h : l+10 ≤ l^2 := by nlinarith
    calc
      _ ≤ (l+10)^6 := Nat.choose_le_pow _ _
      _ ≤ (l^2)^6 := Nat.pow_le_pow_left h _
      _ = _ := by rw [← pow_mul]
  have b1 : l ≤ l^12 := by simpa using Nat.pow_le_pow_right pos (show 1 ≤ 12 by decide)
  have row : w+6*r+10 ≤ l^13*(1+w) := by
    rw [show 13=12+1 by decide,pow_succ]
    have hs : 20*l^12 ≤ l^12*l := by nlinarith
    have ht : 1 ≤ l^12*l := Nat.one_le_iff_ne_zero.mpr (by positivity)
    nlinarith [Nat.mul_le_mul_right w ht]
  have floor : l^27 * (1+w) ≤ budget l l := by
    have h : l^27 ≤ (15*(16*l))^(2*10^9) :=
      (Nat.pow_le_pow_left (show l ≤ 15*(16*l) by omega) 27).trans
        (Nat.pow_le_pow_right (by positivity) (by decide))
    exact (Nat.mul_le_mul_right _ h).trans (Nat.le_add_right _ _)
  refine ⟨le_trans ?_ floor, le_trans ?_ floor, le_trans ?_ floor⟩
  · have h : l^4 ≤ l^27 := Nat.pow_le_pow_right pos (by decide)
    have h' : l*(2*(32*l^2)) ≤ l^4 := by
      calc
        _ = l^3*64 := by ring
        _ ≤ l^3*l := Nat.mul_le_mul_left _ (by omega)
        _ = _ := by ring
    exact (h'.trans h).trans (Nat.le_mul_of_pos_right _ (by omega))
  · exact Nat.mul_le_mul (b1.trans (Nat.pow_le_pow_right pos (by decide)))
      (show w ≤ 1+w by omega)
  · calc
      _ ≤ l*(l*l^12*(l^13*(1+w))) := Nat.mul_le_mul_left l
          (Nat.mul_le_mul (Nat.mul_le_mul (by omega) br) row)
      _ = _ := by ring

theorem stage_le {l e : ℕ} (hl : 240 ≤ l) (he : 1 ≤ e) (h : e ≤ l) :
    l * stage l e ≤ e * (3*budget l l) := by
  obtain ⟨a,b,c⟩ := dominates hl
  have step := scaled_budget h
  have hk : budget l l ≤ e*budget l l := Nat.le_mul_of_pos_left _ he
  unfold stage
  simp only [mul_max_of_nonneg _ _ (Nat.zero_le _), max_le_iff]
  refine ⟨?_,?_,?_,?_⟩ <;> nlinarith

theorem stage_eq {l : ℕ} (hl : 240 ≤ l) : stage l l = 3*budget l l := by
  apply Nat.eq_of_mul_eq_mul_left (show 0 < l by omega)
  refine le_antisymm (stage_le hl (by omega) le_rfl) (Nat.mul_le_mul_left _ ?_)
  exact le_trans (Nat.mul_le_mul_left _ (le_trans (le_max_left _ _) (le_max_right _ _)))
    (le_max_right _ _)

theorem even_multiple (l : ℕ) : 2*l ∣ 3*budget l l := by
  have d : 2*l ∣ 15*(16*l) := ⟨120, by ring⟩
  exact dvd_mul_of_dvd_right (dvd_add (dvd_mul_of_dvd_left
    (dvd_pow d (by decide : 2*10^9 ≠ 0)) _) (dvd_pow d (by decide : 4*10^16 ≠ 0))) _

/-- There is no rounding loss in taking the l-th root of the old cutoff. -/
theorem exact_scale {l : ℕ} (hl : 240 ≤ l) :
    ∃ Y : ℕ, integerBound (32*l^2) (exceptionalHeight l) = Y^l ∧
      ∀ e : ℕ, 1 ≤ e → e ≤ l → 3^(stage l e) ≤ (Y^e)^2 := by
  obtain ⟨s,hs⟩ := even_multiple l
  refine ⟨3^s,?_,?_⟩
  · change Nat.sqrt (3^(stage l l)) = _
    rw [stage_eq hl,hs, show 2*l*s = s*l*2 by ring, pow_mul, pow_mul, Nat.sqrt_eq']
  · intro e he h
    have hi := stage_le hl he h
    rw [hs,show e*(2*l*s) = l*(s*e*2) by ring] at hi
    rw [← pow_mul 3 s e, ← pow_mul 3 (s*e) 2]
    exact Nat.pow_le_pow_right (by decide) (Nat.le_of_mul_le_mul_left hi (by omega))

/-- The truncated substitution can have an arbitrary multiple of t^m
as its remainder. All arithmetic is on integral representatives. -/
theorem jet_dvd {p t : ℤ} {m : ℕ} (c : ℕ → ℤ) (r : ℤ)
    (ht : p ∣ t) (hc : ∀ j < m, p^(m-j) ∣ c j) :
    p^m ∣ (∑ j ∈ range m, c j*t^j) + t^m*r := by
  apply dvd_add _ (dvd_mul_of_dvd_left (pow_dvd_pow_of_dvd ht m) _)
  apply Finset.dvd_sum
  intro j hj
  have h := mem_range.mp hj
  have d := mul_dvd_mul (hc j h) (pow_dvd_pow_of_dvd ht j)
  rwa [← pow_add,Nat.sub_add_cancel h.le] at d

/-- A derivative which is a unit makes the local branch unique. -/
theorem same_branch {p y z q : ℤ} {m : ℕ} (hq : IsCoprime p q)
    (hx : p^m ∣ (y-z)*q) : p^m ∣ y-z :=
  hq.pow_left.dvd_of_dvd_mul_right hx

/-- Clearing a common denominator leaves the prime power intact. -/
theorem clear_jet {p den value jet : ℤ} {m : ℕ}
    (hd : IsCoprime p den) (h : p^m ∣ jet)
    (he : p^m ∣ den*value-jet) : p^m ∣ value :=
  hd.pow_left.dvd_of_dvd_mul_left ((dvd_sub_left h).mp he)

theorem size_gap {p m Y B e : ℕ} (hp : 2^16 ≤ p) (hm : 3 ≤ m)
    (hy0 : 0 < Y) (hy : Y^8 ≤ p) (he : e*(e-1) ≤ 2*m)
    (hb : B^4 ≤ 2^m*p^(2*(m+1))) :
    m*B*Y^(e*(e-1)) < p^m := by
  have hY : (Y^(e*(e-1)))^4 ≤ p^m := by
    rw [← pow_mul]
    have h : Y^(e*(e-1)*4) ≤ Y^(8*m) := Nat.pow_le_pow_right hy0 (by omega)
    rw [pow_mul Y 8 m] at h
    exact h.trans (Nat.pow_le_pow_left hy _)
  have hu : (m*B*Y^(e*(e-1)))^4 < (p^m)^4 := by
    rw [mul_pow, mul_pow, ← pow_mul p m]
    calc
      _ ≤ ((2^m)^4 * (2^m*p^(2*(m+1)))) * p^m :=
        Nat.mul_le_mul (Nat.mul_le_mul (Nat.pow_le_pow_left Nat.lt_two_pow_self.le 4) hb) hY
      _ = 2^(5*m)*p^(2*(m+1)+m) := by
        rw [← pow_mul, ← mul_assoc, ← pow_add, mul_assoc, ← pow_add]
        rw [show m*4+m=5*m by omega]
      _ < 2^(16*(m-2))*p^(2*(m+1)+m) := by
        have : 0 < p := by omega
        exact Nat.mul_lt_mul_of_pos_right (Nat.pow_lt_pow_right (by decide) (by omega)) (by positivity)
      _ ≤ p^(m-2)*p^(2*(m+1)+m) := by
        rw [pow_mul]
        exact Nat.mul_le_mul_right _ (Nat.pow_le_pow_left hp _)
      _ = _ := by rw [← pow_add, show m-2+(2*(m+1)+m)=m*4 by omega]
  exact lt_of_not_ge (fun h => (Nat.not_le_of_gt hu) (Nat.pow_le_pow_left h 4))


/-- From a short coefficient vector and a truncated substitution certificate,
the homogeneous evaluation vanishes over the integers. -/
theorem exact_zero {p m Y B e : ℕ} (hp : 2^16 ≤ p) (hm : 3 ≤ m)
    (hy0 : 0 < Y) (hy : Y^8 ≤ p) (he : e*(e-1) ≤ 2*m)
    (hb : B^4 ≤ 2^m*p^(2*(m+1)))
    (u a c : ℕ → ℤ) (t den r : ℤ)
    (hu : ∀ j < m, (u j).natAbs ≤ Y^(e*(e-1)))
    (ha : ∀ j < m, (a j).natAbs ≤ B)
    (hd : IsCoprime (p:ℤ) den) (ht : (p:ℤ) ∣ t)
    (hc : ∀ j < m, (p:ℤ)^(m-j) ∣ c j)
    (hsub : (p:ℤ)^m ∣ den*(∑ j ∈ range m, a j*u j) -
      ((∑ j ∈ range m, c j*t^j) + t^m*r)) :
    (∑ j ∈ range m, a j*u j) = 0 := by
  have h := clear_jet hd (jet_dvd c r ht hc) hsub
  apply Int.eq_zero_of_dvd_of_natAbs_lt_natAbs h
  rw [Int.natAbs_pow, Int.natAbs_natCast]
  apply lt_of_le_of_lt (Int.natAbs_sum_le _ _) _
  calc
    _ ≤ ∑ _j ∈ range m, B*Y^(e*(e-1)) := by
      apply sum_le_sum
      intro j hj
      rw [Int.natAbs_mul]
      exact Nat.mul_le_mul (ha j (mem_range.mp hj)) (hu j (mem_range.mp hj))
    _ = m*B*Y^(e*(e-1)) := by simp [mul_assoc]
    _ < _ := size_gap hp hm hy0 hy he hb

/-- Enough distinct primes in the large interval ensure that the
denominator and a chosen nonzero derivative can both be units. -/
theorem good_prime {Y n : ℕ} (s : Finset ℕ)
    (hc : (↑s : Set ℕ).Pairwise (Function.onFun IsCoprime id))
    (hp : ∀ p ∈ s, Y^8 ≤ p) (hn : 0 < n) (hs : n < Y^(8*s.card)) :
    ∃ p ∈ s, ¬p ∣ n := by
  by_contra! h
  have hz : ∏ p ∈ s, id p ∣ n := Finset.prod_dvd_of_coprime hc h
  have hh : Y^(8*s.card) ≤ ∏ p ∈ s, id p := by
    rw [pow_mul, ← Finset.prod_const]
    exact Finset.prod_le_prod' hp
  exact (not_le_of_gt hs) (hh.trans (Nat.le_of_dvd hn hz))

/-- Three projections per output. Polynomial list, singular trials, prime
list and coordinate-pair trials each cost at most Y. At most two charts
and Y^18 residues occur for each prime. -/
theorem all_rows {Y polys singular primes pairs residues low high : ℕ}
    (hy : 8 ≤ Y) (hf : polys ≤ Y) (hs : singular ≤ Y)
    (hp : primes ≤ Y) (hpairs : pairs ≤ Y) (hr : residues ≤ Y^18)
    (hl : low ≤ Y^3)
    (hh : high ≤ polys*(singular + primes*residues*2*pairs)) :
    3*(low+high) ≤ Y^24 := by
  have pos : 0 < Y := by omega
  have ha : high ≤ Y*(Y+Y*Y^18*2*Y) :=
    hh.trans (Nat.mul_le_mul hf (Nat.add_le_add hs (Nat.mul_le_mul
      (Nat.mul_le_mul_right 2 (Nat.mul_le_mul hp hr)) hpairs)))
  have hb : Y*(Y+Y*Y^18*2*Y) = Y^2 + 2*Y^21 := by ring
  have h2 : Y^2 ≤ Y^21 := Nat.pow_le_pow_right pos (by decide)
  have h3 : Y^3 ≤ Y^21 := Nat.pow_le_pow_right pos (by decide)
  have h4 : 12*Y^21 ≤ Y^24 := by
    rw [show 24=3+21 by decide,pow_add]
    exact Nat.mul_le_mul_right _ (le_trans (by decide : 12 ≤ 8^3) (Nat.pow_le_pow_left hy 3))
  omega

set_option exponentiation.threshold 800 in
theorem compare {Y n l : ℕ} (hy : 1 ≤ Y) (h : n ≤ Y^24) (hl : 696 ≤ l) :
    n^29 ≤ Y^l := by
  have h' := Nat.pow_le_pow_left h 29
  rw [← pow_mul] at h'
  exact h'.trans (Nat.pow_le_pow_right hy hl)

#print axioms exact_zero
#print axioms good_prime
#print axioms all_rows
#print axioms compare


/-- This hypothesis is local to a point and an exceptional factor degree.
The surface inequality and the projected curve estimates are external. -/
def height_input (l e : ℕ) (p : PrimitiveBox) : Prop :=
  let b := max (coefficientBudget l) (max (budget l e) (other l))
  Real.log (p.D : ℝ) ≤ ↑(32*l^2 : ℕ) ∨
  (Real.log ((normalizeBox p).x.den : ℝ) ≤ b ∧
   Real.log ((normalizeBox p).y.den : ℝ) ≤ b ∧
   Real.log ((normalizeBox p).z.den : ℝ) ≤ b)

theorem body_square {l e : ℕ} {p : PrimitiveBox} (h : height_input l e p) :
    p.D.toNat^2 ≤ 3^stage l e := by
  let b := max (coefficientBudget l) (max (budget l e) (other l))
  have hd := p.perfect.2.2.2.2.2.2.1
  have hh : Real.log ((p.D:ℝ)^2) ≤ (stage l e:ℝ) := by
    rcases h with hs|⟨hx,hy,hz⟩
    · apply le_trans _ (Nat.cast_le.mpr (le_max_left (2*(32*l^2)) (3*b)))
      rw [Real.log_pow]
      push_cast
      push_cast at hs
      linarith
    · apply le_trans _ (Nat.cast_le.mpr (le_max_right (2*(32*l^2)) (3*b)))
      have a := (normalizeBox p).x.den_pos
      have b' := (normalizeBox p).y.den_pos
      have c := (normalizeBox p).z.den_pos
      have hk : (p.D:ℝ)^2 ≤ ((normalizeBox p).x.den:ℝ) *
          (normalizeBox p).y.den * (normalizeBox p).z.den := by
        exact_mod_cast body_square_le_denominators p
      apply le_trans (Real.log_le_log (by positivity) hk)
      rw [Real.log_mul (by positivity) (by positivity),Real.log_mul (by positivity) (by positivity)]
      rw [Nat.cast_mul,Nat.cast_ofNat]
      dsimp only [b]
      linarith
  have h3 : (1 : ℝ) ≤ Real.log 3 := by
    have h₁ := Real.log_le_sub_one_of_pos (show (0:ℝ) < ((6:ℝ)/5)⁻¹ by norm_num)
    rw [Real.log_inv] at h₁
    have h₂ := Real.log_le_log (by norm_num : (0:ℝ) < (6/5 : ℝ)^6)
      (show (6/5 : ℝ)^6 ≤ 3 by norm_num)
    rw [Real.log_pow] at h₂
    norm_num at h₁ h₂
    linarith
  have hj : Real.log ((p.D:ℝ)^2) ≤ Real.log ((3:ℝ)^stage l e) := by
    rw [Real.log_pow (3:ℝ)]
    exact hh.trans (le_mul_of_one_le_right (by positivity) h3)
  have hi := (Real.log_le_log_iff (by positivity) (by positivity)).mp hj
  have hn : p.D^2 ≤ (3:ℤ)^stage l e := by exact_mod_cast hi
  have ht : (↑p.D.toNat:ℤ)^2 ≤ 3^stage l e := by rwa [Int.toNat_of_nonneg hd.le]
  exact_mod_cast ht

theorem curve_cutoff {l : ℕ} (hl : 240 ≤ l) :
    ∃ Y : ℕ, integerBound (32*l^2) (exceptionalHeight l) = Y^l ∧
      ∀ e : ℕ, 1 ≤ e → e ≤ l → ∀ p : PrimitiveBox, height_input l e p → p.D.toNat ≤ Y^e := by
  obtain ⟨Y,hY,scale⟩ := exact_scale hl
  refine ⟨Y,hY,?_⟩
  intro e he h p hp
  have hi := (body_square hp).trans (scale e he h)
  exact le_of_not_gt (fun hg => (not_lt_of_ge hi) (Nat.pow_lt_pow_left hg (by decide)))

private theorem eq_pos {u v : ℚ} (hu : 0 < u) (hv : 0 < v) (he : u^2 = v^2) : u = v := by
  rcases eq_or_eq_neg_of_sq_eq_sq _ _ he with h|h
  · exact h
  · linarith

/-- The two chart coordinates determine all lengths without extra choices. -/
theorem chart_unique {u v b b' d d' f f' g g' : ℚ}
    (hb : 0 < b) (hb' : 0 < b') (hd : 0 < d) (hd' : 0 < d')
    (hf : 0 < f) (hf' : 0 < f') (hg : 0 < g) (hg' : 0 < g')
    (a1 : u^2+b^2=1) (a2 : u^2+b'^2=1)
    (d1 : d^2=1+v^2) (d2 : d'^2=1+v^2)
    (f1 : f^2=u^2+v^2) (f2 : f'^2=u^2+v^2)
    (g1 : g^2=b^2+v^2) (g2 : g'^2=b'^2+v^2) :
    b=b' ∧ d=d' ∧ f=f' ∧ g=g' :=
  ⟨eq_pos hb hb' (by linarith),eq_pos hd hd' (by linarith),
    eq_pos hf hf' (by linarith),eq_pos hg hg' (by linarith)⟩

#print axioms body_square
#print axioms curve_cutoff
#print axioms chart_unique

#print axioms scaled_budget
#print axioms dominates
#print axioms stage_le
#print axioms exact_scale
#print axioms jet_dvd
#print axioms same_branch
#print axioms clear_jet
#print axioms size_gap
end Cuboid.CurveCover
