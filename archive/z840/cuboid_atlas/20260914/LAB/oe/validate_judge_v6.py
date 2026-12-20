#!/usr/bin/env python3
"""Acceptance test for judge v6: does the yield model rank known programs the way the live hunt did?
Prints the model-only prediction for the frozen control (seed 'smooth'), the hand-written seeds, the deployed champion,
the current best and any gate-passed champion still present in a checkpoint, next to their observed hunt rates."""
import glob,json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cuboid_oe_core as core
from evolve_proposer import SEEDS
R=os.environ['CUBOID_OE_RUN'];RUN=Path(R)
progs=[('seed: '+s.splitlines()[1].strip('# ')[:40],core.wrap(s)) for s in SEEDS]
try:progs.append(('deployed champion',json.load(open(Path(R).parent/'evolve_proposer'/'CHAMPION.json'))['code']))
except Exception as e:print('no deployed champion',e)
gates=[json.loads(l) for l in open(RUN/'gate.jsonl')] if (RUN/'gate.jsonl').exists() else []
cks=sorted(glob.glob(str(RUN/'openevolve/checkpoints/checkpoint_*')))
for g in gates:
    if not g.get('passed'):continue
    for ck in cks:
        p=Path(ck)/'programs'/(g['program_id']+'.json')
        if p.exists():progs.append(('gate-passed %.2f (judge %s)'%(g['challenger_small_scale'],g.get('judge',5)),json.load(open(p))['code']));break
try:
    import urllib.request
    d=json.loads(urllib.request.urlopen('http://127.0.0.1:8804/api/state',timeout=60).read())
    progs.append(('current best %.2f (%s)'%(d['best']['score'],d['best']['model']),json.loads(urllib.request.urlopen('http://127.0.0.1:8804/api/program?id='+d['best']['id'],timeout=60).read())['code']))
except Exception as e:print('dashboard unavailable',e)
seen=set()
print('%-44s %10s %12s %8s %8s'%('program','pred/core-h','pairs/s','valid','skipped'))
for name,code in progs:
    sha=core.code_sha(code)
    if sha in seen:continue
    seen.add(sha)
    try:
        r=core.predicted_yield(code,n=2000)
        print('%-44s %10.3f %12.2e %7.0f%% %7.1f%%'%(name,r['expected_compatible_per_core_hour'],r['expected_pairs_per_second'],100*r['valid_fraction'],100*r['skipped_fraction']))
    except Exception as e:print('%-44s error %s'%(name,str(e)[:80]))
print('observed in the live frontier hunt (rule-compatible new objects per core-hour): control smooth 0.36; 4.94 champion era evolved 0.43; 5.30-5.99 champions 0.04-0.14')
