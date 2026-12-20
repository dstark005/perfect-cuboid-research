import CuboidCompanionSieve

/-!
A signed rotation changes at most one of four pairwise coprime factors
of the squared body after removing a fixed square. See
research/cuboid_rotation_walk.md for the Gaussian valuation inputs.
-/
namespace Cuboid.RotationWalk

/-- At a split prime, primitivity leaves at most one interior row. -/
def Admissible (f x y z : ℕ) : Prop :=
  x ≤ f ∧ y ≤ f ∧ z ≤ f ∧
  (((x=0 ∨ x=f) ∧ (y=0 ∨ y=f)) ∨
   ((x=0 ∨ x=f) ∧ (z=0 ∨ z=f)) ∨
   ((y=0 ∨ y=f) ∧ (z=0 ∨ z=f)))

def depth (f x y z : ℕ) : ℕ :=
  min x (min y z) + (f - max x (max y z))

def gap (x y : ℕ) : ℕ := max x y - min x y

/- The exponent belonging to the sign that flips the first row is
determined by three pairwise distances in the current orientation. -/
set_option maxHeartbeats 1500000 in
theorem distance_formula {f x y z : ℕ} (h : Admissible f x y z) :
    2*depth f (f-x) y z + gap y z = gap x y + gap x z := by
  rcases h with ⟨hx,hy,hz,h⟩
  rcases h with ⟨h1|h1,h2|h2⟩|⟨h1|h1,h2|h2⟩|⟨h1|h1,h2|h2⟩ <;>
    rw [h1,h2] <;> simp [depth, gap] <;> omega

theorem preserved_gap {x y a b u v : ℕ}
    (hx : a+v=x+u) (hy : b+v=y+u) : gap a b = gap x y := by
  unfold gap
  omega

