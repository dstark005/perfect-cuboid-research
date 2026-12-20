import CuboidRotationWalk

/-!
The same three square classes constrain every prime of the body and all
four rotation tests. See research/cuboid_rotation_forcing.md.
-/
namespace Cuboid.RotationForcing

variable {K : Type*} [Field K]

/-- The row singled out is x. Set A = (g+z)(h+y), B = (g-z)(h-y).
The three quantities of interest are 2A and its cyclic permutations. -/
theorem row_data {x y z g h : K} (hg : g^2=x^2+z^2) (hh : h^2=x^2+y^2) :
    ((g+z)*(h+y))*((g-z)*(h-y))=x^4 ∧
    (g+z)*(h+y)-(g-z)*(h-y)=2*(y*g+z*h) := by
  constructor
  · linear_combination (h^2-y^2)*hg + x^2*hh
  · ring

theorem face_product {f y z : K} (hf : f^2=y^2+z^2) :
    2*(f+y)*(f+z)=(f+y+z)^2 := by linear_combination hf

theorem class_product {x y z f g h : K}
    (hf : f^2=y^2+z^2) (hg : g^2=x^2+z^2) (hh : h^2=x^2+y^2) :
    2*(g+z)*(h+y) * (2*(h+x)*(f+z)) * (2*(f+y)*(g+x)) =
      ((f+y+z)*(g+x+z)*(h+x+y))^2 := by
  rw [mul_pow,mul_pow,← face_product hf,← face_product hg,← face_product hh]
  ring

theorem two_lifts {x f A B t n : K}
    (h : A*B=x^4) (ht : A-B=2*(t-x*f)) (hn : x^2+f^2=n) :
    (x*f+A)^2=n*x^2+2*t*A ∧ (x*f-B)^2=n*x^2-2*t*B := by
  constructor
  · linear_combination h + A*ht + x^2*hn
  · linear_combination h - B*ht + x^2*hn

/-- The two abscissas are on the cubic with roots 0, 1 and d.
On a perfect box u = (T+C)/(Dx), v = (T-C)/(Dx). -/
theorem cubic_point {u v d : K} (h : d=u^2-(u^2-1)*v^2) :
    (u*(u^2-1)*v)^2=u^2*(u^2-1)*(u^2-d) := by
  linear_combination u^2*(u^2-1)*h

/-- The identity underlying the two complementary coordinates. -/
theorem norm_relation {x A B n t a b : K}
    (h : A*B=x^4) (ha : a^2=n*x^2+2*t*A) (hb : b^2=n*x^2-2*t*B) :
    n*x^2*a^2-2*t*A*b^2=(n^2+4*t^2)*x^4 := by
  linear_combination n*x^2*ha - 2*t*A*hb + 4*t^2*h

private theorem scaled_square {a b c : K} (hb : b ≠ 0) (h : a^2=c*b^2) :
    IsSquare c := by
  apply (isSquare_iff_exists_sq _).mpr
  exact ⟨a/b, by rw [div_pow,h,mul_div_cancel_right₀ _ (pow_ne_zero 2 hb)]⟩

/-- At a body prime, one of two explicit expressions gives the square.
This includes x = 0 in the residue field. -/
theorem body_split {x y z g h : K} (hg : g^2=x^2+z^2)
    (hh : h^2=x^2+y^2) (hn : g^2+y^2=0) :
    IsSquare (2*((g+z)*(h+y))) := by
  let U := g+z
  let V := h+y
  have hu : U^2+x^2=2*g*U := by dsimp [U]; linear_combination -hg
  have hv : V^2-x^2=2*y*V := by dsimp [V]; linear_combination hh
  have hp : (U^2+V^2)*((U*V)^2+x^4)=0 := by
    calc
      _ = ((U^2+x^2)*V)^2 + ((V^2-x^2)*U)^2 := by ring
      _ = 4*(g^2+y^2)*(U*V)^2 := by rw [hu,hv]; ring
      _ = 0 := by rw [hn]; ring
  change IsSquare (2*(U*V))
  rcases mul_eq_zero.mp hp with h1|h2
  · exact (isSquare_iff_exists_sq _).mpr ⟨U+V,by linear_combination -h1⟩
  · by_cases hx : x=0
    · rw [hx] at h2
      have hz : U*V=0 := sq_eq_zero_iff.mp (by simpa using h2)
      simp [hz]
    · exact scaled_square (a:=U*V+x^2) hx (by linear_combination h2)

