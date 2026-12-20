import CuboidTwinRanks

namespace Cuboid.RankFork

/-- Abscissas in the reduced model.  This also works when u is divisible
by a prime of the reduced numerator or denominator. -/
theorem scaled_translate (x D t u : ℚ) (hx : x ≠ 0) (hd : D ≠ 0)
    (ht : t ≠ 0) (hu : u ≠ 0) :
    -( (x/u)^2 * (D/u)^2 ) / (x*D/(u*t))^2 = -(t/u)^2 := by
  field_simp

/-- At an unequally shared prime the reduced face is a unit, and the
other two legs are units before reduction. -/
theorem different_powers {a b : ℕ} (ha : 0 < a) (hb : 0 < b) (hne : a ≠ b) :
    0 < a+b-2*min a b ∧ 0 < a+b-min a b ∧ 0 < min a b := by omega

/-- The odd edge's row has both shallower parameters equal in depth at 2. -/
theorem shallow {A : Type*} [AddCommGroup A] (F L H : A) (M : AddSubgroup A)
    (hf : F ∉ M) (hfl : F-L ∈ M) (hll : L+L ∈ M) (hh : H ∈ M) :
    F+L ∈ M ∧ F+H ∉ M := by
  constructor
  · have h := M.add_mem hfl hll
    rwa [show F-L+(L+L)=F+L by abel] at h
  · intro h
    exact hf (by simpa using M.sub_mem h hh)

/-- Three independent binary tests on F, F+H_y, F+H_z. -/
theorem full (a b c : ZMod 2) (hf : a=0) (hy : a+b=0) (hz : a+c=0) :
    a=0 ∧ b=0 ∧ c=0 := by
  subst a
  simpa using And.intro hy hz

/-- Even if the pointing row has an unspecified first bit, it still
provides the third pivot once F and the other direction are detected. -/
theorem full_any (a b c δ : ZMod 2) (hf : a=0) (hy : a+b=0) (hz : δ*a+c=0) :
    a=0 ∧ b=0 ∧ c=0 := by
  subst a
  simpa using And.intro hy hz

/-- Work modulo squares and the class of 2. Two rank-one rows cannot
use each other: the common odd part is forced to be nonzero on both
sides and would identify two distinct edge classes. -/
theorem no_reciprocal {A : Type*} [AddCommGroup A] (x y D g : A)
    (hne : x ≠ y) (hx : x+D ≠ 0) (hy : y+D ≠ 0)
    (rx : g=0 ∨ g=x+D) (ry : g=0 ∨ g=y+D) :
    g=0 ∧ g ≠ x+D ∧ g ≠ y+D := by
  have hz : g=0 := by
    by_contra hg
    exact hne (add_right_cancel ((rx.resolve_left hg).symm.trans (ry.resolve_left hg)))
  exact ⟨hz,fun e => hx (e.symm.trans hz),fun e => hy (e.symm.trans hz)⟩

/-- Three low ranks are impossible. The first two paired exclusions use
the 2-adic direction. A low odd and low less-even row force rank at
least three on the last row and a second high rank on the middle row. -/
theorem rank_fork (o l h op lp hp : ℕ)
    (po : 1 ≤ o) (pl : 1 ≤ l) (ph : 1 ≤ h)
    (noh : o=1 → 2 ≤ h) (nlh : l=1 → 2 ≤ h)
    (both : o=1 → l=1 → 3 ≤ h ∧ 2 ≤ lp) :
    5 ≤ o+l+h ∧
    (((2 ≤ o ∨ 2 ≤ op) ∧ (2 ≤ l ∨ 2 ≤ lp)) ∨
     ((2 ≤ o ∨ 2 ≤ op) ∧ (2 ≤ h ∨ 2 ≤ hp)) ∨
     ((2 ≤ l ∨ 2 ≤ lp) ∧ (2 ≤ h ∨ 2 ≤ hp))) := by omega

/-- When both smaller-power rows share body primes and all first
ranks are at most two, neither row has a fully shared or odd exponent.
Unequal powers at one row exclude any detection from the other. -/
theorem no_detect (activeO activeL diffO diffL : Prop)
    (sO : ¬activeO → diffO) (sL : ¬activeL → diffL)
    (dO : diffO → ¬activeL) (dL : diffL → ¬activeO)
    (area : ¬diffO → ¬diffL → False) :
    ¬activeO ∧ ¬activeL := by
  by_cases ho : diffO
  · exact ⟨dL (sL (dO ho)),dO ho⟩
  · by_cases hl : diffL
    · exact ⟨dL hl,dO (sO (dL hl))⟩
    · exact (area ho hl).elim

theorem undetected_cube {a b : ℕ} (hb : 0 < b) (ha : b<a) (he : b%2=0) :
    3 ≤ a := by omega

