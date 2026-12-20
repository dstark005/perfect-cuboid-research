#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidSharedIndex CuboidQuotientGrid > shared_index_build.log 2>&1
grep -q 'Build completed successfully' shared_index_build.log
test "$(grep -c 'Cuboid.SharedIndex.*axioms' shared_index_build.log)" = 36
if grep -E 'Cuboid.SharedIndex.*sorryAx|^(warning|error): CuboidSharedIndex' shared_index_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidSharedIndex.lean cuboid_shared_index{.py,_run.sh}
  for receipt in cuboid_{signed_residual,rotation_index,shared_abc,quotient_grid}_receipt.txt; do
    sha256sum -c <(grep '^[a-f0-9]\{64\}  ' "$receipt" | grep -E '  Cuboid.*\.lean$|  cuboid_(quotient_grid|rotation_index|shared_abc)\.py$')
  done
  grep -E 'Cuboid\.SharedIndex\.|Build completed successfully' shared_index_build.log
  for script in cuboid_quotient_grid.py cuboid_rotation_index.py cuboid_shared_index.py; do
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u "$script"
  done
} 2>&1 | tee cuboid_shared_index_receipt.txt
grep -q 'all shared index controls passed' cuboid_shared_index_receipt.txt
