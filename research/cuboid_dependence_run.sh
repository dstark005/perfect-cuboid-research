#!/usr/bin/env bash
# Use the Z840 project's root with Lean and the Sage Python environment on PATH.
set -euo pipefail
export LC_ALL=C
lake build CuboidDependence > dependence_build.log 2>&1
grep -q 'Build completed successfully' dependence_build.log
if grep 'Cuboid.Dependence.*sorryAx' dependence_build.log; then exit 1; fi
{
    date -u
    hostname
    python --version
    lean --version
    sha256sum CuboidDependence.lean CuboidSevenCover.lean cuboid_dependence{.py,_replay.py,_run.sh} cuboid_joint_controls_500000.txt
    grep -E "Cuboid.Dependence\\.|Build completed successfully" dependence_build.log
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_dependence.py | tee dependence_control.log
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_dependence_replay.py dependence_control.log
} 2>&1 | tee cuboid_dependence_receipt.txt
