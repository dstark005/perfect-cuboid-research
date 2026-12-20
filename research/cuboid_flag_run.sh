#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidFlag > flag_build.log 2>&1
grep -q 'Build completed successfully' flag_build.log
for lemma in vanishing_minor stable hasse_lift join tags quad residue_margin order_split budget indices proposals slot_degree half_step direction_step clear_columns rectangle adjusted_cost both_orders full_parameters full_proposals; do
  grep -Eq "Cuboid.Flag.$lemma.*(depends on axioms|does not depend on any axioms)" flag_build.log
done
if grep -Eq 'Cuboid.Flag.*sorryAx|^(warning|error): CuboidFlag' flag_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum CuboidFlag.lean CuboidTangent.lean CuboidEleven.lean CuboidWittBound.lean cuboid_flag{.py,_run.sh}
  if test -f ../vojta383.pdf; then sha256sum ../vojta383.pdf; fi
  grep -E 'Cuboid\.Flag\.|Build completed successfully' flag_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_flag.py
} 2>&1 | tee cuboid_flag_receipt.txt
grep -q 'all flag controls passed' cuboid_flag_receipt.txt
