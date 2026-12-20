import CuboidRotationRanks
import Mathlib.NumberTheory.Padics.PadicVal.Basic
import Mathlib.Data.Nat.Factorization.Basic

/-! A common frame for all four rational-half tests.
See research/cuboid_reciprocal_frame.md. -/
namespace Cuboid.ReciprocalFrame

variable {K : Type*} [Field K]

def quad (a b c d : K) := (a+b+c+d)^2-2*(a^2+b^2+c^2+d^2)
def harm (a b c d : K) := a*b*c+a*b*d+a*c*d+b*c*d

theorem transform (a b c d : K) :
    (a+b+c+d)^2-(a+b-c-d)^2-(a-b+c-d)^2-(a-b-c+d)^2 =
      2*quad a b c d ∧
    8*harm a b c d = (a+b+c+d)*quad a b c d +
      (a+b-c-d)*(a-b+c-d)*(a-b-c+d) := by
  unfold quad harm
  constructor <;> ring

theorem row_relation {a b c d : K} (hq : quad a b c d=1) (he : harm a b c d=0) :
    ((a+b-c-d)*(a-b+c-d)*(a-b-c+d))^2 =
    (a+b-c-d)^2+(a-b+c-d)^2+(a-b-c+d)^2+2 := by
  obtain ⟨h,k⟩ := transform a b c d
  rw [hq] at h k
  rw [he] at k
  have e : (a+b-c-d)*(a-b+c-d)*(a-b-c+d)= -(a+b+c+d) := by
    linear_combination -k
  rw [e]
  linear_combination h

theorem unit_sum {x y z : K}
    (hx : 1+x^2 ≠ 0) (hy : 1+y^2 ≠ 0) (hz : 1+z^2 ≠ 0) :
    1/(1+x^2)+1/(1+y^2)+1/(1+z^2)=1 ↔
    (x*y*z)^2=x^2+y^2+z^2+2 := by
  field_simp
  constructor <;> intro h <;> linear_combination -h

theorem forward {x y z : ℚ} (h : (x*y*z)^2=x^2+y^2+z^2+2) :
    let a := (-x*y*z+x+y+z)/4
    let b := (-x*y*z+x-y-z)/4
    let c := (-x*y*z-x+y-z)/4
    let d := (-x*y*z-x-y+z)/4
    quad a b c d=1 ∧ harm a b c d=0 ∧
      a*b*c*d= -((1+x^2)*(1+y^2)*(1+z^2))/64 := by
  dsimp
  unfold quad harm
  refine ⟨?_, ?_, ?_⟩
  · linear_combination h/2
  · linear_combination -(x*y*z/16)*h
  · linear_combination ((x^2*y^2*z^2-x^2-y^2-z^2-2)/256)*h

theorem pair {a b c d : K} (hq : quad a b c d=1) (he : harm a b c d=0) :
    1+(a+b-c-d)^2 = 4*(a*b+c*d) ∧
    (1+(a+b-c-d)^2)*(a+b)=4*(a+b-c-d)*(a*b) := by
  unfold quad at hq
  unfold harm at he
  constructor
  · linear_combination -hq
  · linear_combination -(a+b)*hq + 4*he

theorem pair_sum {a b c d : K} (hq : quad a b c d=1) (he : harm a b c d=0)
    (ha : a ≠ 0) (hb : b ≠ 0) (hu : 1+(a+b-c-d)^2 ≠ 0) :
    1/a+1/b = 4*(a+b-c-d)/(1+(a+b-c-d)^2) := by
  rw [div_add_div _ _ ha hb, div_eq_div_iff (mul_ne_zero ha hb) hu]
  linear_combination (pair hq he).2

