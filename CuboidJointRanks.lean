import CuboidRowRanks

namespace Cuboid.JointRanks

/-- The two points with opposite abscissas on the same integral model.
Here x,y,z are the signed physical edges. -/
theorem opposite {x y z g h D C : ℤ}
    (hg : g^2+y^2=D^2) (hh : h^2+z^2=D^2)
    (hb : x^2+y^2+z^2=D^2) (hc : C=g*h+y*z) :
    (C*(g+h))^2=C*(C+x^2)*(C+D^2) ∧
    (-C*(g-h))^2=(-C)*(-C+x^2)*(-C+D^2) := by
  have he : g^2+h^2=x^2+D^2 := by linarith
  have hp : C*(g*h-y*z)=D^2*x^2 := by
    rw [hc]
    linear_combination h^2*hg+(D^2-y^2)*hh-D^2*hb
  constructor
  · linear_combination C^2*he+C*hp - C^2*hc
  · linear_combination C^2*he-C*hp + C^2*hc

theorem chord {g h x D : ℚ} (he : g^2+h^2=x^2+D^2) (C : ℚ) :
    C*(g+h)-(-C*(g-h))=g*(C-(-C)) ∧
    g^2-(x^2+D^2)-C-(-C)= -h^2 := by
  exact ⟨by ring,by linarith⟩

/-- The positive abscissa cannot be a square if the right-triangle
theorem is assumed. This is the square-area construction in normalized units. -/
theorem square_area {u w : ℚ} (h : (u^2)^2+w^2=1) :
    (2*u^2)^2+(w^2)^2=(1+u^4)^2 ∧ (2*u^2)*w^2=2*(u*w)^2 := by
  constructor
  · linear_combination (w^2+1-u^4)*h
  · ring

theorem pick_unit {p U V y z : ℤ} (he : U-V=2*y*z) (h : ¬p ∣ 2*y*z) :
    ¬ p ∣ U ∨ ¬ p ∣ V := by
  by_cases hu : p ∣ U
  · right
    intro hv
    exact h (he ▸ dvd_sub hu hv)
  exact Or.inl hu

/-- The abscissas after translating H by (-x²,0) and K by (-D²,0). -/
theorem translates {x y z g h D : ℚ}
    (hh : h^2=x^2+y^2) (hg : g^2=x^2+z^2) (hd : x^2+y^2+z^2=D^2)
    (hy : y ≠ 0) :
    -x^2+(-x^2)*(D^2-x^2)/(-h^2+x^2)=(x*z/y)^2 ∧
    -D^2+(-D^2)*(x^2-D^2)/(-g^2+D^2)=(D*z/y)^2 := by
  rw [show -h^2+x^2= -y^2 by linarith,show -g^2+D^2=y^2 by linarith]
  constructor
  · field_simp
    linear_combination -x^2*hd
  · field_simp
    linear_combination -D^2*hd

variable {A : Type*} [AddCommGroup A]

/-- No two-torsion in the kernel and three non-doubles give independence.
This argument only uses an abelian group, with no rank or saturation oracle. -/
theorem independence (P Q : A) (K : AddSubgroup A) (hP : P ∈ K) (hQ : Q ∈ K)
    (hK : ∀ R ∈ K, R+R=0 → R=0)
    (hp : ∀ R ∈ K, R+R ≠ P) (hq : ∀ R ∈ K, R+R ≠ Q)
    (hs : ∀ R ∈ K, R+R ≠ P+Q)
    (m n : ℤ) (hrel : m • P+n • Q=0) : m=0 ∧ n=0 := by
  suffices ∀ k : ℕ, ∀ a b : ℤ, a.natAbs+b.natAbs=k → a • P+b • Q=0 → a=0 ∧ b=0 from
    this _ m n rfl hrel
  intro k
  induction k using Nat.strong_induction_on with
  | h k ih =>
    intro a b hab hr
    by_cases hz : k=0
    · omega
    let R := (a/2) • P+(b/2) • Q
    have hR : R ∈ K := K.add_mem (K.zsmul_mem hP _) (K.zsmul_mem hQ _)
    have e : R+R+(a%2) • P+(b%2) • Q=0 := by
      have ha := congrArg (fun j : ℤ => j • P) (Int.mul_ediv_add_emod a 2)
      have hb := congrArg (fun j : ℤ => j • Q) (Int.mul_ediv_add_emod b 2)
      dsimp only at ha hb
      rw [add_zsmul,mul_zsmul,two_zsmul] at ha hb
      dsimp [R]
      rw [← ha,← hb] at hr
      convert hr using 1
      abel
    rcases Int.emod_two_eq_zero_or_one a with ha|ha <;>
      rcases Int.emod_two_eq_zero_or_one b with hb|hb <;>
      simp only [ha,hb,zero_zsmul,one_zsmul,add_zero] at e
    · have e' := hK R hR e
      have hi := ih ((a/2).natAbs+(b/2).natAbs) (by omega) (a/2) (b/2) rfl e'
      omega
    · exact False.elim (hq (-R) (K.neg_mem hR) (by rw [← neg_add]; exact neg_eq_of_add_eq_zero_right e))
    · exact False.elim (hp (-R) (K.neg_mem hR) (by rw [← neg_add]; exact neg_eq_of_add_eq_zero_right e))
    · rw [add_assoc (R+R)] at e
      exact False.elim (hs (-R) (K.neg_mem hR) (by rw [← neg_add]; exact neg_eq_of_add_eq_zero_right e))

