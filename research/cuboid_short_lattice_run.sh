#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidShortLattice > short_lattice_build.log 2>&1
grep -q 'Build completed successfully' short_lattice_build.log
for lemma in tangent_split tangent_nonzero third_sine saturation_size resultant_size varying_minor subpower_rate odd_shortest no_four_large_directions shared_minor relation_minors shared_specialization projected_combine projected_rate invert_gaussian core_valuation one_unit sine_product high_triangle gaussian_short index_cut ray_floor shortest_norm complete_rate parametrization branch_disjoint chord_polynomial; do
  grep -q "Cuboid.ShortLattice.$lemma.*depends on axioms" short_lattice_build.log
done
if grep -Eq 'Cuboid.ShortLattice.*sorryAx|^(warning|error): CuboidShortLattice' short_lattice_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidShortLattice.lean CuboidFaceGenus.lean cuboid_short_lattice{.py,_run.sh} cuboid_dependence.py cuboid_joint_controls_500000.txt
  grep -E 'Cuboid\.ShortLattice\.|Build completed successfully' short_lattice_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_short_lattice.py
} 2>&1 | tee cuboid_short_lattice_receipt.txt
grep -q 'all short lattice checks passed' cuboid_short_lattice_receipt.txt
