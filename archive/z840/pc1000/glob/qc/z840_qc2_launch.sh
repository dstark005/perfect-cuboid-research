#!/bin/bash
# Z840: quadratic Chabauty with the SMALL H-model (qc_h2.sage); args m/n:p ; PREC env (default 20)
cd ~/pc1000/glob/qc || exit 1
source ~/miniforge3/bin/activate sage106
for spec in "$@"; do m=${spec%%/*}; rest=${spec#*/}; n=${rest%%:*}; p=${rest#*:}
  setsid nohup sage qc_h2.sage $m $n $p ${PREC:-20} > qc_h2_${m}_${n}_p$p.out 2>&1 < /dev/null &
done
sleep 8; echo "Z840 QC2 runs: $(pgrep -f 'qc_h2.sage.py' | wc -l); load $(cut -d' ' -f1 /proc/loadavg)"
