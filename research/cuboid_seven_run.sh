#!/usr/bin/env bash
# Use the project root on the Z840, with research scripts and control data staged here.
# No denominator interval, rank sweep, or prior index sieve is run.
set -euo pipefail
export LC_ALL=C
{
    date -u
    hostname
    lean --version
    python --version
    gp --version-short
    sha256sum CuboidSevenCover.lean CuboidPowerCover.lean cuboid_seven_{checks.py,run.sh} \
       cuboid_cyclic_{checks.py,descent.gp} cuboid_joint_controls_500000.txt
    lake build CuboidSevenCover >seven_cover_build.log 2>&1
    tail -10 seven_cover_build.log
    for prog in cuboid_seven_checks.py cuboid_cyclic_checks.py; do
        echo "$prog"
        /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u "$prog"
    done
    echo 'cuboid_cyclic_descent.gp'
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' gp -fq cuboid_cyclic_descent.gp
} 2>&1 | tee cuboid_seven_receipt.txt
grep -q 'Build completed successfully' cuboid_seven_receipt.txt
grep -q 'Gaussian descent checks passed' cuboid_seven_receipt.txt
if grep -Fq '***' cuboid_seven_receipt.txt; then exit 1; fi
