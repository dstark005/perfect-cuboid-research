#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C.UTF-8
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidSlotPower.lean cuboid_slot_power.py cuboid_slot_power_run.sh CuboidJointPower.lean CuboidGlobalPower.lean CuboidPrime.lean cuboid_prime.py CuboidPrimeLayers.lean cuboid_energy.py
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrime.lean|cuboid_prime.py|cuboid_energy.py|lakefile.toml)$' cuboid_energy_receipt.txt)
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidPrimeLayers.lean|lakefile.toml)$' cuboid_prime_layers_receipt.txt)
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidGlobalPower.lean|lakefile.toml)$' cuboid_global_power_receipt.txt)
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidJointPower.lean|lakefile.toml)$' cuboid_joint_power_receipt.txt)
  lake build Mathlib.RingTheory.Length >slot_power_build.log 2>&1
  for name in CuboidPrime CuboidPrimeLayers CuboidGlobalPower CuboidJointPower; do
    /usr/bin/time -f 'dependency wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean -o ".lake/build/lib/lean/$name.olean" "$name.lean"
  done
  /usr/bin/time -f 'SlotPower wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean CuboidSlotPower.lean
  /usr/bin/time -f 'Sage wall=%es user=%Us sys=%Ss peak=%M KiB' python -u cuboid_slot_power.py
  wc -c CuboidSlotPower.lean cuboid_slot_power.py cuboid_slot_power_run.sh
} 2>&1 | tee cuboid_slot_power_receipt.txt
for lemma in count_good mixed_limit product_card aggregate iterate degrees contacts trigger root_margin cutoff endpoints; do
  grep -Eq "Cuboid.SlotPower.$lemma.*depends on axioms" cuboid_slot_power_receipt.txt
done
grep -q 'Cuboid.JointPower.charge.*depends on axioms' cuboid_slot_power_receipt.txt
grep -q 'Cuboid.GlobalPower.strict_compare.*depends on axioms' cuboid_slot_power_receipt.txt
grep -q 'Cuboid.PrimeStep.joint.*depends on axioms' cuboid_slot_power_receipt.txt
grep -q 'Cuboid.PrimeLayers.layer.*depends on axioms' cuboid_slot_power_receipt.txt
if grep -Eq 'warning:|error:|sorryAx' cuboid_slot_power_receipt.txt; then exit 1; fi
grep -q 'all slot power controls passed' cuboid_slot_power_receipt.txt
