#!/usr/bin/env python3
"""Standalone exact verification from three original integer edge lengths.

Reads {"edges":[x,y,z]} from stdin. Imports no search kernel or controller.
Exit 0 only for a primitive-normalized positive perfect cuboid; exit 2
means rejection/invalid input. All reported integer values are exact strings.
"""

import hashlib
import json
from math import gcd,isqrt
from pathlib import Path
import sys

sys.set_int_max_str_digits(0)


def integer(value):
    if type(value) is int:return value
    if isinstance(value,str) and value and (value.isdecimal() or value[0]=='-' and value[1:].isdecimal()):
        return int(value)
    raise ValueError('Coordinates must be integers or decimal integer strings')


def verify(payload):
    try:
        values=payload.get('edges') if isinstance(payload,dict) else None
        if not isinstance(values,(tuple,list)) or len(values)!=3:raise ValueError('Exactly three original edges are required')
        edges=list(map(integer,values))
        if min(edges)<=0:raise ValueError('All original edges must be strictly positive')
        divisor=gcd(*edges);primitive=[v//divisor for v in edges]
        x,y,z=primitive
        squares=[x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z]
        roots=list(map(isqrt,squares))
        checks=[r*r==n for r,n in zip(roots,squares)]
        verified=all(checks) and gcd(*primitive)==1
        return {'verified':verified,'status':'VERIFIED_PERFECT_CUBOID' if verified else 'NOT_PERFECT_CUBOID',
                'original_edges':list(map(str,edges)),'primitive_edges':list(map(str,primitive)),
                'removed_gcd':str(divisor),'squared_lengths':list(map(str,squares)),
                'integer_floor_roots':list(map(str,roots)),
                'square_checks':checks,'positive':True,'primitive':gcd(*primitive)==1}
    except (ValueError,TypeError,OverflowError) as exc:
        return {'verified':False,'status':'INVALID_CANDIDATE_INPUT','error':str(exc)}


def main():
    raw=sys.stdin.buffer.read((1<<20)+1)
    if len(raw)>1<<20:result={'verified':False,'status':'INPUT_TOO_LARGE'}
    else:
        try:result=verify(json.loads(raw))
        except (ValueError,UnicodeError) as exc:result={'verified':False,'status':'INVALID_JSON','error':str(exc)}
    result['verifier_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if result['verified'] else 2


if __name__=='__main__':raise SystemExit(main())