/-- The proof uses no division by a face or an edge. -/
theorem test_split {x f A B t n : K} (h2 : (2:K) ≠ 0)
    (h : A*B=x^4) (ht : A-B=2*(t-x*f)) (hn : x^2+f^2=n)
    (hne : n ≠ 0) (hr : n^2+4*t^2=0) : IsSquare (2*A) := by
  have ht0 : t ≠ 0 := by
    intro he
    rw [he] at hr
    exact hne (sq_eq_zero_iff.mp (by simpa using hr))
  by_cases hz : A=0
  · simp [hz]
  by_cases hx : x=0
  · rw [hx] at h ht hn
    have hb : B=0 := (mul_eq_zero.mp (show A*B=0 by simpa using h)).resolve_left hz
    have he : A=2*t := by simpa [hb] using ht
    have hf : f^2=n := by simpa using hn
    have hf0 : f ≠ 0 := by
      intro h0
      rw [h0] at hf
      exact hne (by simpa using hf.symm)
    exact scaled_square (a:=n+2*t) hf0 (by rw [he,hf]; linear_combination hr)
  obtain ⟨ha,hb⟩ := two_lifts h ht hn
  have he := norm_relation h ha hb
  rw [hr,zero_mul] at he
  have hb0 : x*f-B ≠ 0 := by
    intro heq
    rw [heq] at he
    have ha0 : (x*f+A)^2=0 := by
      apply (mul_eq_zero.mp (show n*x^2*(x*f+A)^2=0 by simpa using he)).resolve_left
      exact mul_ne_zero hne (pow_ne_zero 2 hx)
    have hta : 2*t=0 := by linear_combination sq_eq_zero_iff.mp ha0 + heq - ht
    exact mul_ne_zero h2 ht0 hta
  apply scaled_square (a:=(n-2*t)*x*(x*f+A)) (mul_ne_zero hne hb0)
  linear_combination (x^2*(x*f+A)^2-2*A*(x*f-B)^2)*hr - 4*t*he

/-- Uniform implication for each prime and each signed orientation. -/
theorem all_tests_split {x y z f g h n t : K} (h2 : (2:K) ≠ 0)
    (hn : x^2+f^2=n) (hy : g^2+y^2=n) (hg : g^2=x^2+z^2)
    (hh : h^2=x^2+y^2) (ht : t=x*f+y*g+z*h)
    (hp : n=0 ∨ n^2+4*t^2=0) : IsSquare (2*((g+z)*(h+y))) := by
  by_cases he : n=0
  · exact body_split hg hh (hy.trans he)
  obtain ⟨hab,hs⟩ := row_data hg hh
  exact test_split h2 hab (by linear_combination hs - 2*ht) hn he (hp.resolve_left he)

#print axioms class_product
#print axioms cubic_point
#print axioms norm_relation
#print axioms all_tests_split


/-- The class does not change under any word of rotations.
The identity is given before division by the square of the content. -/
theorem transported_class {x y z g h n : K} (t : K)
    (hg : g^2=x^2+z^2) (hh : h^2=x^2+y^2) :
    let A := (g+z)*(h+y)
    let A' := ((n*g+2*t*y)+(n*z-2*t*h))*((n*h+2*t*z)+(n*y-2*t*g))
    A*A'=(n*A-2*t*x^2)^2 := by
  dsimp
  have hab := (row_data hg hh).1
  linear_combination 4*t^2*hab - 2*n*t*((g+z)*(h+y))*hg -
    2*n*t*((g+z)*(h+y))*hh

/-- If Y² = X(X−1)(X−d), the duplication abscissa is
(X²−d)²/(4Y²). The numerator of its difference from d is a square. -/
theorem double_root (X d : K) :
    (X^2-d)^2-4*d*(X*(X-1)*(X-d))=(X^2-2*d*X+d)^2 := by ring

/-- The doubling test at d = 1+4t² is precisely the rotation condition.
The inequalities on t and d exclude singular cubics. -/
theorem half_iff {t d : ℚ} (ht : t ≠ 0) (hd : d=1+4*t^2) :
    (∃ X Y : ℚ, Y ≠ 0 ∧ Y^2=X*(X-1)*(X-d) ∧
      (X^2-d)^2=4*d*Y^2) ↔ IsSquare d := by
  constructor
  · rintro ⟨X,Y,hY,_,h⟩
    apply scaled_square (a:=X^2-d) (mul_ne_zero (by norm_num : (2:ℚ) ≠ 0) hY)
    linear_combination h
  · intro hs
    obtain ⟨s,hs⟩ := (isSquare_iff_exists_sq d).mp hs
    let r := 2*t
    have hr : r ≠ 0 := mul_ne_zero (by norm_num) ht
    have h : s^2-r^2=1 := by dsimp [r]; linear_combination hd - hs
    have hs0 : s ≠ 0 := by intro e; rw [e] at h; nlinarith [sq_nonneg r]
    have hp : s+r ≠ 0 := by
      intro e
      have he : (s+r)*(s-r)=1 := by linear_combination h
      rw [e,zero_mul] at he
      exact zero_ne_one he
    refine ⟨s*(s+r),s*r*(s+r),by exact mul_ne_zero (mul_ne_zero hs0 hr) hp,?_,?_⟩
    · rw [hs]
      linear_combination -s^2*r*(s+r)*h
    · rw [hs]
      have he : (s*(s+r))^2-s^2=2*s^2*r*(s+r) := by linear_combination s^2*h
      rw [he]
      ring

