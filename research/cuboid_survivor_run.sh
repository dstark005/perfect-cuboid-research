#!/usr/bin/env bash
# Run from the Z840 project's root with Lean, GP and Sage's Python on PATH.
# Read existing sparse lists only. No scan of the completed intervals.
set -euo pipefail
export LC_ALL=C
stamp() { /usr/bin/time -f 'wall=%es user=%Us system=%Ss peak_RSS=%M_KiB' "$@" 2>&1; }
{
    date -u
    hostname
    python --version
    lean --version
    g++ --version | head -1
    sha256sum CuboidSurvivorCount.lean cuboid_survivor_{family,prime,lift,encoding}.py \
      cuboid_survivor_signature.cpp cuboid_survivor_run.sh \
      cuboid_cutoff_linear_100m.txt cuboid_cutoff_replay_100m.txt \
      cuboid_cosine_direct.cpp cuboid_cutoff_linear.cpp cuboid_cosine_exception.py \
      cuboid_cutoff_pairs.py cuboid_cosine_sieve.py cuboid_joint_controls_500000.txt
    g++ -O3 -march=native -std=c++20 -Wall -fopenmp cuboid_survivor_signature.cpp -o survivor_direct
    g++ -O3 -march=native -std=c++20 -Wall -fopenmp -DLINEAR cuboid_survivor_signature.cpp -o survivor_linear
    stamp ./survivor_direct
    stamp ./survivor_linear
    for stage in encoding family prime lift; do
        echo "Stage $stage"
        stamp python -u "cuboid_survivor_$stage.py"
    done
    echo 'Optional cross-check on E_21. Neither family nor the tangent test needs this rank.'
    gp -fq <<'GP'
E=ellinit([0,0,0,-441,0]);print(ellrank(E));print(elltors(E));F=ellinit(E,3041);G=[-3,36];print([ellcard(F),ellorder(F,G),ellmul(F,G,394)]);
GP
    lake build CuboidSurvivorCount >survivor_count_build.log 2>&1
    tail -7 survivor_count_build.log
    echo 'Direct recheck from source'
    stamp lake env lean CuboidSurvivorCount.lean
} | tee cuboid_survivor_receipt.txt