theorem combined_norm {a b c d : K} (hq : quad a b c d=1) (he : harm a b c d=0) :
    16*(1+a^2)*(1+b^2)*(1+c^2)*(1+d^2) =
      (4*a*b*c*d+3-(a+b+c+d)^2)^2+16*(a+b+c+d)^2 := by
  have e : (1+a^2)*(1+b^2)*(1+c^2)*(1+d^2) =
      (a*b*c*d+1-(a*b+a*c+a*d+b*c+b*d+c*d))^2+
      (a+b+c+d-harm a b c d)^2 := by unfold harm; ring
  have f : 4*(a*b+a*c+a*d+b*c+b*d+c*d)=(a+b+c+d)^2+1 := by
    unfold quad at hq
    linear_combination hq
  rw [he] at e
  linear_combination 16*e -
    (4*a*b*c*d+4-4*(a*b+a*c+a*d+b*c+b*d+c*d)+
     (4*a*b*c*d+3-(a+b+c+d)^2))*f

theorem reciprocal_half {r t d : ℚ} (h : 2*r*t=1) (hd : d=1+4*t^2) :
    (∃ X Y : ℚ, Y ≠ 0 ∧ Y^2=X*(X-1)*(X-d) ∧
      (X^2-d)^2=4*d*Y^2) ↔ IsSquare (1+r^2) := by
  have ht : t ≠ 0 := by intro e; rw [e] at h; norm_num at h
  have hr : r ≠ 0 := by intro e; rw [e] at h; norm_num at h
  have e : d*r^2=1+r^2 := by linear_combination r^2*hd+(2*r*t+1)*h
  rw [Cuboid.RotationForcing.half_iff ht hd, ← e]
  constructor
  · rintro ⟨u, hu⟩
    exact ⟨u*r, by rw [hu]; ring⟩
  · rintro ⟨u, hu⟩
    exact ⟨u/r, by rw [div_mul_div_comm,eq_div_iff (mul_ne_zero hr hr)]; linear_combination hu⟩

#print axioms row_relation
#print axioms unit_sum
#print axioms forward
#print axioms pair_sum
#print axioms combined_norm
#print axioms reciprocal_half


/-- An absolute square numerator gives even strictly positive valuations. -/
def Good (x : ℚ) : Prop := x ≠ 0 ∧ IsSquare x.num.natAbs

variable {p : ℕ} [hp : Fact p.Prime]

theorem positive_even {x : ℚ} (hx : Good x) (hv : 0 < padicValRat p x) :
    Even (padicValRat p x) := by
  change 0 < (padicValNat p x.num.natAbs : ℤ) - padicValNat p x.den at hv
  have ht : p ∣ x.num.natAbs := dvd_of_one_le_padicValNat (by omega)
  have hd : ¬ p ∣ x.den := by
    intro e
    have h := Nat.dvd_gcd ht e
    rw [x.reduced.gcd_eq_one] at h
    exact hp.out.not_dvd_one h
  change Even ((padicValNat p x.num.natAbs : ℤ) - padicValNat p x.den)
  obtain ⟨u, hu⟩ := hx.2
  have hnu : u ≠ 0 := by
    intro he
    rw [he,zero_mul] at hu
    exact hx.1 (Rat.num_eq_zero.mp (Int.natAbs_eq_zero.mp hu))
  rw [padicValNat.eq_zero_of_not_dvd hd, hu, padicValNat.mul hnu hnu]
  exact ⟨padicValNat p u, by simp⟩

theorem val_four (p : ℕ) [hp : Fact p.Prime] : padicValRat p 4 ≤ 2 := by
  have e : (4 : ℚ) = ((2 : ℕ) : ℚ)^2 := by norm_num
  rw [e, padicValRat.pow (by norm_num : ((2 : ℕ) : ℚ) ≠ 0)]
  by_cases h : p = 2
  · subst p
    rw [padicValRat.self (by decide : 1 < 2)]
    norm_num
  · rw [padicValRat.of_nat, padicValNat.eq_zero_of_not_dvd
        (mt (Nat.prime_dvd_prime_iff_eq hp.out Nat.prime_two).mp h)]
    norm_num

