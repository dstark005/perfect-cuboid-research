#!/bin/bash
set -euo pipefail
geometry_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
project_dir=$(cd -- "$geometry_dir/../../../.." && pwd)
exec flock -s /tmp/cuboid-nearmiss-impl-20260908-cpu.lock \
  "$project_dir/code/kroute/capped.sh" 1 nice -n 19 taskset -c 0 \
  "$project_dir/venv/bin/python" "$geometry_dir/geometry_driver.py" "$@"
