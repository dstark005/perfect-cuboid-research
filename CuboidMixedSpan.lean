import CuboidShortLattice

/-! Mixed relations, the shared and row two-forms, and the
degree bounds used in research/cuboid_mixed_span.md. -/
namespace Cuboid.MixedSpan

section Group
variable {G : Type*} [AddCommGroup G]

/-- In the generic field an involution negates the row and fixes
the shared group.  Here V is the whole signed row contribution. -/
theorem separate (σ : G →+ G) {V W : G} (hV : σ V = -V) (hW : σ W = W)
    (h : V+W=0) : V+V=0 ∧ W+W=0 := by
  have e := congrArg σ h
  rw [map_add,hV,hW,map_zero] at e
  constructor
  · linear_combination (norm := abel) h-e
  · linear_combination (norm := abel) h+e

theorem row_action (σ : G →+ G) {P Q : G} (hp : σ P = -P) (hq : σ Q = -Q)
    (a b : ℤ) : σ (a • P+b • Q) = -(a • P+b • Q) := by
  simp only [map_add,map_zsmul,hp,hq,smul_neg,neg_add]

theorem kill_shift {V : G} (h : V+V=0) : (2:ℤ) • V=0 := by
  simpa [two_zsmul] using h

end Group

section Algebra
variable {K : Type*} [Field K]

/-- If v changes sign under an involution fixing i, v cannot be a square. -/
theorem fourth_root (σ : K →+* K) (h : ∀ z, σ (σ z) = z)
    (i : K) (hi : i^2 = -1) (hfix : σ i = i)
    (z : K) (hn : z ≠ -z) : σ (z^2) ≠ -(z^2) := by
  intro he
  rw [map_pow] at he
  have e : (σ z)^2=(i*z)^2 := by rw [he,mul_pow,hi,neg_one_mul]
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp e with e|e
  · have hh := congrArg σ e
    rw [h,map_mul,hfix,e,← mul_assoc,← sq,hi,neg_one_mul] at hh
    exact hn hh
  · have hh := congrArg σ e
    rw [h,map_neg,map_mul,hfix,e,mul_neg,neg_neg,← mul_assoc,← sq,hi,neg_one_mul] at hh
    exact hn hh

def chord (x y z : K) := (x-y)^2*z^2-2*(x+y)*(x*y-1)*z+(x*y+1)^2

theorem discriminant (x y : K) :
    (-2*(x+y)*(x*y-1))^2-4*(x-y)^2*(x*y+1)^2 =
    16*(x^3-x)*(y^3-y) := by ring

theorem no_content (x : K) (h : x^2+1=0) :
    -2*(x+x)*(x*x-1)=8*x := by linear_combination -4*x*h

theorem row_area (x y z f g k : K) (hf : f^2=y^2+z^2)
    (hg : g^2=x^2+z^2) (hk : k^2=x^2+y^2) :
    (x*f)^2-(y*g)^2-(z*k)^2 = -2*y^2*z^2 := by
  linear_combination x^2*hf-y^2*hg-z^2*hk

theorem shared_area (x y z f g k : K) :
    (x*f)^4-(x*f)^2*((y*g)^2+(z*k)^2) =
    ((x*f)^2-(z*k)^2)*((x*f)^2-(y*g)^2) - (y*g*z*k)^2 := by ring

theorem wedge_root (x u w : K)
    (hx : 4*x^2*u*w=(1-u^2)*(1-w^2)) :
    (2*x*u*w)^2 = u*(1-u^2)*(w*(1-w^2)) := by
  linear_combination u*w*hx

end Algebra

theorem minor_bound {J T h v u : ℝ}
    (hJ : 1 ≤ J) (ht : 0 < T)
    (hvol : T^2 ≤ 16*J^2*v) (hm : |h| * v ≤ u) (hu : u ≤ T^2) :
    |h| ≤ 16*J^2 := by
  have hv : 0 < v := by
    by_contra! hn
    nlinarith [mul_nonpos_of_nonneg_of_nonpos (show 0 ≤ 16*J^2 by positivity) hn]
  apply le_of_mul_le_mul_right _ hv
  linarith

theorem section_bound {J : ℝ} (h : 1 ≤ J) :
    68+400*(32*J^2)^2 ≤ 10^6*J^4 := by
  have h₁ : 1 ≤ J^4 := one_le_pow₀ h
  linarith

theorem multidegree :
    Nat.factorial 4 * (2^4)^4 ≤ 2^21 ∧
    Nat.factorial 6 * (2^21)^2 * (2^4)^4 ≤ 2^68 ∧
    10^6*65^4 < (10^14 : ℕ) := by norm_num [Nat.factorial]

/-- Mixed terminal relations may include five known points and one
point supplied by the gcd triangle. -/
theorem triangle_section {J : ℝ} (h : 1 ≤ J) :
    640*(500*J^3)^2 * (1710*(500*J^3)^2) ≤ 10^18*J^12 := by
  have e := one_le_pow₀ (n:=12) h
  linarith

theorem triangle_constants :
    Nat.factorial 10 * (2^68)^2 * (2^4)^8 ≤ 2^192 ∧
    10^18*65^12 < (10^40 : ℕ) := by norm_num [Nat.factorial]

theorem mixed_separation {K : Type*} [Field K] [CharZero K]
    (a b z : K) (h : z ≠ 0)
    (h₁ : (b+a*z)*z^2=0) (h₂ : (b-a*z)*z=0) : a=0 ∧ b=0 := by
  have h₃ := (mul_eq_zero.mp h₁).resolve_right (pow_ne_zero _ h)
  have h₄ := (mul_eq_zero.mp h₂).resolve_right h
  have hz : 2*(a*z)=0 := by linear_combination h₃-h₄
  have ha := (mul_eq_zero.mp ((mul_eq_zero.mp hz).resolve_left (by norm_num))).resolve_right h
  exact ⟨ha,by simpa [ha] using h₃⟩

#print axioms triangle_section
#print axioms triangle_constants
#print axioms mixed_separation
#print axioms separate
#print axioms row_action
#print axioms kill_shift
#print axioms fourth_root
#print axioms discriminant
#print axioms no_content
#print axioms row_area
#print axioms shared_area
#print axioms wedge_root
#print axioms minor_bound
#print axioms section_bound
#print axioms multidegree
end Cuboid.MixedSpan
