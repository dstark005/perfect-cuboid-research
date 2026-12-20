#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
lake build Mathlib.RingTheory.Length >prime_layers_build.log 2>&1
{
  date -u
  hostname
  lean --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidPrimeLayers.lean cuboid_prime_layers.py cuboid_prime_layers_run.sh ../mathlib29/Mathlib/RingTheory/Length.lean
  /usr/bin/time -f 'Lean wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean CuboidPrimeLayers.lean
  /usr/bin/time -f 'Sage wall=%es user=%Us sys=%Ss peak=%M KiB' python -u cuboid_prime_layers.py
} 2>&1 | tee cuboid_prime_layers_receipt.txt
for lemma in layer layers power_bound; do
  grep -Eq "Cuboid.PrimeLayers.$lemma.*depends on axioms" cuboid_prime_layers_receipt.txt
done
if grep -Eq 'warning:|error:|sorryAx' cuboid_prime_layers_receipt.txt; then exit 1; fi
grep -q 'all layer checks passed' cuboid_prime_layers_receipt.txt
