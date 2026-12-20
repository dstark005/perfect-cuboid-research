import CuboidPairBound

namespace Cuboid.LinkedBlocks

/-- The three parity inputs come from primitivity, a (100) component
and a valuation on the nontrivial class of d_y d_z. -/
theorem forced_odd (m n r : ℤ)
    (prim : m%2=1 ∨ n%2=1 ∨ r%2=1)
    (comp : (m+n+r)%2=0)
    (cl : n%2=0 ∨ r%2=0) :
    m%2=1 ∧ (n+r)%2=1 := by omega

theorem two_targets (m n r : ℤ)
    (prim : m%2=1 ∨ n%2=1 ∨ r%2=1)
    (hy : (m+r)%2=0) (hz : (m+n)%2=0) :
    m%2=1 ∧ n%2=1 ∧ r%2=1 := by omega

theorem lower_unshared (m n r : ℤ)
    (hm : m%2=1) (h : (m+n+r)%2=0) (h₂ : (m+n)%2=0) :
    n%2=1 ∧ r%2=0 := by omega

section Group
variable {G : Type*} [AddCommGroup G]

theorem odd_on_two (d : G) (h : d+d=0) (m : ℤ) (hm : m%2=1) :
    m • d=d := by
  rw [show m=2*(m/2)+1 by omega, add_zsmul, mul_comm, mul_zsmul,
    two_zsmul, h, smul_zero, one_zsmul, zero_add]

/-- At unequal positive valuations of the row edge and the body, the
two other points reduce to zero and P reduces to nonzero two-torsion. -/
theorem unequal_obstruction (P Y Z : G) (m n r : ℤ)
    (hm : m%2=1) (hp : P+P=0) (hn : P≠0) (hy : Y=0) (hz : Z=0)
    (rel : (3 : ℤ) • (m • P+n • Y+r • Z)=0) : False := by
  rw [hy,hz,smul_zero,smul_zero,add_zero,add_zero,odd_on_two P hp m hm,
    odd_on_two P hp 3 (by decide)] at rel
  exact hn rel

/-- The linked torus equations, in additive notation after cubing.
The third equation has zero right hand side because both cross-row
changes include a minus sign in multiplicative notation. -/
theorem determinant_eq (u v w d : G) (a b c e f g : ℤ)
    (h₁ : a • v+b • w=d) (h₂ : c • u+e • w=d) (h₃ : f • u+g • v=0) :
    (a*e*f+b*c*g) • w=(a*f+c*g) • d := by
  calc
    _ = (a*f) • (c • u+e • w)+(c*g) • (a • v+b • w) -
         (a*c) • (f • u+g • v) := by module
    _ = _ := by rw [h₁,h₂,h₃,smul_zero,sub_zero,add_zsmul]

theorem det_parity (a b c e f g : ℤ)
    (ha : a%2=1) (hb : b%2=0) (hc : c%2=1) (he : e%2=0)
    (hfg : (f+g)%2=1) :
    (a*e*f+b*c*g)%2=0 ∧ (a*f+c*g)%2=1 := by
  rw [Int.add_emod] at hfg
  constructor
  · rw [Int.add_emod, Int.mul_emod (a*e) f, Int.mul_emod (b*c) g,
      Int.mul_emod a e, Int.mul_emod b c, hb, he]
    simp
  · rw [Int.add_emod, Int.mul_emod a f, Int.mul_emod c g, ha,hc]
    simpa using hfg

theorem determinant_nonzero (u v w d : G) (a b c e f g : ℤ)
    (h₁ : a • v+b • w=d) (h₂ : c • u+e • w=d) (h₃ : f • u+g • v=0)
    (hd : d+d=0) (hne : d≠0) (ho : (a*f+c*g)%2=1) :
    (a*e*f+b*c*g) • w=d ∧ a*e*f+b*c*g ≠ 0 := by
  have h := determinant_eq u v w d a b c e f g h₁ h₂ h₃
  rw [odd_on_two d hd _ ho] at h
  refine ⟨h, fun hzero => ?_⟩
  rw [hzero,zero_zsmul] at h
  exact hne h.symm

