import CuboidWittCover
import CuboidLocalProduct

/-! Seven-length search. This file proves the local vanishing and count
implications with their size and congruence hypotheses. Geometry, the
relative factor, disk construction, and LLL remain external inputs. -/
namespace Cuboid.LengthLattice
open Finset Cuboid.CurveCover
set_option maxRecDepth 6000
set_option exponentiation.threshold 25000
set_option maxHeartbeats 1000000

def cols (h : ℕ) : ℕ :=
  ((List.range 7).map (fun i =>
    if i ≤ h then Nat.choose 6 i * Nat.choose ((h-i)/2+2) 2 else 0)).sum

def margin (h t : ℕ) : Prop :=
  3 ≤ cols h ∧ cols h ≤ 512 ∧ 32*h ≤ 256 ∧
  2*cols h + 4*h*10001 < t*(2*cols h-2)

theorem sizes :
    cols 5 = 168 ∧ cols 6 = 248 ∧ cols 7 = 344 ∧ cols 8 = 456 ∧
    margin 5 600 ∧ margin 6 490 ∧ margin 7 410 ∧ margin 8 360 := by
  unfold margin cols
  decide +kernel

def extended (h t : ℕ) : Prop :=
  3 ≤ cols h ∧ cols h ≤ 2048 ∧ 32*h ≤ 512 ∧
  2*cols h + 4*h*10001 < t*(2*cols h-2) ∧ 29*(t+4) < 10000

theorem extended_prices :
    cols 9 = 584 ∧ cols 10 = 728 ∧ cols 16 = 1928 ∧
    extended 9 320 ∧ extended 10 280 ∧ extended 16 170 ∧
    15*256 < (2:ℕ)^12 ∧ (32768+6)^6 < (2:ℕ)^96 ∧
    6*16384^2 ≤ (2:ℕ)^31 ∧
    32768*(3+5*31) < (2:ℕ)^23 ∧
    2^96*(96+2^23+1)+2^33 < (2:ℕ)^128 ∧
    2^16*(2^128+33) < (2:ℕ)^160 ∧
    24000000256+4 ≤ 1950000*12308 ∧ 24000000256+4 ≤ 10500000*2286 ∧
    18*(1950000*(12308+300))+9 = 442540800009 ∧
    18*(10500000*(2286+300))+9 = 488754000009 ∧
    4004*286*(1950000*(12308+300))+10 = 28154052326400010 ∧
    4004*364*(10500000*(2286+300))+10 = 39574302768000010 := by
  unfold extended cols
  decide +kernel

theorem transfer_prices :
    22000000256+4 ≤ 1950000*11283 ∧
    22000000256+4 ≤ 10500000*2096 ∧
    18*(1950000*(11283+300))+9 = 406563300009 ∧
    18*(10500000*(2096+300))+9 = 452844000009 ∧
    4004*286*(1950000*(11283+300))+10 = 25865195756400010 ∧
    4004*364*(10500000*(2096+300))+10 = 36666678048000010 := by decide

theorem component_forced {b n e : ℕ} {X W C : ℝ}
    (hx : 0 < X) (hbase : 2*C < X) (h : 22000000256+4 ≤ b*n)
    (hc : W ≤ 5*X/(2:ℝ)^(b*n))
    (hp : e ≤ 128 → X ≤ C + (2:ℝ)^(22000000256)*W) : 128 < e := by
  by_contra! hs
  exact Cuboid.WittCover.small_degree_gap hbase hx (by positivity)
    (by positivity) (Cuboid.WittCover.scalar_gap h) hc (hp hs)

theorem projection_prices :
    15*128 < (2:ℕ)^11 ∧ 16*8 = 128 ∧ 32*8 = 256 ∧
    (16384+6)^6 < (2:ℕ)^90 ∧
    6*8192^2 ≤ (2:ℕ)^30 ∧
    16384*(3+5*30) < (2:ℕ)^22 ∧
    2^90*(90+2^22+1)+2^32 < (2:ℕ)^128 ∧
    2^15*(2^128+31) < (2:ℕ)^160 ∧
    3*(2^128+1) < (2:ℕ)^256 := by decide +kernel

theorem sign_norm {R : Type*} [CommRing R] (x y t : R) :
    (x+t*y)*(x-t*y) = x^2 - t^2*y^2 := by ring

theorem nonzero_norm {K : Type*} [Field K] (a b f : K)
    (ns : ∀ t : K, f ≠ t^2) (h : a ≠ 0 ∨ b ≠ 0) :
    a^2 - f*b^2 ≠ 0 := by
  intro hz
  by_cases hb : b = 0
  · have ha := h.resolve_right (not_not.mpr hb)
    simp [hb, ha] at hz
  apply ns (a/b)
  rw [div_pow]
  exact (eq_div_iff (pow_ne_zero 2 hb)).mpr (sub_eq_zero.mp hz).symm

