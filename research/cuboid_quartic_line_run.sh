#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidQuarticLine > quartic_line_build.log 2>&1
grep -q 'Build completed successfully' quartic_line_build.log
for lemma in signed_shift rational_character field_square_split generated_dyadic generated_size twist_product conjugate_shared fixed_cosine conjugate_independent conjugate_cosines half_inverse half kummer odd_obstruction quarter_size choose_signs factor other_pair faces products box_iff_line; do
  grep -q "Cuboid.QuarticLine.$lemma.*depends on axioms" quartic_line_build.log
done
if grep -Eq 'Cuboid.QuarticLine.*sorryAx|^(warning|error): CuboidQuarticLine' quartic_line_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidQuarticLine.lean CuboidSignedResidual.lean cuboid_quartic_line{.py,_run.sh} cuboid_local_cyclicity.py
  grep -E 'Cuboid\.QuarticLine\.|Build completed successfully' quartic_line_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_quartic_line.py
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_local_cyclicity.py
} 2>&1 | tee cuboid_quartic_line_receipt.txt
grep -q 'all quartic-line checks passed' cuboid_quartic_line_receipt.txt
