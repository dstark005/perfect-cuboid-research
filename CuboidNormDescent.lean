import CuboidDependence

/-! The algebra of the index-norm obstructions. The formal group, field
descent and reduction at three are documented separately. -/
namespace Cuboid.NormDescent

theorem gaussian_norm {K : Type*} [CommRing K] (a b r s : K) :
    (a*r-b*s)^2+(a*s+b*r)^2=(a^2+b^2)*(r^2+s^2) := by ring

/-- If both signed linear forms vanish after the same order-two shift,
then a primitive pair forces the reduced generator to be killed by two. -/
theorem two_signs {G : Type*} [AddCommGroup G]
    (I : G →+ G) (ii : ∀ g, I (I g) = -g)
    {a b r s : ℤ} (coprime : r*a+s*b=1) {W T : G} (tors : (2:ℤ) • T=0)
    (h₁ : a • W + b • I W = T) (h₂ : a • W - b • I W = T) :
    (2:ℤ) • W = 0 := by
  have ha : a • ((2:ℤ) • W) = 0 := by
    calc
      _ = (a • W+b • I W)+(a • W-b • I W) := by rw [two_zsmul, smul_add]; abel
      _ = 0 := by rw [h₁,h₂,← two_zsmul, tors]
  have hb : b • ((2:ℤ) • I W) = 0 := by
    calc
      _ = (a • W+b • I W)-(a • W-b • I W) := by rw [two_zsmul, smul_add]; abel
      _ = 0 := by rw [h₁,h₂,sub_self]
  have e := congrArg I hb
  simp only [map_zsmul,ii,smul_neg,map_zero,neg_eq_zero] at e
  exact (Dependence.joint_zero coprime).mp ⟨ha,e⟩

theorem valuation_parity {v w top other left right : ℤ}
    (hu : v=top-left) (hv : w=top+other-right)
    (h1 : left%2=0) (h2 : right%2=0) (h3 : other%2=0)
    (hw : w%2=0) : v%2=0 := by omega

/-- The elementary point count on the reduced twist suffices to force a
new odd obstruction beyond the prime dividing the smaller index norm. -/
theorem larger_prime {q p card : ℕ} (lo : 4*q ≤ card)
    (hi : card ≤ 2*p+1) : 2*q ≤ p := by omega

/-- A reduction involving a proper odd Gaussian cofactor lowers the
reduced denominator, even after the possible cross cancellation. -/
theorem smaller_body {N M h s t : ℝ} (hm : 5 ≤ M) (hn : 5*M ≤ N)
    (hh : 1/6 ≤ h) (large : (N-1)*h ≤ s+1) (small : t ≤ M*h+2/3) :
    t < s := by
  have q := mul_le_mul_of_nonneg_right (show 19 ≤ N-1-M by linarith)
    (show 0 ≤ h by linarith)
  linarith

theorem signed_shift {G : Type*} [AddCommGroup G] (I : G →+ G)
    (ii : ∀ P, I (I P) = -P) (P S : G) (fixS : I S = S)
    (hs : (2:ℤ) • S = 0) (a b r s : ℤ) (par : (r+s)%2=1) :
    let Q := a • P + b • I P - S
    r • Q + s • I Q =
      (a*r-b*s) • P + (a*s+b*r) • I P - S := by
  dsimp
  have k := Dependence.odd_on_two (r+s) S hs par
  rw [add_zsmul] at k
  simp only [map_sub,map_add,map_zsmul,ii,fixS,smul_sub,smul_add,
    smul_neg,mul_zsmul,sub_zsmul,add_zsmul]
  rw [smul_comm a r P,smul_comm b s P,smul_comm a s (I P),smul_comm b r (I P)]
  calc
    _ = r • (a • P) - s • (b • P) + (s • (a • I P) + r • (b • I P)) -
      (r • S+s • S) := by abel
    _ = _ := by rw [k]; abel

def f5 (a b : ℚ) := 5*a^4-2*a^2*b^2+b^4

