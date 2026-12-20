#!/bin/bash
# h2_pilot.sh m n p prec -- H_2 quadratic-Chabauty pilot: capped h2_states runs at every bad prime of the even sextic
# (3 GB cap each, outputs data/kroute/iso/h2_states_m_n_q*.json), then h2_qc_run.py (8 GB cap). Logs in data/kroute/h2/.
# Start: nohup bash code/kroute/h2_pilot.sh 32 7 11 20 > data/kroute/h2/pilot_32_7.log 2>&1 &
cd /home/researcher/perfect_cuboid_1000/code/kroute || exit 1
export PATH=/home/researcher/miniforge3/envs/sage106/bin:$PATH KROUTE_OUT=/home/researcher/perfect_cuboid_1000/data/kroute/iso
m=$1; n=$2; p=$3; prec=$4; LOG=/home/researcher/perfect_cuboid_1000/data/kroute/h2
bad=$(python -c "from sage.all import *; from h2_bianchi import bianchi_sextic; f,Q=bianchi_sextic($m,$n); a0,a6=ZZ(f[0]),ZZ(f[6]); print(' '.join(str(q) for q in sorted(set(q for q,_ in factor(f.discriminant()))|set(q for q,_ in factor(a0*a6)))))")
echo "$(date -u +%FT%TZ) ($m,$n) bad primes: $bad"
for q in $bad; do
  [ -s $KROUTE_OUT/h2_states_${m}_${n}_q${q}.json ] && { echo "have q=$q"; continue; }
  ./capped.sh 3 python h2_states.py $m $n $q 40 > $LOG/h2_${m}_${n}_q${q}.log 2>&1 &
done
wait
for q in $bad; do [ -s $KROUTE_OUT/h2_states_${m}_${n}_q${q}.json ] || { echo "$(date -u +%FT%TZ) MISSING q=$q (see $LOG/h2_${m}_${n}_q${q}.log) -> no QC"; exit 1; }; done
echo "$(date -u +%FT%TZ) all W_q present; QC at p=$p prec=$prec"
./capped.sh 8 python h2_qc_run.py $m $n $p $prec > $LOG/h2_qc_${m}_${n}_p${p}.log 2>&1
echo "$(date -u +%FT%TZ) QC finished rc=$?"
