#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidPrime.lean cuboid_prime.py cuboid_prime_run.sh CuboidWittBound.lean CuboidEleven.lean CuboidLengthLattice.lean
  echo "Prior statement verification only, no claim about intermediate names"
  head -4 ../cuboid383/aac/EffectiveMordell.log
  head -5 ../cuboid383/aac/EffectiveMordell.nano.log
  test "$(cat ../cuboid383/aac/EffectiveMordell.status)" = 0
  test "$(cat ../cuboid383/aac/EffectiveMordell.nano.status)" = 0
  /usr/bin/time -f 'Lean wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean CuboidPrime.lean
  /usr/bin/time -f 'Sage wall=%es user=%Us sys=%Ss peak=%M KiB' python -u cuboid_prime.py
  wc -c CuboidPrime.lean cuboid_prime.py cuboid_prime_run.sh
} 2>&1 | tee cuboid_prime_receipt.txt
for lemma in first second expand detect incompatible joint slack trigger root_margin dominant indices cutoff; do
  grep -Eq "Cuboid.PrimeStep.$lemma.*(depends on axioms|does not depend on any axioms)" cuboid_prime_receipt.txt
done
if grep -Eq 'warning:|error:|sorryAx' cuboid_prime_receipt.txt; then exit 1; fi
grep -q 'all prime-step checks passed' cuboid_prime_receipt.txt
