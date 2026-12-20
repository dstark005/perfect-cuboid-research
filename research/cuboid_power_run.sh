#!/usr/bin/env bash
# From the root of the Z840 project with the Sage Python and Lean on PATH.
# Run normally to reproduce all new arithmetic, or --collect to assemble
# logs after the individual commands have already finished successfully.
set -euo pipefail
export LC_ALL=C
if [[ "$#" == 0 ]]; then
    g++ -O3 -march=native -std=c++20 -Wall -fopenmp cuboid_power_21.cpp -o power_21
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' ./power_21 500000 32 173 >power_first.log 2>&1
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_power_21_replay.py 500000 >power_independent.log 2>&1
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_power_controls.py >power_controls.log 2>&1
    lake build CuboidPowerCover >power_cover_build.log 2>&1
else
    [[ "$1" == --collect ]]
fi
grep -q 'pairs=124999750000 after_block=4199154 survivors=0' power_first.log
grep -q 'pairs 124999750000 post-table rejections 2 survivors 0' power_independent.log
grep -q 'exact index pairs 3160 nontrivial cancellation 2132' power_controls.log
grep -q 'Build completed successfully' power_cover_build.log
{
    date -u
    hostname
    python --version
    lean --version
    g++ --version | head -1
    sha256sum CuboidPowerCover.lean CuboidSurvivorCount.lean cuboid_power_{21.cpp,21_replay.py,controls.py,run.sh} \
       cuboid_joint_controls_500000.txt cuboid_cosine_counts.py cuboid_cosine_sieve.py
    cat power_first.log power_independent.log power_controls.log
    tail -7 power_cover_build.log
    echo 'Direct Lean check from source'
    /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' lake env lean CuboidPowerCover.lean 2>&1
} | tee cuboid_power_receipt.txt
