import CuboidCutoffAudit

namespace Cuboid.CutoffPairs

/-- The list contains all nonzero square residues, once each. -/
def squares (p : ℕ) : List (ZMod p) :=
  (((List.range p).map (fun n : ℕ => (n : ZMod p)^2)).filter (· != 0)).eraseDups

theorem listed {p : ℕ} [NeZero p] {x : ZMod p}
    (hn : x ≠ 0) (hs : ∃ a, x = a^2) : x ∈ squares p := by
  obtain ⟨a,rfl⟩ := hs
  rw [squares,List.mem_eraseDups,List.mem_filter,List.mem_map]
  exact ⟨⟨a.val,List.mem_range.mpr a.val_lt,by rw [ZMod.natCast_zmod_val]⟩, by simpa using hn⟩

def noPairs (p : ℕ) : Bool :=
  let r := squares p
  r.all fun a => r.all fun b =>
    let u := a+b
    let v := 1-a*b
    !(r.contains ((1-a^2)*(1-b^2)) && r.contains (u^2-v^2) && r.contains ((1-a^2)*u*v))

theorem obstruction {p : ℕ} [NeZero p] (hp : noPairs p = true)
    (a b : ZMod p)
    (h : ∀ x ∈ [a,b,(1-a^2)*(1-b^2),(a+b)^2-(1-a*b)^2,(1-a^2)*(a+b)*(1-a*b)],
        x ≠ 0 ∧ ∃ t, x=t^2) : False := by
  have mem : ∀ x ∈ [a,b,(1-a^2)*(1-b^2),(a+b)^2-(1-a*b)^2,(1-a^2)*(a+b)*(1-a*b)],
      x ∈ squares p := fun x hx => listed (h x hx).1 (h x hx).2
  simp only [List.forall_mem_cons] at mem
  obtain ⟨ha,hb,h₁,h₂,h₃⟩ := mem
  unfold noPairs at hp
  have e := List.all_eq_true.mp (List.all_eq_true.mp hp a ha) b hb
  simp [h₁,h₂,h₃] at e

set_option maxHeartbeats 8000000
set_option maxRecDepth 6000

theorem small : noPairs 3 && noPairs 5 && noPairs 7 && noPairs 11 &&
    noPairs 13 && noPairs 19 := by decide +kernel
theorem p29 : noPairs 29 = true := by decide +kernel
theorem p37 : noPairs 37 = true := by decide +kernel
theorem p61 : noPairs 61 = true := by decide +kernel

/-- Square conditions before reduction, with a,b two square half-angles.
    Here c=t_i and u=a+b and v=1-ab. -/
theorem numerators {a b c r s h k l : ℚ}
    (rel : a*b+b*c+c*a=1)
    (ha : a=r^2) (hb : b=s^2)
    (h₁ : (1-a^2)*(1-b^2)=a*b*h^2)
    (h₂ : 1-c^2=k^2)
    (h₃ : (1-a^2)*c=l^2) :
    (1-a^2)*(1-b^2)=(r*s*h)^2 ∧
    (a+b)^2-(1-a*b)^2=((a+b)*k)^2 ∧
    (1-a^2)*(a+b)*(1-a*b)=((a+b)*l)^2 := by
  have uv : 1-a*b=(a+b)*c := by linear_combination -rel
  refine ⟨by rw [h₁,ha,hb]; ring,?_,?_⟩
  · rw [uv]
    linear_combination (a+b)^2*h₂
  · rw [uv]
    linear_combination (a+b)^2*h₃

theorem local_family (x : ℚ) :
    let a := (1-x^4)^2
    let b := x^2
    let u := a+b
    let v := 1-a*b
    let w := 1-3*x^4/2+2*x^6+3*x^8/8
    u*v-w^2 = x^12*(-31/8+5*x^2/2-9*x^4/64-x^6) ∧
    u^2-v^2=x^2*(1-x^4)*(x^6+2*x^4-2)*(x^8-2*x^6+2*x^2-2) := by
  dsimp
  constructor <;> ring

theorem three_squares {a b c : ℚ} (rel : a*b+b*c+c*a=1) :
    (1-a^2)*(1-b^2)*c+(1-b^2)*(1-c^2)*a+(1-c^2)*(1-a^2)*b=4*a*b*c ∧
    4*a*b-(1-a^2)*(1-b^2)=(a+b)^2*(1-c^2) := by
  have uv : 1-a*b=(a+b)*c := by linear_combination -rel
  constructor
  · linear_combination (a*b*c-a-b-c)*rel
  · linear_combination -(1-a*b+(a+b)*c)*uv

#print axioms listed
#print axioms local_family
#print axioms three_squares
#print axioms obstruction
#print axioms small
#print axioms p29
#print axioms p37
#print axioms p61
#print axioms numerators
end Cuboid.CutoffPairs
