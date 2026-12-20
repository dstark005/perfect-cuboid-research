#!/bin/bash
# re-enumerate all bad primes (recording accepted cylinders) then run the power-series constancy certificate on each; log per prime
cd /home/researcher/perfect_cuboid_1000/code/kroute; export PATH=/home/researcher/miniforge3/envs/sage106/bin:$PATH KROUTE_OUT=/home/researcher/perfect_cuboid_1000/data/kroute/iso
m=$1; n=$2; LOG=/home/researcher/perfect_cuboid_1000/data/kroute/h2
for q in 3 7 13 17 29 31 37 2 5 1423; do
  ./capped.sh 8 python h2_states.py $m $n $q 40 8 > $LOG/h2z_${m}_${n}_q$q.log 2>&1
  ncyl=$(python3 -c "import json; print(len(json.load(open('$KROUTE_OUT/h2_states_${m}_${n}_q$q.json'))['accepted_cyl']))")
  echo "$(date -u +%T) q=$q enumerated: $(grep W_q $LOG/h2z_${m}_${n}_q$q.log | cut -c1-70) accepted cylinders $ncyl"
  ./capped.sh 12 python h2_cylcert.py $m $n $q 1000000000 12 > $LOG/cylcert_${m}_${n}_q$q.log 2>&1
  echo "$(date -u +%T) q=$q: $(grep -E 'CERTIFICATE|NOT certified' $LOG/cylcert_${m}_${n}_q$q.log | tr '\n' ' ' | cut -c1-160)"
done
echo "$(date -u +%T) CERT ALL DONE"
