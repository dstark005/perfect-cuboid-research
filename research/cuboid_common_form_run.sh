#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidCommonForm > common_form_build.log 2>&1
grep -q 'Build completed successfully' common_form_build.log
for lemma in paired_minimum dual_cut minor_dvd common_minor weights order_budget forbids exact_row wide_weights wide_forbids; do
  grep -Eq "Cuboid.CommonForm.$lemma.*(depends on axioms|does not depend on any axioms)" common_form_build.log
done
if grep -Eq 'Cuboid.CommonForm.*sorryAx|^(warning|error): CuboidCommonForm' common_form_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum CuboidCommonForm.lean CuboidWittCover.lean cuboid_common_form{.py,_run.sh}
  if test -f ../vojta383.pdf; then sha256sum ../vojta383.pdf; fi
  grep -E 'Cuboid\.CommonForm\.|Build completed successfully' common_form_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_common_form.py
} 2>&1 | tee cuboid_common_form_receipt.txt
grep -q 'all common form checks passed' cuboid_common_form_receipt.txt
