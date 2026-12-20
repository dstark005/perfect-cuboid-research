import CuboidFiniteness
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Data.Nat.Choose.Bounds

/-!
An efficient set of chart generators, and the arithmetic end of the
conditional height bound. Geometry and the external height inequalities
are separate inputs. See research/cuboid_explicit_cutoff.md.
-/

namespace Cuboid.Explicit

/-- Twice the missing length in a normalized chart. No variable denominators. -/
def recoverTwice {R : Type*} [CommRing R] (u w A B C : R) : R :=
  2*A*(A^2-u^2-w^2) - B*(B^2-w^2) - C*(C^2+1-2*u^2-w^2)
    - 4*(1-u^2)*(2*A-B-C)

theorem chart_recovery {R : Type*} [CommRing R] {u v w c p q : R}
    (hv : v^2 = 1-u^2) (hc : c^2 = 1+w^2)
    (hp : p^2 = v^2+w^2) (hq : q^2 = u^2+w^2) :
    recoverTwice u w (v+c) (v+p) (v+q) = 2*v := by
  have ha : (v+c)^2-u^2-w^2 = 2*v*(v+c) := by linear_combination hc - hv
  have hb : (v+p)^2-w^2 = 2*v*(v+p) := by linear_combination hp
  have hd : (v+q)^2+1-2*u^2-w^2 = 2*v*(v+q) := by linear_combination hq - hv
  unfold recoverTwice
  rw [ha, hb, hd, ← hv]
  linear_combination 2*v*(2*hc - hp - hq - hv)

/-- Denominator cancellation needs only the sphere equation and primitivity. -/
theorem square_divides_product {x y z D i j k : ℤ}
    (prim : PrimitiveEdges x y z) (sphere : x^2+y^2+z^2 = D^2)
    (hi : D ∣ i*x) (hj : D ∣ j*y) (hk : D ∣ k*z) :
    D^2 ∣ i*j*k := by
  obtain ⟨r,s,t,hrs⟩ := primitive_combination prim
  have hxy : D^2 ∣ i*j*k*(x*y) := by
    rw [sq, show i*j*k*(x*y) = (i*x)*(j*y)*k by ring]
    exact dvd_mul_of_dvd_left (mul_dvd_mul hi hj) _
  have hxz : D^2 ∣ i*j*k*(x*z) := by
    rw [sq, show i*j*k*(x*z) = (i*x)*(k*z)*j by ring]
    exact dvd_mul_of_dvd_left (mul_dvd_mul hi hk) _
  have hyz : D^2 ∣ i*j*k*(y*z) := by
    rw [sq, show i*j*k*(y*z) = (j*y)*(k*z)*i by ring]
    exact dvd_mul_of_dvd_left (mul_dvd_mul hj hk) _
  let A := (3*r^2*s-s^3)*x+(3*r*s^2-r^3)*y+6*r*s*t*z
  let B := (3*r^2*t-t^3)*x+(3*r*t^2-r^3)*z
  let C := (3*s^2*t-t^3)*y+(3*s*t^2-s^3)*z
  have he : i*j*k = D^2*(i*j*k*(r^3*x+s^3*y+t^3*z)) +
      i*j*k*(x*y)*A + i*j*k*(x*z)*B + i*j*k*(y*z)*C := by
    calc
      _ = i*j*k*(x*r+y*s+z*t)^3 := by rw [hrs]; ring
      _ = _ := by rw [← sphere]; dsimp [A,B,C]; ring
  exact he.symm ▸ dvd_add (dvd_add (dvd_add (dvd_mul_right _ _)
    (dvd_mul_of_dvd_left hxy A)) (dvd_mul_of_dvd_left hxz B)) (dvd_mul_of_dvd_left hyz C)

