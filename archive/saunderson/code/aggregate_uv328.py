"""Aggregate the 328 E_uV run into outcome categories and a clean report."""
import os, json
OUTD="data/scan_independent"
rows=[]
for f in sorted(os.listdir(OUTD)):
    if f.startswith("uv328_worker_") and f.endswith(".tsv"):
        for line in open(os.path.join(OUTD,f)):
            p=line.rstrip("\n").split("\t")
            if len(p)>=8:
                rows.append(dict(m=int(p[0]),n=int(p[1]),nz=int(p[2]),sem=int(p[3]),
                                 h=int(p[4]),na=int(p[5]),comp=int(p[6]),elim=int(p[7])))
print(f"total rows: {len(rows)} / 328")
elim=[r for r in rows if r['elim']==1]
rank0_lift_gt8=[r for r in rows if r['nz']==1 and r['h']!=8]
rank0_incomplete=[r for r in rows if r['nz']==1 and r['comp']==0]
L0=[r for r in rows if r['nz']==0]
fail=[r for r in rows if r['nz']==-1]
print(f"\nELIMINATED (L!=0 & lift=8 & complete): {len(elim)}")
print(f"  {sorted((r['m'],r['n']) for r in elim)}")
print(f"\nrank 0 but lift-count != 8 (H has extra rational point): {len(rank0_lift_gt8)}")
print(f"  {sorted((r['m'],r['n']) for r in rank0_lift_gt8)}")
print(f"\nrank 0 but INCOMPLETE enumeration (h is lower bound only): {len(rank0_incomplete)}")
print(f"  {sorted((r['m'],r['n']) for r in rank0_incomplete)}")
print(f"\nL-ratio == 0 (rank >= 2, dead): {len(L0)}")
print(f"\nL-ratio FAILED (stack overflow/timeout, need bigger pass): {len(fail)}")
print(f"  {sorted((r['m'],r['n']) for r in fail)}")
# save eliminated list
json.dump([{'m':r['m'],'n':r['n']} for r in elim], open('data/uv328_eliminated.json','w'), indent=0)
json.dump([{'m':r['m'],'n':r['n']} for r in fail], open('data/uv328_failed.json','w'), indent=0)
print("\nsaved data/uv328_eliminated.json, data/uv328_failed.json")
