#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidIndependentFloor > independent_floor_build.log 2>&1
grep -q 'Build completed successfully' independent_floor_build.log
for lemma in twist reciprocal chord shifts diff projected gram independent_transfer binary_obstruction; do
  grep -q "Cuboid.IndependentFloor.$lemma' depends on axioms" independent_floor_build.log
done
if grep -Eq 'Cuboid.IndependentFloor.*sorryAx|^(warning|error): CuboidIndependentFloor' independent_floor_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidIndependentFloor.lean CuboidConicCount.lean cuboid_independent_floor{.py,_run.sh}
  grep -E 'Cuboid\.IndependentFloor\.|Build completed successfully' independent_floor_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_independent_floor.py
} 2>&1 | tee cuboid_independent_floor_receipt.txt
grep -q 'all independent projection checks passed' cuboid_independent_floor_receipt.txt
