#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidTwoDependent > two_dependent_build.log 2>&1
grep -q 'Build completed successfully' two_dependent_build.log
for lemma in near_unit face_coefficient joined height_compare hypotenuse records; do
  grep -q "Cuboid.TwoDependent.$lemma.*depends on axioms" two_dependent_build.log
done
if grep -Eq 'Cuboid.TwoDependent.*sorryAx|^(warning|error): CuboidTwoDependent' two_dependent_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidTwoDependent.lean CuboidNormDescent.lean cuboid_dependence.py cuboid_two_dependent{.py,_run.sh}
  grep -E 'Cuboid\.TwoDependent\.|Build completed successfully' two_dependent_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_two_dependent.py
} 2>&1 | tee cuboid_two_dependent_receipt.txt
grep -q 'all joint face checks passed' cuboid_two_dependent_receipt.txt
