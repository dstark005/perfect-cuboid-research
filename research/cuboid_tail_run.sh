#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
/usr/bin/time -o tail_time.txt -f 'build wall=%es user=%Us sys=%Ss rss=%M KiB' lake build CuboidTail > tail_build.log 2>&1
grep -q 'Build completed successfully' tail_build.log
for lemma in nested span_closed stop rectangle fresh rectangular_cost two_prices order_price budgets join_cost functional transport_floor floor_exponent indices ceilings; do
  grep -Eq "Cuboid.Tail.$lemma.*(depends on axioms|does not depend on any axioms)" tail_build.log
done
if grep -Eq 'Cuboid.(Tail|LengthLattice|LocalProduct).*sorryAx|^(warning|error): Cuboid(Tail|LengthLattice|LocalProduct)' tail_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidTail.lean cuboid_tail{.py,_run.sh} ../vojta383.{pdf,txt}
  for receipt in cuboid_{length_lattice,local_product}_receipt.txt; do
    sha256sum -c <(grep '^[a-f0-9]\{64\}  ' "$receipt" | grep -E '  Cuboid.*\.lean$|  cuboid_.*\.py$|  ../vojta383.pdf$')
  done
  cat tail_time.txt
  grep -E 'Cuboid\.Tail\.|Cuboid\.LengthLattice\.(extended_prices|crossing_prices)|Cuboid\.LocalProduct\.(contacts|scalar_product|root_product)|Build completed successfully' tail_build.log
  for script in cuboid_length_controls.py cuboid_length_lattice.py cuboid_local_product.py cuboid_tail.py; do
    echo "$script"
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u "$script"
  done
} 2>&1 | tee cuboid_tail_receipt.txt
grep -q 'all tail controls passed' cuboid_tail_receipt.txt
grep -q 'all local product controls passed' cuboid_tail_receipt.txt
grep -q 'all seven length controls passed' cuboid_tail_receipt.txt
test "$(grep -c 'six evaluations modulo Q\^m passed' cuboid_tail_receipt.txt)" = 2