private theorem ratio_den {x D : ℤ} (hd : 0 < D) :
    D ∣ (((x : ℚ)/D).den : ℤ)*x := by
  let q : ℚ := (x : ℚ)/D
  have e : (q.num : ℚ) / q.den = (x : ℚ)/D := Rat.num_div_den q
  have h := (div_eq_div_iff (by exact_mod_cast q.den_pos.ne') (by exact_mod_cast hd.ne')).mp e
  have h' : q.num * D = x * (q.den : ℤ) := by exact_mod_cast h
  exact ⟨q.num, by change (q.den : ℤ)*x = D*q.num; rw [mul_comm, ← h', mul_comm]⟩

theorem body_square_le_denominators (p : PrimitiveBox) :
    p.D^2 ≤ ((normalizeBox p).x.den : ℤ) * (normalizeBox p).y.den * (normalizeBox p).z.den := by
  obtain ⟨_,_,_,_,_,_,hd,_,_,_,hs⟩ := p.perfect
  have a := (normalizeBox p).x.den_pos
  have b := (normalizeBox p).y.den_pos
  have c := (normalizeBox p).z.den_pos
  exact Int.le_of_dvd (by positivity) (square_divides_product p.primitive hs
    (ratio_den hd) (ratio_den hd) (ratio_den hd))

/-- Surface bound, or the exceptional-curve estimate for each edge.
This hypothesis is deliberately visible in the final theorem. -/
def HeightAlternative (S H : ℕ) : Prop := ∀ p : PrimitiveBox,
  Real.log (p.D : ℝ) ≤ S ∨
    (Real.log ((normalizeBox p).x.den : ℝ) ≤ H ∧
     Real.log ((normalizeBox p).y.den : ℝ) ≤ H ∧
     Real.log ((normalizeBox p).z.den : ℝ) ≤ H)

theorem log_square_bound (S H : ℕ) (alt : HeightAlternative S H) (p : PrimitiveBox) :
    Real.log ((p.D : ℝ)^2) ≤ (max (2*S) (3*H) : ℕ) := by
  rcases alt p with hs | ⟨hx,hy,hz⟩
  · apply le_trans _ (Nat.cast_le.mpr (le_max_left (2*S) (3*H)))
    rw [Real.log_pow]
    push_cast
    linarith
  · apply le_trans _ (Nat.cast_le.mpr (le_max_right (2*S) (3*H)))
    have hd := p.perfect.2.2.2.2.2.2.1
    have a := (normalizeBox p).x.den_pos
    have b := (normalizeBox p).y.den_pos
    have c := (normalizeBox p).z.den_pos
    have hu : (p.D : ℝ)^2 ≤ ((normalizeBox p).x.den : ℝ) *
        (normalizeBox p).y.den * (normalizeBox p).z.den := by
      exact_mod_cast body_square_le_denominators p
    apply le_trans (Real.log_le_log (by positivity) hu)
    rw [Real.log_mul (by positivity) (by positivity), Real.log_mul (by positivity) (by positivity)]
    push_cast
    linarith

def integerBound (S H : ℕ) : ℕ := Nat.sqrt (3 ^ max (2*S) (3*H))

private theorem body_le_sqrt {D : ℤ} {n : ℕ} (hd : 0 < D)
    (h : Real.log ((D : ℝ)^2) ≤ n) : D ≤ (Nat.sqrt (3^n) : ℤ) := by
  have ht : (1 : ℝ) ≤ Real.log 3 := by
    have h₁ := Real.log_le_sub_one_of_pos (show (0 : ℝ) < ((6:ℝ)/5)⁻¹ by norm_num)
    rw [Real.log_inv] at h₁
    have h₂ := Real.log_le_log (show (0:ℝ) < (6/5 : ℝ)^6 by norm_num)
      (show (6/5 : ℝ)^6 ≤ 3 by norm_num)
    rw [Real.log_pow] at h₂
    norm_num at h₁ h₂
    linarith
  have hlog : Real.log ((D : ℝ)^2) ≤ Real.log ((3 : ℝ)^n) := by
    rw [Real.log_pow (3 : ℝ)]
    exact h.trans (le_mul_of_one_le_right (by positivity) ht)
  have hr := (Real.log_le_log_iff (by positivity) (by positivity)).mp hlog
  have hn : (D.toNat)^2 ≤ (3 : ℕ)^n := by
    have hi : D^2 ≤ (3 : ℤ)^n := by exact_mod_cast hr
    have hi' : (D.toNat : ℤ)^2 ≤ (3 : ℤ)^n := by rwa [Int.toNat_of_nonneg hd.le]
    exact_mod_cast hi'
  have he : D.toNat ≤ Nat.sqrt (3^n) := Nat.le_sqrt.mpr (by rwa [← sq])
  omega

theorem cutoff_from_heights (S H : ℕ) (alt : HeightAlternative S H) :
    (∀ p : PrimitiveBox, p.D ≤ (integerBound S H : ℤ)) ∧
    (BoundedWitness (integerBound S H) ↔ ExistsPerfect) := by
  have hb (p : PrimitiveBox) : p.D ≤ (integerBound S H : ℤ) :=
    body_le_sqrt p.perfect.2.2.2.2.2.2.1 (log_square_bound S H alt p)
  exact ⟨hb, finite_search_of_primitive_body_bound (integerBound S H)
    (fun x y z a b c d hp hprim => hb ⟨x,y,z,a,b,c,d,hp,hprim⟩)⟩

/-- All constants are symbolic. Never evaluate the tower or the search by reduction. -/
def tower : ℕ → ℕ → ℕ
  | 0, n => n
  | k+1, n => 2 ^ tower k n

def L : ℕ := tower 5 (10^16 * 9^5)
def projectionRows (l : ℕ) : ℕ := Nat.choose (l+10) 6
def coefficientBudget (l : ℕ) : ℕ :=
  let r := projectionRows l
  let a := r*(r+2*l+(16*l)^2+20)
  a+(a+3)*r*(r+2)+4

def planeHeight (δ W : ℕ) : ℕ :=
  (15*δ)^(2*10^9)*(1+W)+(15*δ)^(4*10^16)

def exceptionalHeight (l : ℕ) : ℕ :=
  let r := projectionRows l
  let w := coefficientBudget l
  max w (max (planeHeight (16*l) w) (2*r*(w+6*r+10)))

def cutoff : ℕ := integerBound (32*L^2) (exceptionalHeight L)

theorem global_cutoff (alt : HeightAlternative (32*L^2) (exceptionalHeight L)) :
    (∀ p : PrimitiveBox, p.D ≤ (cutoff : ℤ)) ∧ (BoundedWitness cutoff ↔ ExistsPerfect) :=
  cutoff_from_heights _ _ alt

#print axioms chart_recovery
#print axioms square_divides_product
#print axioms body_square_le_denominators
#print axioms log_square_bound
#print axioms global_cutoff

/-- At a node above p=0 the two available rows cannot both miss
the same tangent direction. The unsquared sign matters in the first case. -/
theorem deleted_directions_incompatible {K : Type*} [Field K] [CharZero K]
    {A B C D : K} (hB : B ≠ 0) (hD : D ≠ 0)
    (hr : 3*A = 4*B) (hq : 4*C = -3*D)
    (node : A*C = B*D ∨ A*D = -(C*B)) : False := by
  apply mul_ne_zero hB hD
  rcases node with h | h
  · linear_combination (C/6)*hr + (B/6)*hq - (1/2)*h
  · linear_combination (-4*D/7)*hr + (-3*B/7)*hq + (12/7)*h

#print axioms deleted_directions_incompatible

/- The following comparison is symbolic throughout. The degrees of the
polynomial bounds are evaluated, never the tower itself. -/
private def Fits (l a i : ℕ) : Prop := a ≤ l^i

section
variable {l a b i j : ℕ}

private theorem Fits.prod (ha : Fits l a i) (hb : Fits l b j) :
    Fits l (a*b) (i+j) := by
  unfold Fits at *
  rw [pow_add]
  exact Nat.mul_le_mul ha hb

private theorem Fits.power (ha : Fits l a i) (k : ℕ) : Fits l (a^k) (i*k) := by
  unfold Fits at *
  rw [pow_mul]
  exact Nat.pow_le_pow_left ha k

private theorem Fits.larger (ha : Fits l a i) (hb : Fits l b j) (hl : 2 ≤ l) :
    Fits l (max a b) (max i j) := by
  unfold Fits at *
  have hp : 0 < l := by omega
  exact max_le (ha.trans (Nat.pow_le_pow_right hp (le_max_left _ _)))
    (hb.trans (Nat.pow_le_pow_right hp (le_max_right _ _)))

private theorem Fits.plus (ha : Fits l a i) (hb : Fits l b j) (hl : 2 ≤ l) :
    Fits l (a+b) (max i j+1) := by
  have hm : max a b ≤ l^(max i j) := ha.larger hb hl
  unfold Fits
  rw [pow_succ]
  exact le_trans (show a+b ≤ l^(max i j)*2 by omega) (Nat.mul_le_mul_left _ hl)

end

private theorem exponent_bound (l : ℕ) (hl : 240 ≤ l) :
    2 * max (2*(32*l^2)) (3*exceptionalHeight l) ≤ l^(10^17) := by
  have h2 : 2 ≤ l := by omega
  have c (k : ℕ) (hk : k ≤ 240) : Fits l k 1 := by
    unfold Fits
    rw [pow_one]
    exact hk.trans hl
  have hl1 : Fits l l 1 := by simp [Fits]
  have two := c 2 (by decide)
  have three := c 3 (by decide)
  have ten := c 10 (by decide)
  have delta := (c 16 (by decide)).prod hl1
  have rows : Fits l (projectionRows l) 12 :=
    (Nat.choose_le_pow (l+10) 6).trans ((hl1.plus ten h2).power 6)
  have hA := rows.prod (((rows.plus (two.prod hl1) h2).plus (delta.power 2) h2).plus
    (c 20 (by decide)) h2)
  have hW := (hA.plus (((hA.plus three h2).prod rows).prod (rows.plus two h2)) h2).plus
    (c 4 (by decide)) h2
  have base : Fits l (15*(16*l)) 2 := by
    rw [← Nat.mul_assoc]
    exact (c 240 (by decide)).prod hl1
  have plane := ((base.power (2*10^9)).prod ((c 1 (by decide)).plus hW h2)).plus
    (base.power (4*10^16)) h2
  have res := (two.prod rows).prod
    ((hW.plus ((c 6 (by decide)).prod rows) h2).plus ten h2)
  have exceptional := hW.larger (plane.larger res h2) h2
  have surface := two.prod ((c 32 (by decide)).prod (hl1.power 2))
  have h := two.prod (surface.larger (three.prod exceptional) h2)
  unfold Fits at h
  exact h.trans (Nat.pow_le_pow_right (by omega) (by decide))

private theorem seed_le_tower (k n : ℕ) : n ≤ tower k n := by
  induction k with
  | zero => exact le_rfl
  | succ k ih =>
    rw [tower]
    exact ih.trans Nat.lt_two_pow_self.le

private theorem tower_strict (k n : ℕ) : tower k n < tower k (n+1) := by
  induction k with
  | zero => exact Nat.lt_succ_self n
  | succ k ih =>
    rw [tower, tower]
    exact Nat.pow_lt_pow_right (by decide) ih

private theorem lift_seed (n : ℕ) (hn : 240 ≤ n) :
    (tower 5 n)^(10^17) < tower 5 (n+1) := by
  have hgap : tower 3 n + 60 ≤ tower 3 (n+1) := by
    have h : 2^(tower 2 n + 1) ≤ 2^tower 2 (n+1) :=
      Nat.pow_le_pow_right (by decide) (tower_strict 2 n)
    rw [pow_succ] at h
    have hl := seed_le_tower 3 n
    change n ≤ 2^tower 2 n at hl
    change 2^tower 2 n + 60 ≤ 2^tower 2 (n+1)
    omega
  have h₄ : tower 4 n * 10^17 < tower 4 (n+1) := by
    have h := Nat.pow_le_pow_right (show 0 < 2 by decide) hgap
    rw [pow_add] at h
    exact lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_left (show 10^17 < 2^60 by decide)
      (show 0 < 2^tower 3 n by positivity)) h
  rw [show 5 = 4+1 from rfl, tower, tower, ← pow_mul]
  exact Nat.pow_lt_pow_right (by decide) h₄

