#!/usr/bin/env bash
# Run from the Lean project after building CuboidLengthLattice. The
# research directory can be either local (.) or ./research.
set -euo pipefail
export LC_ALL=C OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=8
d=$(dirname "$0")
if [ $# -eq 0 ]; then set -- 5 6; fi
timed() {
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' "$@"
}
{
  date -u
  hostname
  lean --version
  python --version
  python -c 'import sage.all as S; print(S.version())'
  sha256sum "$d/CuboidDense.lean" "$d"/cuboid_dense{.py,_check.py,_sieve.py,_run.sh} "$d/cuboid_length_lattice.py" CuboidLengthLattice.lean
  if test -x ../length-tools/build/bin/flatter; then
    git -C ../length-tools/flatter rev-parse HEAD
    sha256sum ../length-tools/build/bin/flatter ../length-tools/build/lib/libflatter.so
  fi
  timed lake env lean "$d/CuboidDense.lean"
  for h in "$@"; do
    if test -f "dense_h$h.log"; then
      echo "Archived generation log h=$h"
      cat "dense_h$h.log"
    fi
    echo "Exact vector replay h=$h"
    timed python -u "$d/cuboid_dense.py" "$h"
  done
  echo "Separate series and field checks"
  timed python -u "$d/cuboid_dense_check.py" "$@"
  echo "Exhaustive modular sieve on the projected graph"
  timed python -u "$d/cuboid_dense_sieve.py" "$@"
} 2>&1 | tee "$d/cuboid_dense_receipt.txt"
test "$(grep -c 'Cuboid.Dense.*axioms' "$d/cuboid_dense_receipt.txt")" = 5
if grep -E 'sorryAx|warning:|error:' "$d/cuboid_dense_receipt.txt";then exit 1;fi
test "$(grep -c 'zero section values 0' "$d/cuboid_dense_receipt.txt")" = "$#"
