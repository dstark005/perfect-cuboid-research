#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidPowerGrid > power_grid_build.log 2>&1
grep -q 'Build completed successfully' power_grid_build.log
for lemma in small_factors rough_window improvement vanish triangular_step shift_entry modulus_power profile det_gap terminal_gap ceiling local_det local_gap ramsey_loss diameter window graph_height record_bound; do
  grep -q "Cuboid.PowerGrid.$lemma.*depends on axioms" power_grid_build.log
done
if grep -Eq 'Cuboid.PowerGrid.*sorryAx|^(warning|error): CuboidPowerGrid' power_grid_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidPowerGrid.lean CuboidGridCover.lean cuboid_power_grid{.py,_run.sh}
  grep -E 'Cuboid\.PowerGrid\.|Build completed successfully' power_grid_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_power_grid.py
} 2>&1 | tee cuboid_power_grid_receipt.txt
grep -q 'all higher-power checks passed' cuboid_power_grid_receipt.txt
