#!/usr/bin/env bash
# cn_run.sh TAG M MLO ADMIN ADMAX GPU NCHUNKS
# Chunked, resumable driver for the congruent-number sieve.  Each chunk is verified IMMEDIATELY, so
# a hit surfaces within one chunk instead of at the end of the whole run, and coverage is recorded
# fail-closed: a chunk counts as covered only after its verifier exits cleanly with the diagonal
# control at 100%.
set -u
TAG=$1; M=$2; MLO=$3; ADMIN=$4; ADMAX=$5; GPU=$6; NC=$7
cd "$(dirname "$0")"
LEDGER="cn_ledger_${TAG}.jsonl"; touch "$LEDGER"
echo "[cn_run $TAG] M=$M partners>=$MLO angle-doubles[$ADMIN,$ADMAX] gpu=$GPU chunks=$NC"
for ((i=0;i<NC;i++)); do
  if grep -q "\"chunk\": $i," "$LEDGER" 2>/dev/null; then continue; fi     # resume
  OUT="cn_${TAG}_$i.txt"
  T0=$(date +%s)
  CUDA_DEVICE_ORDER=PCI_BUS_ID ${CNBIN:-./cnsieve2} "$M" --gpu "$GPU" --shard "$i/$NC" \
      --mlo "$MLO" --admin "$ADMIN" --admax "$ADMAX" --out "$OUT" 2> "cn_${TAG}_$i.log"
  rc=$?
  if [ $rc -ne 0 ]; then echo "[cn_run $TAG] chunk $i SIEVE FAILED rc=$rc"; cat "cn_${TAG}_$i.log"; exit 1; fi
  SC=$(grep -oP 'scanned \K[0-9]+' "cn_${TAG}_$i.log" | head -1)
  python3 cnverify.py "$OUT" > "cn_${TAG}_$i.ver" 2>&1
  vrc=$?
  T1=$(date +%s)
  if [ $vrc -eq 2 ]; then
    echo "[cn_run $TAG] ############ VERIFIED PERFECT CUBOID IN CHUNK $i ############"
    cat "cn_${TAG}_$i.ver"; exit 2
  fi
  if [ $vrc -ne 0 ]; then echo "[cn_run $TAG] chunk $i VERIFIER rc=$vrc -- STOPPING (control failed)"; cat "cn_${TAG}_$i.ver"; exit 1; fi
  HITS=$(grep -oP 'VERIFIED CUBOIDS \K[0-9]+' "cn_${TAG}_$i.ver" | head -1)
  PAIRS=$(grep -oP 'non-similar pairs tested \K[0-9]+' "cn_${TAG}_$i.ver" | head -1)
  CTRL=$(grep -c 'DIAGONAL CONTROL: .* OK' "cn_${TAG}_$i.ver")
  if [ "$CTRL" != "1" ]; then echo "[cn_run $TAG] chunk $i control not OK -- STOPPING"; exit 1; fi
  printf '{"chunk": %d, "of": %d, "M": %s, "mlo": %s, "admin": %s, "admax": %s, "scanned": %s, "pairs": %s, "cuboids": %s, "sec": %d, "ts": "%s"}\n' \
    "$i" "$NC" "$M" "$MLO" "$ADMIN" "$ADMAX" "${SC:-0}" "${PAIRS:-0}" "${HITS:-0}" "$((T1-T0))" "$(date -u +%FT%TZ)" >> "$LEDGER"
  rm -f "$OUT"
  echo "[cn_run $TAG] chunk $i/$NC done: scanned ${SC:-0} pairs ${PAIRS:-0} cuboids ${HITS:-0} in $((T1-T0))s"
done
echo "[cn_run $TAG] ALL $NC CHUNKS COMPLETE -- no cuboid"
