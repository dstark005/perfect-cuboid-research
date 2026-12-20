#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidRowCollision > row_collision_build.log 2>&1
grep -q 'Build completed successfully' row_collision_build.log
grep -q "Cuboid.RowCollision.forbid_pair.*depends on axioms" row_collision_build.log
if grep -q 'Cuboid.RowCollision.*sorryAx' row_collision_build.log; then exit 1; fi
{
  date -u
  hostname
  python --version
  gp --version-short
  lean --version
  sha256sum CuboidRowCollision.lean cuboid_row_collision{.py,_run.sh} cuboid_dependence.py
  grep -E 'Cuboid.RowCollision\.|Build completed successfully' row_collision_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_row_collision.py
} 2>&1 | tee cuboid_row_collision_receipt.txt