/-- A square raised to an even exponent in a group of order 4 times
an odd number cannot be the element of order two. -/
theorem not_four_mod_eight (q w d : G) (k N : ℤ)
    (hs : w=q+q) (he : k%2=0) (ho : N%2=1)
    (ht : (4*N) • q=0) (hd : d+d=0) (hne : d≠0) (hk : k • w=d) : False := by
  apply hne
  calc
    d = N • d := (odd_on_two d hd _ ho).symm
    _ = N • (k • (q+q)) := by rw [← hs,hk]
    _ = (k/2) • ((4*N) • q) := by
      have h : k=2*(k/2) := by omega
      conv => lhs; rw [h]
      module
    _ = 0 := by rw [ht,smul_zero]

end Group

section Algebra
variable {R : Type*} [CommRing R]

theorem opposite_parameter (x z i : R) (hi : i^2 = -1) :
    (z+i*x)*(x+i*z) = -(z-i*x)*(x-i*z) := by
  linear_combination 2*x*z*hi

/-- Cleared formulae for the three torus coordinates on x²+y²+z²=0.
Use 2x t = i z(t²+1), 2y t = z(t²-1). -/
theorem parameterization (t i : R) (hi : i^2 = -1) :
    (2*t + i*(t^2-1))*(t+i)^2 = -(2*t-i*(t^2-1))*(t-i)^2 ∧
    (2*t + i*(i*(t^2+1)))*(t+1)^2 = -(2*t-i*(i*(t^2+1)))*(t-1)^2 ∧
    ((t^2-1)+i*(i*(t^2+1)))*t^2 = -((t^2-1)-i*(i*(t^2+1))) := by
  refine ⟨?_,?_,?_⟩
  · linear_combination 4*t^3*hi
  · linear_combination 4*t*(t^2+1)*hi
  · linear_combination (t^2+1)*(t^2-1)*hi

theorem shared_trace (i g y D : R) (hi : i^2 = -1) (h : g^2+y^2=D^2) :
    (i*g-y)*(i*g+y) = -D^2 ∧
    ((i*g-y)+(i*g+y))^2 = -4*g^2 := by
  constructor
  · linear_combination g^2*hi - h
  · linear_combination 4*g^2*hi

theorem first_order (s : R) (h : s^2=0) :
    (s+1)*(-1+2*s)=s-1 := by linear_combination 2*h

