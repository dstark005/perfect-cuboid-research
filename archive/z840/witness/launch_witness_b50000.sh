#!/bin/bash
# B=50000 expansion of the top-9 ALIVE near-miss fibers (witness extension W2).
# Fresh outdir so it does not collide with the completed B=20000 results.jsonl.
# 8 workers (the 297-batch keeps most CPU). Resumable.
cd ~/witness
setsid bash -c "cd ~/witness && python3 witness_search.py witness_expand_fibers.txt 50000 8 data/witness_search_b50000 > data/witness_search_b50000.log 2>&1" < /dev/null &
echo "witness B=50000 launched (8 workers); log=~/witness/data/witness_search_b50000.log"
