#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidGlobalPower.lean cuboid_global_power.py cuboid_global_power_run.sh CuboidPrime.lean cuboid_prime.py CuboidPrimeLayers.lean cuboid_energy.py
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrime.lean|cuboid_prime.py|cuboid_energy.py|lakefile.toml)$' cuboid_energy_receipt.txt)
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrimeLayers.lean|lakefile.toml)$' cuboid_prime_layers_receipt.txt)
  lake build Mathlib.RingTheory.Length >global_power_build.log 2>&1
  for name in CuboidPrime CuboidPrimeLayers; do
    /usr/bin/time -f 'dependency wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean -o ".lake/build/lib/lean/$name.olean" "$name.lean"
  done
  /usr/bin/time -f 'GlobalPower wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean CuboidGlobalPower.lean
  /usr/bin/time -f 'Sage wall=%es user=%Us sys=%Ss peak=%M KiB' python -u cuboid_global_power.py
  wc -c CuboidGlobalPower.lean cuboid_global_power.py cuboid_global_power_run.sh
} 2>&1 | tee cuboid_global_power_receipt.txt
for lemma in residual embedded good_factors reduction_gap strict_compare compare_lengths iterate degrees contacts cutoff endpoints; do
  grep -Eq "Cuboid.GlobalPower.$lemma.*depends on axioms" cuboid_global_power_receipt.txt
done
grep -q 'Cuboid.PrimeStep.joint.*depends on axioms' cuboid_global_power_receipt.txt
grep -q 'Cuboid.PrimeLayers.layer.*depends on axioms' cuboid_global_power_receipt.txt
if grep -Eq 'warning:|error:|sorryAx' cuboid_global_power_receipt.txt; then exit 1; fi
grep -q 'all global power controls passed' cuboid_global_power_receipt.txt
