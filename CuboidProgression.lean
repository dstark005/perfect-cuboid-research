import Cuboid
import Mathlib.Algebra.Order.Ring.Abs
import Mathlib.RingTheory.Int.Basic
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum

/-! An exact integer reformulation at all heights. The three rational circle
coordinates are u/n, v/n, w/n. We impose just one further square test. -/

namespace Cuboid

def CircleGP (n u v w : ℤ) : Prop :=
  0 < u ∧ u < w ∧ w < n ∧ 0 < v ∧ u*w = v^2 ∧
  ∃ A B C : ℤ, A^2 = n^2-u^2 ∧ B^2 = n^2-v^2 ∧ C^2 = n^2-w^2

theorem no_equal_legs (x a : ℤ) (hx : 0 < x) (he : x^2 + x^2 = a^2)
    (ha : 0 < a) : False := by
  have h₁ : x < a := by
    by_contra! h
    nlinarith [pow_le_pow_left₀ ha.le h 2, sq_pos_of_pos hx]
  have h₂ : a < 2*x := by
    by_contra! h
    nlinarith [pow_le_pow_left₀ (show 0 ≤ 2*x by omega) h 2, sq_pos_of_pos hx]
  exact no_equal_legs (a-x) (2*x-a) (by omega) (by linear_combination -he) (by omega)
termination_by x.toNat
decreasing_by omega

