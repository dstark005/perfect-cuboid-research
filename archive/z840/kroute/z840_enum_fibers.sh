#!/bin/bash
# zone-mode enumeration of all bad primes of the backup prototype fibers on the Z840 (generality test)
cd ~/kroute; export PATH=$HOME/miniforge3/envs/sage106/bin:$PATH KROUTE_OUT=$HOME/kroute_out
for mn in "44 17" "63 8"; do
  set -- $mn; m=$1; n=$2
  bad=$(python -c "from sage.all import *; from h2_bianchi import bianchi_sextic; f,Q=bianchi_sextic($m,$n); a0,a6=ZZ(f[0]),ZZ(f[6]); print(' '.join(str(q) for q in sorted(set(q for q,_ in factor(f.discriminant()))|set(q for q,_ in factor(a0*a6)))))")
  echo "$(date -u +%T) ($m,$n) bad primes: $bad"
  for q in $bad; do
    nice -n 5 python h2_states.py $m $n $q 40 8 > ~/kroute_out/h2_${m}_${n}_q$q.log 2>&1
    echo "$(date -u +%T) ($m,$n) q=$q: $(grep -E 'W_q' ~/kroute_out/h2_${m}_${n}_q$q.log | cut -c1-100) $(grep -c FLAG ~/kroute_out/h2_${m}_${n}_q$q.log) flags"
  done
done
echo "$(date -u +%T) FIBERS DONE"
