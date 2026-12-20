#!/bin/bash
# ls_fiber.sh m n  -- exploratory-depth local-state census at every bad prime of the five factors (depth: q^k <= 2e4, k>=2)
cd /home/researcher/perfect_cuboid_1000; m=$1; n=$2; export PATH=/home/researcher/miniforge3/envs/sage106/bin:$PATH
PY=/home/researcher/miniforge3/envs/sage106/bin/python
primes=$($PY -c "
from sage.all import *
import sys; sys.path.insert(0,'code/kroute')
from local_states import quartics
U,V,W,D,Q=quartics($m,$n); s=set()
for ax,f in Q.items():
    E=Jacobian(HyperellipticCurve(f), morphism=True).codomain().minimal_model(); s|=set(p for p,_ in factor(E.conductor()))
print(' '.join(str(p) for p in sorted(s)))")
echo "fiber ($m,$n) bad primes: $primes"
for q in $primes; do
  k=2; while [ $(python3 -c "print($q**($k+1) <= 20000)") = True ]; do k=$((k+1)); done
  echo "=== q=$q k=$k ==="; timeout 3600 $PY code/kroute/local_states.py $m $n $q $k 2>&1 | grep -v "^     (" | tail -8
done
