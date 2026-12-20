#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidSharedABC > shared_abc_build.log 2>&1
grep -q 'Build completed successfully' shared_abc_build.log
for lemma in base_product sign_products differences twist_square normalized_signs together gain_at_other_sign avoid_both fourth_power_gain height_input pair_logs rad_logs pair_abc opposite sum_six sandwich lower_38 bounds_144 lower_1024 short_exclusion small_label triangle_growth triangle_labels heights_for_relation; do
  grep -Eq "Cuboid.SharedABC.$lemma'.*(depends on axioms|does not depend on any axioms)" shared_abc_build.log
done
if grep -Eq 'Cuboid.(SharedABC|GaussianABC).*sorryAx|^(warning|error): Cuboid(SharedABC|GaussianABC)' shared_abc_build.log; then exit 1; fi
grep -q 'AbcInequalityRelativeProofB.theoremProved : AbcInequalityRelative.AllDegrees' gaussian_abc_replay.txt
grep -q 'Checked 155501 declarations with no errors' gaussian_abc_replay.txt
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidSharedABC.lean CuboidMixedSpan.lean cuboid_shared_abc{.py,_run.sh} cuboid_gaussian_abc_receipt.txt
  # The project manifest now includes the additional shared module.
  sha256sum -c <(grep '^[a-f0-9]\{64\}  ' cuboid_gaussian_abc_receipt.txt | grep -v '  lakefile.toml')
  if test -f ../cuboid383/aac/AbcInequalityRelative.lean; then
    cache=../cuboid383/aac
    for file in AbcInequalityRelative.lean AbcInequalityRelativeProvedB.solution.ndjson; do
      digest=$(awk -v f="$file" '$1==f {print $2}' gaussian_abc_replay.txt)
      echo "$digest  $cache/$file" | sha256sum -c
    done
  fi
  grep -E 'Cuboid\.SharedABC\.|Cuboid\.GaussianABC\.no_cyclic_row|Build completed successfully' shared_abc_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_gaussian_abc.py
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_shared_abc.py
} 2>&1 | tee cuboid_shared_abc_receipt.txt
grep -q 'all shared abc controls passed' cuboid_shared_abc_receipt.txt
