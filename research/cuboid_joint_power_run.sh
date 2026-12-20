#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidJointPower.lean cuboid_joint_power.py cuboid_joint_power_run.sh CuboidGlobalPower.lean CuboidPrime.lean cuboid_prime.py CuboidPrimeLayers.lean cuboid_energy.py
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrime.lean|cuboid_prime.py|cuboid_energy.py|lakefile.toml)$' cuboid_energy_receipt.txt)
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrimeLayers.lean|lakefile.toml)$' cuboid_prime_layers_receipt.txt)
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidGlobalPower.lean|lakefile.toml)$' cuboid_global_power_receipt.txt)
  lake build Mathlib.RingTheory.Length >joint_power_build.log 2>&1
  for name in CuboidPrime CuboidPrimeLayers CuboidGlobalPower; do
    /usr/bin/time -f 'dependency wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean -o ".lake/build/lib/lean/$name.olean" "$name.lean"
  done
  /usr/bin/time -f 'JointPower wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean CuboidJointPower.lean
  /usr/bin/time -f 'Sage wall=%es user=%Us sys=%Ss peak=%M KiB' python -u cuboid_joint_power.py
  wc -c CuboidJointPower.lean cuboid_joint_power.py cuboid_joint_power_run.sh
} 2>&1 | tee cuboid_joint_power_receipt.txt
for lemma in chain charge joint infinity iterate clear degrees contacts cutoff endpoints; do
  grep -Eq "Cuboid.JointPower.$lemma.*depends on axioms" cuboid_joint_power_receipt.txt
done
grep -q 'Cuboid.GlobalPower.strict_compare.*depends on axioms' cuboid_joint_power_receipt.txt
grep -q 'Cuboid.PrimeStep.joint.*depends on axioms' cuboid_joint_power_receipt.txt
grep -q 'Cuboid.PrimeLayers.layer.*depends on axioms' cuboid_joint_power_receipt.txt
if grep -Eq 'warning:|error:|sorryAx' cuboid_joint_power_receipt.txt; then exit 1; fi
grep -q 'all joint power controls passed' cuboid_joint_power_receipt.txt
