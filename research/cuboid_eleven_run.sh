#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidEleven > eleven_build.log 2>&1
grep -q 'Build completed successfully' eleven_build.log
for lemma in node_sum conic_sum invariant_line wedge frobenius pole_chord tensor_cost slope_cases restriction_sum string_step budget constants interval_parameters trial_power elimination11 regular alternate; do
  grep -Eq "Cuboid.Eleven.$lemma.*(depends on axioms|does not depend on any axioms)" eleven_build.log
done
if grep -Eq 'Cuboid.Eleven.*sorryAx|^(warning|error): CuboidEleven' eleven_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidEleven.lean CuboidWittBound.lean cuboid_eleven{.py,_run.sh}
  if test -f ../vojta383.pdf; then sha256sum ../vojta383.pdf; fi
  grep -E 'Cuboid\.Eleven\.|Build completed successfully' eleven_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_eleven.py
} 2>&1 | tee cuboid_eleven_receipt.txt
grep -q 'all length-eleven controls passed' cuboid_eleven_receipt.txt