theorem sqrt_unique {Q x y : ℤ} {m : ℕ}
    (h : IsCoprime Q (x+y)) (h2 : Q^m ∣ x^2-y^2) : Q^m ∣ x-y := by
  apply same_branch h
  rwa [show (x-y)*(x+y)=x^2-y^2 by ring]

theorem gap {H Z Q B h t m : ℕ} (hz : 8 ≤ Z)
    (hh : H ≤ Z^10001) (hq : Z^t ≤ Q)
    (hm : 3 ≤ m) (hb : B^4 ≤ 2^m*Q^(2*(m+1)))
    (hg : 2*m + 4*h*10001 < t*(2*m-2)) :
    m*B*H^h < Q^m := by
  have hp : 0 < Q := lt_of_lt_of_le (by positivity) hq
  have h1 : 2^(5*m) ≤ Z^(2*m) := by
    have ha : 2^(5*m) ≤ (2:ℕ)^(3*(2*m)) :=
      Nat.pow_le_pow_right (by decide) (by omega)
    rw [pow_mul 2 3] at ha
    exact ha.trans (Nat.pow_le_pow_left hz _)
  have h2 : (H^h)^4 ≤ Z^(4*h*10001) := by
    have hw := Nat.pow_le_pow_left (Nat.pow_le_pow_left hh h) 4
    rwa [← pow_mul Z 10001, ← pow_mul Z, show 10001*h*4=4*h*10001 by ring] at hw
  have h3 : 2^(5*m)*(H^h)^4 < Q^(2*m-2) := by
    refine (Nat.mul_le_mul h1 h2).trans_lt ?_
    rw [← pow_add]
    have ht := Nat.pow_lt_pow_right (a:=Z) (by omega) hg
    rw [pow_mul] at ht
    exact ht.trans_le (Nat.pow_le_pow_left hq _)
  have h4 : (m*B*H^h)^4 < (Q^m)^4 := by
    rw [mul_pow, mul_pow, ← pow_mul Q]
    calc
      _ ≤ ((2^m)^4 * (2^m*Q^(2*(m+1)))) * (H^h)^4 :=
          Nat.mul_le_mul_right _ (Nat.mul_le_mul
            (Nat.pow_le_pow_left Nat.lt_two_pow_self.le 4) hb)
      _ = 2^(5*m)*(H^h)^4*Q^(2*(m+1)) := by
          rw [← pow_mul,show 5*m=m*4+m by omega,pow_add]
          ac_rfl
      _ < Q^(2*m-2)*Q^(2*(m+1)) := Nat.mul_lt_mul_of_pos_right h3 (by positivity)
      _ = _ := by rw [← pow_add,show 2*m-2+2*(m+1)=m*4 by omega]
  exact lt_of_not_ge (fun hbad => (Nat.not_le_of_gt h4) (Nat.pow_le_pow_left hbad 4))

theorem zeros {H Z Q B h t m : ℕ} (hz : 8 ≤ Z) (hh : H ≤ Z^10001) (hq : Z^t ≤ Q)
    (hm : 3 ≤ m) (hb : B^4 ≤ 2^m*Q^(2*(m+1)))
    (hg : 2*m + 4*h*10001 < t*(2*m-2))
    (u a c : ℕ → ℤ) (x den r : ℤ)
    (hu : ∀ j < m, (u j).natAbs ≤ H^h)
    (ha : ∀ j < m, (a j).natAbs ≤ B)
    (hd : IsCoprime (Q:ℤ) den) (ht : (Q:ℤ) ∣ x)
    (hc : ∀ j < m, (Q:ℤ)^(m-j) ∣ c j)
    (hsub : (Q:ℤ)^m ∣ den*(∑ j ∈ range m, a j*u j) -
      ((∑ j ∈ range m, c j*x^j) + x^m*r)) :
    (∑ j ∈ range m, a j*u j) = 0 := by
  have hdvd := clear_jet hd (jet_dvd c r ht hc) hsub
  apply Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hdvd
  rw [Int.natAbs_pow, Int.natAbs_natCast]
  apply lt_of_le_of_lt (Int.natAbs_sum_le _ _) _
  calc
    _ ≤ ∑ _j ∈ range m, B*H^h := by
      apply sum_le_sum
      intro j hj
      rw [Int.natAbs_mul]
      exact Nat.mul_le_mul (ha j (mem_range.mp hj)) (hu j (mem_range.mp hj))
    _ = m*B*H^h := by simp [mul_assoc]
    _ < _ := gap hz hh hq hm hb hg

theorem disk_cost {P L t Q Z : ℕ} (hq : Q ≤ P*Z^t)
    (hz : 64*P^2*L ≤ Z) : P*(64*L*Q) ≤ Z^(t+1) := by
  calc
    _ ≤ P*(64*L*(P*Z^t)) := by gcongr
    _ = 64*P^2*L*Z^t := by ring
    _ ≤ Z*Z^t := Nat.mul_le_mul_right _ hz
    _ = _ := by rw [pow_succ,mul_comm]