/-- The normalized nonzero edge squares and their complements modulo p. -/
def slots (p : ℕ) : List ℕ :=
  let sq := (List.range p).map (fun i => i*i%p)
  (List.range p).filter (fun i => i != 0 && sq.contains i && sq.contains (p+1-i))

def forcesZero (p : ℕ) : Bool :=
  let s := slots p
  s.all fun x => s.all fun y => s.all fun z => (x+y+z)%p != 1

theorem forced_primes : [3,7,11,19].all forcesZero = true := by decide

theorem forced_product : 16*3*7*11*19 = (70224:ℕ) := by decide

/-- After dividing out M², the two remaining face squares require
the two quartic expressions used by the local tests. -/
theorem face_filter {M N A F u g h : ℤ} (ht : F*u=M^2+N^2)
    (hg : g^2=(M^2-N^2)^2+(A*u)^2)
    (hh : h^2=(2*M*N)^2+(A*u)^2) :
    (F*g)^2=(F*(M^2-N^2))^2+A^2*(M^2+N^2)^2 ∧
    (F*h)^2=(2*F*M*N)^2+A^2*(M^2+N^2)^2 := by
  rw [← ht]
  constructor
  · linear_combination F^2*hg
  · linear_combination F^2*hh

theorem square_parameter (r s : ℤ) :
    (4*r*s*(r^2-s^2))^2+((r^2-s^2)^2-(2*r*s)^2)^2 =
    ((r^2+s^2)^2)^2 := by ring

/-- Numerator in the sum of the two chord abscissas. This is used
to separate local components even if the two abscissas agree mod p. -/
theorem chord_sum (A B x y v w : ℤ)
    (hp : v^2=x*(x^2+A*x+B)) (hq : w^2=y*(y^2+A*y+B)) :
    (v-w)^2+(v+w)^2-2*(A+x+y)*(x-y)^2 =
      2*(x+y)*(x*y+B)+4*A*x*y := by
  linear_combination 2*hp+2*hq

theorem lead_term {r a k : ℕ} (hr : 0 < r) (ha : r < 2*a)
    (hk : r ≤ k) : 2*r < k+min (2*r) (2*a) := by omega

/-- Away from the midpoint, the duplication formula gives this
folded valuation. At the midpoint the clipped value is the endpoint. -/
theorem fold_value (a r : ℤ) :
    2*min (2*r) (2*a)-2*r=min (2*r) (4*a-2*r) := by omega

theorem fold_congruence {a r : ℤ} :
    min (2*r) (4*a-2*r) = 2*r ∨
    min (2*r) (4*a-2*r) + 2*r = 4*a := by omega

theorem exceptional_prime {a b : ℕ} (h : b < a) (hb : 0 < b)
    (he : a%2=0) (hv : b%4=0) : 6 ≤ a := by omega

/-- The depths of the two sides of a relation on the second curve.
The coefficient valuations are normalized to have minimum zero. -/
theorem formal_depths (r s j M N : ℕ) (hr : r+j=s) (he : r+M=s+N)
    (hc : min M N=0) : M=j ∧ N=0 := by omega

/-- If a coefficient of 2-adic order j carries a component to a
nonzero point of order two, the component order has valuation j+1. -/
theorem component_order (a b j : ℕ) (hj : 2 ≤ j)
    (he : (if a=b then 0 else if a<b then 1 else 1+a-b)=j+1) :
    a=b+j ∧ 2 ≤ a := by
  split_ifs at he <;> omega

theorem three_second_rows (o l h : ℕ)
    (po : 1 ≤ o) (pl : 1 ≤ l) (ph : 1 ≤ h)
    (oddLow : o=1 → 2 ≤ l ∧ 2 ≤ h)
    (otherLow : l=1 → h=1 → False) :
    (2 ≤ o ∧ 2 ≤ l) ∨ (2 ≤ o ∧ 2 ≤ h) ∨ (2 ≤ l ∧ 2 ≤ h) := by
  by_cases ho : o=1
  · exact Or.inr (Or.inr (oddLow ho))
  by_cases hl : l=1
  · have hn : h≠1 := otherLow hl
    exact Or.inr (Or.inl ⟨by omega,by omega⟩)
  exact Or.inl ⟨by omega,by omega⟩

#print axioms formal_depths
#print axioms component_order
#print axioms three_second_rows
#print axioms chord_sum
#print axioms lead_term
#print axioms fold_value
#print axioms fold_congruence
#print axioms exceptional_prime
#print axioms scaled_translate
#print axioms different_powers
#print axioms shallow
#print axioms full
#print axioms full_any
#print axioms no_reciprocal
#print axioms rank_fork
#print axioms no_detect
#print axioms undetected_cube
#print axioms forced_primes
#print axioms forced_product
#print axioms face_filter
#print axioms square_parameter

end Cuboid.RankFork
