#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidConicCount > conic_count_build.log 2>&1
grep -q 'Build completed successfully' conic_count_build.log
for lemma in two_roots pattern circle scaling arc_formula arc_distinct arc_gap shape small_profile signed_moduli lift12 joint12 profile window budget gaps diminished terminal_size lattice_gap heights factor_split graph_resultant packing record_bound saving; do
  grep -q "Cuboid.ConicCount.$lemma' depends on axioms" conic_count_build.log
done
if grep -Eq 'Cuboid.ConicCount.*sorryAx|^(warning|error): CuboidConicCount' conic_count_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidConicCount.lean CuboidNextCoeff.lean CuboidJointDet.lean CuboidPowerGrid.lean CuboidGridCover.lean cuboid_conic_count{.py,_run.sh}
  grep -E 'Cuboid\.ConicCount\.|Build completed successfully' conic_count_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_conic_count.py
} 2>&1 | tee cuboid_conic_count_receipt.txt
grep -q 'all conic and count checks passed' cuboid_conic_count_receipt.txt
