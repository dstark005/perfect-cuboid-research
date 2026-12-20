#!/bin/bash
# h2_batch.sh targets.txt -- run h2_pipeline.sh over a list of fibers (one "m n" per line), skipping fibers with an existing proof artifact
# that passed; summary in $KROUTE_OUT/batch_summary.txt.  Each fiber: full chain (enumeration+certificates+QC+completeness+cosets+sieve+artifact).
cd "$(dirname "$0")"; export PATH=$HOME/miniforge3/envs/sage106/bin:$PATH
SUM=$KROUTE_OUT/batch_summary.txt
while read m n; do
  [ -z "$m" ] && continue
  if [ -s $KROUTE_OUT/h2_proof_${m}_${n}.json ] && grep -q "ALL CERTIFICATES PASS" $KROUTE_OUT/h2_proof_${m}_${n}.json; then echo "$(date -u +%T) ($m,$n) already proven" >> $SUM; continue; fi
  echo "$(date -u +%T) ($m,$n) START" >> $SUM
  bash h2_pipeline.sh $m $n > $KROUTE_OUT/pipe_${m}_${n}.log 2>&1
  echo "$(date -u +%T) ($m,$n) $(grep -E 'PIPELINE|artifact:' $KROUTE_OUT/pipe_${m}_${n}.log | tail -2 | tr '\n' ' ' | cut -c1-200) | $(grep -E 'QC FAILED|CYLCERT FAILED|CAPCERT FAILED|SIEVE' $KROUTE_OUT/pipe_${m}_${n}.log | head -1 | cut -c1-120)" >> $SUM
done < "$1"
echo "$(date -u +%T) BATCH DONE" >> $SUM
