"""Standard-library exact direct-Euler path for a small certified box."""
from fractions import Fraction as F
from hashlib import sha256
from math import gcd,isqrt
from pathlib import Path
from time import perf_counter
import json,os,sys
from paired_models import axis_model,point_bits,Incomplete

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
DEFAULT={'fiber':[22,1],'face':[483,44,485],
         'generators':[['-10164','4319700'],['1636404/25','4537748292/125']],
         'scope':'supplied rank-two subgroup; full Mordell-Weil saturation is not certified'}

def load_input(path,mode):
    if path is None:doc=dict(DEFAULT)
    else:
        path=Path(path)
        if path.stat().st_size>65536:raise ValueError('configuration size cap')
        doc=json.loads(path.read_text())
    fiber=doc.get('fiber');face=doc.get('face');points=doc.get('generators')
    if not isinstance(fiber,list) or len(fiber)!=2 or any(type(x)is not int for x in fiber):raise ValueError('exact integer fiber required')
    curve=axis_model(*fiber,'P')
    if face!=[curve.U,curve.V,curve.W]:raise ValueError('face does not match fiber')
    if not isinstance(points,list) or len(points)!=2 or any(not isinstance(p,list) or len(p)!=2 for p in points):raise ValueError('exactly two supplied generators required')
    original=[];seeds=[]
    for values in points:
        if any(not isinstance(s,str) or len(s)>2500 for s in values):raise ValueError('bounded rational strings required')
        P=tuple(map(F,values))
        if not P[1] or point_bits(P)>4096 or not curve.contains(P):raise ValueError('invalid or oversized generator')
        original.append(P)
        q=curve.add(P,P) if mode=='doubled' else P
        if q is not None and q[0]<0:q=curve.add(q,(F(-curve.U*curve.U),F(0)))
        if q is None or not q[1] or q[0]<=0:raise ValueError('supplied direction becomes boundary')
        seeds.append(q)
    raw=(ROOT/'data/trackB/live_fibers.txt').read_bytes()
    rows={tuple(map(int,line.split()[:2])) for line in raw.decode().splitlines() if line.strip() and not line.lstrip().startswith('#')}
    if tuple(fiber) not in rows:raise ValueError('fiber is absent from canonical live list')
    data={'face':tuple(face),'seeds':tuple(seeds),'torsion':(F(curve.U*curve.V),F(curve.U*curve.V*(curve.U+curve.V)))}
    return doc,original,sha256(raw).hexdigest(),data

def reconstruct_point(face,P,body_max=0):
    if P is None or not P[1]:return {'status':'BOUNDARY'}
    a,b,c=face;X,Y=P
    z=abs((X*X-a*a*b*b)/(2*Y))
    if not z:return {'status':'BOUNDARY'}
    u,v=z.numerator,z.denominator
    edges=(a*v,b*v,u)
    if gcd(gcd(*edges[:2]),edges[2])!=1:raise ArithmeticError('direct primitive content')
    aa,bb,zz=edges;norms=(aa*aa+bb*bb,aa*aa+zz*zz,bb*bb+zz*zz,aa*aa+bb*bb+zz*zz)
    roots=tuple(isqrt(n) for n in norms);flags=tuple(r*r==n for r,n in zip(roots,norms))
    if not all(flags[:3]):raise ArithmeticError('direct Euler map failed a face identity')
    physical={'primitive_body_squared':str(norms[3]),'within_requested_body_max':not body_max or norms[3]<=body_max*body_max}
    if not flags[3]:
        return {'status':'OUTSIDE_BODY_BOUND' if body_max and not physical['within_requested_body_max'] else 'EXACT_REJECTION',
                'point_bits':point_bits(P),**physical}
    values=(*edges,*roots)
    if min(values)<=0:raise ArithmeticError('positive seven lengths required')
    return {'status':'VERIFIED_PERFECT_CUBOID','integer_lengths':list(map(str,values)),
            'rational_point':list(map(str,P)),**physical}

