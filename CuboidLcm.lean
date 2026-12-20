import CuboidDirectPair

namespace Cuboid.Lcm

/-- Product of the signed sums, with no division in the identity. -/
theorem shared_factor {X F l K C d M N i j : ℤ}
    (hrow : X^2+F^2=l^2) (htri : C^2=K^2+X^4)
    (ha : K+X*F=24*i*N^2) (hb : K-X*F=24*j*M^2)
    (hl : l=d*M*N) : M*N ∣ C := by
  apply (Int.pow_dvd_pow_iff (show 2 ≠ 0 by decide)).mp
  refine ⟨(d*X)^2+576*i*j,?_⟩
  have hp := congrArg₂ (· * ·) ha hb
  linear_combination htri + hp + X^2*hrow + X^2*(l+d*M*N)*hl

/-- Here x=G*X and D=G*l. The two physical cosine numerators are
G^2*C and G^2*C-2*y*z. -/
theorem product {g h y z X G l C : ℤ}
    (hg : g^2=(G*X)^2+z^2) (hh : h^2=(G*X)^2+y^2)
    (hd : (G*X)^2+y^2+z^2=(G*l)^2)
    (hc : g*h+y*z=G^2*C) :
    C*(G^2*C-2*y*z)=G^2*l^2*X^2 ∨ G=0 := by
  by_cases hz : G=0
  · exact Or.inr hz
  left
  apply mul_left_cancel₀ (show G^2 ≠ 0 by positivity)
  linear_combination h^2*hg + ((G*X)^2+z^2)*hh + (G*X)^2*hd -
    (g*h+G^2*C-y*z)*hc

/-- A divisibility valid even for partial common factors a and b. -/
theorem strip {G l X C y z a b α β γ : ℤ}
    (hp : C*(G^2*C-2*y*z)=G^2*l^2*X^2)
    (prim : α*(G*l)^2+β*(G*X)^2+γ*(2*y*z)=1)
    (ha : a ∣ C) (hal : a ∣ l^2) (hb : b ∣ C) (hbx : b ∣ X^2) :
    G^2*a*b ∣ C := by
  obtain ⟨s,hs⟩ := ha
  obtain ⟨t,ht⟩ := hb
  obtain ⟨u,hu⟩ := hal
  obtain ⟨v,hv⟩ := hbx
  refine ⟨α*u*t+β*v*s+γ*(s*t-u*v),?_⟩
  have h1 : (G*l)^2*C=G^2*a*b*(u*t) := by rw [mul_pow,hu,ht]; ring
  have h2 : (G*X)^2*C=G^2*a*b*(v*s) := by rw [mul_pow,hv,hs]; ring
  have h3 : (2*y*z)*C=G^2*a*b*(s*t-u*v) := by
    have hc : C*C=(a*s)*(b*t) := congrArg₂ (· * ·) hs ht
    have hx : l^2*X^2=(a*u)*(b*v) := congrArg₂ (· * ·) hu hv
    linear_combination -hp + G^2*hc - G^2*hx
  linear_combination -C*prim + α*h1 + β*h2 + γ*h3

/-- Exact scale determination from the two right triangles. -/
theorem recover {G l X C y z α β γ : ℤ}
    (hp : C*(G^2*C-2*y*z)=G^2*l^2*X^2)
    (prim : α*(G*l)^2+β*(G*X)^2+γ*(2*y*z)=1)
    (hc : 0<C) :
    C=G^2*(Int.gcd C (l^2) : ℤ)*(Int.gcd C (X^2) : ℤ) := by
  have h1 := strip hp prim (Int.gcd_dvd_left C (l^2)) (Int.gcd_dvd_right C (l^2))
    (Int.gcd_dvd_left C (X^2)) (Int.gcd_dvd_right C (X^2))
  have h2 : C ∣ G^2*(Int.gcd C (l^2) : ℤ)*(Int.gcd C (X^2) : ℤ) := by
    rw [Int.gcd_eq_gcd_ab,Int.gcd_eq_gcd_ab]
    generalize Int.gcdA C (l^2) = a
    generalize Int.gcdB C (l^2) = b
    generalize Int.gcdA C (X^2) = c
    generalize Int.gcdB C (X^2) = d
    refine ⟨G^2*(C*a*c+l^2*b*c+X^2*a*d)+(G^2*C-2*y*z)*b*d,?_⟩
    linear_combination -b*d*hp
  have h0 : 0 < G^2*(Int.gcd C (l^2) : ℤ)*(Int.gcd C (X^2) : ℤ) := by
    have hne := ne_zero_of_dvd_ne_zero (ne_of_gt hc) h1
    exact lt_of_le_of_ne (by positivity) (Ne.symm hne)
  exact le_antisymm (Int.le_of_dvd h0 h2) (Int.le_of_dvd hc h1)

/-- A bound for every ordered pair, allowing negative second signed sum. -/
theorem scale_bound {G l X C y z α β γ d M N : ℤ}
    (hp : C*(G^2*C-2*y*z)=G^2*l^2*X^2)
    (prim : α*(G*l)^2+β*(G*X)^2+γ*(2*y*z)=1)
    (hc : 0<C) (hlc : C<l^2) (hf : M*N ∣ C)
    (hl : l=d*M*N) (hm : 0<M) (hn : 0<N) :
    G^2 < (d*M)*(d*N) := by
  have hdiv : M*N ∣ l^2 := ⟨d^2*M*N,by rw [hl]; ring⟩
  have h := Int.le_of_dvd hc (strip hp prim hf hdiv (one_dvd C) (one_dvd (X^2)))
  apply lt_of_mul_lt_mul_right _ (show 0 < M*N by positivity).le
  calc
    G^2*(M*N) ≤ C := by simpa using h
    _ < l^2 := hlc
    _ = d*M*(d*N)*(M*N) := by rw [hl]; ring

