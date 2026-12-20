import CuboidSharedABC

/-!
Saturation of the two rotations. The height comparison and first descent
homomorphism are inputs. All lattice heights use squared lengths.
-/
namespace Cuboid.RotationIndex

theorem height_floors {m t s : ℝ} (ht : m ≤ 8*t+8/3) (hs : m ≤ 4*s+4/3) :
    (m-8/3)/8 ≤ t ∧ 2*((m-8/3)/8) ≤ s := by constructor <;> linarith

theorem trigger {L m a b : ℝ} (hm : 6*L+46 < 15*m)
    (ht : 2*(a+b) ≤ L+1) : a+b < 10*((m-8/3)/8) := by linarith

theorem cyclic_cost {i j : ℕ} (hi : 0 < i) (hj : i < j) :
    5 ≤ i^2+j^2 ∧ (i%2=j%2 → 10 ≤ i^2+j^2) := by
  have hj' : 2 ≤ j := by omega
  constructor
  · nlinarith
  · intro h
    have hj'' : 3 ≤ j := by omega
    nlinarith

theorem cyclic_excluded {i j : ℕ} {h l : ℝ} (hi : 0 < i) (hj : i < j)
    (hp : 0 < l) (hh : l ≤ h) (he : i%2 ≠ j%2 → 2*l ≤ h)
    (htr : ((i:ℝ)^2+(j:ℝ)^2)*h < 10*l) : False := by
  obtain ⟨ha,hb⟩ := cyclic_cost hi hj
  by_cases hx : i%2=j%2
  · have h1 : (10:ℝ) ≤ (i:ℝ)^2+(j:ℝ)^2 := by exact_mod_cast hb hx
    nlinarith [mul_le_mul_of_nonneg_right h1 (show 0 ≤ h by linarith)]
  · have h1 : (5:ℝ) ≤ (i:ℝ)^2+(j:ℝ)^2 := by exact_mod_cast ha
    nlinarith [he hx, mul_le_mul_of_nonneg_right h1 (show 0 ≤ h by linarith)]

