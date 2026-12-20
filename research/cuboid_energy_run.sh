#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidEnergy.lean cuboid_energy.py cuboid_energy_run.sh CuboidPrime.lean cuboid_prime.py CuboidWittBound.lean CuboidEleven.lean
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrime.lean|cuboid_prime.py|CuboidWittBound.lean|CuboidEleven.lean|lakefile.toml)$' cuboid_prime_receipt.txt)
  /usr/bin/time -f 'Prime wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean -o .lake/build/lib/lean/CuboidPrime.olean CuboidPrime.lean
  /usr/bin/time -f 'Energy wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean CuboidEnergy.lean
  /usr/bin/time -f 'Sage wall=%es user=%Us sys=%Ss peak=%M KiB' python -u cuboid_energy.py
  wc -c CuboidEnergy.lean cuboid_energy.py cuboid_energy_run.sh
} 2>&1 | tee cuboid_energy_receipt.txt
for lemma in column_sum energy_minor tariff residues residue_bound costs triple margin cutoff endpoints; do
  grep -Eq "Cuboid.Energy.$lemma.*depends on axioms" cuboid_energy_receipt.txt
done
grep -q 'Cuboid.PrimeStep.joint.*depends on axioms' cuboid_energy_receipt.txt
if grep -Eq 'warning:|error:|sorryAx' cuboid_energy_receipt.txt; then exit 1; fi
grep -q 'all energy checks passed' cuboid_energy_receipt.txt
