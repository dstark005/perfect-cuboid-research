#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidComplement > complement_build.log 2>&1
grep -q 'Build completed successfully' complement_build.log
for lemma in shape small_profile signed_moduli moments profile full full_second trim trim_second height_costs slots label_square root_gap window one_impossible labels side_bounds common_scale linear_ratio gap_divisor all_low_blocked two_pieces residual two_high_bounds improve norm_roots both_windows both_sizes norm_sizes small_body_piece residual_class prime_limits allocation; do
  grep -q "Cuboid.Complement.$lemma' depends on axioms" complement_build.log
done
if grep -Eq 'Cuboid.Complement.*sorryAx|^(warning|error): CuboidComplement' complement_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidComplement.lean CuboidConicCount.lean CuboidOpposite.lean cuboid_conic_count.py cuboid_opposite.py cuboid_joint_controls_500000.txt cuboid_complement{.py,_run.sh}
  grep -E 'Cuboid\.Complement\.|Build completed successfully' complement_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_complement.py
} 2>&1 | tee cuboid_complement_receipt.txt
grep -q 'all complement controls passed' cuboid_complement_receipt.txt
