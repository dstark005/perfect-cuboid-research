#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidNormDescent > norm17_build.log 2>&1
grep -q 'Build completed successfully' norm17_build.log
if grep -q 'Cuboid.NormDescent.*sorryAx' norm17_build.log; then exit 1; fi
timed() { /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' "$@"; }
{
 date -u
 hostname
 python --version
 gp --version-short
 lean --version
 sha256sum CuboidNormDescent.lean CuboidDependence.lean cuboid_norm17{.gp,_replay.py} cuboid_norm_{run.sh,checks.py}
 grep -E "Cuboid.NormDescent\\.|Build completed successfully" norm17_build.log
 timed gp -fq cuboid_norm17.gp </dev/null
 timed python -u cuboid_norm17_replay.py
 timed python -u cuboid_norm_checks.py
} 2>&1 | tee cuboid_norm_receipt.txt
grep -q 'quartic descent certificate passed' cuboid_norm_receipt.txt
grep -q 'independent local replay passed' cuboid_norm_receipt.txt
grep -q 'moving-prime comparisons' cuboid_norm_receipt.txt
if grep -Fq '***' cuboid_norm_receipt.txt; then exit 1; fi