/-- If an inverse pair has an odd-order pole, both entries themselves
must have strictly higher valuation. -/
theorem high_pair {a b : ℚ} {n : ℤ} (ha : Good a) (hb : Good b)
    (hn : 0 < n) (ho : ¬ Even n) (hs : padicValRat p (a⁻¹+b⁻¹) = -n) :
    2*n+2 ≤ padicValRat p (a*b) := by
  have hz : a⁻¹+b⁻¹ ≠ 0 := by
    intro e
    rw [e,padicValRat.zero] at hs
    omega
  have hu := padicValRat.min_le_padicValRat_add (p := p) hz
  rw [hs, padicValRat.inv, padicValRat.inv] at hu
  have hna : padicValRat p a ≠ n := by
    intro e
    exact ho (e ▸ positive_even ha (by omega) : Even n)
  have hnb : padicValRat p b ≠ n := by
    intro e
    exact ho (e ▸ positive_even hb (by omega) : Even n)
  have he : padicValRat p a = padicValRat p b := by
    by_contra h
    have h' : padicValRat p a⁻¹ ≠ padicValRat p b⁻¹ := by
      rw [padicValRat.inv,padicValRat.inv]; omega
    have hh := padicValRat.add_eq_min hz (inv_ne_zero ha.1) (inv_ne_zero hb.1) h'
    rw [hs,padicValRat.inv,padicValRat.inv] at hh
    omega
  rw [padicValRat.mul ha.1 hb.1]
  omega

/-- An odd positive valuation in a row norm is impossible at *every*
prime, including 2. The coordinates a,b,c,d here are 4r. -/
theorem row_even {a b c d h : ℚ} (ha : Good a) (hb : Good b) (hc : Good c) (hd : Good d)
    (hpairs : a*b+c*d=4*(1+h^2))
    (hs : a⁻¹+b⁻¹=h/(1+h^2)) (ht : c⁻¹+d⁻¹= -(h/(1+h^2))) :
    Even (padicValRat p (1+h^2)) := by
  have hu : 1+h^2 ≠ 0 := by positivity
  by_cases hz : h=0
  · simp [hz]
  have hw := padicValRat.pow (p := p) (k := 2) hz
  norm_num at hw
  by_cases hv : padicValRat p h ≠ 0
  · have he : padicValRat p (1:ℚ) ≠ padicValRat p (h^2) := by
      rw [padicValRat.one,hw]; omega
    rw [padicValRat.add_eq_min hu one_ne_zero (pow_ne_zero 2 hz) he,
        padicValRat.one, hw]
    rcases min_choice (0:ℤ) (2*padicValRat p h) with h1 | h1
    · rw [h1]; exact ⟨0, by ring⟩
    · rw [h1]; exact ⟨padicValRat p h, by ring⟩
  push Not at hv
  have hn := padicValRat.min_le_padicValRat_add (p := p) hu
  rw [padicValRat.one,hw,hv] at hn
  by_contra ho
  have hn' : 0 < padicValRat p (1+h^2) := by
    have he : padicValRat p (1+h^2) ≠ 0 := by intro h0; exact ho ⟨0, by omega⟩
    omega
  have h1 := high_pair (p := p) ha hb hn' ho (by rw [hs,padicValRat.div hz hu,hv,zero_sub])
  have h2 := high_pair (p := p) hc hd hn' ho
    (by rw [ht,padicValRat.neg,padicValRat.div hz hu,hv,zero_sub])
  have hnz : a*b+c*d ≠ 0 := by rw [hpairs]; positivity
  have h3 := padicValRat.min_le_padicValRat_add (p := p) hnz
  rw [hpairs,padicValRat.mul (by norm_num : (4:ℚ) ≠ 0) hu] at h3
  have h4 := val_four p
  omega

#print axioms row_even