/-- In a reduced basis each squared coefficient costs at least 3/4 of the floor. -/
theorem box_one {a b t u w l : ℝ} (hl : 0 < l) (ht : l ≤ t) (hu : t ≤ u)
    (hw : -t ≤ w) (hw' : w ≤ t)
    (high : a^2*t+b^2*u+a*b*w < 10*l) : |a| < 4 ∧ |b| < 4 := by
  have h : (a^2+b^2-|a*b|)*l < 10*l := by
    have h1 : 0 ≤ a^2+b^2-|a*b| := by
      rw [sub_nonneg, abs_le]
      constructor <;> nlinarith [sq_nonneg (a+b), sq_nonneg (a-b)]
    have h2 : -(t*|a*b|) ≤ a*b*w := by
      rw [abs_mul]
      have ha := neg_le_abs (a*b*w)
      rw [abs_mul, abs_mul] at ha
      nlinarith [mul_le_mul_of_nonneg_left (abs_le.mpr ⟨hw,hw'⟩)
        (mul_nonneg (abs_nonneg a) (abs_nonneg b))]
    nlinarith [mul_le_mul_of_nonneg_left ht h1, mul_le_mul_of_nonneg_left hu (sq_nonneg b)]
  have h1 := lt_of_mul_lt_mul_right h hl.le
  rw [abs_mul] at h1
  constructor
  · nlinarith [sq_abs a, sq_abs b, sq_nonneg (|a|-2*|b|)]
  · nlinarith [sq_abs a, sq_abs b, sq_nonneg (|b|-2*|a|)]

/-- The three vertices needed when the sum of the columns is (1,1)
modulo two. The normalization is l = 1. -/
theorem vertices {p q c t u w : ℝ} (hq : 0 ≤ q) (hc : 0 ≤ c)
    (hbase : 0 ≤ p+q-c) (ht : 1 ≤ t) (hu : t ≤ u) (hw : w ≤ t)
    (htr : p*t+q*u-c*w < 10) :
    p+q-c < 10 ∧
    (2 ≤ t → 2*(p+q-c) < 10) ∧
    (2 ≤ u → p+2*q-c < 10 ∨ 2*(p+q-c) < 10) ∧
    (w ≤ t+u-2 → p+q < 10 ∨ p+2*q-c < 10 ∨ 2*(p+q-c) < 10) := by
  have ha : (p+q-c)*t < 10 := by
    nlinarith [mul_le_mul_of_nonneg_left hw hc, mul_le_mul_of_nonneg_left hu hq]
  have hb : 2 ≤ t → 2*(p+q-c) < 10 := by
    intro h
    nlinarith [mul_le_mul_of_nonneg_left h hbase]
  have hd : 2 ≤ u → p+2*q-c < 10 ∨ 2*(p+q-c) < 10 := by
    intro h
    by_cases h2 : 2 ≤ t
    · exact Or.inr (hb h2)
    by_contra! he
    nlinarith only [htr, mul_le_mul_of_nonneg_left hw hc,
      mul_le_mul_of_nonneg_left h hq,
      mul_le_mul_of_nonneg_left he.1 (show 0 ≤ 2-t by linarith),
      mul_le_mul_of_nonneg_left he.2 (show 0 ≤ t-1 by linarith)]
  refine ⟨?_,hb,hd,?_⟩
  · nlinarith [mul_le_mul_of_nonneg_left ht hbase]
  · intro h
    by_cases h2 : 2 ≤ u
    · exact Or.inr (hd h2)
    by_contra! he
    nlinarith only [htr, mul_le_mul_of_nonneg_left h hc,
      mul_le_mul_of_nonneg_left he.1 (show 0 ≤ 2-u by linarith),
      mul_le_mul_of_nonneg_left he.2.1 (sub_nonneg.mpr hu),
      mul_le_mul_of_nonneg_left he.2.2 (sub_nonneg.mpr ht)]

/-- Integer test after column signs and a basis sign have been chosen. -/
def admissible (a b c d : ℤ) : Bool :=
  let p := a*a+c*c
  let q := b*b+d*d
  let e := (a*b+c*d).natAbs
  let v := p+q-(e:ℤ)
  let x := (a+c)%2
  let y := (b+d)%2
  decide (v < 10) &&
   (if x = 1 ∧ y = 0 then decide (2*v < 10)
    else if x = 0 ∧ y = 1 then decide (p+2*q-e < 10 ∨ 2*v < 10)
    else if x = 1 ∧ y = 1 then decide (p+q < 10 ∨ p+2*q-e < 10 ∨ 2*v < 10)
    else true)

def halves (a b c d : ℤ) : ℕ :=
  (if a%2 = 0 ∧ b%2 = 0 then 1 else 0) +
  (if c%2 = 0 ∧ d%2 = 0 then 1 else 0) +
  (if (a+c)%2 = 0 ∧ (b+d)%2 = 0 then 1 else 0)

def test (a b c d : ℤ) : Bool :=
  let j := (a*d-b*c).natAbs
  !admissible a b c d || j == 0 ||
    (decide (j = halves a b c d + 1) && (j == 1 || j == 2 || j == 4))

set_option maxHeartbeats 4000000 in
theorem finite_cases :
    ∀ a b c d : Fin 4,
      (test a.val b.val c.val d.val && test a.val b.val c.val (-(d.val:ℤ))) = true := by
  decide +kernel

theorem index_from_halves {a b c : Fin 4} {d : ℤ} (hd : |d| < 4)
    (ha : admissible a.val b.val c.val d = true)
    (hn : (a.val:ℤ)*d-b.val*c.val ≠ 0) :
    let j := ((a.val:ℤ)*d-b.val*c.val).natAbs
    j = halves a.val b.val c.val d + 1 ∧ (j = 1 ∨ j = 2 ∨ j = 4) := by
  rw [abs_lt] at hd
  have ht := Bool.and_eq_true _ _ |>.mp (finite_cases a b c ⟨d.natAbs,by omega⟩)
  have ht' : test a.val b.val c.val d = true := by
    dsimp at ht
    rcases le_total 0 d with h|h
    · simpa [Int.natCast_natAbs, abs_of_nonneg h] using ht.1
    · simpa [Int.natCast_natAbs, abs_of_nonpos h] using ht.2
  simp [test,ha,hn] at ht'
  simpa [or_assoc] using ht'

theorem two_halves_force_all (a b c d : ℤ)
    (h : 2 ≤ halves a b c d) : halves a b c d = 3 := by
  unfold halves at *
  split_ifs at * <;> omega

theorem sum_only {l t u r s : ℝ}
    (hp : 4*l ≤ t) (hq : 4*l ≤ u) (htr : t+u = 2*(r+s)) :
    4*l ≤ r+s := by linarith

theorem axis {l a b : ℝ} (ha : 4*l ≤ a) (hb : 2*l ≤ b) :
    6*l ≤ a+b := by linarith

theorem both {l a b : ℝ} (ha : 4*l ≤ a) (hb : 4*l ≤ b) :
    8*l ≤ a+b := by linarith

theorem costs {L M s : ℝ} (ht : 2*s ≤ L+1) :
    (4*((M-8/3)/8) ≤ s → M ≤ L+1+8/3) ∧
    (6*((M-8/3)/8) ≤ s → 3*M ≤ 2*(L+1)+8) ∧
    (8*((M-8/3)/8) ≤ s → 2*M ≤ L+1+16/3) := by
  refine ⟨?_,?_,?_⟩ <;> intro h <;> linarith

theorem q21 {L W K m n : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (h : 17*L ≤ 21*W+101+40*K) (hm : W ≤ 2*m) (hn : 2*W ≤ 3*n) :
    809*L < 1000*W ∧ 6*L+46 < 15*m ∧ L+1+16/3 < 2*n := by
  refine ⟨?_,?_,?_⟩ <;> linarith

theorem sparse {L W m n w : ℝ} (hl : 100000 ≤ L)
    (h : 809*L < 1000*W) (he : W ≤ m+n+1)
    (hn : 2*n ≤ L+1+16/3) (hw : W ≤ w) :
    308*L < 1000*m ∧ 2*(L+1)+8 < 3*w := by
  constructor <;> linarith


/-- Excludes orders 3 and 5, and cyclic order 4. Columns are (a,b),(c,d),
with signs fixed as in the note. All heights are divided by the floor. -/
theorem matrix_index (a b c : Fin 4) (d : ℤ) (hd : |d| < 4)
    (hn : (a.val:ℤ)*d-b.val*c.val ≠ 0)
    {t u w : ℝ} (ht : 1 ≤ t) (hu : t ≤ u) (hw : |w| ≤ t)
    (he : (a.val+c.val:ℤ)%2 = 1 → (b.val+d:ℤ)%2 = 0 → 2 ≤ t)
    (hf : (a.val+c.val:ℤ)%2 = 0 → (b.val+d:ℤ)%2 = 1 → 2 ≤ u)
    (hg : (a.val+c.val:ℤ)%2 = 1 → (b.val+d:ℤ)%2 = 1 → |w| ≤ t+u-2)
    (htr : ((a.val:ℝ)^2+(c.val:ℝ)^2)*t+((b.val:ℝ)^2+(d:ℝ)^2)*u+
           (a.val*(b.val:ℝ)+c.val*(d:ℝ))*w < 10) :
    let j := ((a.val:ℤ)*d-b.val*c.val).natAbs
    j = halves a.val b.val c.val d + 1 ∧ (j = 1 ∨ j = 2 ∨ j = 4) := by
  let p : ℤ := a.val*a.val+c.val*c.val
  let q : ℤ := b.val*b.val+d*d
  let e : ℤ := a.val*b.val+c.val*d
  have hp : (p:ℝ) = (a.val:ℝ)^2+(c.val:ℝ)^2 := by unfold p; push_cast; ring
  have hq : (q:ℝ) = (b.val:ℝ)^2+(d:ℝ)^2 := by unfold q; push_cast; ring
  have heq : (e:ℝ) = a.val*(b.val:ℝ)+c.val*(d:ℝ) := by unfold e; push_cast; ring
  have h1 : 0 ≤ (p:ℝ)+q-(e.natAbs:ℝ) := by
    rw [← Int.cast_natCast, Int.natCast_natAbs, Int.cast_abs, hp,hq,heq,
      sub_nonneg, abs_le]
    constructor <;> nlinarith [sq_nonneg ((a.val:ℝ)+b.val),
      sq_nonneg ((a.val:ℝ)-b.val), sq_nonneg ((c.val:ℝ)+d), sq_nonneg ((c.val:ℝ)-d)]
  have h2 : (p:ℝ)*t+q*u-(e.natAbs:ℝ)*|w| < 10 := by
    rw [← Int.cast_natCast, Int.natCast_natAbs, Int.cast_abs, hp,hq,heq, ← abs_mul]
    linarith [neg_le_abs ((a.val*(b.val:ℝ)+c.val*(d:ℝ))*w)]
  have hq' : 0 ≤ (q:ℝ) := by rw [hq]; positivity
  obtain ⟨h0,ht',hu',hw'⟩ := vertices hq' (Nat.cast_nonneg e.natAbs) h1 ht hu hw h2
  have hc : (e.natAbs:ℝ) = ((|e|:ℤ):ℝ) := by rw [← Int.cast_natCast, Int.natCast_natAbs]
  rw [hc] at h0 ht' hu' hw'
  apply index_from_halves hd _ hn
  change (decide (p+q-(e.natAbs:ℤ)<10) && _) = true
  rw [Bool.and_eq_true, decide_eq_true_eq]
  refine ⟨by exact_mod_cast h0, ?_⟩
  split_ifs with h h' h''
  · rw [decide_eq_true_eq]
    exact_mod_cast ht' (he h.1 h.2)
  · rw [decide_eq_true_eq]
    exact_mod_cast hu' (hf h'.1 h'.2)
  · rw [decide_eq_true_eq]
    exact_mod_cast hw' (hg h''.1 h''.2)
  · rfl

theorem q41 {L W K m n : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (h : 37*L ≤ 41*W+201+80*K) (hm : W ≤ m+n) (hs : 15*m ≤ 6*L+46) :
    902*L < 1000*W ∧ L+1+16/3 < 2*n := by constructor <;> linarith

theorem large_partner {L W m n : ℝ} (hl : 100000 ≤ L)
    (h : 972*L < 1000*W) (hm : W ≤ m+n) (hs : 1000*m ≤ 124*L) :
    848*L < 1000*n ∧ 2*(L+1)+8 < 3*n := by constructor <;> linarith

/-- Bits 0,1,2 stand for -1, 2, m. A place acts by a bit character. -/
def symbol (v i : ℕ) : ℕ :=
  ((v%2)*(i%2)+(v/2%2)*(i/2%2)+(v/4%2)*(i/4%2))%2

def charMatch (v r s x y : ℕ) : Bool :=
  symbol v r == symbol v x && symbol v s == symbol v y

def localMatch (v r s : ℕ) : Bool :=
  charMatch v r s 0 0 || charMatch v r s 1 4 ||
  charMatch v r s 4 6 || charMatch v r s 5 2

def actual (r s : ℕ) : Bool :=
  (r == 0 && s == 0) || (r == 1 && s == 4) ||
  (r == 4 && s == 6) || (r == 5 && s == 2)

def extra (r s : ℕ) : Bool :=
  (r == 0 && s == 2) || (r == 1 && s == 6) ||
  (r == 4 && s == 4) || (r == 5 && s == 0)

def bothMatch (r s x y : ℕ) : Bool := charMatch 2 r s x y && charMatch 6 r s x y

set_option maxHeartbeats 2000000 in
theorem all_local_classes :
    ∀ r s : Fin 8,
      ((List.range 8).all (fun v => localMatch v r.val s.val)) =
      (actual r.val s.val || extra r.val s.val) := by decide +kernel

theorem two_places :
    ∀ r s : Fin 8, extra r.val s.val = true →
      (bothMatch r.val s.val 0 0 || bothMatch r.val s.val 1 4 ||
       bothMatch r.val s.val 4 6 || bothMatch r.val s.val 5 2) = false := by
  decide +kernel


end Cuboid.RotationIndex

#print axioms Cuboid.RotationIndex.all_local_classes
#print axioms Cuboid.RotationIndex.two_places

#print axioms Cuboid.RotationIndex.matrix_index
#print axioms Cuboid.RotationIndex.q41
#print axioms Cuboid.RotationIndex.large_partner

#print axioms Cuboid.RotationIndex.height_floors
#print axioms Cuboid.RotationIndex.trigger
#print axioms Cuboid.RotationIndex.cyclic_cost
#print axioms Cuboid.RotationIndex.cyclic_excluded
#print axioms Cuboid.RotationIndex.box_one
#print axioms Cuboid.RotationIndex.vertices
#print axioms Cuboid.RotationIndex.finite_cases
#print axioms Cuboid.RotationIndex.index_from_halves
#print axioms Cuboid.RotationIndex.two_halves_force_all
#print axioms Cuboid.RotationIndex.sum_only
#print axioms Cuboid.RotationIndex.axis
#print axioms Cuboid.RotationIndex.both
#print axioms Cuboid.RotationIndex.costs
#print axioms Cuboid.RotationIndex.q21
#print axioms Cuboid.RotationIndex.sparse