theorem twist5 {x y d : ℚ} (h : f5 x 1=d*y^2) :
    (5*d^2*x*y)^2=(5*d*x^2)^3-2*d*(5*d*x^2)^2+5*d^2*(5*d*x^2) := by
  unfold f5 at h
  linear_combination -25*d^3*x^2*h

theorem pair5 (x : ℚ) :
    f5 (1-x) (1+x)*f5 (1+x) (1-x)=16*((1+x^2)^4+64*x^4) := by
  unfold f5
  ring

theorem mod_five : ∀ a b : ZMod 5, a ≠ 0 ∨ b ≠ 0 →
    a^4+4*a^2*b^2-16*b^4 ≠ 0 ∧ a^4-4*a^2*b^2-16*b^4 ≠ 0 := by decide

def norm17 (a b : ℚ) :=
  a^16+24*a^14*b^2+524*a^12*b^4-1400*a^10*b^6+886*a^8*b^8-
  408*a^6*b^10+748*a^4*b^12-136*a^2*b^14+17*b^16

theorem rel_norm {K : Type*} [Field K] (i t z : K)
    (ht : t^2=1-4*i) (hi : i^2= -1) :
    (z^2+(6*i*t+10*i+6)*z+(2*i+4)*t-2*i+9)*
    (z^2+(-6*i*t+10*i+6)*z+(-2*i-4)*t-2*i+9) =
    z^4+(12+20*i)*z^3+(-10-28*i)*z^2+(-20+12*i)*z+1-4*i := by
  ring_nf
  simp only [show t ^ 2 = 1 - 4*i from ht,hi]
  ring_nf
  simp only [hi]
  ring

theorem curve_point {K : Type*} [CommRing K] {A C z y : K}
    (hy : y^2=z^4+A*z^2+C) :
    (z*y)^2=(z^2)^3+A*(z^2)^2+C*(z^2) := by
  linear_combination z^2*hy

theorem four_one (x : ℚ) :
    (x^8+20*x^6-26*x^4+20*x^2+1)^2 -
      x*(4*(4*x*(1-x^2))*((1+x^2)^4-(4*x*(1-x^2))^2)*(1+x^2)^2)
      = norm17 1 x := by
  unfold norm17
  ring

set_option maxHeartbeats 1500000 in
theorem five_three (x : ℚ) :
    65536 * (((1+6*x^2-3*x^4)*(5*x^4-2*x^2+1)*
      (x^8-12*x^6-26*x^4+52*x^2+1))^2 -
      (x*(3-6*x^2-x^4)*(x^4-2*x^2+5)*(x^8+52*x^6-26*x^4-12*x^2+1))^2)
    = (1-x^2)*norm17 (1-x) (1+x)*norm17 (1+x) (1-x) := by
  unfold norm17
  ring

/-- Ordered positive coprime indices in the two parity regimes. -/
theorem lower_min (a b : ℕ) (ha : a%2=1) (hb : b%2=1)
    (hlt : b < a) (h3 : (a,b) ≠ (3,1)) (h5 : (a,b) ≠ (5,1))
    (h53 : (a,b) ≠ (5,3)) (h71 : (a,b) ≠ (7,1)) : 58 ≤ a^2+b^2 := by
  by_cases h : a ≥ 8
  · have e:=Nat.pow_le_pow_left h 2
    norm_num at e
    omega
  simp only [ne_eq, Prod.mk.injEq] at h3 h5 h53 h71
  have r : a=7 ∧ 3 ≤ b := by omega
  have e:=Nat.pow_le_pow_left r.2 2
  rw [r.1]
  norm_num at *
  omega

theorem high_min (a b : ℕ) (ha : a%2 ≠ b%2) (hp : 0 < b)
    (hlt : b < a) (h2 : (a,b) ≠ (2,1)) (h32 : (a,b) ≠ (3,2))
    (h41 : (a,b) ≠ (4,1)) (h43 : (a,b) ≠ (4,3)) : 29 ≤ a^2+b^2 := by
  simp only [ne_eq, Prod.mk.injEq] at h2 h32 h41 h43
  have r : 6 ≤ a ∨ a=5 ∧ 2 ≤ b := by omega
  rcases r with h|⟨h,g⟩
  · have e:=Nat.pow_le_pow_left h 2
    norm_num at e
    omega
  · have e:=Nat.pow_le_pow_left g 2
    rw [h]
    norm_num at *
    omega

