#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidAmplify.lean cuboid_amplify.py cuboid_amplify_run.sh CuboidGlobalPower.lean CuboidPrime.lean cuboid_prime.py CuboidPrimeLayers.lean cuboid_energy.py
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrime.lean|cuboid_prime.py|cuboid_energy.py|lakefile.toml)$' cuboid_energy_receipt.txt)
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrimeLayers.lean|lakefile.toml)$' cuboid_prime_layers_receipt.txt)
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidGlobalPower.lean|lakefile.toml)$' cuboid_global_power_receipt.txt)
  lake build Mathlib.RingTheory.Length >amplify_build.log 2>&1
  for name in CuboidPrime CuboidPrimeLayers CuboidGlobalPower; do
    /usr/bin/time -f 'dependency wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean -o ".lake/build/lib/lean/$name.olean" "$name.lean"
  done
  /usr/bin/time -f 'Amplify wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean CuboidAmplify.lean
  /usr/bin/time -f 'Sage wall=%es user=%Us sys=%Ss peak=%M KiB' python -u cuboid_amplify.py
  wc -c CuboidAmplify.lean cuboid_amplify.py cuboid_amplify_run.sh
} 2>&1 | tee cuboid_amplify_receipt.txt
for lemma in fpow distribute power_step amplified_detect margin budget interpolation schedules trigger root_margin cutoff endpoints; do
  grep -Eq "Cuboid.Amplify.$lemma.*depends on axioms" cuboid_amplify_receipt.txt
done
grep -q 'Cuboid.GlobalPower.strict_compare.*depends on axioms' cuboid_amplify_receipt.txt
grep -q 'Cuboid.PrimeStep.joint.*depends on axioms' cuboid_amplify_receipt.txt
grep -q 'Cuboid.PrimeLayers.layer.*depends on axioms' cuboid_amplify_receipt.txt
if grep -Eq 'warning:|error:|sorryAx' cuboid_amplify_receipt.txt; then exit 1; fi
grep -q 'all amplify controls passed' cuboid_amplify_receipt.txt
