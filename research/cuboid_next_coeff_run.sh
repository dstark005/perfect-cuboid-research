#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidNextCoeff > next_coeff_build.log 2>&1
grep -q 'Build completed successfully' next_coeff_build.log
for lemma in pair_coeff det_dvd both_nonzero swap_axis unique_line centre_equation bounded_error zero_case quotient_range narrow harmonic terminal window budget gaps diminished three_gap terminal_size lattice_gap heights record_bound saving; do
  grep -q "Cuboid.NextCoeff.$lemma.*depends on axioms" next_coeff_build.log
done
if grep -Eq 'Cuboid.NextCoeff.*sorryAx|^(warning|error): CuboidNextCoeff' next_coeff_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidNextCoeff.lean CuboidJointDet.lean CuboidPowerGrid.lean CuboidGridCover.lean cuboid_next_coeff{.py,_run.sh}
  grep -E 'Cuboid\.NextCoeff\.|Build completed successfully' next_coeff_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_next_coeff.py
} 2>&1 | tee cuboid_next_coeff_receipt.txt
grep -q 'all next-coefficient checks passed' cuboid_next_coeff_receipt.txt
