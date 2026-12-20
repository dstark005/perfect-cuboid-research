#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidOpposite > opposite_build.log 2>&1
grep -q 'Build completed successfully' opposite_build.log
for lemma in common_root opposite_gap scale side_identities matched slot_min excess_match common_two both_gaps hard_window no_zero one_deficient narrow_gap full_forms two_low high_middle middle_split; do
  grep -q "Cuboid.Opposite.$lemma.*depends on axioms" opposite_build.log
done
if grep -Eq 'Cuboid.Opposite.*sorryAx|^(warning|error): CuboidOpposite' opposite_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidOpposite.lean CuboidJointDet.lean cuboid_joint_controls_500000.txt cuboid_opposite{.py,_run.sh}
  grep -E 'Cuboid\.Opposite\.|Build completed successfully' opposite_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_opposite.py
} 2>&1 | tee cuboid_opposite_receipt.txt
grep -q 'all opposite checks passed' cuboid_opposite_receipt.txt
