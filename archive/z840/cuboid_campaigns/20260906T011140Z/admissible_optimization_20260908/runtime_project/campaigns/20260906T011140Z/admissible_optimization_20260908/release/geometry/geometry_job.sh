#!/bin/bash
set -euo pipefail
launcher_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
project_dir=$(cd -- "$launcher_dir/../../../../.." && pwd)
exec flock -s /tmp/cuboid-admissible-20260908-cpu.lock \
  "$project_dir/code/kroute/capped.sh" 1 nice -n 19 taskset -c 0 \
  "$project_dir/venv/bin/python" -I -B "$launcher_dir/launch.py" "$@"
