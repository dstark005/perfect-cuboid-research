#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidCurveCover > curve_cover_build.log 2>&1
grep -q 'Build completed successfully' curve_cover_build.log
for lemma in exact_zero curve_cutoff good_prime all_rows compare; do
  grep -q "Cuboid.CurveCover.$lemma.*depends on axioms" curve_cover_build.log
done
if grep -Eq 'Cuboid.CurveCover.*sorryAx|^(warning|error): CuboidCurveCover' curve_cover_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum CuboidCurveCover.lean CuboidExplicitCutoff.lean CuboidFiniteness.lean cuboid_curve_{cover.py,run.sh} cuboid_joint_controls_500000.txt
  grep -E 'Cuboid\.CurveCover\.|Build completed successfully' curve_cover_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_curve_cover.py
} 2>&1 | tee cuboid_curve_receipt.txt
grep -q 'all curve cover checks passed' cuboid_curve_receipt.txt
