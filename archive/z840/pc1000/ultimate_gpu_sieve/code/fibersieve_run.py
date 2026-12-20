#!/usr/bin/env python3
"""fibersieve_run.py -- production driver for the master-tuple (fiber) GPU search.

Runs fibersieve over a box of (a,b) in resumable chunks.  EVERY survivor is verified exactly in
Python arbitrary precision: P*(a,b) and Q*(a,b) must both be perfect squares.  If they are, the
tuple is expanded to (X,Y,Z) via C1 and handed to the SAME dual-verification and FOUND_CUBOID
machinery as the odd-edge search (Python isqrt + the independent C++ __int128 verifier).

usage: fibersieve_run.py fibers.txt A0 A1 --gpu G [--step N] [--np N] [--tag T] [--repo P]
  searches b in [1,a], b < a <= A for every a-block; the box grows from A0 to A1.
"""
import sys, os, json, subprocess, math, time, hashlib, tempfile, socket
sys.set_int_max_str_digits(0)
HERE=os.path.dirname(os.path.abspath(__file__))
a=sys.argv[1:]
def opt(n,d=None): return a[a.index(n)+1] if n in a else d
FIB=a[0]; A0=int(float(a[1])); A1=int(float(a[2]))
gpu=int(opt("--gpu","0")); STEP=int(float(opt("--step","2e5"))); NPR=int(opt("--np","32"))
tag=opt("--tag","fib"); REPO=opt("--repo",os.path.dirname(os.path.dirname(HERE)))
EXE=os.path.join(HERE,"fibersieve"); VER=os.path.join(HERE,"verify_cuboid")
ROOT=os.path.join(REPO,"ultimate_gpu_sieve")
for d in ("checkpoints","data","logs"): os.makedirs(os.path.join(ROOT,d),exist_ok=True)
CKPT=os.path.join(ROOT,"checkpoints",f"{tag}.json"); LED=os.path.join(ROOT,"data",f"coverage_{tag}.jsonl")
SURV=os.path.join(ROOT,"data","fiber_survivors.jsonl")
FOUND=os.path.join(REPO,"FOUND_CUBOID"); FJSON=os.path.join(REPO,"FOUND_CUBOID.json")
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
CFG=dict(exe_sha=sha(EXE),src_sha=sha(os.path.join(HERE,"fibersieve.cu")),ver_sha=sha(VER),
         fibers=sha(FIB),np=NPR)
CFGH=hashlib.sha256(json.dumps(CFG,sort_keys=True).encode()).hexdigest()[:16]
def issq(v):
    if v<0: return False
    r=math.isqrt(v); return r*r==v
def Pstar(a_,b_,U,V): return V*V*b_**4+(4*U*U-2*V*V)*a_*a_*b_*b_+V*V*a_**4
def Qstar(a_,b_,U,V,W): return W*W*b_**4+2*(U*U-V*V)*a_*a_*b_*b_+W*W*a_**4
def expand(a_,b_,m,n):
    U1,V1=a_*a_-b_*b_,2*a_*b_; U,V=m*m-n*n,2*m*n
    g=math.gcd(U1,U)
    return U1*U//g, V1*U//g, U1*V//g
def verify_cpp(x,y,z):
    r=subprocess.run([VER,str(x),str(y),str(z)],capture_output=True,text=True)
    return (r.returncode==0 and r.stdout.startswith("VERIFIED ")), r.stdout.strip()
def announce(x,y,z,pyd,cppout,ctx):
    alt = FOUND if not os.path.exists(FOUND) else FOUND+time.strftime(".%Y%m%dT%H%M%SZ",time.gmtime())
    rec=dict(a=x,b=y,c=z,d1=pyd[0],d2=pyd[1],d3=pyd[2],D=pyd[3],python_verified=True,
             cpp_verifier_output=cppout,config=CFG,config_hash=CFGH,host=socket.gethostname(),
             gpu=gpu,tag=tag,timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),context=ctx)
    open(alt,"w").write(f"VERIFIED PERFECT CUBOID\nx={x}\ny={y}\nz={z}\n"
                        f"d_xy={pyd[0]}\nd_xz={pyd[1]}\nd_yz={pyd[2]}\nD={pyd[3]}\n")
    json.dump(rec,open(FJSON if alt==FOUND else alt+".json","w"),indent=1)
    bar="!"*56
    for _ in range(5):
        print("\a"+bar); print("!!!!!!!!!!!! VERIFIED PERFECT CUBOID FOUND !!!!!!!!!!!!"); print(bar,flush=True)
    print(json.dumps(rec,indent=1),flush=True)
