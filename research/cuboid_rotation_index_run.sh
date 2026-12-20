#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidRotationIndex > rotation_index_build.log 2>&1
grep -q 'Build completed successfully' rotation_index_build.log
test "$(grep -c 'Cuboid.RotationIndex.*axioms' rotation_index_build.log)" = 20
if grep -E 'Cuboid.RotationIndex.*sorryAx|^(warning|error): CuboidRotationIndex' rotation_index_build.log; then exit 1; fi
grep -q 'Checked 155501 declarations with no errors' gaussian_abc_replay.txt
grep -q 'AbcInequalityRelativeProofB.theoremProved : AbcInequalityRelative.AllDegrees' gaussian_abc_replay.txt
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidRotationIndex.lean cuboid_rotation_index{.py,_run.sh} cuboid_shared_abc_receipt.txt
  for receipt in cuboid_{shared,gaussian}_abc_receipt.txt; do
    sha256sum -c <(grep '^[a-f0-9]\{64\}  ' "$receipt" | grep -v '  lakefile.toml')
  done
  for file in AbcInequalityRelative.lean AbcInequalityRelativeProvedB.solution.ndjson; do
    digest=$(awk -v f="$file" '$1==f {print $2}' gaussian_abc_replay.txt)
    echo "$digest  ../cuboid383/aac/$file" | sha256sum -c
  done
  grep -E 'Cuboid\.RotationIndex\.|Cuboid\.GaussianABC\.no_cyclic_row|Cuboid\.SharedABC\.(pair_abc|sum_six|bounds_144)|Build completed' rotation_index_build.log
  for script in cuboid_gaussian_abc.py cuboid_shared_abc.py cuboid_rotation_index.py; do
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u "$script"
  done
} 2>&1 | tee cuboid_rotation_index_receipt.txt
grep -q 'all rotation index controls passed' cuboid_rotation_index_receipt.txt
