import CuboidNormDescent

/-! Cross-row obstructions. The only elliptic input is the point list
for y² = x(x-1)(x+4), supplied as an explicit hypothesis. -/
namespace Cuboid.RowCollision

theorem mod3 : ∀ x y : ZMod 3, x^2+y^2=0 → x=0 ∧ y=0 := by decide

theorem div3 {x y : ℤ} (h : 3 ∣ x^2+y^2) : 3 ∣ x ∧ 3 ∣ y := by
  have hz := (ZMod.intCast_zmod_eq_zero_iff_dvd _ 3).mpr (by norm_num; exact h :
    (↑(3:ℕ) : ℤ) ∣ x^2+y^2)
  push_cast at hz
  have hr := mod3 x y hz
  exact ⟨(ZMod.intCast_zmod_eq_zero_iff_dvd _ 3).mp hr.1,
    (ZMod.intCast_zmod_eq_zero_iff_dvd _ 3).mp hr.2⟩

theorem no3int (n : ℕ) (x y : ℤ) (hn : 0 < n) (h : x^2+y^2=3*(n:ℤ)^2) : False := by
  induction n using Nat.strong_induction_on generalizing x y with
  | h n ih =>
    obtain ⟨⟨a,ha⟩,⟨b,hb⟩⟩ := div3 (x:=x) (y:=y) ⟨_,h⟩
    rw [ha,hb] at h
    have e : (n:ℤ)^2=3*(a^2+b^2) := by linarith
    obtain ⟨c,hc⟩ := (div3 (x:=(n:ℤ)) (y:=0) ⟨a^2+b^2,by simpa using e⟩).1
    have h0 : (n:ℤ) = 3*((n/3:ℕ):ℤ) := by omega
    apply ih (n/3) (by omega) a b (by omega)
    rw [h0] at e
    linarith

theorem no3 (a b : ℚ) (h : a^2+b^2=3) : False := by
  apply no3int (a.den*b.den) (a.num*b.den) (b.num*a.den)
    (Nat.mul_pos a.den_pos b.den_pos)
  have ha : (a.num:ℚ) = a * a.den := by
    exact (div_eq_iff (by exact_mod_cast a.den_ne_zero : (a.den:ℚ) ≠ 0)).mp a.num_div_den
  have hb : (b.num:ℚ) = b * b.den := by
    exact (div_eq_iff (by exact_mod_cast b.den_ne_zero : (b.den:ℚ) ≠ 0)).mp b.num_div_den
  have H : ((a.num:ℚ)*b.den)^2+((b.num:ℚ)*a.den)^2=3*((a.den:ℚ)*b.den)^2 := by
    rw [ha,hb]
    linear_combination (a.den:ℚ)^2*(b.den:ℚ)^2*h
  exact_mod_cast H

theorem gram {x y z f g k : ℚ}
    (hf : f^2+x^2=1) (hg : g^2+y^2=1) (hk : k^2+z^2=1) :
    let u := g*k+y*z
    let v := f*k+x*z
    let w := f*g+x*y
    u^2+v^2+w^2-2*u*v*w=1 := by
  dsimp
  have e : f*g+x*y-(g*k+y*z)*(f*k+x*z)=(g*z-y*k)*(f*z-x*k) := by
    linear_combination -(f*g+x*y)*hk
  have p : 1-(g*k+y*z)^2=(g*z-y*k)^2 := by
    linear_combination -(k^2+z^2)*hg-hk
  have q : 1-(f*k+x*z)^2=(f*z-x*k)^2 := by
    linear_combination -(k^2+z^2)*hf-hk
  have h : (f*g+x*y-(g*k+y*z)*(f*k+x*z))^2 =
      (1-(g*k+y*z)^2)*(1-(f*k+x*z)^2) := by rw [e,p,q,mul_pow]
  linarith

theorem signed_square {x y z f g k : ℚ}
    (hf : f^2+x^2=1) (hg : g^2+y^2=1) (hk : k^2+z^2=1)
    (hs : x^2+y^2+z^2=1) :
    (x*f+y*g+z*k)^2=2*(g*k+y*z)*(f*k+x*z)*(f*g+x*y) := by
  have e := gram hf hg hk
  dsimp at e
  have t : (g*k+y*z)^2+(f*k+x*z)^2+(f*g+x*y)^2-(x*f+y*g+z*k)^2=1 := by
    linear_combination (g^2+k^2-x^2)*hf+(k^2+1-x^2-y^2)*hg+
      (2-x^2-y^2-z^2)*hk + (x^2+y^2+z^2-2)*hs
  linarith

def Endpoint : Prop := ∀ X Y : ℚ, -4 < X → X < 0 → Y^2=X*(X-1)*(X+4) → False