def save(d):
    fd,tmp=tempfile.mkstemp(dir=os.path.dirname(CKPT))
    with os.fdopen(fd,"w") as f: json.dump(d,f,indent=1); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,CKPT)
ck=None
if os.path.exists(CKPT):
    ck=json.load(open(CKPT))
    if ck.get("config_hash")!=CFGH:
        sys.exit(f"REFUSING TO RESUME: {CKPT} written under {ck.get('config_hash')}, this build is {CFGH}")
A=ck["next"] if ck and ck["A0"]==A0 and ck["A1"]==A1 else A0
totals=ck.get("totals",dict(pairs=0.0,surv=0,secs=0.0)) if ck else dict(pairs=0.0,surv=0,secs=0.0)
fibs=[tuple(map(int,l.split())) for l in open(FIB) if l.strip()]
print(f"# fibersieve_run tag={tag} cfg={CFGH} host={socket.gethostname()} gpu={gpu} "
      f"fibers={len(fibs)} box A:[{A0},{A1}] resume={A} step={STEP} np={NPR}",flush=True)
TARGET=float(opt("--target","8e13"))   # pairs per shell -> ~13 min on an RTX 3050
while A < A1:
    # work of a shell [A,An] is about nf*(An^2-A^2)/4 ; solve for An at the target
    step_a = max(20000, int(4*TARGET/(len(fibs)*2.0*max(A,1))))
    An=min(A1,A+min(STEP,step_a)); t0=time.time()
    # search the L-shaped shell: all (a,b) with b<a<=An that were not covered by b<a<=A
    r=subprocess.run([EXE,FIB,str(An),str(An),str(gpu),"--np",str(NPR),"--amin",str(A+1)],
                     capture_output=True,text=True)
    ok=(r.returncode==0) and ("searched" in r.stderr) and ("overflow" not in r.stderr.lower())
    nsurv=0; cub=[]
    for line in r.stdout.splitlines():
        f=line.split()
        if not f or f[0]!="S": continue
        m,n,aa,bb=int(f[1]),int(f[2]),int(f[3]),int(f[4]); nsurv+=1
        if math.gcd(aa,bb)!=1 or (aa-bb)%2==0: continue
        U,V,W=m*m-n*n,2*m*n,m*m+n*n
        p_ok=issq(Pstar(aa,bb,U,V)); q_ok=issq(Qstar(aa,bb,U,V,W))
        open(SURV,"a").write(json.dumps(dict(m=m,n=n,a=aa,b=bb,P_square=p_ok,Q_square=q_ok,tag=tag,
             time=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())))+"\n")
        if p_ok and q_ok:
            X,Y,Z=expand(aa,bb,m,n)
            s=[X*X+Y*Y,X*X+Z*Z,Y*Y+Z*Z,X*X+Y*Y+Z*Z]
            if all(issq(v) for v in s) and len({X,Y,Z})==3 and min(X,Y,Z)>0:
                cub.append((X,Y,Z,[math.isqrt(v) for v in s],f"fiber({m},{n}) a={aa} b={bb}"))
    for (X,Y,Z,pyd,ctx) in cub:
        good,out=verify_cpp(X,Y,Z)
        if good:
            announce(X,Y,Z,pyd,out,ctx)
            save(dict(A0=A0,A1=A1,next=A,config_hash=CFGH,config=CFG,totals=totals,halted_on_candidate=True))
            sys.exit(0)
        else:
            print(f"!! VERIFIER DISAGREEMENT on ({X},{Y},{Z}): {out}",flush=True)
    dt=time.time()-t0
    pr=0.0
    for w in r.stderr.split():
        if w.startswith("~"): 
            try: pr=float(w[1:])
            except: pass
    row=dict(A_from=A+1,A_to=An,status="complete" if ok else "INCOMPLETE",survivors=nsurv,
             cuboids=len(cub),secs=round(dt,2),pairs=pr,host=socket.gethostname(),gpu=gpu,tag=tag,
             cfg=CFGH,stats=r.stderr.strip()[-200:],time=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()))
    open(LED,"a").write(json.dumps(row)+"\n")
    print(json.dumps({k:v for k,v in row.items() if k!="stats"}),flush=True)
    if not ok: print("# INCOMPLETE -- not advancing",flush=True); sys.exit(3)
    totals["pairs"]+=pr; totals["surv"]+=nsurv; totals["secs"]+=dt
    A=An; save(dict(A0=A0,A1=A1,next=A,config_hash=CFGH,config=CFG,totals=totals,
                    updated=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())))
print(f"# BOX COMPLETE A<={A1}  totals={json.dumps(totals)}",flush=True)