def run_exact(args,config,data,live_hash,height_info,started,native,manifest,save,append):
    out=args.output_dir;bound=height_info['effective_bound']
    offsets=[('identity',None)]+([('order_four',data['torsion'])] if args.torsion=='both' else [])
    count=(2*bound+1)**2*len(offsets)
    result={'status':'RUNNING','engine':'exact','native_executed':False,'SymPy_imported':'sympy' in sys.modules,
            'requested_bound':args.bound,'effective_bound':bound,'body_max':str(args.body_max),
            'height_pruning':height_info,'coefficient_count':count,'processed':0,'exact_rejections':0,
            'outside_body_bound':0,'boundaries':0,'verified_cuboids':0,'pending_reconstruction':count,
            'campaign_interval_credit':False,'full_mordell_weil_basis_claimed':False}
    plan={'format':1,'scope':config,'options':{k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items() if not k.startswith('_')},
          'live_manifest_sha256':live_hash,'effective_positive_generators':[list(map(str,P)) for P in data['seeds']],
          'torsion_offsets':[name for name,_ in offsets],'height_pruning':height_info,
          'source_pins':manifest['direct_height_sources'],'native_binary_pin_retained':native['binary_sha256'],
          'modular_tables':'not needed: all four original integer-square conditions checked directly',
          'meaning':'same supplied direct-map subgroup/offset box and body predicate; no interval credit'}
    save(out/'plan.json',plan);save(out/'result.json',result)
    negative_log=None
    try:
        if args.reconstruct=='none':raise Incomplete('exact path requires exact reconstruction')
        if count>min(args.max_reconstructions,200000):raise Incomplete('exact coefficient/reconstruction count cap')
        negative_log=(out/'exact_checks.jsonl').open('x')
        curve=axis_model(*config['fiber'],'P')
        def budget():
            if perf_counter()-started>min(args.native_timeout,args.reconstruction_seconds):raise Incomplete('exact wall-time budget')
        walks=[]
        for G in data['seeds']:
            budget();walk=[];P=curve.multiply(-bound,G,args.max_reconstruction_bits)
            for n in range(-bound,bound+1):
                budget();walk.append(P)
                if n<bound:P=curve.add(P,G,args.max_reconstruction_bits)
            walks.append(walk)
        for i,P in enumerate(walks[0]):
            for j,Q in enumerate(walks[1]):
                budget();base=curve.add(P,Q,args.max_reconstruction_bits)
                for name,T in offsets:
                    budget();point=curve.add(base,T,args.max_reconstruction_bits)
                    record={'n':i-bound,'m':j-bound,'offset':name,**reconstruct_point(data['face'],point,args.body_max)}
                    result['processed']+=1;result['pending_reconstruction']=count-result['processed']
                    if record['status']=='VERIFIED_PERFECT_CUBOID':
                        result['verified_cuboids']=1;result['found_record']=record
                        try:print(json.dumps(record),file=sys.stderr,flush=True)
                        except OSError:pass
                        append(out/'VERIFIED_CANDIDATES.jsonl',record)
                        result['status']='VERIFIED_PERFECT_CUBOID_FOUND_SEARCH_STOPPED';save(out/'result.json',result)
                        try:print(json.dumps(record),flush=True)
                        except OSError:pass
                        return 42
                    if record['status']=='BOUNDARY':result['boundaries']+=1
                    elif record['status']=='OUTSIDE_BODY_BOUND':result['outside_body_bound']+=1
                    else:result['exact_rejections']+=1
                    # Negative/boundary auditing is buffered. The complete
                    # result is committed only after the final flush+fsync.
                    negative_log.write(json.dumps(record)+'\n')
        result['status']='COMPLETE_STATED_COEFFICIENT_SEARCH_WITH_BODY_BOUND' if args.body_max else 'COMPLETE_STATED_COEFFICIENT_SEARCH'
        return 0
    except Exception as exc:
        result['status']='INCOMPLETE';result['error']=type(exc).__name__+': '+str(exc)
        return 3
    finally:
        try:
            if negative_log is not None:
                negative_log.flush();os.fsync(negative_log.fileno());negative_log.close()
                fd=os.open(out,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
        except Exception as exc:
            result['status']='INCOMPLETE';result['error']='negative audit durability failure: '+str(exc)
            save(out/'result.json',result)
            raise
        result['total_seconds']=perf_counter()-started
        save(out/'result.json',result)
