#!/bin/bash
# capped.sh GB cmd... -- run cmd in a user cgroup scope with a hard RAM cap (no swap), niced. Rule: CLAUDE.md "NEVER OOM".
G=$1; shift
exec systemd-run --user --scope --quiet -p MemoryMax=${G}G -p MemorySwapMax=0 nice -n 10 "$@"
