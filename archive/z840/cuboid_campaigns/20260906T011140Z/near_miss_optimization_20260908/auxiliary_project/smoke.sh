#!/bin/bash
set -euo pipefail
project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec flock -s /tmp/cuboid-nearmiss-impl-20260908-cpu.lock \
  "$project_dir/code/kroute/capped.sh" 1 nice -n 19 taskset -c 0 \
  "$project_dir/venv/bin/python" "$project_dir/smoke.py" "$@"
