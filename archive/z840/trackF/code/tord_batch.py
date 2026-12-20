import sys, subprocess, os, re
from multiprocessing import Pool
TPL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"tord_probe.gp")).read()
def one(line):
    parts=line.split()
    if len(parts)<2: return None
    m,n = int(parts[0]),int(parts[1])
    body = TPL.replace("__M__",str(m)).replace("__N__",str(n))
    try:
        p = subprocess.run(["gp","-q"], input=body.encode(), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
        t = p.stdout.decode(errors="replace")
        mm = re.search(r"TORD (\S+)", t)
        if mm: return (m,n,mm.group(1))
        return (m,n,"GPFAIL")
    except Exception as e:
        return (m,n,"ERR")
def main():
    fibs=[l for l in open(sys.argv[1]).read().splitlines() if l.strip()]
    W=int(sys.argv[2]) if len(sys.argv)>2 else 32
    out=sys.argv[3]
    with Pool(W) as pool:
        res=[r for r in pool.map(one,fibs) if r]
    with open(out,"w") as f:
        for m,n,t in res: f.write(f"{m} {n} {t}\n")
    print("done",len(res))
main()
