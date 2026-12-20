#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidJetCount > jet_count_build.log 2>&1
grep -q 'Build completed successfully' jet_count_build.log
for lemma in stationary transverse simplex count_class sum_bound reduction discard lift_all simultaneous indices bounds exchange no_drop no_early_term no_positive_exchange positive_energy iterates stronger_degree; do
  grep -Eq "Cuboid.JetCount.$lemma.*(depends on axioms|does not depend on any axioms)" jet_count_build.log
done
if grep -Eq 'Cuboid.JetCount.*sorryAx|^(warning|error): CuboidJetCount' jet_count_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum CuboidJetCount.lean CuboidFlag.lean CuboidCommonForm.lean CuboidTangent.lean CuboidEleven.lean CuboidWittBound.lean cuboid_jet_count{.py,_run.sh}
  if test -f ../vojta383.pdf; then sha256sum ../vojta383.pdf; fi
  grep -E 'Cuboid\.JetCount\.|Build completed successfully' jet_count_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_jet_count.py
} 2>&1 | tee cuboid_jet_count_receipt.txt
grep -q 'all jet count controls passed' cuboid_jet_count_receipt.txt
