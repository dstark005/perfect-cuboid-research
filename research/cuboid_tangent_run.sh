#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidTangent > tangent_build.log 2>&1
grep -q 'Build completed successfully' tangent_build.log
for lemma in cancel_step unit_step clear_error tangent_degree resultant total_degree last_budget parameters regular modified; do
  grep -Eq "Cuboid.Tangent.$lemma.*(depends on axioms|does not depend on any axioms)" tangent_build.log
done
if grep -Eq 'Cuboid.Tangent.*sorryAx|^(warning|error): CuboidTangent' tangent_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum CuboidTangent.lean CuboidEleven.lean CuboidWittBound.lean cuboid_tangent{.py,_run.sh}
  if test -f ../vojta383.pdf; then sha256sum ../vojta383.pdf; fi
  grep -E 'Cuboid\.Tangent\.|Build completed successfully' tangent_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_tangent.py
} 2>&1 | tee cuboid_tangent_receipt.txt
grep -q 'all tangent controls passed' cuboid_tangent_receipt.txt
