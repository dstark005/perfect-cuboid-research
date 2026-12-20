#!/bin/bash
# QC pilot at p=11 then p=19 (capped); logs data/kroute/h2/h2_qc_32_7_p{11,19}.log
cd /home/researcher/perfect_cuboid_1000/code/kroute; export PATH=/home/researcher/miniforge3/envs/sage106/bin:$PATH KROUTE_OUT=/home/researcher/perfect_cuboid_1000/data/kroute/iso
m=$1; n=$2; LOG=/home/researcher/perfect_cuboid_1000/data/kroute/h2
for p in 11 19; do
  echo "$(date -u +%FT%TZ) QC p=$p start"
  ./capped.sh 10 python h2_qc_run.py $m $n $p 20 > $LOG/h2_qc_${m}_${n}_p${p}.log 2>&1
  echo "$(date -u +%FT%TZ) QC p=$p rc=$? : $(grep -E 'KNOWN-POINT|rational points recognised|Omega' $LOG/h2_qc_${m}_${n}_p${p}.log | tr '\n' '|' | cut -c1-300)"
done
echo "$(date -u +%FT%TZ) QC CHAIN DONE"
