#!/bin/bash
# Z840: run quadratic Chabauty (qc_h.sage) on three hard fibres with rank E_ab = rank E_ba = 1, at their smallest boundary-only prime >= 5.
cd ~/pc1000/glob/qc || exit 1
source ~/miniforge3/bin/activate sage106
for spec in "$@"; do m=${spec%%/*}; rest=${spec#*/}; n=${rest%%:*}; p=${rest#*:}
  setsid nohup sage qc_h.sage $m $n $p ${PREC:-25} > qc_h_${m}_${n}_p$p.out 2>&1 < /dev/null &
done
sleep 5; echo "Z840 QC runs: $(pgrep -f 'sage qc_h' | wc -l) processes; load $(cut -d' ' -f1 /proc/loadavg)"
