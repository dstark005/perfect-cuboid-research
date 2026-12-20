#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidQuotientGrid > quotient_build.log 2>&1
grep -q 'Build completed successfully' quotient_build.log
for lemma in shape quad_profile modulus eval_content content_vanish pivots multiples scalar_divisor paired_size lift profile range_bound start second lift_gap end_lift sizes cost; do
  grep -q "Cuboid.QuotientGrid.$lemma' .*axioms" quotient_build.log
done
if grep -Eq 'Cuboid.QuotientGrid.*sorryAx|^(warning|error): CuboidQuotientGrid' quotient_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidQuotientGrid.lean CuboidComplement.lean CuboidConicCount.lean CuboidPowerGrid.lean cuboid_quotient_grid{.py,_run.sh}
  grep -E 'Cuboid\.QuotientGrid\.|Build completed successfully' quotient_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_quotient_grid.py
} 2>&1 | tee cuboid_quotient_grid_receipt.txt
grep -q 'all quotient grid controls passed' cuboid_quotient_grid_receipt.txt
