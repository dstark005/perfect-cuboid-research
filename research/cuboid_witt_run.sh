#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidWittBound > witt_bound_build.log 2>&1
grep -q 'Build completed successfully' witt_bound_build.log
for lemma in full_standard full_adapted elimination absorb obstruction_margin conditional_cutoff standard adapted published_comparison; do
  grep -q "Cuboid.WittBound.$lemma.*depends on axioms" witt_bound_build.log
done
if grep -Eq 'Cuboid.WittBound.*sorryAx|^(warning|error): CuboidWittBound' witt_bound_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidWittBound.lean CuboidExplicitCutoff.lean CuboidFiniteness.lean cuboid_witt_{bound.py,run.sh}
  if test -f ../vojta383.pdf; then sha256sum ../vojta383.pdf; fi
  grep -E 'Cuboid\.WittBound\.|Build completed successfully' witt_bound_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_witt_bound.py
} 2>&1 | tee cuboid_witt_receipt.txt
grep -q 'all Witt numerical checks passed' cuboid_witt_receipt.txt
