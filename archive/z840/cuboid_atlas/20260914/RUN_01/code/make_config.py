#!/usr/bin/env python3
"""Write CONFIG.json for an atlas run (tasks, sampling rates, binary pin)."""
import argparse,hashlib,json
from pathlib import Path
from atlas_controller import make_tasks

ap=argparse.ArgumentParser()
ap.add_argument('--binary',required=True);ap.add_argument('--out',required=True)
ap.add_argument('--xhi',type=int,default=1<<32);ap.add_argument('--task-core-seconds',type=float,default=600)
ap.add_argument('--sample-shift',type=int,default=24);ap.add_argument('--hard-shift',type=int,default=16)
ap.add_argument('--x-shift',type=int,default=8);ap.add_argument('--seed',type=int,default=20260914)
a=ap.parse_args()
assert a.xhi<=1<<32
tasks=make_tasks(a.xhi,a.task_core_seconds,a.seed)
cfg={'run_id':'constraint-atlas-20260914-v1','xhi':a.xhi,'tasks':tasks,
     'binary_sha256':hashlib.sha256(Path(a.binary).read_bytes()).hexdigest(),
     'source_sha256':hashlib.sha256((Path(a.binary).parent/'atlas.c').read_bytes()).hexdigest(),
     'sample_shift':a.sample_shift,'hard_shift':a.hard_shift,'x_shift':a.x_shift,
     'scope':('Exhaustive exact enumeration over every integer edge x < xhi of all partner pairs (y<z) '
              'with x^2+y^2 and x^2+z^2 square; every primitive Euler brick (B), face cuboid (F, apex x), '
              'edge cuboid (E) and imaginary edge cuboid (I) through x is emitted; perfect cuboids alert. '
              'Training data for search-guidance models; not new perfect-cuboid coverage (x < 2^32 lies '
              'far inside published bounds).')}
Path(a.out).write_text(json.dumps(cfg,indent=1)+'\n')
print(json.dumps({'tasks':len(tasks),'binary_sha256':cfg['binary_sha256'],'first':tasks[:2],'last':tasks[-1]}))
