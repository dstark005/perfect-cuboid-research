#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidGaussianABC > gaussian_abc_build.log 2>&1
grep -q 'Build completed successfully' gaussian_abc_build.log
for lemma in no_cyclic_row six_factors radical_divisor norm_comparison norm_identities split_content cost fourfold growth slopes dependent_contradiction parity_floor large_labels point_floor index_bound index_largest no_three allowed_indices short_pair_obstruction mixed_reduction odd_reduction change_parity parity_bounds dependent_height mixed_floor short_coefficients coefficient_list exclude_two_one shortest_pair; do
  grep -Eq "Cuboid.GaussianABC.$lemma'.*(depends on axioms|does not depend on any axioms)" gaussian_abc_build.log
done
if grep -Eq 'Cuboid.GaussianABC.*sorryAx|^(warning|error): CuboidGaussianABC' gaussian_abc_build.log; then exit 1; fi
grep -q 'Checked 155501 declarations with no errors' gaussian_abc_replay.txt
grep -q 'AbcInequalityRelativeProofB.theoremProved : AbcInequalityRelative.AllDegrees' gaussian_abc_replay.txt
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum CuboidGaussianABC.lean GaussianTwists.lean CuboidShortLattice.lean CuboidNormDescent.lean CuboidDependence.lean cuboid_gaussian_abc{.py,_run.sh} replay_gaussian_abc.py gaussian_abc_replay.txt cuboid_joint_controls_500000.txt lakefile.toml
  grep -E 'Cuboid\.GaussianABC\.|Build completed successfully' gaussian_abc_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_gaussian_abc.py
} 2>&1 | tee cuboid_gaussian_abc_receipt.txt
grep -q 'all Gaussian abc controls passed' cuboid_gaussian_abc_receipt.txt
