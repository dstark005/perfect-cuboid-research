#!/bin/bash
set -euo pipefail
project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec flock -s /tmp/cuboid-nearmiss-impl-20260908-cpu.lock \
  "$project_dir/code/kroute/capped.sh" 1 nice -n 19 taskset -c 0 \
  "$project_dir/campaigns/20260906T011140Z/near_miss_optimization_20260908/auxiliary/builds/generic_v2/auxiliary_check" "$@"