/-- A square at the abscissa Q of the translated point forces success
even if only the product of Q with a known square is given. -/
theorem translated_test {u v d : ℚ} (hv : v ≠ 0)
    (h : d=u^2-(u^2-1)*v^2) (hne : u^2 ≠ d) :
    IsSquare (d*(u^2-1)/(u^2-d)) ↔ IsSquare d := by
  have e : d*(u^2-1)/(u^2-d)*v^2 = d := by
    rw [div_mul_eq_mul_div,div_eq_iff (sub_ne_zero.mpr hne)]
    linear_combination d*h
  constructor
  · intro hs
    exact e ▸ hs.mul ((isSquare_iff_exists_sq _).mpr ⟨v,rfl⟩)
  · intro hs
    obtain ⟨s,hs⟩ := (isSquare_iff_exists_sq _).mp hs
    apply (isSquare_iff_exists_sq _).mpr
    exact ⟨s/v,by rw [div_pow,← hs,eq_div_iff (pow_ne_zero 2 hv)]; exact e⟩

#print axioms transported_class
#print axioms half_iff
#print axioms translated_test


/-- For a successful ratio v = a/b from the fourth-power factorization,
the abscissa of a rational half has 2X-1 = v⁴ or v⁻⁴. -/
theorem half_abscissa {v X d : ℚ} (hv : v ≠ 0)
    (hd : 4*v^4*d=(v^4+1)^2) (hx : X^2-2*d*X+d=0) :
    2*X-1=v^4 ∨ 2*X-1=(v⁻¹)^4 := by
  have h : (2*X-1-v^4)*((2*X-1)*v^4-1)=0 := by
    linear_combination 4*v^4*hx + (2*X-1)*hd
  rcases mul_eq_zero.mp h with e|e
  · exact .inl (sub_eq_zero.mp e)
  · right
    rw [inv_pow,← one_div,eq_div_iff (pow_ne_zero 4 hv)]
    exact sub_eq_zero.mp e

/-- The exceptional square abscissa would give a square-area triangle.
The nonexistence of such a triangle is the separate Fermat input. -/
theorem fermat_triangle {w v : ℚ} (h : 2*w^2-1=v^4) :
    (w^4-v^4)^2+(2*w^2*v^2)^2=(w^4+v^4)^2 ∧
    (w^4-v^4)*(2*w^2*v^2)=2*(w*v*(w^2-1))^2 := by
  constructor
  · ring
  · linear_combination 2*w^2*v^2*h

/-- A fixed line through three points of the cubic has squared intercept
equal to the product of their abscissas. This is the ordinary chord
part of the square-class homomorphism. -/
theorem chord_product {P Q S m b d : ℚ}
    (h : ∀ X : ℚ, X*(X-1)*(X-d)-(m*X+b)^2=(X-P)*(X-Q)*(X-S)) :
    P*Q*S=b^2 := by
  linear_combination h 0

/-- A half outside the chosen subgroup supplies the missing rational
half of the distinguished root, once the independent row classes
force the free coefficients of its double to be even. -/
theorem outside_half {G : Type*} [AddCommGroup G] (H : AddSubgroup G)
    (T Q : G) (hker : ∀ A : G, A+A=0 → A ∈ H)
    (hQ : Q ∉ H) (h : ∃ A ∈ H, Q+Q=A+A ∨ Q+Q=A+A+T) :
    ∃ B : G, B+B=T := by
  obtain ⟨A,hA,h|h⟩ := h
  · have e : (Q-A)+(Q-A)=0 := by
      rw [sub_add_sub_comm,h,sub_self]
    exact (hQ (by simpa using H.add_mem (hker _ e) hA)).elim
  · exact ⟨Q-A,by rw [sub_add_sub_comm,h,add_sub_cancel_left]⟩

#print axioms half_abscissa
#print axioms fermat_triangle
#print axioms chord_product
#print axioms outside_half


/-- Concrete lifts. The sign indexed by i has valuation exactly one,
and each of the other three has valuation zero. Additional square-class
and unit tests are in the Python audit. -/
def Marked (p i : ℕ) (x y z f g h D : ℤ) : Prop :=
  let n := D^2
  let q := (p:ℤ)^2
  let R := fun a : ℤ => n^2+4*a^2
  let marks := fun j t => if i=j then R t % (p:ℤ) = 0 ∧ R t % q ≠ 0 else R t % (p:ℤ) ≠ 0
  (x^2+y^2+z^2-n)%q=0 ∧ (x^2+f^2-n)%q=0 ∧
  (y^2+g^2-n)%q=0 ∧ (z^2+h^2-n)%q=0 ∧
  marks 0 (x*f+y*g+z*h) ∧ marks 1 (-x*f+y*g+z*h) ∧
  marks 2 (x*f-y*g+z*h) ∧ marks 3 (x*f+y*g-z*h)

theorem local_marks :
    Marked 5197 0 423 2558 4727 8739772 22343860 18244597 1029007 ∧
    Marked 6373 1 (-423) 131 2916 8695872 5080685 37715484 24657138 ∧
    Marked 6397 2 1459 (-4366) 2853 20636683 18737641 26790990 35125928 ∧
    Marked 7237 3 1984 4674 (-2564) 18376927 293808 37769054 42365399 := by
  norm_num [Marked]

#print axioms local_marks

end Cuboid.RotationForcing
