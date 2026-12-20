import CuboidTangent
import Mathlib.LinearAlgebra.Matrix.Adjugate

/-!
Supporting implications for the proposed length-nine elimination.
The jet constructions, geometry and height transfer are not formalized.
See research/cuboid_flag.md, including the precise additional hypotheses.
-/
namespace Cuboid.Flag
open Cuboid.Explicit Cuboid.WittBound Cuboid.Tangent
open Matrix

/-- Even in a truncated increment ring, a kernel vector with first
coordinate one suffices. No rank calculation over a field is needed. -/
theorem vanishing_minor {R ι : Type*} [CommRing R] [Fintype ι] [DecidableEq ι]
    (A : Matrix ι ι R) (v : ι → R) (i : ι) (hv : v i = 1)
    (ha : A *ᵥ v = 0) : A.det = 0 := by
  have h := congrArg (fun w => A.adjugate *ᵥ w) ha
  change A.adjugate *ᵥ A *ᵥ v = A.adjugate *ᵥ (0 : ι → R) at h
  rw [mulVec_mulVec,adjugate_mul,smul_mulVec,one_mulVec,mulVec_zero] at h
  simpa [hv] using congrFun h i

/-- A derivation-stable set contains the iterated ordinary derivatives if
the p-fold iterate of the connection is the ordinary derivative. -/
theorem stable {X : Type*} (S : Set X) (D d : X → X) (x : X) (p : ℕ)
    (hx : x ∈ S) (hS : ∀ a ∈ S, D a ∈ S) (hd : D^[p] = d) :
    ∀ j : ℕ, d^[j] x ∈ S := by
  have hit (a : X) (ha : a ∈ S) (n : ℕ) : D^[n] a ∈ S := by
    induction n with
    | zero => exact ha
    | succ n ih => rw [Function.iterate_succ_apply']; exact hS _ ih
  intro j
  induction j with
  | zero => exact hx
  | succ j ih => rw [Function.iterate_succ_apply', ← hd]; exact hit _ (by rwa [hd]) p

/-- One block of Hasse lifting, assuming the order-L product identity
on a jL-th power. The output power is (j+1)L. -/
theorem hasse_lift {R : Type*} [CommRing R] (D : R → R)
    (a f c w : R) (j L : ℕ)
    (rule : D (c + f^((j+1)*L)*w) =
      D c + a*f^(j*L)*w + f^((j+1)*L)*D w) :
    a*(c + f^((j+1)*L)*w) - f^L*D (c + f^((j+1)*L)*w) =
      (a*c-f^L*D c) + f^((j+2)*L)*(-D w) := by
  rw [rule, show (j+2)*L=(j+1)*L+L by ring, pow_add,
    show (j+1)*L=j*L+L by ring, pow_add]
  ring

/-- The error and beta identities are needed just once each. -/
theorem join {R : Type*} [CommRing R] (I : Ideal R)
    (s a c w t q : R) (b : ℕ)
    (h1 : c+w ∈ I) (h2 : s*t ∈ I) (hdiv : a*w^b = q*t) :
    s*a*c^b ∈ I := by
  apply clear_error I h1
  rw [mul_assoc, hdiv, mul_left_comm]
  exact I.mul_mem_left q h2

/-- Clear both scalar tags only after taking the resultant. -/
theorem tags {R : Type*} [CommRing R] (I : Ideal R)
    (s t a b x y z : R) (hx : s*x ∈ I) (hy : t*y ∈ I)
    (hz : a*x + b*y = z) : s*t*z ∈ I := by
  rw [← hz, show s*t*(a*x+b*y)=(t*a)*(s*x)+(s*b)*(t*y) by ring]
  exact I.add_mem (I.mul_mem_left _ hx) (I.mul_mem_left _ hy)

/-- Bound the small degree recurrence separately from the certificate. -/
theorem quad {v : ℕ → ℕ} (u : ℕ) (h0 : v 0 ≤ u)
    (h : ∀ i, v (i+1) ≤ 4*(v i)^2) (n : ℕ) :
    4*v n ≤ (4*u)^(2^n) := by
  induction n with
  | zero => simpa using Nat.mul_le_mul_left 4 h0
  | succ n ih =>
    rw [pow_succ, pow_mul]
    calc
      _ ≤ 4*(4*(v n)^2) := Nat.mul_le_mul_left _ (h n)
      _ = (4*v n)^2 := by ring
      _ ≤ _ := Nat.pow_le_pow_left ih 2

theorem residue_margin {i P p l : ℕ} (hl : l < p) :
    3*i*(p*P)+2*(p*P-1)+l*P ≤ 3*(i+1)*(p*P) := by
  have h1 := Nat.mul_le_mul_right P hl.le
  nlinarith [show 2*(p*P-1) ≤ 2*(p*P) by omega]

theorem order_split (P : ℕ) :
    max (2*P+P/2) (P+2*P)+P/2 ≤ 4*P := by omega

theorem budget (h D : ℕ) (hh : 65536 ≤ h) (hD : h^16 ≤ D) :
    37500*h^9*D^11 + h^2*D^3 + 10000*h^8*D^9 ≤ D^12 := by
  have h1 : 1 ≤ h := by omega
  have d1 : 1 ≤ D := (one_le_pow₀ h1).trans hD
  have h2 : h^2*D^3 ≤ h^9*D^11 :=
    Nat.mul_le_mul (Nat.pow_le_pow_right h1 (by decide)) (Nat.pow_le_pow_right d1 (by decide))
  have h3 : h^8*D^9 ≤ h^9*D^11 :=
    Nat.mul_le_mul (Nat.pow_le_pow_right h1 (by decide)) (Nat.pow_le_pow_right d1 (by decide))
  calc
    _ ≤ 47501*h^9*D^11 := by linarith only [h2,h3]
    _ ≤ h*h^9*D^11 := Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (by omega))
    _ = h^10*D^11 := by ring
    _ ≤ D*D^11 := Nat.mul_le_mul_right _ ((Nat.pow_le_pow_right h1 (by decide)).trans hD)
    _ = _ := by ring

def kappa (d : ℕ) := (d+4)*257+3
def rb' (b : ℕ) := b*1500
def jb' (b w : ℕ) := rb' b*w*1001
def limits (s d b w N N' a b' j : ℕ) : Prop :=
  a*3^(s-9) ≤ d ∧ a*3^(s-1)+10 ≤ b' ∧
  59+3*(s-9) ≤ 6*s ∧ 16*(16+16*d*3^8) ≤ (d+2)*12^7 ∧
  (d+2)*12^8+200*d*3^8+30 < b ∧
  1+256*(d+3) ≤ kappa d ∧ 2+d+256*(d+2) ≤ kappa d ∧
  (kappa d+10)*2000000000+16*kappa d+10 < b*1200 ∧
  (kappa d+10)*40000000000000000+10 < b*10^17 ∧
  4*jb' b w+10 ≤ N ∧ 18*rb' b+9 ≤ N' ∧
  4*b'*100000300*w*1001+10+j ≤ N ∧
  18*b'*100000300+9+j ≤ N' ∧ 4000000000*j+4 < b'*100000000

theorem indices :
    limits 11 300 135000000000 286 240000000000000000000 3700000000000000
      33 1950000 45000 ∧ kappa 300 = 78131 ∧
    limits 12 1600 720000000000 364 1600000000000000000000 20000000000000000
      59 10500000 250000 ∧ kappa 1600 = 412231 := by
  unfold limits
  decide

def ceiling (b k j u N : ℕ) : Prop :=
  LowFactor b k 1200 j u → Plane k →
  (∀ p : PrimitiveBox, p.D < (tower 4 N : ℤ)) ∧
    (BoundedWitness (tower 4 N) ↔ ExistsPerfect)

theorem proposals :
    (let B := 135000000000
     let J := jb' B 286
     ceiling B 78131 J (4*J+1) 240000000000000000000 ∧
     ceiling B 78131 (16*rb' B) (18*rb' B) 3700000000000000) ∧
    (let B := 720000000000
     let J := jb' B 364
     ceiling B 412231 J (4*J+1) 1600000000000000000000 ∧
     ceiling B 412231 (16*rb' B) (18*rb' B) 20000000000000000) := by
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩
  all_goals
    unfold ceiling
    exact Cuboid.Tangent.conditional (by decide) (by decide) (by decide)
      (by decide) (by decide)

/-- At the next step, subtracting the sum of the column indices saves
half the quadratic term. This is twice the desired inequality. -/
theorem slot_degree (M l : ℕ) (hl : l ≤ M) :
    2*(l+1)*M ≤ (M+1)*M+l*(l+1) := by
  rcases hl.eq_or_lt with h|h
  · subst l; exact le_of_eq (by ring)
  · have h0 : 0 ≤ ((M:ℤ)-l)*((M:ℤ)-l-1) := mul_nonneg (by omega) (by omega)
    zify
    linarith

theorem half_step (M : ℕ) (hm : 1 ≤ M) :
    M*(M+1)+2 ≤ (M+1)^2 := by nlinarith

theorem direction_step (M Z t : ℕ) (hz : Z ≤ t*M) :
    2*((M+1)*(Z+M)) ≤ (2*t+2)*(M*(M+1)) := by
  nlinarith [Nat.mul_le_mul_left (2*(M+1)) hz]

/-- Basis and input denominators may be cleared separately. -/
theorem clear_columns {R ι : Type*} [CommRing R] [Fintype ι] [DecidableEq ι]
    (B : Matrix ι ι R) (a c : R) (x v : ι → R) (h : B *ᵥ x = c • v) :
    (a*B.det) • x = c • (B.adjugate *ᵥ (a • v)) := by
  have w := congrArg (fun u => B.adjugate *ᵥ u) h
  change B.adjugate *ᵥ B *ᵥ x = B.adjugate *ᵥ (c • v) at w
  rw [mulVec_mulVec,adjugate_mul,smul_mulVec,one_mulVec,Matrix.mulVec_smul] at w
  rw [Matrix.mulVec_smul,smul_comm c a,SemigroupAction.mul_smul,w]

theorem rectangle (D b : ℕ) (hd : 1 ≤ D) (hb : b ≤ D) :
    (5*D^2+1)*b ≤ 6*D^3 := by
  calc
    _ ≤ (5*D^2+D^2)*D := Nat.mul_le_mul
      (Nat.add_le_add_left (one_le_pow₀ hd) _) hb
    _ = _ := by ring

theorem adjusted_cost (h D : ℕ) (hh : 1 ≤ h) (hd : 1 ≤ D) :
    10*h*D^3*(5000*(h*D)^5)+h^2*D^3+2*D*h*(5000*(h*D)^5)
      ≤ 2^20*h^8*D^8 := by
  have h1 : h^6*D^8 ≤ h^8*D^8 :=
    Nat.mul_le_mul_right _ (Nat.pow_le_pow_right hh (by decide))
  have h2 : h^2*D^3 ≤ h^8*D^8 :=
    Nat.mul_le_mul (Nat.pow_le_pow_right hh (by decide)) (Nat.pow_le_pow_right hd (by decide))
  have h3 : h^6*D^6 ≤ h^8*D^8 :=
    Nat.mul_le_mul (Nat.pow_le_pow_right hh (by decide)) (Nat.pow_le_pow_right hd (by decide))
  linarith only [h1,h2,h3,Nat.zero_le (h^8*D^8)]

theorem both_orders {A B u k : ℕ} (hA : 4*A^2 ≤ 2^k) (hB : 4*u*B ≤ 2^k) :
    2*(2*A^2+2*u*B) ≤ 2^(k+1) := by
  rw [pow_succ 2 k]
  linarith only [hA,hB]

def fullParams (m d b n w k N N' B n' j : ℕ) : Prop :=
    k=(d-1)*2^m+d+m+6 ∧ 13*m ≤ 6*24 ∧ 54+7*m ≤ 12*(m+1) ∧
    2*(m+2+(d-1)*2^(m-1))+3 ≤ k ∧
    3+d+(m+3+(d-1)*2^m) ≤ k ∧ 2^(m+1) ≤ 2^d ∧
    (3*d+40)*8^(m-1)+200*(8^(m-1)-1)/7+360*d*3^m+30 < b ∧
    (k+10)*2000000000+16*k+10 < b*n ∧
    (k+10)*40000000000000000+10 < b*10^17 ∧
    4*b*(n+300)*w*1001+10 ≤ N ∧ 18*b*(n+300)+9 ≤ N' ∧
    4*B*(n'+300)*w*1001+10+j ≤ N ∧ 18*B*(n'+300)+9+j ≤ N' ∧
    d*3^m+10 ≤ B ∧ 4000000000*j+4 < B*n'

theorem full_parameters :
    fullParams 10 33 24000000000 2750 286 32817 84000000000000000000
      1320000000000000 1950000 37000000 17500 ∧
    fullParams 11 59 270000000000 885 364 118860 470000000000000000000
      5800000000000000 10500000 30000000 75000 ∧
    20+16*8 ≤ 200 ∧ 16*8 ≤ 160 := by
  unfold fullParams
  decide

def fullConclusion (b n k w N N' : ℕ) : Prop :=
  let r := b*(n+300)
  let j := r*w*1001
  let result := fun z : ℕ => (∀ p : PrimitiveBox, p.D < (tower 4 z : ℤ)) ∧
    (BoundedWitness (tower 4 z) ↔ ExistsPerfect)
  (LowFactor b k n j (4*j+1) → Plane k → result N) ∧
  (LowFactor b k n (16*r) (18*r) → Plane k → result N')

theorem full_proposals :
    fullConclusion 24000000000 2750 32817 286 84000000000000000000 1320000000000000 ∧
    fullConclusion 270000000000 885 118860 364 470000000000000000000 5800000000000000 := by
  unfold fullConclusion
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩
  all_goals
    exact Cuboid.Tangent.conditional (by decide) (by decide) (by decide)
      (by decide) (by decide)

#print axioms slot_degree
#print axioms half_step
#print axioms direction_step
#print axioms clear_columns
#print axioms rectangle
#print axioms adjusted_cost
#print axioms both_orders
#print axioms full_parameters
#print axioms full_proposals
#print axioms vanishing_minor
#print axioms stable
#print axioms hasse_lift
#print axioms join
#print axioms tags
#print axioms quad
#print axioms residue_margin
#print axioms order_split
#print axioms budget
#print axioms indices
#print axioms proposals
end Cuboid.Flag