theorem cross_cancel (m n r M N S d g i T : R)
    (h : m*d+r*g=n*T) (h' : M*d+S*g=N*T) :
    (m*N-M*n)*d+(r*N-S*n)*g=0 ∧
    (i*m*N-i*M*n)*d+(i*r*N-i*S*n)*g=0 := by
  constructor
  · linear_combination N*h - n*h'
  · linear_combination i*N*h - i*n*h'

theorem shared_eliminate (p q A B t : R)
    (h : A*p+B*q=0) (ht : p^2*(t+1)^2=4*q^2*t) :
    p^2*(B^2*(t+1)^2-4*A^2*t)=0 := by
  linear_combination B^2*ht + 4*t*(B*q-A*p)*h
end Algebra

/-- The two fractions at a place above 2. -/
theorem fractions {R : Type*} [CommRing R] (t i : R) :
    (t-1)*(t+i)-(t-i)*(t+1) = 2*t*(i-1) ∧
    (t-1)^2-(t+1)^2 = -4*t ∧
    (t-i)^2-(t+i)^2 = -4*i*t := by
  exact ⟨by ring, by ring, by ring⟩

theorem quarter_impossible (v : ℚ) (hv : v=1/4)
    (h : 1-v=2*v ∨ 1-v≥4*v) : False := by
  rcases h with h|h <;> linarith

theorem no_sign_cancellation (d : ℚ) (hd : d<1/2) (hq : d≠1/4) :
    3/2-2*d < 2-2*d ∧ 3/2-2*d ≠ 1 ∧ 1 < 2-2*d := by
  exact ⟨by linarith, fun h => hq (by linarith), by linarith⟩

theorem no_half (m r : ℤ) (hr : r%2=1) : 2*m ≠ r ∧ 2*m ≠ -r := by omega

theorem excluded_boundary (a b : ℝ) (h : a^2+b^2=1)
    (ht : (a-1)^2+b^2=(a+1)^2+b^2) :
    a=0 ∧ (b=1 ∨ b= -1) := by
  have ha : a=0 := by nlinarith
  have hv : (b-1)*(b+1)=0 := by nlinarith
  exact ⟨ha, (mul_eq_zero.mp hv).imp (by intro hh; linarith) (by intro hh; linarith)⟩

theorem radical_bound (L R K : ℝ) (hr : 0 < R) (hk : 0 ≤ K)
    (large : R ≤ 2*(5000*K^2)) (cap : K ≤ 10^27*(L/R)^8) :
    R^17 ≤ 10^58*L^16 := by
  have h := large.trans (by gcongr : 2*(5000*K^2) ≤ 2*(5000*(10^27*(L/R)^8)^2))
  field_simp at h
  linarith only [h]

theorem exponent_bound (L H K : ℝ) (hk : 0 ≤ K)
    (large : L ≤ 2*(5000*K^2)) (cap : K ≤ 10^27*H^7) :
    L ≤ 10^58*H^14 := by
  calc
    L ≤ 2*(5000*(10^27*H^7)^2) := large.trans (by gcongr)
    _ = _ := by ring

theorem conductor_floor (L Q T M N : ℝ)
    (hL : 100 ≤ L) (ht : 2*T ≤ L) (hq : L ≤ 2*Q)
    (habc : 2*Q ≤ T+2*M) (hn : M ≤ N+1) : L ≤ 5*N := by linarith

theorem cap_rad (s : ℝ) (hs : 1 ≤ s) :
    4*s*10^15*(28*s)^6*(20^2*s) ≤ 10^27*s^8 := by
  have h : 0 ≤ s^8 := by positivity
  linarith only [h]

theorem cap_exp (s : ℝ) (hs : 1 ≤ s) :
    4*10^15*(28*s)^6*(20^2*s) ≤ 10^27*s^7 := by
  have h : 0 ≤ s^7 := by positivity
  linarith only [h]

theorem log_loss (s : ℝ) (hs : 1 ≤ s)
    (h : Real.log (104613 * 28^2) ≤ 20) :
    Real.log (104613*(28*s)^2) ≤ 20*Real.sqrt s := by
  have hpos : 0 < s := by linarith
  have hr : 1 ≤ Real.sqrt s := by simpa using Real.sqrt_le_sqrt hs
  have hj := Real.log_le_sub_one_of_pos (by positivity : 0 < Real.sqrt s)
  rw [Real.log_sqrt hpos.le] at hj
  rw [show 104613*(28*s)^2=104613*28^2*s^2 by ring,
      Real.log_mul (by norm_num) (by positivity),Real.log_pow]
  norm_num at h ⊢
  linarith

theorem small_sig : (4:ℝ)*10^15*70^6*21^2 ≤ 10^30 := by norm_num

theorem block_bound (L K : ℝ) (hk : 0 ≤ K)
    (large : L ≤ 2*(5000*K^2)) (cap : K ≤ 10^30) :
    L ≤ 10^64 := by
  have h : K^2 ≤ (10^30:ℝ)^2 := by gcongr
  linarith only [large,h]

end Cuboid.LinkedBlocks

namespace Cuboid.LinkedBlocks

/-- Short model and flat point for the division polynomial on a scaled row. -/
theorem short_model {R : Type*} [CommRing R] (r x : R) :
    (9*x+3*r)^3+(81*(r-1)-27*r^2)*(9*x+3*r)+(54*r^3-243*r*(r-1))
      = 27^2*x*(x-(1-r))*(x+1) ∧
    (-r)*(-r-(1-r))*(-r+1) = r*(1-r) := by
  exact ⟨by ring, by ring⟩

theorem simple_translation {𝕂 : Type*} [Field 𝕂] {s : 𝕂} (hs : s≠0) :
    1+(1+1/s)/(-(1-s)/s-1) = -s := by
  rw [show -(1-s)/s-1= -1/s by field_simp; ring]
  field_simp
  ring

theorem recurrence_odd (j : ℝ) (h : 0 ≤ j) :
    let k := j+2
    27+10*((k+2)^3+3*k^3) ≤ 10*(2*k+1)^3 ∧
    27+10*((k-1)^3+3*(k+1)^3) ≤ 10*(2*k+1)^3 := by
  dsimp
  constructor <;> linarith only [h,sq_nonneg j,pow_nonneg h 3]

theorem recurrence_even (j : ℝ) (h : 0 ≤ j) :
    let k := j+3
    1+10*(k^3+(k+2)^3+2*(k-1)^3) ≤ 10*(2*k)^3 ∧
    1+10*(k^3+(k-2)^3+2*(k+1)^3) ≤ 10*(2*k)^3 := by
  dsimp
  constructor <;> linarith only [h,sq_nonneg j,pow_nonneg h 3]

theorem dominant_scale (L Q : ℝ) (hl : 100 ≤ L)
    (h : Q ≥ L/2 ∨ L/2 ≤ 2+6*10^30*Q) :
    L ≤ 10^32*Q := by rcases h with h|h <;> linarith

theorem scaled_conductor (L T Q M N : ℝ)
    (hL : 100 ≤ T) (ht : 10^33*T ≤ L) (hq : L ≤ 10^32*Q)
    (habc : 2*Q ≤ T+2*M) (hn : M ≤ N+1) : Q ≤ 4*N := by linarith

theorem large_coefficient :
    (2:ℝ)*10^32*10^15*56^6*21^2 ≤ 10^63 := by norm_num

theorem last_blocks (L X Z Q Y : ℝ)
    (hx : X ≤ 20000*(10^63)^4) (hz : Z ≤ 20000*(10^63)^4)
    (hq : Q ≤ X+Z+1000*(10^63)^3) (hy : Y ≤ 2+6*10^63*Q)
    (hL : L ≤ Q+Y) : L ≤ 10^321 := by
  have hq' : Q ≤ 5*10^256 := by
    apply hq.trans
    calc
      X+Z+1000*(10^63)^3 ≤ 20000*(10^63)^4+20000*(10^63)^4+1000*(10^63)^3 := by gcongr
      _ ≤ 5*10^256 := by norm_num
  apply hL.trans
  apply (add_le_add hq' hy).trans
  calc
    5*10^256+(2+6*10^63*Q) ≤ 5*10^256+(2+6*10^63*(5*10^256)) := by gcongr
    _ ≤ 10^321 := by
      rw [show 321=160+161 by decide, pow_add]
      norm_num

end Cuboid.LinkedBlocks

open Cuboid.LinkedBlocks
#print axioms short_model
#print axioms simple_translation
#print axioms recurrence_odd
#print axioms recurrence_even
#print axioms dominant_scale
#print axioms scaled_conductor
#print axioms large_coefficient
#print axioms last_blocks
#print axioms forced_odd
#print axioms two_targets
#print axioms lower_unshared
#print axioms odd_on_two
#print axioms unequal_obstruction
#print axioms determinant_eq
#print axioms det_parity
#print axioms determinant_nonzero
#print axioms not_four_mod_eight
#print axioms opposite_parameter
#print axioms parameterization
#print axioms shared_trace
#print axioms first_order
#print axioms cross_cancel
#print axioms shared_eliminate
#print axioms fractions
#print axioms quarter_impossible
#print axioms no_sign_cancellation
#print axioms no_half
#print axioms excluded_boundary
#print axioms radical_bound
#print axioms exponent_bound
#print axioms conductor_floor
#print axioms cap_rad
#print axioms cap_exp
#print axioms log_loss
#print axioms small_sig
#print axioms block_bound
