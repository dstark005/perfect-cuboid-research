#!/usr/bin/env bash
set -euo pipefail
here=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
project=$(realpath -- "$here/../../../..")
exec flock -s /tmp/cuboid-admissible-20260908-cpu.lock \
  "$project/code/kroute/capped.sh" 1 nice -n 19 taskset -c 0 \
  python3 "$here/family_job.py" "$@"
