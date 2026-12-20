#!/usr/bin/env python3
"""The GPU sieve is only useful if it rejects exactly what the CPU sieve rejects. A faster sieve that quietly drops a
parameter could drop the one that matters, so this compares the two survivor sets element for element over the same
range of q, with the same moduli."""
import json,math,os,subprocess,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','oe'))
sys.path.insert(0,'/home/researcher/cuboid_sieve/20260918/lab')
import sieve_core_dgh as S

GPU=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dgh_sieve')
MODS=[11,17,19,23,29,31,37,41,43,47,53,59,61,63,64,65,67,71,73,79,83,89,97,101,103,107]

def gpu_survivors(qfrom,qto,secs=120):
    env=dict(os.environ);env['CUDA_DEVICE_ORDER']='PCI_BUS_ID';env['CUDA_VISIBLE_DEVICES']='3'
    r=subprocess.run([GPU,str(qfrom),str(qto),str(secs),','.join(map(str,MODS))],capture_output=True,text=True,timeout=secs+120,env=env)
    out=set();done=None
    for line in r.stdout.splitlines():
        if line.startswith('S '):
            _,p,q=line.split();out.add((int(p),int(q)))
        elif line.startswith('DONE'):done=line
    return out,done,r.stderr[-300:]

def cpu_survivors(qfrom,qto):
    """the same masks the CPU sweep uses, enumerated rather than counted"""
    sv=S.Sieve(MODS);out=set()
    q=qfrom|1
    while q<qto:
        p0=q+2;p1=int(S.PMAX*q)+1;n=p1-p0
        if n>0:
            mask=sv.row_mask(q,p0,n)
            while mask:
                b=mask&-mask;i=b.bit_length()-1;mask^=b
                p=p0+i
                if p%2==1 and math.gcd(p,q)==1:out.add((p,q))
        q+=2
    return out

if __name__=='__main__':
    qfrom=int(sys.argv[1]) if len(sys.argv)>1 else 2001
    qto=int(sys.argv[2]) if len(sys.argv)>2 else 6000
    g,done,err=gpu_survivors(qfrom,qto)
    c=cpu_survivors(qfrom,qto)
    # the GPU processes whole blocks, so restrict both to the compared window
    g={(p,q) for p,q in g if qfrom<=q<qto}
    print('q range [%d, %d) with moduli %s'%(qfrom,qto,MODS))
    print('  GPU survivors: %d'%len(g))
    print('  CPU survivors: %d'%len(c))
    only_g=g-c;only_c=c-g
    print('  only on GPU: %d    only on CPU: %d'%(len(only_g),len(only_c)))
    if only_g:print('    GPU-only examples:',sorted(only_g)[:5])
    if only_c:print('    CPU-only examples (THESE WOULD BE LOST):',sorted(only_c)[:5])
    print('  IDENTICAL' if not only_g and not only_c else '  MISMATCH')
    print('  gpu line:',done)
    sys.exit(0 if (not only_g and not only_c) else 1)
