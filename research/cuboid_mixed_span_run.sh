#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidMixedSpan > mixed_span_build.log 2>&1
grep -q 'Build completed successfully' mixed_span_build.log
for lemma in triangle_section triangle_constants mixed_separation separate row_action kill_shift fourth_root discriminant no_content row_area shared_area wedge_root minor_bound section_bound multidegree; do
  grep -q "Cuboid.MixedSpan.$lemma.*depends on axioms" mixed_span_build.log
done
if grep -Eq 'Cuboid.MixedSpan.*sorryAx|^(warning|error): CuboidMixedSpan' mixed_span_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidMixedSpan.lean CuboidShortLattice.lean cuboid_mixed_span{.py,_run.sh}
  grep -E 'Cuboid\.MixedSpan\.|Build completed successfully' mixed_span_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_mixed_span.py
} 2>&1 | tee cuboid_mixed_span_receipt.txt
grep -q 'all mixed-span checks passed' cuboid_mixed_span_receipt.txt
