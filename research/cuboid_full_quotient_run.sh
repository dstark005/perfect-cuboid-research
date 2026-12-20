#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidFullQuotient CuboidSharedIndex > full_quotient_build.log 2>&1
grep -q 'Build completed successfully' full_quotient_build.log
test "$(grep -c 'Cuboid.FullQuotient.*axioms' full_quotient_build.log)" = 25
test "$(grep -c 'Cuboid.SharedIndex.*axioms' full_quotient_build.log)" = 36
if grep -E 'Cuboid.(FullQuotient|SharedIndex).*sorryAx|^(warning|error): Cuboid(FullQuotient|SharedIndex)' full_quotient_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidFullQuotient.lean cuboid_full_quotient{.py,_run.sh}
  for receipt in cuboid_{quotient_grid,shared_index,rotation_index}_receipt.txt; do
    sha256sum -c <(grep '^[a-f0-9]\{64\}  ' "$receipt" | grep -E '  Cuboid.*\.lean$|  cuboid_.*\.py$')
  done
  grep -E 'Cuboid\.FullQuotient\.|Cuboid\.SharedIndex\.(small_scores|numerical_indices)|Build completed successfully' full_quotient_build.log
  for script in cuboid_rotation_index.py cuboid_shared_index.py cuboid_quotient_grid.py cuboid_full_quotient.py; do
    echo "$script"
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u "$script"
  done
} 2>&1 | tee cuboid_full_quotient_receipt.txt
grep -q 'all full quotient controls passed' cuboid_full_quotient_receipt.txt