theorem tower_comparison (n : ℕ) (hn : 240 ≤ n) :
    integerBound (32*(tower 5 n)^2) (exceptionalHeight (tower 5 n)) < tower 6 (n+1) := by
  have he := exponent_bound (tower 5 n) (hn.trans (seed_le_tower 5 n))
  have hlt := lt_of_le_of_lt he (lift_seed n hn)
  let j := max (2*(32*(tower 5 n)^2)) (3*exceptionalHeight (tower 5 n))
  calc
    _ ≤ 3^j := Nat.sqrt_le_self _
    _ ≤ (2^2)^j := Nat.pow_le_pow_left (by decide) _
    _ = 2^(2*j) := (pow_mul 2 2 j).symm
    _ < 2^tower 5 (n+1) := Nat.pow_lt_pow_right (by decide) hlt
    _ = _ := rfl

theorem explicit_tower_bound (alt : HeightAlternative (32*L^2) (exceptionalHeight L)) :
    ∀ p : PrimitiveBox, p.D < (tower 6 590490000000000000001 : ℤ) := by
  have h := tower_comparison (10^16*9^5) (by decide)
  rw [show (10:ℕ)^16*9^5+1 = 590490000000000000001 by decide] at h
  intro p
  have hb := (global_cutoff alt).1 p
  unfold cutoff L at hb
  exact lt_of_le_of_lt hb (Int.ofNat_lt.mpr h)

#print axioms tower_comparison
#print axioms explicit_tower_bound

end Cuboid.Explicit
