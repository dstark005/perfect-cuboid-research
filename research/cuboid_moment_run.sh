#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidMomentCover CuboidShiftDet > moment_pair_build.log 2>&1
grep -q 'Build completed successfully' moment_pair_build.log
grep -q "Cuboid.MomentCover.shift_count.*depends on axioms" moment_pair_build.log
grep -q "Cuboid.ShiftDet.divisible.*depends on axioms" moment_pair_build.log
if grep -Eq '(Cuboid.MomentCover|Cuboid.ShiftDet).*sorryAx|^(warning|error): Cuboid(MomentCover|ShiftDet)' moment_pair_build.log; then exit 1; fi
{
  date -u
  hostname
  python --version
  gp --version-short
  lean --version
  sha256sum CuboidMomentCover.lean CuboidShiftDet.lean CuboidSevenCover.lean cuboid_moment_{checks.py,run.sh} cuboid_joint_controls_500000.txt
  grep -E 'Cuboid\.(MomentCover|ShiftDet)\.|Build completed successfully' moment_pair_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_moment_checks.py
} 2>&1 | tee cuboid_moment_receipt.txt
grep -q 'all moment-cover checks passed' cuboid_moment_receipt.txt
