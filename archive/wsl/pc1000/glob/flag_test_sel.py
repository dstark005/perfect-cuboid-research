#!/usr/bin/env python3
"""classify the FLAGged boundary shadows of the sweep: extras with w_M outside delta_M(E_23(Q)) (when Sha[2]=0) die globally;
extras with boundary w_M (h/[g]-direction) are undecided."""
import glob, re, subprocess, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
GP = "/home/researcher/miniforge3/envs/sage/bin/gp"
def _factors(n):
    n = abs(n); f = []; d = 2
    while d * d <= n:
        while n % d == 0: f.append(d); n //= d
        d += 1
    if n > 1: f.append(n)
    return f
helper = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'e23_flag_test.gp')).read()
def mimage(t):
    out = subprocess.run([GP, "-q"], input=helper + f"\nmimage({t});\n\\q\n", capture_output=True, text=True, timeout=20000).stdout
    m = re.search(r"t=(\S+) E23 rank (\d+)\.\.(\d+) s=(\d+) tors (\[[^\]]*\]) Sha2zero=(\d) delta_M image: (\[.*\])", out)
    if not m: return None
    img = {(int(c), int(w)) for c, w in re.findall(r"\[(-?\d+), (\d+)\]", m.group(7))}
    return dict(r1=int(m.group(2)), r2=int(m.group(3)), s=int(m.group(4)), sha2zero=m.group(6) == '1', img=img)
for f in (sys.argv[1:] if len(sys.argv)>1 else sorted(glob.glob('bnd_out/*.out'))):
    txt = open(f).read()
    if 'FLAG' not in txt: continue
    t = os.path.basename(f)[:-4].replace('_', '/')
    info = mimage(t)
    for m in re.finditer(r"BOUNDARY t=(\S+) shadow \((-?\d+), (-?\d+)\): (\d+) joint survivors \[([^\]]*)\] FLAG", txt):
        c1, c2 = int(m.group(2)), int(m.group(3))
        pairs = [(int(a), int(b)) for a, b in re.findall(r"\((\d+), (\d+)\)", m.group(5))]
        if info is None: print(f"{t} shadow {(c1,c2)}: E23 test failed"); continue
        allowed = {w for (c, w) in info['img'] if c == c2}
        mw_complete = info['r1'] == info['r2'] and (info['r1'] == 0 or info['s'] == 0)
        mult = [1]
        if not info['sha2zero']:
            from e23_sel2 import sel2
            from al_shadow import sqfree_class
            _, mult = sel2(t, verbose=False)
        def times(w, m):
            x = w * m; r = 1
            for q in set(_factors(x)):
                if _factors(x).count(q) % 2: r *= q
            return r
        allowed_full = {times(w, m) for w in allowed for m in mult}
        image_label = "MW" if mw_complete else "known MW (possibly incomplete)"
        print(f"{t} shadow {(c1,c2)}: E23 rank {info['r1']}..{info['r2']} s={info['s']} Sha2zero={info['sha2zero']} allowed w_M ({image_label})={sorted(allowed)} iota(Sel2) multipliers={mult}")
        hdir = [p for p in pairs if p[0] in allowed]
        for p in pairs:
            if p[0] in allowed: print(f"      {p}: M-value in delta_M(E23(Q))")
            elif p[0] in allowed_full:
                if mw_complete: print(f"      {p}: M-value = MW x iota(Sha[2]) -> Sha-supported, UNDECIDED")
                else: print(f"      {p}: M-value lies in known-MW x Sel2; rank-one generator missing -> MW-vs-Sha UNRESOLVED")
            else: print(f"      {p}: M-value NOT in Im Sel4(E23) -> dies globally")
        if len(hdir) > 2:
            # h-direction extras: [g]-twist ratio between pairs with the same w_M; check against Sha(E_12)[2] coordinates
            from e23_sel2 import sel2_E12
            c12, _ = sel2_E12(t, verbose=False)
            d2s = sorted({abs(d2) for _, d2 in c12})
            byM = {}
            for (wm, wh) in hdir: byM.setdefault(wm, []).append(wh)
            for wm, whs in byM.items():
                if len(whs) > 1:
                    r = times(whs[0], whs[1]); print(f"      h-direction: w_M={wm} has w_h in {whs}: [g]-twist class {r}; Sel2(E_12) second coords {d2s}: {'Sha(E12)-coordinate ✓' if r in d2s else 'NOT an E12 Selmer coordinate'}")