theorem square_of_even {q : ℚ} (hq : 0 < q)
    (he : ∀ p : ℕ, p.Prime → Even (padicValRat p q)) : IsSquare q := by
  let n := q.num.natAbs*q.den
  have hd : (q.den : ℚ) ≠ 0 := by exact_mod_cast q.den_nz
  have h : (n : ℚ) = q * (q.den : ℚ)^2 := by
    have hu : (q.num.natAbs : ℚ) = q.num := by
      rw [← Int.cast_natCast, Int.natAbs_of_nonneg (Rat.num_nonneg.mpr hq.le)]
    dsimp [n]
    rw [Nat.cast_mul,hu, (div_eq_iff hd).mp (Rat.num_div_den q)]
    ring
  have hn : n ≠ 0 := by
    have h' : (n : ℚ) ≠ 0 := by rw [h]; exact mul_ne_zero hq.ne' (pow_ne_zero 2 hd)
    exact_mod_cast h'
  have ev : ∀ p ∈ n.primeFactors, n.factorization p = n.factorization p / 2 +
      n.factorization p / 2 := by
    intro p hp
    have hp' := Nat.prime_of_mem_primeFactors hp
    letI : Fact p.Prime := ⟨hp'⟩
    have u := congrArg (padicValRat p) h
    rw [padicValRat.of_nat, padicValRat.mul hq.ne' (pow_ne_zero 2 hd),
        padicValRat.pow hd] at u
    obtain ⟨m, hm⟩ := he p hp'
    rw [Nat.factorization_def n hp']
    norm_num at u
    omega
  have sq : IsSquare n := by
    refine ⟨∏ p : n.primeFactors, (p : ℕ) ^ (n.factorization p / 2), ?_⟩
    calc
      n = ∏ p : n.primeFactors, (p : ℕ) ^ (n.factorization p) :=
        Nat.prod_pow_primeFactors_factorization hn
      _ = _ := by
        rw [← Finset.prod_mul_distrib]
        apply Finset.prod_congr rfl
        intro p _
        rw [← pow_add, ← ev p p.property]
  obtain ⟨u,hu⟩ := sq
  refine ⟨(u : ℚ)/q.den, ?_⟩
  rw [div_mul_div_comm,eq_div_iff (mul_ne_zero hd hd), ← Nat.cast_mul u u, ← hu, h]
  ring

theorem row_square {a b c d : ℚ} (hq : quad a b c d=1) (he : harm a b c d=0)
    (ha : Good (4*a)) (hb : Good (4*b)) (hc : Good (4*c)) (hd : Good (4*d)) :
    IsSquare (1+(a+b-c-d)^2) := by
  have hna := right_ne_zero_of_mul ha.1
  have hnb := right_ne_zero_of_mul hb.1
  have hnc := right_ne_zero_of_mul hc.1
  have hnd := right_ne_zero_of_mul hd.1
  have hu : 1+(a+b-c-d)^2 ≠ 0 := by positivity
  have hs : (4*a)⁻¹+(4*b)⁻¹=(a+b-c-d)/(1+(a+b-c-d)^2) := by
    calc
      _ = (1/a+1/b)/4 := by field_simp
      _ = _ := by rw [pair_sum hq he hna hnb hu]; ring
  have ht : (4*c)⁻¹+(4*d)⁻¹= -((a+b-c-d)/(1+(a+b-c-d)^2)) := by
    have hh : (4*a)⁻¹+(4*b)⁻¹+((4*c)⁻¹+(4*d)⁻¹)=0 := by
      unfold harm at he
      field_simp
      linear_combination he
    rw [hs] at hh
    exact eq_neg_of_add_eq_zero_right hh
  have hpairs : 4*a*(4*b)+4*c*(4*d)=4*(1+(a+b-c-d)^2) := by
    linear_combination -4*(pair hq he).1
  apply square_of_even (by positivity)
  intro p hp
  letI : Fact p.Prime := ⟨hp⟩
  exact row_even ha hb hc hd hpairs hs ht

#print axioms square_of_even
#print axioms row_square


/-- No edge or face is zero in the normalized reconstruction. -/
theorem reconstruct {a b c d : ℚ} (hq : quad a b c d=1) (he : harm a b c d=0)
    (ha : Good (4*a)) (hb : Good (4*b)) (hc : Good (4*c)) (hd : Good (4*d)) :
    ∃ x y z f g h : ℚ, x*y*z*f*g*h ≠ 0 ∧ x^2+y^2+z^2=1 ∧
      x^2+f^2=1 ∧ y^2+g^2=1 ∧ z^2+h^2=1 ∧
      1/a=2*(x*f+y*g+z*h) ∧ 1/b=2*(x*f-y*g-z*h) ∧
      1/c=2*(-x*f+y*g-z*h) ∧ 1/d=2*(-x*f-y*g+z*h) := by
  have q2 : quad a c b d=1 := by unfold quad at *; linear_combination hq
  have e2 : harm a c b d=0 := by unfold harm at *; linear_combination he
  have q3 : quad a d b c=1 := by unfold quad at *; linear_combination hq
  have e3 : harm a d b c=0 := by unfold harm at *; linear_combination he
  let u := a+b-c-d
  let v := a+c-b-d
  let w := a+d-b-c
  have hrel : (u*v*w)^2=u^2+v^2+w^2+2 := by
    unfold u v w
    linear_combination row_relation hq he
  have hp : u*v*w ≠ 0 := by
    intro hn
    rw [hn,zero_pow (by decide : 2 ≠ 0)] at hrel
    exact (ne_of_lt (by positivity : (0:ℚ) < u^2+v^2+w^2+2)) hrel
  have hnu := left_ne_zero_of_mul (left_ne_zero_of_mul hp)
  have hnv := right_ne_zero_of_mul (left_ne_zero_of_mul hp)
  have hnw := right_ne_zero_of_mul hp
  have row : ∀ t : ℚ, t ≠ 0 → IsSquare (1+t^2) →
      ∃ x f : ℚ, x ≠ 0 ∧ f ≠ 0 ∧ x^2+f^2=1 ∧ x^2=1/(1+t^2) ∧
        4*x*f=4*t/(1+t^2) := by
    rintro t ht ⟨s,hs⟩
    have hn : s ≠ 0 := by
      intro h
      rw [h,zero_mul] at hs
      exact (ne_of_gt (by positivity : (0:ℚ)<1+t^2)) hs
    refine ⟨1/s,t/s,by simp [hn], div_ne_zero ht hn, ?_, ?_, ?_⟩
    · field_simp
      linear_combination hs
    · rw [hs,div_pow]; ring
    · rw [hs]; ring
  obtain ⟨x,f,hx,hf,rx,sx,tx⟩ := row u hnu (row_square hq he ha hb hc hd)
  obtain ⟨y,g,hy,hg,ry,sy,ty⟩ := row v hnv (row_square q2 e2 ha hc hb hd)
  obtain ⟨z,h,hz,hh,rz,sz,tz⟩ := row w hnw (row_square q3 e3 ha hd hb hc)
  have hna := right_ne_zero_of_mul ha.1
  have hnb := right_ne_zero_of_mul hb.1
  have hnc := right_ne_zero_of_mul hc.1
  have hnd := right_ne_zero_of_mul hd.1
  have ax := pair_sum hq he hna hnb (by positivity)
  have ay := pair_sum q2 e2 hna hnc (by positivity)
  have az := pair_sum q3 e3 hna hnd (by positivity)
  rw [← tx] at ax
  rw [← ty] at ay
  rw [← tz] at az
  have sum : 1/a+1/b+1/c+1/d=0 := by
    unfold harm at he
    field_simp
    linear_combination he
  refine ⟨x,y,z,f,g,h,by simp [hx,hy,hz,hf,hg,hh],?_,rx,ry,rz,?_,?_,?_,?_⟩
  · rw [sx,sy,sz]
    exact (unit_sum (by positivity) (by positivity) (by positivity)).mpr hrel
  · linear_combination (ax+ay+az-sum)/2
  · linear_combination (ax-ay-az+sum)/2
  · linear_combination (-ax+ay-az+sum)/2
  · linear_combination (-ax-ay+az+sum)/2

#print axioms reconstruct


/-- Two tests with opposite reciprocal roots of -1. -/
theorem opposite_roots {a c d : K} (ha : a^2= -1)
    (hq : quad a (-a) c d=1) (he : harm a (-a) c d=0) :
    c+d=0 ∧ (2*c)^2=3 ∧ 3*(1+c^2)=7*c^2 := by
  unfold quad at hq
  unfold harm at he
  have e : c+d=0 := by linear_combination he+(c+d)*ha
  have f : (2*c)^2=3 := by linear_combination -hq-4*ha+(3*c-d)*e
  exact ⟨e,f,by linear_combination -f⟩

/-- Two tests with equal reciprocal roots of -1. -/
theorem equal_roots {a c d : K} (ha : a^2= -1)
    (hq : quad a a c d=1) (he : harm a a c d=0) :
    c+d=2*a*(c*d) ∧ (2*c*d-1)^2=2 ∧ (c-d)^2= -8*c*d-1 ∧
    1+(a+a-c-d)^2=4*(c*d-1) := by
  have h := (pair hq he).1
  unfold quad at hq
  unfold harm at he
  have e : c+d=2*a*(c*d) := by linear_combination -he+(c+d)*ha
  have f : (2*c*d-1)^2=2 := by
    linear_combination hq + (c+d+2*a*c*d-4*a)*e + (4*(c*d)^2-8*c*d)*ha
  refine ⟨e,f,?_,?_⟩
  · linear_combination -hq+4*a*e+8*c*d*ha
  · linear_combination h+4*ha

theorem edge_case {y z : K} (hs : y^2+z^2=1) (ht : 1+16*y^2*z^2=0) :
    (2*(y^2-z^2))^2=5 := by
  linear_combination 4*(y^2+z^2+1)*hs-ht

/-- At a body prime, two unit roots and two zero residues are impossible
in odd characteristic other than three. -/
theorem body_case {a b : K} (ha : a^2= -1) (hb : b^2= -1)
    (hq : quad a b 0 0=1) : (3:K)=0 := by
  unfold quad at hq
  have e : (a-b)^2= -1 := by linear_combination -hq
  have m : (a-b)*(a+b)=0 := by linear_combination ha-hb
  rcases mul_eq_zero.mp m with h | h
  · rw [h] at e
    have hh : (1:K)=0 := by linear_combination e
    exact absurd hh one_ne_zero
  · linear_combination -e+4*ha-(3*a-b)*h

#print axioms opposite_roots
#print axioms equal_roots
#print axioms edge_case
#print axioms body_case


/-- The four one-minus signed slopes are all in the same square class. -/
theorem one_minus {a b c d : K} (hq : quad a b c d=1) (he : harm a b c d=0) :
    a^2*(1+(-a+b+c+d)^2) = -4*a*b*c*d := by
  unfold quad at hq
  unfold harm at he
  linear_combination -a^2*hq+4*a*he

theorem pair_product {a b c d : K} (hq : quad a b c d=1) (he : harm a b c d=0) :
    (a*b+c*d)*(a*c+b*d)*(a*d+b*c)= -a*b*c*d := by
  have f : (a*b+c*d)*(a*c+b*d)*(a*d+b*c) =
      (harm a b c d)^2-quad a b c d*a*b*c*d := by unfold harm quad; ring
  rw [f, he, hq]
  ring

/-- Seven of the eight signed sums up to reversal have square norms.
The previous row_square supplies the three two-minus sums. -/
theorem extra_slope {a b c d : ℚ} (hq : quad a b c d=1) (he : harm a b c d=0)
    (ha : Good (4*a)) (hb : Good (4*b)) (hc : Good (4*c)) (hd : Good (4*d)) :
    IsSquare (1+(-a+b+c+d)^2) := by
  have q2 : quad a c b d=1 := by unfold quad at *; linear_combination hq
  have e2 : harm a c b d=0 := by unfold harm at *; linear_combination he
  have q3 : quad a d b c=1 := by unfold quad at *; linear_combination hq
  have e3 : harm a d b c=0 := by unfold harm at *; linear_combination he
  obtain ⟨x,hx⟩ := row_square hq he ha hb hc hd
  obtain ⟨y,hy⟩ := row_square q2 e2 ha hc hb hd
  obtain ⟨z,hz⟩ := row_square q3 e3 ha hd hb hc
  have hn := right_ne_zero_of_mul ha.1
  rw [(pair hq he).1] at hx
  rw [(pair q2 e2).1] at hy
  rw [(pair q3 e3).1] at hz
  refine ⟨(x*y*z)/(4*a), ?_⟩
  rw [div_mul_div_comm,eq_div_iff (by exact mul_ne_zero ha.1 ha.1)]
  calc
    _ = 16 * (a^2*(1+(-a+b+c+d)^2)) := by ring
    _ = 64 * ((a*b+c*d)*(a*c+b*d)*(a*d+b*c)) := by
      rw [one_minus hq he, pair_product hq he]
      ring
    _ = (x*x)*(y*y)*(z*z) := by rw [← hx,← hy,← hz]; ring
    _ = _ := by ring

/-- For each of the three other indices b, the signed slopes
a-b+c+d and a+b-c-d have midpoint a. -/
theorem midpoint (a b c d : ℚ) :
    (a-b+c+d + (a+b-c-d))/2=a := by ring

/-- A single midpoint is Pythagorean iff an explicit cubic has a
nonzero root on its horizontal axis. The two remaining roots are
then rational by their product. -/
theorem midpoint_root {a : ℚ} (ha : a ≠ 0) :
    (∃ w : ℚ, w ≠ 0 ∧ w^2+(4*a^2+2)*w+1=0) ↔ IsSquare (1+a^2) := by
  constructor
  · rintro ⟨w,_,hw⟩
    refine ⟨(w+2*a^2+1)/(2*a), ?_⟩
    rw [div_mul_div_comm,eq_div_iff (by simp [ha])]
    linear_combination -hw
  · rintro ⟨s,hs⟩
    let w := -2*a^2-1+2*a*s
    have h : w^2+(4*a^2+2)*w+1=0 := by
      unfold w
      linear_combination -4*a^2*hs
    exact ⟨w, by intro h0; rw [h0] at h; norm_num at h, h⟩

/-- Three known symmetric pairs per midpoint yield three points on
the cubic, with no assumption about a rational square at the center. -/
theorem symmetric_pair {a x y u v : ℚ}
    (hu : u^2=1+x^2) (hv : v^2=1+y^2) (h : x+y=2*a) :
    let U := u+x
    let V := v-y
    let W := U*V
    let Z := (U+V)*(W+1)/2
    W ≠ 0 ∧ (U-V)*(W+1)=4*a*W ∧ Z^2=W*(W^2+(4*a^2+2)*W+1) := by
  intro U V W Z
  have hU : U*(u-x)=1 := by unfold U; linear_combination hu
  have hV : V*(v+y)=1 := by unfold V; linear_combination hv
  have h1 : U ≠ 0 := by intro e; rw [e] at hU; norm_num at hU
  have h2 : V ≠ 0 := by intro e; rw [e] at hV; norm_num at hV
  have hh : (U-V)*(W+1)=4*a*W := by
    unfold W
    have hu' : U^2-2*x*U=1 := by unfold U; linear_combination hu
    have hv' : V^2+2*y*V=1 := by unfold V; linear_combination hv
    linear_combination V*hu' - U*hv' + 2*U*V*h
  refine ⟨mul_ne_zero h1 h2, hh, ?_⟩
  unfold Z W
  unfold W at hh
  linear_combination ((U-V)*(U*V+1)+4*a*(U*V))/4*hh

#print axioms extra_slope
#print axioms midpoint_root
#print axioms symmetric_pair


/-- For a fixed center a, the three row slopes belong to one fiber
of a rational function of degree three. -/
def fiber (a s y : ℚ) :=
  (s+y)*(y^2-4*a*y+1)+8*a^2*y

theorem fiber_zero {a b c d : ℚ} (hq : quad a b c d=1) (he : harm a b c d=0) :
    fiber a (a+b+c+d) (a+b-c-d)=0 := by
  unfold fiber quad harm at *
  linear_combination -2*(a+b)*hq+8*he

theorem fiber_den {a s y : ℚ} (ha : a ≠ 0) (h : fiber a s y=0) :
    y^2-4*a*y+1 ≠ 0 := by
  intro e
  unfold fiber at h
  rw [e,mul_zero,zero_add] at h
  have hy := (mul_eq_zero.mp h).resolve_left (by simp [ha])
  rw [hy] at e
  norm_num at e

theorem fiber_discriminant {a b c d : ℚ} (hq : quad a b c d=1) (he : harm a b c d=0) :
    let y := a+b-c-d
    let z := a-b+c-d
    let w := a-b-c+d
    let D := y^2-4*a*y+1
    D*(z+w)=4*a*D+8*a^2*y ∧ D*(z*w)=D+8*a^2 ∧
    (D*(z-w)/2)^2 = (1+(2*a-y)^2)*((4*a^2-1)*y^2+4*a*y-1) := by
  intro y z w D
  have h1 : D*(z+w)=4*a*D+8*a^2*y := by
    unfold D y z w
    have ff := fiber_zero hq he
    unfold fiber at ff
    linear_combination -ff
  have h2 : D*(z*w)=D+8*a^2 := by
    have h : y*(D*(z*w)-(D+8*a^2))=0 := by
      have ht := (transform a b c d).2
      rw [he,hq] at ht
      have e : y*z*w= -(a+b+c+d) := by
        unfold y z w
        linear_combination -ht
      have h0 : (a+b+c+d+y)*D+8*a^2*y=0 := fiber_zero hq he
      linear_combination D*e-h0
    have hn : y ≠ 0 := by
      have e : (y*z*w)^2=y^2+z^2+w^2+2 := row_relation hq he
      intro hzero
      rw [hzero,zero_mul,zero_mul,zero_pow (by decide : 2 ≠ 0)] at e
      exact (ne_of_lt (by positivity : (0:ℚ) < 0^2+z^2+w^2+2)) e
    exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left hn)
  refine ⟨h1,h2,?_⟩
  have h3 : (D*(z-w)/2)^2=((4*a*D+8*a^2*y)/2)^2-D*(D+8*a^2) := by
    rw [← h1, ← h2]
    ring
  rw [h3]
  unfold D
  ring

