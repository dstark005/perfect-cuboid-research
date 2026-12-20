"""Reuse the audited alert/GMP route with an explicit wider length envelope."""
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REFERENCE = ROOT/'campaigns/20260909T012433Z/near_miss_telemetry_20260909'
REFERENCE_SHA = '77d99a5c0a715f31971ef8b5ebc8b2b8491af3437455bcd8882ee3c0ae56e5e2'
HELPER_SHA = 'fa73df0946e24c9112d139f26eca59093d5c7c78de600144e258f11cc34d9202'

def candidate_roots(edges):
    if not isinstance(edges,list) or len(edges)!=3:return None
    if any(not isinstance(v,str) or not v.isascii() or not v.isdecimal() or not 1<=len(v)<=512 for v in edges):return None
    x,y,z=map(int,edges)
    if min(x,y,z)<=0 or len({x,y,z})!=3:return None
    norms=(x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z)
    roots=[math.isqrt(n) for n in norms]
    return list(map(str,roots)) if all(r*r==n for r,n in zip(roots,norms)) else None

def create(work):
    path=REFERENCE/'code/near_miss_collect.py'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=REFERENCE_SHA:raise ValueError('Candidate bridge reference changed')
    helper=REFERENCE/'code/near_miss_worker.py'
    if hashlib.sha256(helper.read_bytes()).hexdigest()!=HELPER_SHA:raise ValueError('Candidate bridge helper changed')
    existing=sys.modules.get('near_miss_worker')
    if existing is not None and Path(existing.__file__).resolve()!=helper.resolve():
        raise ValueError('A different candidate bridge helper is already imported')
    sys.path.insert(0,str(path.parent))
    spec=importlib.util.spec_from_file_location('sextillion_alert_reference',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    # This private module instance changes only the old 100-digit parser envelope.
    # Candidate persistence, coordinator acknowledgment, GMP verification and alerts
    # remain the original independently reviewed code. No old file is edited.
    module.candidate_roots=candidate_roots
    cfg=json.loads((REFERENCE/'config/collector.json').read_text())
    cfg.update(work_dir=str(Path(work)/'candidate_bridge'),hosts=[])
    return module.Collector(cfg)
