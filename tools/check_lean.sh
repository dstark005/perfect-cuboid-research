#!/usr/bin/env bash
# Run in a new, flattened directory prepared by prepare_lean.py.
set -euo pipefail
lake exe cache get
mapfile -t targets < <(python3 -c "import tomllib; print(*[x['name'] for x in tomllib.load(open('lakefile.toml','rb'))['lean_lib']],sep='\\n')")
lake build "${targets[@]}" Mathlib.RingTheory.Length
for name in CuboidDense CuboidChannels CuboidPrime CuboidPrimeLayers CuboidEnergy CuboidGlobalPower CuboidJointPower CuboidSlotPower CuboidAmplify; do
    lake env lean -o ".lake/build/lib/lean/$name.olean" "$name.lean"
done