theorem third_square {a b c d : ℚ} (hq : quad a b c d=1) (he : harm a b c d=0)
    (ha : Good (4*a)) (hb : Good (4*b)) (hc : Good (4*c)) (hd : Good (4*d)) :
    let y := a+b-c-d
    IsSquare ((4*a^2-1)*y^2+4*a*y-1) := by
  intro y
  have hq' : quad b a c d=1 := by unfold quad at *; linear_combination hq
  have he' : harm b a c d=0 := by unfold harm at *; linear_combination he
  obtain ⟨u, hu⟩ := extra_slope hq' he' hb ha hc hd
  have hh : 1+(2*a-y)^2=u*u := by
    unfold y
    linear_combination hu
  have hn : u ≠ 0 := by
    intro e
    rw [e,zero_mul] at hh
    exact (ne_of_gt (by positivity : (0:ℚ)<1+(2*a-y)^2)) hh
  have h := (fiber_discriminant hq he).2.2
  refine ⟨((y^2-4*a*y+1)*((a-b+c-d)-(a-b-c+d))/2)/u, ?_⟩
  rw [div_mul_div_comm,eq_div_iff (mul_ne_zero hn hn), ← hh]
  unfold y
  linear_combination -h

/-- The failed center 25/24 has infinitely many symmetric pairs.
None can supply all three row tests, even over Q_7. -/
theorem control_mod_seven (m n : ZMod 7)
    (h : m ≠ 0 ∨ n ≠ 0) :
    ¬ (IsSquare (m^2+n^2) ∧ IsSquare (n^2+(2*6*n-m)^2) ∧
       IsSquare ((4*6^2-1)*m^2+4*6*m*n-n^2)) := by
  revert h
  revert m n
  unfold IsSquare
  decide

#print axioms fiber_zero
#print axioms fiber_discriminant
#print axioms third_square
#print axioms control_mod_seven

end Cuboid.ReciprocalFrame