theorem perfect_to_circleGP {x y z a b c D : ℤ} (h : IsPerfect x y z a b c D) :
    CircleGP (D^2) (b*c-x*y) (z*D) (b*c+x*y) ∧
    (D*(b-c))^2 = (D^2-(b*c-x*y))*(D^2-(b*c+x*y)) := by
  obtain ⟨hx, hy, hz, ha, hb, hc, hD, hxy, hxz, hyz, hd⟩ := h
  have hb' : b^2+y^2 = D^2 := by linear_combination hd - hxz
  have hc' : c^2+x^2 = D^2 := by linear_combination hd - hyz
  have hprod : (b*c-x*y)*(b*c+x*y) = (z*D)^2 := by
    linear_combination c^2*hb' + (D^2-y^2)*hc' - D^2*hd
  have hp : 0 < b*c-x*y := by
    apply pos_of_mul_pos_left _ (show 0 ≤ b*c+x*y by positivity)
    rw [hprod]
    positivity
  have hw : (x*b-y*c)^2 = (D^2)^2-(b*c+x*y)^2 := by
    linear_combination (c^2+x^2)*hb' + D^2*hc'
  have hne : x*b-y*c ≠ 0 := by
    intro he
    have hh : (x^2-y^2)*D^2 = 0 := by
      linear_combination (x*b+y*c)*he - x^2*hb' + y^2*hc'
    have hh' := (mul_eq_zero.mp hh).resolve_right (by positivity)
    have heq : x = y := by
      apply sub_eq_zero.mp
      apply (mul_eq_zero.mp (show (x-y)*(x+y) = 0 by linear_combination hh')).resolve_right
      positivity
    exact no_equal_legs x a hx (by rwa [← heq] at hxy) ha
  have hlt : b*c+x*y < D^2 := by
    by_contra! h
    have := pow_le_pow_left₀ (sq_nonneg D) h 2
    linarith only [this, hw, sq_pos_of_ne_zero hne]
  refine ⟨⟨hp, by linarith only [mul_pos hx hy], hlt, by positivity, hprod,
    x*b+y*c, a*D, x*b-y*c, ?_, ?_, hw⟩, ?_⟩
  · linear_combination (c^2+x^2)*hb' + D^2*hc'
  · linear_combination D^2*(hd-hxy)
  · linear_combination D^2*(hd-hxz-hyz) - hprod

private theorem circleGP_recover {n u v w A B C H J : ℤ}
    (hu : 0 < u) (huw : u < w) (hwn : w < n) (hv : 0 < v)
    (he : u*w = v^2) (hA : A^2 = n^2-u^2) (hB : B^2 = n^2-v^2)
    (hC : C^2 = n^2-w^2) (hH : H^2 = (n-u)*(n-w)) (hJ : J^2 = (n+u)*(n+w))
    (hac : A*C = H*J) (pa : 0 < A) (pb : 0 < B) (pj : 0 < J) :
    IsPerfect ((A+C)*(J-H)) ((A-C)*(J+H)) (2*v*(u+w)) (2*B*(u+w))
      ((J+H)*(u+w)) ((J-H)*(u+w)) (2*n*(u+w)) := by
  have pw : 0 < w := by omega
  have pn : 0 < n := by omega
  have h₁ : C^2 < A^2 := by
    nlinarith only [hA, hC, mul_pos (sub_pos.mpr huw) (add_pos hu pw)]
  have h₂ : J^2-H^2 = 2*n*(u+w) := by linear_combination hJ - hH
  have h₃ : H^2 < J^2 := by linarith only [h₂, show 0 < 2*n*(u+w) by positivity]
  have ac₁ : 0 < A+C := by
    by_contra! h
    nlinarith only [h₁, pow_le_pow_left₀ pa.le (show A ≤ -C by omega) 2]
  have ac₂ : 0 < A-C := by
    by_contra! h
    nlinarith only [h₁, pow_le_pow_left₀ pa.le (show A ≤ C by omega) 2]
  have jh₁ : 0 < J+H := by
    by_contra! h
    nlinarith only [h₃, pow_le_pow_left₀ pj.le (show J ≤ -H by omega) 2]
  have jh₂ : 0 < J-H := by
    by_contra! h
    nlinarith only [h₃, pow_le_pow_left₀ pj.le (show J ≤ H by omega) 2]
  have h₄ : (A+C)^2+(u+w)^2 = (J+H)^2 := by
    linear_combination hA + hC + 2*hac - hJ - hH
  have h₅ : (A-C)^2+(u+w)^2 = (J-H)^2 := by
    linear_combination hA + hC - 2*hac - hJ - hH
  have h₆ : ((J+H)*(u+w))^2 + ((J-H)*(u+w))^2 =
      (2*n*(u+w))^2 + (2*v*(u+w))^2 := by
    linear_combination 2*(u+w)^2*(hJ+hH+2*he)
  have h₇ : ((A+C)*(J-H))^2 + ((J-H)*(u+w))^2 = (2*n*(u+w))^2 := by
    linear_combination (J-H)^2*h₄ + (J^2-H^2+2*n*(u+w))*h₂
  have h₈ : ((A-C)*(J+H))^2 + ((J+H)*(u+w))^2 = (2*n*(u+w))^2 := by
    linear_combination (J+H)^2*h₅ + (J^2-H^2+2*n*(u+w))*h₂
  refine ⟨by positivity, by positivity, by positivity, by positivity, by positivity,
    by positivity, by positivity, ?_, ?_, ?_, ?_⟩
  · linear_combination h₇ + h₈ - h₆ - 4*(u+w)^2*hB
  · linear_combination h₇ - h₆
  · linear_combination h₈ - h₆
  · linear_combination h₇ + h₈ - h₆

theorem circleGP_to_perfect {n u v w H : ℤ} (h : CircleGP n u v w)
    (hH : H^2 = (n-u)*(n-w)) : ExistsPerfect := by
  obtain ⟨hu, huw, hwn, hv, he, A, B, C, hA, hB, hC⟩ := h
  have pw : 0 < w := by omega
  have pn : 0 < n := by omega
  have pH : 0 < H^2 := hH.symm ▸ mul_pos (by omega : 0 < n-u) (by omega : 0 < n-w)
  have hdiv : H ∣ |A| * C := by
    apply (Int.pow_dvd_pow_iff (by decide : (2 : ℕ) ≠ 0)).mp
    refine ⟨(n+u)*(n+w), ?_⟩
    rw [mul_pow, sq_abs, hA, hC, hH]
    ring
  obtain ⟨J, hac⟩ := hdiv
  have hJ : J^2 = (n+u)*(n+w) := by
    apply mul_left_cancel₀ pH.ne'
    rw [← mul_pow, ← hac, mul_pow, sq_abs, hA, hC, hH]
    ring
  have pa : 0 < |A| := abs_pos.mpr (by
    intro hz
    rw [hz] at hA
    nlinarith only [hA, mul_pos (show 0 < n-u by omega) (add_pos pn hu)])
  have pb : 0 < |B| := abs_pos.mpr (by
    intro hz
    rw [hz] at hB
    nlinarith only [he, hB, mul_pos (show 0 < n-w by omega) (add_pos pn pw),
      mul_pos (show 0 < w-u by omega) pw])
  have pj : J ≠ 0 := by
    intro hz
    rw [hz] at hJ
    linarith only [hJ, mul_pos (add_pos pn hu) (add_pos pn pw)]
  rw [← sq_abs A] at hA
  rw [← sq_abs B] at hB
  rcases lt_or_gt_of_ne pj with hj | hj
  · exact ⟨_, _, _, _, _, _, _, circleGP_recover hu huw hwn hv he hA hB hC
      (H := -H) (J := -J) (by simpa using hH) (by simpa using hJ)
      (by simpa using hac) pa pb (by omega)⟩
  · exact ⟨_, _, _, _, _, _, _, circleGP_recover hu huw hwn hv he hA hB hC hH hJ hac pa pb hj⟩

theorem existsPerfect_iff_circleGP :
    ExistsPerfect ↔ ∃ n u v w H : ℤ, CircleGP n u v w ∧ H^2 = (n-u)*(n-w) := by
  constructor
  · rintro ⟨x,y,z,a,b,c,D,h⟩
    exact ⟨_, _, _, _, _, perfect_to_circleGP h⟩
  · rintro ⟨n,u,v,w,H,h,hH⟩
    exact circleGP_to_perfect h hH

/-- The extra square test cannot be dropped. -/
theorem circleGP_without_endpoint_square :
    CircleGP 1625 625 975 1521 ∧ ¬ ∃ H : ℤ, H^2 = (1625-625)*(1625-1521) := by
  refine ⟨⟨by decide, by decide, by decide, by decide, by decide, 1500, 1300, 572,
    by decide, by decide, by decide⟩, ?_⟩
  rintro ⟨H, he⟩
  rcases le_or_gt |H| 322 with h | h
  · nlinarith only [he, sq_abs H, pow_le_pow_left₀ (abs_nonneg H) h 2]
  · nlinarith only [he, sq_abs H,
      pow_le_pow_left₀ (by decide : (0 : ℤ) ≤ 323) (show 323 ≤ |H| by omega) 2]

#print axioms existsPerfect_iff_circleGP
#print axioms circleGP_without_endpoint_square

end Cuboid

