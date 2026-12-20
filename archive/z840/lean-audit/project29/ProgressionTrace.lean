import CuboidProgression
namespace Cuboid
theorem progression_trace :
    ExistsPerfect ↔ ∃ n u v w H : ℤ, CircleGP n u v w ∧ H^2 = (n-u)*(n-w) := by
  constructor
  · rintro ⟨x,y,z,a,b,c,D,h⟩
    exact ⟨_, _, _, _, _, perfect_to_circleGP h⟩
  · rintro ⟨n,u,v,w,H,h,hH⟩
    exact circleGP_to_perfect h hH

end Cuboid
