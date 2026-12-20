#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
/usr/bin/time -o length_time.txt -f 'build wall=%es user=%Us sys=%Ss rss=%M KiB' lake build CuboidLengthLattice CuboidSplitCount > length_build.log 2>&1
grep -q 'Build completed successfully' length_build.log
test "$(grep -c 'Cuboid.LengthLattice.*axioms' length_build.log)" = 16
if grep -E 'Cuboid.(LengthLattice|SplitCount|NaturalLifts|WittCover).*sorryAx|^(warning|error): Cuboid(LengthLattice|SplitCount|NaturalLifts|WittCover)' length_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S, fpylll; print(S.version()); print('fpylll',fpylll.__version__)"
  sha256sum lakefile.toml CuboidLengthLattice.lean cuboid_length_{lattice.py,controls.py,lattice_run.sh}
  for receipt in cuboid_{witt_cover,natural_lifts,split_count}_receipt.txt; do
    sha256sum -c <(grep '^[a-f0-9]\{64\}  ' "$receipt" | grep -E '  Cuboid.*\.lean$|  cuboid_.*\.py$|  ../vojta383.pdf$|  cuboid_joint_controls_500000.txt$')
  done
  cat length_time.txt
  grep -E 'Cuboid\.LengthLattice\.|Cuboid\.NaturalLifts\.budgets|Cuboid\.SplitCount\.prices|Build completed successfully' length_build.log
  for script in cuboid_witt_cover.py cuboid_natural_lifts.py cuboid_split_count.py cuboid_length_controls.py; do
    echo "$script"
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u "$script"
  done
  echo 'cuboid_length_lattice.py'
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_length_lattice.py
} 2>&1 | tee cuboid_length_lattice_receipt.txt
test "$(grep -c 'six evaluations modulo Q\^m passed' cuboid_length_lattice_receipt.txt)" = 2
grep -q 'rational lift rejected' cuboid_length_lattice_receipt.txt
