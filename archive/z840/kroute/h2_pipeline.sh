#!/bin/bash
# h2_pipeline.sh m n [p] -- the complete H_2 quadratic-Chabauty elimination chain for one fiber (C181/C182b), re-runnable:
#  1 enumerate W_q (h2_states, factor-wise decidedness) for every bad prime q; branch values (h2_branches)
#  2 certify: h2_certify (audit), h2_cylcert (accepted cylinders), h2_capcert (capped root/cusp cylinders)
#  3 QC at p (h2_qc_run: proven ranks, Omega with vectors, instrumented Bianchi run)  4 completeness audit (h2_complete)
#  5 MW coordinates (h2_cosets, saturation asserted)  6 l-sieve (h2_sieve)  -> summary line.  Logs: $LOG/pipe_m_n_*.log
cd "$(dirname "$0")"; export PATH=$HOME/miniforge3/envs/sage106/bin:$PATH
m=$1; n=$2; p=${3:-auto}; LOG=${H2_LOG:-$KROUTE_OUT}; mkdir -p "$LOG"
say() { echo "$(date -u +%FT%TZ) $*"; }
bad=$(python -c "from sage.all import *; from h2_bianchi import bianchi_sextic; f,Q=bianchi_sextic($m,$n); a0,a6=ZZ(f[0]),ZZ(f[6]); print(' '.join(str(q) for q in sorted(set(q for q,_ in factor(f.discriminant()))|set(q for q,_ in factor(a0*a6)))))")
say "($m,$n) bad primes: $bad"
if [ "$p" = auto ]; then p=$(python -c "from sage.all import *; from h2_bianchi import bianchi_sextic; f,Q=bianchi_sextic($m,$n); a0,a2,a4,a6=[ZZ(f[i]) for i in (0,2,4,6)]; E1=EllipticCurve([0,a4,0,a2*a6,a0*a6**2]); E2=EllipticCurve([0,a2,0,a0*a4,a0**2*a6]); bad=set(q for q,_ in factor(f.discriminant()))|set(q for q,_ in factor(a0*a6)); print([q for q in primes(11,200) if q not in bad and E1.has_good_reduction(q) and E2.has_good_reduction(q) and E1.ap(q)%q and E2.ap(q)%q][0])"); fi
say "QC prime p=$p"
ok=1
for q in $bad; do
  python h2_states.py $m $n $q 40 ${H2_JOBS:-8} > $LOG/pipe_${m}_${n}_enum_q$q.log 2>&1 || { say "ENUM FAILED q=$q"; ok=0; }
  python h2_branches.py $m $n $q > $LOG/pipe_${m}_${n}_br_q$q.log 2>&1 || { say "BRANCHES FAILED q=$q"; ok=0; }
  say "q=$q $(grep W_q $LOG/pipe_${m}_${n}_enum_q$q.log | cut -c1-80)"
done
for q in $bad; do
  python h2_certify.py $m $n $q > $LOG/pipe_${m}_${n}_audit_q$q.log 2>&1 || { say "AUDIT FAILED q=$q"; ok=0; }
  python h2_capcert2.py $m $n $q > $LOG/pipe_${m}_${n}_capcert_q$q.log 2>&1 || { say "CAPCERT FAILED q=$q: $(grep FAIL $LOG/pipe_${m}_${n}_capcert_q$q.log | head -1 | cut -c1-100)"; ok=0; }
  python h2_cylcert2.py $m $n $q 1000000000 ${H2_JOBS:-8} > $LOG/pipe_${m}_${n}_cylcert_q$q.log 2>&1 || { say "CYLCERT FAILED q=$q: $(grep -c NOT $LOG/pipe_${m}_${n}_cylcert_q$q.log)"; ok=0; }
  say "q=$q certificates (all-order): audit $(grep -c CERTIFIED $LOG/pipe_${m}_${n}_audit_q$q.log) capcert $(grep -c 'ALL CAPPED' $LOG/pipe_${m}_${n}_capcert_q$q.log) cylcert $(grep -c 'ALL ACCEPTED' $LOG/pipe_${m}_${n}_cylcert_q$q.log)"
done
python h2_qc_run.py $m $n $p 20 > $LOG/pipe_${m}_${n}_qc_p$p.log 2>&1 || { say "QC FAILED: $(tail -1 $LOG/pipe_${m}_${n}_qc_p$p.log | cut -c1-120)"; ok=0; }
say "QC: $(grep -E 'recognised|KNOWN' $LOG/pipe_${m}_${n}_qc_p$p.log | tr '\n' ' ' | cut -c1-160)"
cp $KROUTE_OUT/qc_dump_${m}_${n}_p${p}_ours.json $KROUTE_OUT/qc_dump_${m}_${n}_p${p}_ours_prec20.json 2>/dev/null
python3 h2_complete.py $m $n $p > $LOG/pipe_${m}_${n}_complete_p$p.log 2>&1 || { say "COMPLETE FAILED"; ok=0; }
say "completeness: $(grep TOTAL $LOG/pipe_${m}_${n}_complete_p$p.log)"
python h2_cosets.py $m $n $p 8 > $LOG/pipe_${m}_${n}_cosets_p$p.log 2>&1 || { say "COSETS FAILED: $(tail -1 $LOG/pipe_${m}_${n}_cosets_p$p.log | cut -c1-120)"; ok=0; }
python h2_sieve.py $m $n $p ${H2_LMAX:-6000} > $LOG/pipe_${m}_${n}_sieve_p$p.log 2>&1 || { say "SIEVE FAILED"; ok=0; }
say "sieve: $(grep 'SIEVE DONE' $LOG/pipe_${m}_${n}_sieve_p$p.log)"
python h2_rankcert.py $m $n > $LOG/pipe_${m}_${n}_rankcert.log 2>&1 || { say "RANK CERTIFICATE FAILED"; ok=0; }
python h2_cover.py $m $n $p > $LOG/pipe_${m}_${n}_cover.log 2>&1 || { say "COVERAGE FAILED"; ok=0; }
python3 h2_artifact.py $m $n $p > $LOG/pipe_${m}_${n}_artifact.log 2>&1; say "artifact: $(grep VERDICT $LOG/pipe_${m}_${n}_artifact.log)"
say "PIPELINE ($m,$n) p=$p: $([ $ok = 1 ] && echo ALL STEPS OK || echo SOME STEP FAILED)"
