#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidFaceGenus > face_genus_build.log 2>&1
grep -q 'Build completed successfully' face_genus_build.log
for lemma in fixed_cosine six_simple uniform_gap branch_floor ladder balance; do
  grep -q "Cuboid.FaceGenus.$lemma.*depends on axioms" face_genus_build.log
done
if grep -Eq 'Cuboid.FaceGenus.*sorryAx|^(warning|error): CuboidFaceGenus' face_genus_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  sha256sum CuboidFaceGenus.lean CuboidTwoDependent.lean cuboid_face_genus{.py,_run.sh}
  grep -E 'Cuboid\.FaceGenus\.|Build completed successfully' face_genus_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_face_genus.py
} 2>&1 | tee cuboid_face_genus_receipt.txt
grep -q 'all face genus checks passed' cuboid_face_genus_receipt.txt