/-- The second test needs two subgroups separating opposite parity cases.
L is one level deeper at 2 and M consists of points of nonsingular reduction
at an odd prime of the body. K is the kernel of reduction at 2. -/
theorem two_places (R S : A) (K L M : AddSubgroup A)
    (hR : R ∈ K) (hS : S ∈ K) (hK : ∀ T ∈ K, T+T=0 → T=0)
    (hr : R ∉ L) (hrr : R+R ∈ L) (hss : S+S ∈ L)
    (hrm : R ∈ M) (hsm : S ∉ M) (hssm : S+S ∈ M)
    (m n : ℤ) (hrel : m • R+n • S=0) : m=0 ∧ n=0 := by
  let W := L ⊓ M
  let J : AddSubgroup A :=
    { carrier := {T : A | T ∈ K ∧ T+T ∈ W}
      zero_mem' := ⟨K.zero_mem,by simp⟩
      add_mem' := by
        rintro a b ⟨ha,ha'⟩ ⟨hb,hb'⟩
        exact ⟨K.add_mem ha hb, by rw [add_add_add_comm]; exact W.add_mem ha' hb'⟩
      neg_mem' := by
        rintro a ⟨ha,ha'⟩
        exact ⟨K.neg_mem ha, by rw [← neg_add]; exact W.neg_mem ha'⟩ }
  have rj : R ∈ J := ⟨hR,hrr,M.add_mem hrm hrm⟩
  have sj : S ∈ J := ⟨hS,hss,hssm⟩
  have rn : R ∉ W := fun h => hr h.1
  have sn : S ∉ W := fun h => hsm h.2
  have rs : R+S ∉ W := by
    intro h
    exact hsm (by simpa using M.sub_mem h.2 hrm)
  have nh (T : A) (ht : T ∉ W) (U : A) (hu : U ∈ J) : U+U ≠ T :=
    fun e => ht (e ▸ (show U+U ∈ W from hu.2))
  exact independence R S J rj sj (fun T h => hK T h.1)
    (nh R rn) (nh S sn) (nh (R+S) rs) m n hrel

/-- A much smaller body search can also bound the size of three
simultaneous primitive row denominators. -/
theorem row_product (k a b c : ℕ) :
    (k*b*c)*(k*a*c)*(k*a*b)=k*(k*a*b*c)^2 := by ring

theorem radii {B u v L : ℕ} (h1 : L < B*u) (h2 : L < B*v) :
    L^2 < (B*u*v)*B := by
  rw [show B*u*v*B=B*u*(B*v) by ring, pow_two]
  exact Nat.mul_lt_mul_of_lt_of_lt h1 h2

theorem two_rows {D B C L H : ℕ} (hb : B ≤ H) (hc : C ≤ H)
    (hpair : D ≤ B*C) (hL : L^2 < D*B) :
    L^2 < H^3 := by
  calc
    L^2 < D*B := hL
    _ ≤ (H*H)*H := Nat.mul_le_mul (hpair.trans (Nat.mul_le_mul hb hc)) hb
    _ = H^3 := by ring

theorem three_rows {D B C E L H : ℕ} (hb : B ≤ H) (hc : C ≤ H) (he : E ≤ H)
    (htriple : D^2 ≤ B*C*E) (hL : L^2 < D*B) :
    L^4 < H^5 := by
  calc
    L^4 = L^2 * L^2 := by ring
    _ < D*B*(D*B) := Nat.mul_lt_mul_of_lt_of_lt hL hL
    _ = D^2*(B*B) := by ring
    _ ≤ (H*H*H)*(H*H) := Nat.mul_le_mul
      (htriple.trans (Nat.mul_le_mul (Nat.mul_le_mul hb hc) he)) (Nat.mul_le_mul hb hb)
    _ = H^5 := by ring

theorem thresholds :
    (2080083:ℕ)^3 ≤ 3000000000^2 ∧ (3000000000:ℕ)^2 < 2080084^3 ∧
    (38167789:ℕ)^5 ≤ 3000000000^4 ∧ (3000000000:ℕ)^4 < 38167790^5 := by decide

#print axioms row_product
#print axioms radii
#print axioms two_rows
#print axioms three_rows
#print axioms thresholds
#print axioms two_places

#print axioms opposite
#print axioms chord
#print axioms square_area
#print axioms pick_unit
#print axioms translates
#print axioms independence
end Cuboid.JointRanks