theorem trial_cost {Z t count : ℕ} (hz : 9 ≤ Z) (ht : 1 ≤ t)
    (h : count ≤ 3*(Z^3+Z*(Z+Z^(t+1)*Z))) :
    count ≤ Z^(t+4) := by
  have hp : 0 < Z := by omega
  have h₂ : Z^2 ≤ Z^(t+3) := Nat.pow_le_pow_right hp (by omega)
  have h₃ : Z^3 ≤ Z^(t+3) := Nat.pow_le_pow_right hp (by omega)
  have hw : 3*(Z^3+Z*(Z+Z^(t+1)*Z)) = 3*(Z^3+Z^2+Z^(t+3)) := by
    rw [show t+3=t+1+1+1 by omega,pow_succ Z (t+1+1),pow_succ Z (t+1)]
    ring
  have hg : 3*(Z^3+Z^2+Z^(t+3)) ≤ 9*Z^(t+3) := by omega
  rw [hw] at h
  have hb : 9 ≤ Z := hz
  rw [show t+4=t+3+1 by omega,pow_succ,mul_comm]
  exact (h.trans hg).trans (Nat.mul_le_mul_right _ hb)

theorem within {Z H count t : ℕ} (hz : 9 ≤ Z) (ht : 1 ≤ t) (ht' : t ≤ 600)
    (hH : Z^10000 ≤ H) (h : count ≤ 3*(Z^3+Z*(Z+Z^(t+1)*Z))) :
    count^16 ≤ H := by
  have h1 := Nat.pow_le_pow_left (trial_cost hz ht h) 16
  rw [← pow_mul] at h1
  exact (h1.trans (Nat.pow_le_pow_right (by omega) (by omega))).trans hH

/-- Two independent covers. Isolated points on the first cost B. Each
other point uses an intersection with a factor from the second. -/
theorem cross {ι α : Type*} [DecidableEq α]
    (boxes isolated : Finset α) (factors : Finset ι) (onFactor : ι → Finset α)
    (deg : ι → ℕ) {B A L : ℕ}
    (hcover : boxes ⊆ isolated ∪ factors.biUnion onFactor)
    (hiso : isolated.card ≤ B) (htotal : ∑ i ∈ factors, deg i ≤ L)
    (hinter : ∀ i ∈ factors, (onFactor i).card ≤ A*deg i) :
    boxes.card ≤ B + A*L := by
  refine (card_le_card hcover).trans ((card_union_le _ _).trans ?_)
  refine Nat.add_le_add hiso (card_biUnion_le.trans ?_)
  refine (sum_le_sum hinter).trans ?_
  rw [← Finset.mul_sum]
  exact Nat.mul_le_mul_left _ htotal

theorem cross_bits {B A b k j : ℕ}
    (ha : A < 2^k) (hb : B < 2^j) (hj : j ≤ k+b) :
    B + A*2^b < 2^(b+k+1) := by
  have hi := hb.trans_le (Nat.pow_le_pow_right (by decide : 0 < (2:ℕ)) hj)
  have hw := Nat.mul_lt_mul_of_pos_right ha (by positivity : 0 < (2:ℕ)^b)
  rw [← pow_add] at hw
  rw [pow_succ, Nat.add_comm b k]
  omega

def sweep (s u R b k j n w N N' : ℕ) (g : List ℕ) : Prop :=
  g.length = s ∧ g.all (fun i => 0 < i) = true ∧
  g.sum+s ≤ R ∧ LocalProduct.estimate u 0 g < 2^k ∧
  LocalProduct.estimate u (2*s) (g ++ List.replicate s 1) < 2^j ∧ j ≤ k+b ∧
  (k+10)*2000000000+16*k+10 < b*n ∧
  (k+10)*40000000000000000+10 < b*10^17 ∧
  4004*w*b*(n+300)+10 = N ∧ 18*b*(n+300)+9 = N'

theorem crossing_prices :
    sweep 11 6999950000 928 1950000 256 750 273000 286
      610287317640000010 9592830000009 [1, 1, 1, 1, 1, 1, 1, 3, 28, 164, 715] ∧
    sweep 12 447968000000000000 (2^39) 10500000 243 1440 48200 364
      742209468000000010 9166500000009
      [1, 1, 1, 85, 28933, 2270955, 59764056, 758723657, 5785157779, 30454438744, 121450607261, 391244822403] := by
  unfold sweep
  decide +kernel

#print axioms cross
#print axioms cross_bits
#print axioms crossing_prices
#print axioms extended_prices
#print axioms sizes
#print axioms transfer_prices
#print axioms component_forced
#print axioms projection_prices
#print axioms sign_norm
#print axioms nonzero_norm
#print axioms sqrt_unique
#print axioms gap
#print axioms zeros
#print axioms disk_cost
#print axioms trial_cost
#print axioms within
end Cuboid.LengthLattice
