#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidChannels.lean cuboid_channels.py cuboid_channels_run.sh CuboidTail.lean CuboidTangent.lean ../vojta383.{pdf,txt}
  sha256sum -c <(grep -E '^[a-f0-9]{64}  (CuboidTail.lean|../vojta383.(pdf|txt)|lakefile.toml)$' cuboid_tail_receipt.txt)
  /usr/bin/time -f 'Lean wall=%es user=%Us sys=%Ss peak=%M KiB' lake env lean CuboidChannels.lean
  /usr/bin/time -f 'Sage wall=%es user=%Us sys=%Ss peak=%M KiB' python -u cuboid_channels.py
  wc -c CuboidChannels.lean cuboid_channels.py cuboid_channels_run.sh
} 2>&1 | tee cuboid_channels_receipt.txt
for lemma in product reexpand cut_zero cut_small support good split cost label gain rectangle whole_error position floor indices ceilings; do
  grep -Eq "Cuboid.Channels.$lemma.*(depends on axioms|does not depend on any axioms)" cuboid_channels_receipt.txt
done
if grep -Eq 'warning:|error:|sorryAx' cuboid_channels_receipt.txt; then exit 1; fi
grep -q 'all channel checks passed' cuboid_channels_receipt.txt
