#!/bin/bash
# W3: next-tier ALIVE near-miss fibers (near 3-6), B=50000. 8 workers, fresh outdir.
cd ~/witness
setsid bash -c "cd ~/witness && python3 witness_search.py witness_expand3_fibers.txt 50000 8 data/witness_search_b50000_w3 > data/witness_search_b50000_w3.log 2>&1" < /dev/null &
echo "W3 launched (12 fibers, 8 workers); log=~/witness/data/witness_search_b50000_w3.log"
