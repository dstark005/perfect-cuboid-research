#!/bin/bash
# h2_enum_all.sh m n -- zone-mode enumerations of every bad prime, locally (capped scopes), into $KROUTE_OUT. Heavy primes first in parallel.
cd /home/researcher/perfect_cuboid_1000/code/kroute; export PATH=/home/researcher/miniforge3/envs/sage106/bin:$PATH KROUTE_OUT=/home/researcher/perfect_cuboid_1000/data/kroute/iso
m=$1; n=$2; LOG=/home/researcher/perfect_cuboid_1000/data/kroute/h2
for q in 2 5 13; do ./capped.sh 6 python h2_states.py $m $n $q 40 8 > $LOG/h2z_${m}_${n}_q$q.log 2>&1 & done
for q in 3 7 17 29 31 37 1423; do ./capped.sh 4 python h2_states.py $m $n $q 40 4 > $LOG/h2z_${m}_${n}_q$q.log 2>&1; echo "$(date -u +%T) q=$q: $(grep W_q $LOG/h2z_${m}_${n}_q$q.log | cut -c1-90)"; done
wait
for q in 2 5 13; do echo "$(date -u +%T) q=$q: $(grep -E 'W_q|FLAG' $LOG/h2z_${m}_${n}_q$q.log | cut -c1-120)"; done
echo "$(date -u +%T) ENUM ALL DONE"
