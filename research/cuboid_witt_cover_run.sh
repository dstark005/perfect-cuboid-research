#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidWittCover > witt_cover_build.log 2>&1
grep -q 'Build completed successfully' witt_cover_build.log
for lemma in compact_count compact_gap compact_params compact_target parameters trigger large_factor root_reaches height_root monomial array_gap interval_count; do
  grep -Eq "Cuboid.WittCover.$lemma.*(depends on axioms|does not depend on any axioms)" witt_cover_build.log
done
if grep -Eq 'Cuboid.WittCover.*sorryAx|^(warning|error): CuboidWittCover' witt_cover_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum CuboidWittCover.lean CuboidWittBound.lean CuboidCurveCover.lean cuboid_curve_cover.py cuboid_joint_controls_500000.txt cuboid_witt_cover{.py,_run.sh}
  if test -f ../vojta383.pdf; then sha256sum ../vojta383.pdf; fi
  grep -E 'Cuboid\.WittCover\.|Build completed successfully' witt_cover_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_witt_cover.py
} 2>&1 | tee cuboid_witt_cover_receipt.txt
grep -q 'all relative Witt cover checks passed' cuboid_witt_cover_receipt.txt
