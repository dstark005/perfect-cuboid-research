#!/usr/bin/env bash
set -euo pipefail
here=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
project=$(realpath -- "$here/../../../../..")
# Explicit later --verifier/--verifier-sha256 arguments override these approved
# defaults. H and the NEW output directory are always supplied by the caller.
exec flock -s /tmp/cuboid-admissible-20260908-cpu.lock \
  "$project/code/kroute/capped.sh" 1 nice -n 19 taskset -c 0 \
  python3 "$here/launch.py" run \
  --verifier "$project/campaigns/20260906T011140Z/code/verify_cuboid_gmp" \
  --verifier-sha256 16e597ae9c36454a5a93055b418af939ee1f4bb1ebc34356afe6cdfe0a132d10 \
  "$@"
