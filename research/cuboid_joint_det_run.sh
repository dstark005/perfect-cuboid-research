#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidJointDet > joint_det_build.log 2>&1
grep -q 'Build completed successfully' joint_det_build.log
for lemma in det_transfer local_lift joint_vanish window excess power_gap mixed_gap terminal_gap minor_cost grid_saving record_bound improvement; do
  grep -q "Cuboid.JointDet.$lemma.*depends on axioms" joint_det_build.log
done
if grep -Eq 'Cuboid.JointDet.*sorryAx|^(warning|error): CuboidJointDet' joint_det_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidJointDet.lean CuboidPowerGrid.lean CuboidGridCover.lean cuboid_joint_det{.py,_run.sh}
  grep -E 'Cuboid\.JointDet\.|Build completed successfully' joint_det_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_joint_det.py
} 2>&1 | tee cuboid_joint_det_receipt.txt
grep -q 'all joint determinant checks passed' cuboid_joint_det_receipt.txt
