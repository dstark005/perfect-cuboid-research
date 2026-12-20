import CuboidCutoffRecovery

namespace Cuboid.SignedResidual
open Cuboid.CutoffPairs

/-- The two opposite products of the three primitive hypotenuse shifts. -/
theorem shifts {D f g h : ℚ} (faces : f^2+g^2+h^2=2*D^2) :
    (D+f)*(D+g)*(D+h)+(D-f)*(D-g)*(D-h)=D*(f+g+h)^2 ∧
    (D+f)*(D+g)*(D+h)-(D-f)*(D-g)*(D-h)=2*(D^2*(f+g+h)+f*g*h) := by
  constructor
  · linear_combination -D*faces
  · ring

theorem factors {W T s d e : ℚ} (hs : d^2+e^2=W*s^2) (ht : d*e=T) :
    W*s^2+2*T=(d+e)^2 ∧ W*s^2-2*T=(d-e)^2 := by
  constructor
  · linear_combination -hs - 2*ht
  · linear_combination -hs + 2*ht

/-- Pair the first two Paulsen-West abscissas, using z or -z for
    the relative choice of sign of the ordinates. -/
theorem pair_chord {a b c z : ℚ} (rel : a*b+b*c+c*a=1)
    (hz : (1-a^2)*(1-b^2)=4*a*b*z^2) :
    ((a+b)*(1-a*b)-4*a*b*z)*(c+z)=(1+c*z)*(a-b)^2 := by
  have h₁ : (1-a*b)^2-(a-b)^2=4*a*b*z^2 := by linear_combination hz
  have h₂ : (a+b)^2*(1-c^2)=4*a*b*(1-z^2) := by
    linear_combination -(three_squares rel).2 - hz
  have h₃ : (a+b)*c=1-a*b := by linear_combination rel
  linear_combination (1+c*z)*h₁ + z*c*h₂ + (1-a*b+z*(c*((a+b)*c+1-a*b)-(a+b)))*h₃

/-- Sum and product formulas for addition and subtraction of the third
    point translated by (0,0) on Y²=X³-X. Here m=fg and n=xy. -/
theorem last_chord {c z m n X : ℚ} (hc : c ≠ 0) (hs : c+z ≠ 0)
    (hx : X*(c+z)=1+c*z)
    (hm : z*(1+c^2)=2*c*m) (hn : z*(1-c^2)=2*c*n) :
    n*z*(c*X+1)*(X-c)=(1+m)*(c*X-1)^2 ∧
    n*z*(X+c)= -(m+z^2)*(c*X-1) := by
  have h₁ : c*X-1= -z*(X-c) := by linear_combination hx
  have h₂ : n*(c*X+1)=(1+m)*z*(X-c) := by
    apply mul_left_cancel₀ hs
    linear_combination (n*c-(1+m)*z)*hx + n*hm - (1+m)*hn
  have h₃ : n*(X+c)=(m+z^2)*(X-c) := by
    apply mul_left_cancel₀ hs
    apply mul_left_cancel₀ hc
    linear_combination c*(n-m-z^2)*hx - ((1+c^2)/2+c*z)*hn + (1-c^2)/2*hm
  constructor
  · rw [h₁]
    linear_combination z*(X-c)*h₂
  · rw [h₁]
    linear_combination z*h₃

theorem two_roots {f g h z : ℚ} (hf : f^2+g^2=1+z^2) (hh : h^2=1-z^2) :
    (f+g+h)^2+(f+g-h)^2=4*(1+f*g) ∧
    (f+g+h)*(f+g-h)=2*(f*g+z^2) := by
  constructor
  · linear_combination 2*hf+2*hh
  · linear_combination hf-hh

def faces (p : ℕ) : List (ZMod p) :=
  ((List.range p).map (fun n : ℕ => (n : ZMod p))).filter
    (fun f => (squares p).contains (1-f^2))

def noUnit (p : ℕ) : Bool :=
  let fs := faces p
  fs.all fun f => fs.all fun g => fs.all fun h =>
    !(f^2+g^2+h^2 == 2 && (squares p).contains ((1+f)*(1+g)*(1+h)))

theorem face_mem {p : ℕ} [NeZero p] {f : ZMod p}
    (h : 1-f^2 ∈ squares p) : f ∈ faces p := by
  rw [faces,List.mem_filter,List.mem_map]
  exact ⟨⟨f.val,List.mem_range.mpr f.val_lt, ZMod.natCast_zmod_val f⟩,by simpa using h⟩

theorem unit_test {p : ℕ} [NeZero p] {f g h : ZMod p} (he : noUnit p = true)
    (hf : 1-f^2 ∈ squares p) (hg : 1-g^2 ∈ squares p) (hh : 1-h^2 ∈ squares p)
    (hs : f^2+g^2+h^2=2) (hc : (1+f)*(1+g)*(1+h) ∈ squares p) : False := by
  unfold noUnit at he
  have e := List.all_eq_true.mp (List.all_eq_true.mp (List.all_eq_true.mp he f
    (face_mem hf)) g (face_mem hg)) h (face_mem hh)
  simp [hs,hc] at e

def noShiftPair (p : ℕ) : Bool :=
  let r := squares p
  r.all fun a => r.all fun b =>
    let u := a+b
    let v := 1-a*b
    !(r.contains ((1-a^2)*(1-b^2)) && r.contains (u^2-v^2) &&
      r.contains ((1-a^2)*u*v) && r.contains ((1+a)*(1+b)*(u+v)*u))

theorem shift_test {p : ℕ} (he : noShiftPair p = true) {a b : ZMod p}
    (ha : a ∈ squares p) (hb : b ∈ squares p)
    (h₁ : (1-a^2)*(1-b^2) ∈ squares p)
    (h₂ : (a+b)^2-(1-a*b)^2 ∈ squares p)
    (h₃ : (1-a^2)*(a+b)*(1-a*b) ∈ squares p)
    (h₄ : (1+a)*(1+b)*(a+b+(1-a*b))*(a+b) ∈ squares p) : False := by
  unfold noShiftPair at he
  have e := List.all_eq_true.mp (List.all_eq_true.mp he a ha) b hb
  simp [h₁,h₂,h₃,h₄] at e

set_option maxHeartbeats 12000000
set_option maxRecDepth 8000
theorem p17 : noUnit 17 = true := by decide +kernel
theorem p23 : noUnit 23 = true := by decide +kernel
theorem p43 : noUnit 43 = true := by decide +kernel
theorem p53 : noShiftPair 53 = true := by decide +kernel

#print axioms shifts
#print axioms factors
#print axioms pair_chord
#print axioms last_chord
#print axioms two_roots
#print axioms unit_test
#print axioms shift_test
#print axioms p17
#print axioms p23
#print axioms p43
#print axioms p53
end Cuboid.SignedResidual