set_option maxHeartbeats 1200000 in
theorem no_complement (ban : Endpoint) {x y z f g k : ℚ}
    (hf : f^2+x^2=1) (hg : g^2+y^2=1) (hk : k^2+z^2=1)
    (hs : x^2+y^2+z^2=1) (hz : z ≠ 0) (hK : k ≠ 0)
    (hw : 0 < f*g+x*y) (hw' : f*g+x*y < 1) :
    (g*k+y*z)^2+(f*k+x*z)^2 ≠ 1 := by
  intro bad
  let w := f*g+x*y
  let r := f*g-x*y
  let t := g*x+f*y
  have gr := gram hf hg hk
  dsimp at gr
  have sub : (f*g+x*y)*(2*(g*k+y*z)*(f*k+x*z)-(f*g+x*y))=0 := by linarith
  have zero := (mul_eq_zero.mp sub).resolve_left hw.ne'
  have h0 : (1-2*z^2)*r+2*z*k*t=0 := by
    unfold r t
    linear_combination zero-2*f*g*hk
  have h1 : r^2+t^2=1 := by
    unfold r t
    linear_combination (g^2+y^2)*hf+hg
  have h2 : w*r=z^2 := by
    unfold w r
    linear_combination g^2*hf+(1-x^2)*hg-hs
  have h3 : r^2=4*z^2*k^2 := by
    linear_combination ((1-2*z^2)*r-2*z*k*t)*h0+4*z^2*k^2*h1-4*z^2*r^2*hk
  have h4 : 4*w^2*k^2=z^2 := by
    apply mul_left_cancel₀ (pow_ne_zero 2 hz)
    linear_combination (w*r+z^2)*h2-w^2*h3
  have h5 : (1/k)^2=1+4*w^2 := by
    field_simp
    linarith
  have h6 : (g*x-f*y)^2+w^2=1 := by
    unfold w
    linear_combination (g^2+y^2)*hf+hg
  change 0 < w at hw
  change w < 1 at hw'
  apply ban (-4*w^2) (4*w*(g*x-f*y)*(1/k)) (by nlinarith) (by nlinarith)
  linear_combination 16*w^2*(1/k)^2*h6+16*w^2*(1-w^2)*h5

/-- Two entries u and 2ub in distinct rows, u²+b²=1, would give
either the complementary entry b or a sum of two rational squares equal to 3. -/
theorem no_double_angle {u b w S : ℚ} (hu : u ≠ 0) (hb : b ≠ 0)
    (unit : u^2+b^2=1)
    (gramEq : u^2+(2*u*b)^2+w^2-2*u*(2*u*b)*w=1)
    (signed : S^2=2*u*(2*u*b)*w) (other : u^2+w^2 ≠ 1) : False := by
  have e : (w-b)*(w-b*(4*u^2-1))=0 := by
    linear_combination gramEq-unit
  have he := (mul_eq_zero.mp e).resolve_left (by intro h; apply other; rwa [sub_eq_zero.mp h])
  have q : S^2+(2*u*b*b)^2=3*(2*u*b*u)^2 := by
    linear_combination signed+4*u^2*b*he+4*u^2*b^2*unit
  apply no3 (S/(2*u*b*u)) ((2*u*b*b)/(2*u*b*u))
  rw [div_pow,div_pow,← add_div,div_eq_iff (by positivity : (2*u*b*u)^2 ≠ 0)]
  exact q

theorem forbid_pair (ban : Endpoint) {x y z f g k b : ℚ}
    (hf : f^2+x^2=1) (hg : g^2+y^2=1) (hk : k^2+z^2=1)
    (hs : x^2+y^2+z^2=1) (hy : y ≠ 0) (hz : z ≠ 0) (hG : g ≠ 0) (hK : k ≠ 0)
    (hu : g*k+y*z ≠ 0) (hv : 0 < f*k+x*z) (hv' : f*k+x*z < 1)
    (hw : 0 < f*g+x*y) (hw' : f*g+x*y < 1)
    (hb : b ≠ 0) (unit : (g*k+y*z)^2+b^2=1) :
    f*k+x*z ≠ b ∧ f*k+x*z ≠ 2*(g*k+y*z)*b := by
  constructor
  · intro e
    apply no_complement ban hf hg hk hs hz hK hw hw'
    rwa [e]
  · intro e
    have t := no_complement ban hf hk hg (by linarith) hy hG hv hv'
    rw [mul_comm k g,mul_comm z y] at t
    have d := gram hf hg hk
    have s := signed_square hf hg hk hs
    dsimp at d s
    rw [e] at d s
    exact no_double_angle hu hb unit d s t

#print axioms no3
#print axioms gram
#print axioms signed_square
#print axioms no_complement
#print axioms no_double_angle
#print axioms forbid_pair
end Cuboid.RowCollision
