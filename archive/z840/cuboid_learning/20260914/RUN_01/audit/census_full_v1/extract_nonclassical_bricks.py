#!/usr/bin/env python3
"""Read-only: collect every distinct nonclassical EEE brick from COMPLETE data blocks."""
import argparse,gzip,json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

def scan(path):
    out={};cofactor=None
    with gzip.open(path,'rb') as s:
        cofactor=json.loads(next(s))['cofactor_id']
        for line in s:
            if b'"nonclassical":true' not in line:continue
            row=json.loads(line)
            for root in row['oracle']['roots']:
                if root.get('nonclassical') is not True:continue
                bid=root['canonical_brick_id']
                e=out.setdefault(bid,{'edges':root['edges'],'face_roots':root['face_roots'],'body_N':root['body_N'],
                                      'roots':0,'records':set(),'families':set()})
                e['roots']+=1;e['records'].add(row['record_id']);e['families'].add(row['normalized_rotation_family_id'])
    return cofactor,out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--run-dir',type=Path,required=True)
    ap.add_argument('--workers',type=int,default=4);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    assert not a.output.exists()
    paths=sorted(a.run_dir.glob('tasks/*/attempt-*/dataset/records.jsonl.gz'))
    bricks={}
    with ProcessPoolExecutor(a.workers) as pool:
        for cof,out in pool.map(scan,paths,chunksize=4):
            for bid,e in out.items():
                g=bricks.setdefault(bid,{'edges':e['edges'],'face_roots':e['face_roots'],'body_N':e['body_N'],
                                         'roots':0,'records':0,'families':set(),'cofactors':set()})
                assert g['edges']==e['edges']
                g['roots']+=e['roots'];g['records']+=len(e['records']);g['families']|=e['families'];g['cofactors'].add(cof)
    res={'blocks_scanned':len(paths),'distinct_nonclassical_bricks':len(bricks),
         'bricks':{bid:{**{k:v for k,v in g.items() if k not in('families','cofactors')},
                        'families':sorted(g['families']),'cofactor_count':len(g['cofactors'])} for bid,g in bricks.items()}}
    with a.output.open('x') as f:json.dump(res,f,indent=1)
    print(json.dumps({k:v for k,v in res.items() if k!='bricks'}))
if __name__=='__main__':main()