/-- The exact cross cancellation restores the scale lost on reducing x/D. -/
theorem body_height {D g c v : ℝ}
    (h : 2*(D-g)=c+v-2*g) : c+v=2*D := by linarith

theorem canonical_cost {D c v x y h : ℝ} (hd : c+v=2*D)
    (hc : |c-2*x*h| ≤ 2/3) (hv : |v-2*y*h| ≤ 2/3) :
    |D-(x+y)*h| ≤ 2/3 := by
  rw [abs_le] at *
  constructor <;> linarith

/-- k is the odd part of the primitive index norm. -/
theorem odd_cost {k u h L : ℝ} (hk : 0 ≤ k)
    (cost : (u-2/3 ≤ 2*h ∧ (2*k)*h ≤ L+2/3) ∨
            (2*u-2/3 ≤ 2*h ∧ k*h ≤ L+2/3)) :
    k*(u-2/3) ≤ L+2/3 := by
  rcases cost with ⟨p,q⟩|⟨p,q⟩ <;> nlinarith [mul_le_mul_of_nonneg_left p hk]

theorem log_floor : (2:ℕ)^41 ≤ 5^18 := by norm_num

theorem seed_bin {u L k j : ℝ} (hu : 41/18 ≤ u)
    (cost : k*(u-2/3) ≤ L+2/3) (start : 29+18*j ≤ k) (hj : 0 ≤ j) :
    u ≤ 1+L/29-j := by
  nlinarith [mul_le_mul_of_nonneg_right start (show 0 ≤ u-2/3 by linarith),
    mul_le_mul_of_nonneg_left hu hj]

theorem odd_transform {a b r s : ℝ} (hr : 2*r=a+b) (hs : 2*s=a-b) :
    2*(r^2+s^2)=a^2+b^2 := by
  nlinarith [congrArg (fun x => x^2) hr,congrArg (fun x => x^2) hs]

theorem parity_grid {ev od V : ℝ} (h : (ev+od)^2 ≤ V) : ev*od ≤ V/4 := by
  nlinarith [sq_nonneg (ev-od)]

noncomputable def budget (j : ℕ) (T : ℝ) := (48+27*(j:ℝ)/2)*T/2^j

theorem bin_budget (j : ℕ) (T : ℝ) :
    3*((46+18*(j:ℝ))/4)*((2*T/2^j)/4) = budget j T - budget (j+1) T := by
  unfold budget
  push_cast
  rw [pow_succ]
  ring

theorem total (n : ℕ) {T : ℝ} (ht : 0 ≤ T) (records : ℕ → ℝ)
    (hb : ∀ j, records j ≤ 3*((46+18*(j:ℝ))/4)*((2*T/2^j)/4)) :
    ∑ j ∈ Finset.range n, records j ≤ 48*T := by
  calc
    _ ≤ ∑ j ∈ Finset.range n, (budget j T - budget (j+1) T) := by
      apply Finset.sum_le_sum
      intro j _
      rw [← bin_budget]
      exact hb j
    _ = budget 0 T - budget n T := Finset.sum_range_sub' (fun j => budget j T) n
    _ ≤ 48*T := by
      have h : 0 ≤ budget n T := by unfold budget; positivity
      have h0 : budget 0 T = 48*T := by simp [budget]
      linarith

#print axioms two_signs
#print axioms signed_shift
#print axioms smaller_body
#print axioms rel_norm
#print axioms four_one
#print axioms five_three
#print axioms lower_min
#print axioms high_min
#print axioms canonical_cost
#print axioms odd_cost
#print axioms seed_bin
#print axioms total
end Cuboid.NormDescent
