#!/usr/bin/env python3
"""Sequential certified campaign stages, with one combined dashboard snapshot."""
import argparse,json,os,signal,subprocess,sys,time
from pathlib import Path
from queue_runner import atomic_json,stamp,sha,cpus
from certified_edge_counts import plan_edge_bounds

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',type=Path,required=True);ap.add_argument('--cpus',type=cpus,required=True)
    args=ap.parse_args();base=args.base;work=base/'work';work.mkdir(exist_ok=True)
    definitions=[('31',base/'plans/Z840_31_PLAN.json'),('43',base/'plans/Z840_43_PLAN.json')]
    plans=[json.loads(p.read_text()) for _,p in definitions]
    plan_totals={name:p['job_count'] for (name,_),p in zip(definitions,plans)}
    numbers=[plan_edge_bounds(p) for p in plans]
    number_total_lower=sum(n['distinct_odd_edges_lower'] for n in numbers)
    number_total_upper=sum(n['distinct_odd_edges_upper'] for n in numbers)
    total=sum(p['job_count'] for p in plans);total_work=sum(p['aggregate_A_pair_slots'] for p in plans)
    meta_path=work/'fleet_meta.json';start=time.monotonic()
    if meta_path.exists():meta=json.loads(meta_path.read_text())
    else:
        meta=dict(started_at=stamp(),started_epoch_ns=str(time.time_ns()),plans=[sha(p) for _,p in definitions]);atomic_json(meta_path,meta)
    if meta['plans']!=[sha(p) for _,p in definitions]:raise RuntimeError('fleet plan hashes changed')
    stop=[False];child=[None]
    def halt(signum,frame):
        stop[0]=True
        if child[0] is not None and child[0].poll() is None:child[0].send_signal(signal.SIGTERM)
    signal.signal(signal.SIGTERM,halt);signal.signal(signal.SIGINT,halt)
    def publish(current,phase,terminal=None):
        done=done_work=failures=0;lower=upper=0;number_ready=True;stages=[]
        for name,plan_path in definitions:
            path=work/name/'status.json'
            try:value=json.loads(path.read_text())
            except (FileNotFoundError,json.JSONDecodeError):value={}
            family=value.get('families',{});done+=family.get('completed',0);failures+=family.get('failed',0)
            done_work+=int(value.get('work',{}).get('completed',0))
            n=value.get('numbers',{})
            if n.get('completed_lower_bound') is None:
                if family.get('completed',0):number_ready=False
            else:lower+=int(n['completed_lower_bound']);upper+=int(n['completed_upper_bound'])
            stages.append(dict(name=name,status=value.get('status','QUEUED'),completed=family.get('completed',0),
                               total=plan_totals[name]))
        elapsed_ns=max(0,time.time_ns()-int(meta['started_epoch_ns']))
        elapsed_ms=max(1,(elapsed_ns+999999)//1000000);elapsed=elapsed_ms/1000
        rate=done_work/elapsed if elapsed>1 and done_work else None
        result=dict(current)
        result.update(schema_version=1,job_id='z840-balanced-31-and-43-newspace',status=terminal or current.get('status','VALIDATING'),
                      started_at=meta['started_at'],updated_at=stamp(),phase=phase,stages=stages,
                      host='Z840 · dual Xeon E5-2699 v4',worker_capacity=len(args.cpus),
                      manifest=dict(path=str(base/'plans'),sha256=' / '.join(meta['plans'])),
                      eta_seconds=(total_work-done_work)/rate if rate else None,
                      eta_basis='Combined committed endpoint-pair work on this host; queued stages included; estimate not a deadline')
        family=dict(current.get('families',{}));family.update(total=total,completed=done,failed=failures,
                       queued=total-done-failures-family.get('running',0),skipped_known=2330,
                       skipped_campaign_floor=plans[0].get('skipped_campaign_floor',0))
        result['families']=family
        result['work']=dict(current.get('work',{}),completed=str(done_work),total_estimate=str(total_work),unit='endpoint_pair_slots')
        result['coverage']=dict(type='structural_families',odd_edge_floor=str(plans[0]['odd_edge_floor']),
                               largest_family_endpoint=str(max(p['largest_declared_odd_edge_endpoint'] for p in plans)),
                               description='31-smooth then new 43-smooth cofactors; exponents 0..2, tau(m²)<=2187, outside prime p>=m/2, x=mp above prior frontier',
                               omitted=['other factor patterns','p<m/2','powerful odd edges','all gaps between represented odd-edge values'],contiguous_frontier=None)
        if number_ready:
            result['numbers']=dict(completed_lower_bound=str(lower),completed_upper_bound=str(upper),exact=False,
                        total_lower_bound=str(number_total_lower),total_upper_bound=str(number_total_upper),
                        count_type='rigorous_prime_count_bounds',per_second_lower_bound=str(lower*1000//elapsed_ms),
                        elapsed_seconds_for_rate=str(elapsed_ms//1000)+'.'+str(elapsed_ms%1000).zfill(3),
                        definition='Distinct odd edges x=mp ruled out by committed family certificates; coordinate gaps and pending work are not counted')
        if terminal:result.update(heartbeat_at=stamp(),workers=[],eta_seconds=0 if terminal=='COMPLETED' else None)
        atomic_json(work/'status.json',result)
    last={}
    for (name,plan_path),plan in zip(definitions,plans):
        if stop[0]:break
        stage=work/name;stage.mkdir(exist_ok=True)
        command=[sys.executable,str(base/'source/queue_runner.py'),'--manifest',str(plan_path),
                 '--native',str(base/'bin/balanced_native_t1'),'--work',str(stage),'--cpus',','.join(map(str,args.cpus))]
        with (work/f'queue-{name}.log').open('a') as log:
            child[0]=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
            while child[0].poll() is None:
                try:last=json.loads((stage/'status.json').read_text())
                except (FileNotFoundError,json.JSONDecodeError):last=dict(status='VALIDATING',heartbeat_at=stamp())
                publish(last,name);time.sleep(2)
        # Read the terminal receipt even when the process exits between polls.
        try:last=json.loads((stage/'status.json').read_text())
        except (FileNotFoundError,json.JSONDecodeError):pass
        if child[0].returncode==42 or last.get('status')=='CANDIDATE':
            publish(last,name,'CANDIDATE');raise SystemExit(42)
        if child[0].returncode or stop[0]:
            publish(last,name,'PAUSED' if stop[0] else 'FAILED');raise SystemExit(0 if stop[0] else 2)
        summary=json.loads((stage/'SUMMARY.json').read_text())
        if summary['status']!='COMPLETED':
            publish(last,name,'FAILED');raise SystemExit(2)
        # The next stage is never started on a partial or failed previous stage.
        last=json.loads((stage/'status.json').read_text());publish(last,name)
    publish(last,'all','PAUSED' if stop[0] else 'COMPLETED')

if __name__=='__main__':main()
