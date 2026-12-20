#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidGridCover > grid_build.log 2>&1
grep -q 'Build completed successfully' grid_build.log
for lemma in choose_group group_mass strip divisible det_size window det_gap final_gap minor_bounds terminal group_bound diameter_loss grid_bound record_bound ceiling_rate; do
  grep -q "Cuboid.GridCover.$lemma.*depends on axioms" grid_build.log
done
if grep -Eq 'Cuboid.GridCover.*sorryAx|^(warning|error): CuboidGridCover' grid_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  gp --version-short
  sha256sum CuboidGridCover.lean CuboidShiftDet.lean CuboidMomentCover.lean cuboid_grid_{checks.py,run.sh} cuboid_moment_checks.py cuboid_joint_controls_500000.txt
  grep -E 'Cuboid\.GridCover\.|Build completed successfully' grid_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_grid_checks.py
} 2>&1 | tee cuboid_grid_receipt.txt
grep -q 'all grid checks passed' cuboid_grid_receipt.txt
