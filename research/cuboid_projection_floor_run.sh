#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidProjectionFloor > projection_floor_build.log 2>&1
grep -q 'Build completed successfully' projection_floor_build.log
for lemma in bounds shifts point box projection missing square_area missing_triangle mismatch_17 exponent; do
  grep -q "Cuboid.ProjectionFloor.$lemma' depends on axioms" projection_floor_build.log
done
if grep -Eq 'Cuboid.ProjectionFloor.*sorryAx|^(warning|error): CuboidProjectionFloor' projection_floor_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidProjectionFloor.lean CuboidConicCount.lean cuboid_projection_floor{.py,_run.sh}
  grep -E 'Cuboid\.ProjectionFloor\.|Build completed successfully' projection_floor_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_projection_floor.py
} 2>&1 | tee cuboid_projection_floor_receipt.txt
grep -q 'all projection lower-bound controls passed' cuboid_projection_floor_receipt.txt
