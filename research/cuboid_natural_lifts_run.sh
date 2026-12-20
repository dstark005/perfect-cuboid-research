#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
/usr/bin/time -o natural_build_time.txt -f 'build wall=%es user=%Us sys=%Ss rss=%M KiB' lake build CuboidNaturalLifts CuboidFullQuotient > natural_build.log 2>&1
grep -q 'Build completed successfully' natural_build.log
test "$(grep -c 'Cuboid.NaturalLifts.*axioms' natural_build.log)" = 10
if grep -E 'Cuboid.(NaturalLifts|LocalProduct|FullQuotient).*sorryAx|^(warning|error): Cuboid(NaturalLifts|LocalProduct|FullQuotient)' natural_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidNaturalLifts.lean cuboid_natural_lifts{.py,_run.sh} cuboid_joint_controls_500000.txt
  for receipt in cuboid_{local_product,full_quotient}_receipt.txt; do
    sha256sum -c <(grep '^[a-f0-9]\{64\}  ' "$receipt" | grep -E '  Cuboid.*\.lean$|  cuboid_.*\.py$|  ../vojta383.pdf$')
  done
  cat natural_build_time.txt
  grep -E 'Cuboid\.NaturalLifts\.|Cuboid\.LocalProduct\.schedules|Build completed successfully' natural_build.log
  for script in cuboid_local_product.py cuboid_full_quotient.py cuboid_natural_lifts.py; do
    echo "$script"
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u "$script"
  done
} 2>&1 | tee cuboid_natural_lifts_receipt.txt
grep -q 'all natural lift controls passed' cuboid_natural_lifts_receipt.txt