theorem cubic {G l H m n d : ℤ} (hg : 0 < G)
    (hm : 0 < m) (hn : 0 < n) (hm' : m ≤ H) (hn' : n ≤ H)
    (he : d*l=m*n) (h : G^2 < m*n) : d*(G*l) < H^3 := by
  have hmn : m*n ≤ H*H := mul_le_mul hm' hn' hn.le (by omega)
  have hG : G < H := by nlinarith
  calc
    d*(G*l) = G*(m*n) := by rw [← he]; ring
    _ < H*(m*n) := mul_lt_mul_of_pos_right hG (by positivity)
    _ ≤ H*(H*H) := mul_le_mul_of_nonneg_left hmn (by omega)
    _ = H^3 := by ring

/-- The Bezout premise of the scale calculation follows from primitivity
of the three edges and odd diameter. -/
theorem primitive {D x y z a b c s : ℤ}
    (he : a*x+b*y+c*z=1) (hd : x^2+y^2+z^2=D^2) (ho : D^2=2*s+1) :
    ∃ α β γ : ℤ, α*D^2+β*x^2+γ*(2*y*z)=1 := by
  let u := b^3*y+c^3*z
  let v := (3*b^2*c-c^3)*y+(3*b*c^2-b^3)*z
  have h1 : (b*y+c*z)^3 = u*(D^2-x^2)+v*y*z := by
    unfold u v
    linear_combination (b^3*y+c^3*z)*hd
  let w := 1+3*a*x
  let r := a^2*(6-8*a*x+3*(a*x)^2)
  have h2 : (b*y+c*z)^3*w+r*x^2=1 := by
    rw [show b*y+c*z=1-a*x by linarith]
    unfold w r
    ring
  refine ⟨1-2*s*w*u,2*s*(w*u-r),-s*w*v,?_⟩
  linear_combination ho + 2*s*w*h1 - 2*s*h2

theorem box_scale {G l X C g h y z a b c s : ℤ}
    (hg : g^2=(G*X)^2+z^2) (hh : h^2=(G*X)^2+y^2)
    (hd : (G*X)^2+y^2+z^2=(G*l)^2) (hc : g*h+y*z=G^2*C)
    (he : a*(G*X)+b*y+c*z=1) (ho : (G*l)^2=2*s+1)
    (hC : 0<C) :
    C=G^2*(Int.gcd C (l^2) : ℤ)*(Int.gcd C (X^2) : ℤ) := by
  obtain ⟨α,β,γ,hprim⟩ := primitive he hd ho
  have hG : G ≠ 0 := by intro hz; rw [hz] at ho; norm_num at ho; omega
  exact recover ((product hg hh hd hc).resolve_right hG) hprim hC

/-- Each cross cancellation must separately be square. The second one
follows by interchanging the two fractions. -/
theorem cross_square {P q R s x D : ℕ} (hp : P ≠ 0) (hq : q ≠ 0)
    (hr : R ≠ 0) (hs : s ≠ 0) (h1 : P.Coprime q) (h2 : R.Coprime s)
    (hn : P*R=x^2) (hd : q*s=D^2) : IsSquare (P.gcd s) := by
  have ev (p : ℕ) : (P.gcd s).factorization p =
      (P.gcd s).factorization p / 2 + (P.gcd s).factorization p / 2 := by
    have a := congrArg (fun z : ℕ => z.factorization p) h1.gcd_eq_one
    have b := congrArg (fun z : ℕ => z.factorization p) h2.gcd_eq_one
    have c := congrArg (fun z : ℕ => z.factorization p) hn
    have d := congrArg (fun z : ℕ => z.factorization p) hd
    simp only [Nat.factorization_gcd hp hq, Nat.factorization_gcd hr hs,
      Nat.factorization_gcd hp hs, Finsupp.inf_apply, Nat.factorization_one,
      Finsupp.zero_apply, Nat.factorization_mul hp hr,
      Nat.factorization_mul hq hs, Nat.factorization_pow, Finsupp.add_apply,
      Finsupp.smul_apply, smul_eq_mul] at a b c d ⊢
    omega
  let n := P.gcd s
  have hz : n ≠ 0 := Nat.gcd_ne_zero_left hp
  refine ⟨∏ p : n.primeFactors, (p : ℕ) ^ (n.factorization p / 2), ?_⟩
  calc
    n = ∏ p : n.primeFactors, (p : ℕ) ^ (n.factorization p) :=
      Nat.prod_pow_primeFactors_factorization hz
    _ = _ := by
      rw [← Finset.prod_mul_distrib]
      apply Finset.prod_congr rfl
      intro p _
      rw [← pow_add]
      exact congrArg ((p : ℕ) ^ ·) (ev p)

#print axioms cross_square
#print axioms primitive
#print axioms box_scale
#print axioms shared_factor
#print axioms product
#print axioms strip
#print axioms recover
#print axioms scale_bound
#print axioms cubic

end Cuboid.Lcm