/-- Before and after a common rotation, all three row valuations
shift by the same signed integer. The other directions stay fixed. -/
theorem unchosen {f x y z F X Y Z u v : ℕ} (h : Admissible f x y z)
    (h' : Admissible F X Y Z) (hx : X+v=x+u) (hy : Y+v=y+u) (hz : Z+v=z+u) :
    depth F (F-X) Y Z = depth f (f-x) y z := by
  have hk := distance_formula h'
  rw [preserved_gap hy hz,preserved_gap hx hy,preserved_gap hx hz] at hk
  have hm := distance_formula h
  omega

/- The four minimum exponents have total f. -/
set_option maxHeartbeats 1500000 in
theorem total {f x y z : ℕ} (h : Admissible f x y z) :
    depth f x y z + depth f (f-x) y z +
      depth f (f-y) z x + depth f (f-z) x y = f := by
  rcases h with ⟨hx,hy,hz,h⟩
  rcases h with ⟨h1|h1,h2|h2⟩|⟨h1|h1,h2|h2⟩|⟨h1|h1,h2|h2⟩ <;>
    rw [h1,h2] <;> simp [depth, min_eq_right hx, min_eq_right hy, min_eq_right hz,
      min_eq_left hx, min_eq_left hy, min_eq_left hz, max_eq_left hx,
      max_eq_left hy, max_eq_left hz, max_eq_right hx, max_eq_right hy,
      max_eq_right hz, Nat.sub_sub_self hx, Nat.sub_sub_self hy,
      Nat.sub_sub_self hz] <;> omega

/-- In the range 2t < f both multiplier valuations equal 2t.
Then the valuation of the primitive squared body does not change. -/
theorem low_step {f F t l r : ℕ} (hs : F+4*t=f+l+r)
    (hl : 2*t < f → l=2*t) (hr : 2*t < f → r=2*t)
    (h : 2*t < f) : F=f := by
  specialize hl h
  specialize hr h
  omega

/-- k is the sum of the other three exponents. Apply the low-step
implication in both directions, using the inverse rotation. -/
theorem overlap_fixed (t t' k : ℕ)
    (hf : 2*t<t+k → t'+k=t+k) (hr : 2*t'<t'+k → t+k=t'+k) :
    min t k = min t' k ∧ (∀ j : ℕ, j ≤ k → min t j = min t' j) := by
  constructor
  · omega
  · intro j hj; omega

theorem local_core (t k : ℕ) :
    t-min t k = t-k ∧ min (t+k) (2*t)=t+min t k := by omega

/-- The paired contributions d leave one prime power in one coordinate. -/
theorem local_split {f d : ℕ} (h : 2*d ≤ f) :
    min (f-d) d = d ∧ f = 2*d + ((f-d)-d) ∧ d-(min d (f-d))=0 := by
  omega

/-- Algebraic transfer from the primitive norm update to a one-coordinate
exchange. B = C*q and the product of the other B's is C*m. -/
theorem exchange {q q' C m t N N' T : ℤ} (hc : C ≠ 0) (hm : m ≠ 0)
    (hq : q ≠ 0) (hn : N=C^2*q*m) (hn' : N'=C^2*q'*m) (ht : T=C^2*q*t)
    (h : N'*(C*q)^4=N*(N^2+4*T^2)) :
    q*q'=m^2+4*t^2 := by
  apply mul_left_cancel₀ (show C^6*q^3*m ≠ 0 by positivity)
  rw [hn,hn',ht] at h
  linear_combination h

theorem square_factor {a b : ℕ} (hab : Nat.Coprime a b) (hs : IsSquare (a*b)) :
    IsSquare a := by
  obtain ⟨c,he⟩ := (isSquare_iff_exists_sq _).mp hs
  exact (isSquare_iff_exists_sq _).mpr
    (exists_eq_pow_of_mul_eq_pow (show IsUnit (GCDMonoid.gcd a b) from Nat.isUnit_iff.mpr hab) he)

/-- Strip the squared fixed content. -/
theorem cancel_square {a b : ℕ} (ha : a ≠ 0) (h : IsSquare (a^2*b)) :
    IsSquare b := by
  obtain ⟨c,hc⟩ := (isSquare_iff_exists_sq _).mp h
  have hd : a ∣ c := (Nat.pow_dvd_pow_iff (by decide : 2 ≠ (0:ℕ))).mp ⟨b,hc.symm⟩
  obtain ⟨d,hd⟩ := hd
  rw [hd,mul_pow] at hc
  exact (isSquare_iff_exists_sq _).mpr ⟨d,Nat.eq_of_mul_eq_mul_left (by positivity) hc⟩

abbrev State := Fin 4 → ℕ
def Clear (q : State) : Prop := ∀ i, IsSquare (q i)

theorem square_iff {L : ℕ} {q : State} (hl : L ≠ 0)
    (hc : ∀ i j, i ≠ j → Nat.Coprime (q i) (q j)) :
    IsSquare (L^2*(q 0*q 1*q 2*q 3)) ↔ Clear q := by
  constructor
  · intro h
    have h' := cancel_square hl h
    have ab : Nat.Coprime (q 0) (q 1) := hc 0 1 (by decide)
    have abc : Nat.Coprime (q 0*q 1) (q 2) :=
      (hc 0 2 (by decide)).mul_left (hc 1 2 (by decide))
    have abcd : Nat.Coprime (q 0*q 1*q 2) (q 3) :=
      ((hc 0 3 (by decide)).mul_left (hc 1 3 (by decide))).mul_left (hc 2 3 (by decide))
    have h3 := square_factor abcd.symm (by rwa [mul_comm])
    have h2' := square_factor abcd h'
    have h2 := square_factor abc.symm (by rwa [mul_comm])
    have h1' := square_factor abc h2'
    have h1 := square_factor ab.symm (by rwa [mul_comm])
    have h0 := square_factor ab h1'
    intro i
    have hi : i=0 ∨ i=1 ∨ i=2 ∨ i=3 := by omega
    rcases hi with rfl|rfl|rfl|rfl <;> assumption
  · intro h
    exact ((isSquare_iff_exists_sq _).mpr ⟨L,rfl⟩).mul
      ((((h 0).mul (h 1)).mul (h 2)).mul (h 3))

/-- A walk records just the coordinates fixed by each move. -/
inductive Walk : State → List (Fin 4) → State → Prop where
  | nil (q : State) : Walk q [] q
  | cons {i : Fin 4} {w : List (Fin 4)} {q r s : State} :
      (∀ j, j ≠ i → q j = r j) → Walk r w s → Walk q (i::w) s

theorem untouched {q r : State} {w : List (Fin 4)} (h : Walk q w r)
    (i : Fin 4) (hi : i ∉ w) : q i = r i := by
  induction h with
  | nil => rfl
  | @cons j w q r s he _ ih =>
    simp only [List.mem_cons,not_or] at hi
    exact (he i hi.1).trans (ih hi.2)

/-- A perfect-to-perfect walk splits at every cut with disjoint alphabets. -/
theorem disjoint_cut {q r s : State} {u v : List (Fin 4)} (hl : Walk q u r)
    (hr : Walk r v s) (hd : ∀ i, i ∈ u → i ∉ v)
    (hq : Clear q) (hs : Clear s) : Clear r := by
  intro i
  by_cases h : i ∈ u
  · rw [untouched hr i (hd i h)]; exact hs i
  · rw [← untouched hl i h]; exact hq i

/-- If the first move fails, any later square body must reuse its direction. -/
theorem must_revisit {q r s : State} {i : Fin 4} {v : List (Fin 4)}
    (hl : Walk q [i] r) (hr : Walk r v s)
    (hq : Clear q) (hfail : ¬ Clear r) (hs : Clear s) : i ∈ v := by
  by_contra hn
  exact hfail (disjoint_cut hl hr (by intro j hj; simp at hj; rwa [hj]) hq hs)

theorem no_two_step_bypass {q r s : State} {i j : Fin 4}
    (hl : Walk q [i] r) (hr : Walk r [j] s) (hne : i ≠ j)
    (hq : Clear q) (hs : Clear s) : Clear r :=
  disjoint_cut hl hr (by simpa using hne) hq hs

#print axioms distance_formula
#print axioms unchosen
#print axioms total
#print axioms overlap_fixed
#print axioms exchange
#print axioms square_iff
#print axioms disjoint_cut
#print axioms must_revisit
#print axioms no_two_step_bypass

end Cuboid.RotationWalk
