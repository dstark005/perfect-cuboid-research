#!/usr/bin/env python3
"""ratpoints_sweep.py -- direct exact intersection engine (PRODUCTION).

For each master fiber (m,n) at height bound B, enumerate EXACTLY:

  S_P(B) = { t in Q : P(t) is a square, height(t) <= B }
  S_Q(B) = { t in Q : Q(t) is a square, height(t) <= B }

via PARI `hyperellratpoints` (certified complete enumeration of rational
points on the quartics below the bound):

  C_P: w^2 = V^2 t^4 + (4U^2-2V^2) t^2 + V^2
  C_Q: w^2 = W^2 t^4 + 2D t^2 + W^2

with U=m^2-n^2, V=2mn, W=m^2+n^2, D=U^2-V^2.

  candidates = (S_P ∩ S_Q) \ {0, +-1}     (t=+-infinity degenerate by
  construction: hyperellratpoints returns affine points only)

Every returned (t,w) is re-substituted into ITS quartic with exact rational
arithmetic (w^2 == P(t) resp. Q(t)) BEFORE it enters a set. Any substitution
failure marks the fiber status="error" -- never a silent skip, never an
elimination, never a candidate.

A nonempty intersection is a CANDIDATE EMERGENCY (constitution 22):
verify_witness (3 independent exact paths) + append to HITS.jsonl + loud print.

Usage (worker):
    python3 ratpoints_sweep.py <shard_id> <shard_file> <B> <out_dir>
Shard file lines: "m n".  Independently resumable: (m,n) with an "ok" record in
<out_dir>/shard<id>_results.jsonl is skipped; "error" fibers are retried on
restart.  Per-fiber exceptions (GP timeout, parse error, self-check assert,
OSError) are ISOLATED to that fiber and never kill the shard.

Record fields per fiber: m,n,B,nP,nQ,n_inter,n_sp_only,n_sq_only,
max_h_P,max_h_Q (max max(|num|,|den|) of t actually encountered, per side),
wall_s, cpu_s (CPU of the GP child processes, rUSAGE_CHILDREN), status, note.
"""
import sys, os, json, math, time, resource, subprocess, tempfile, re
try:
    sys.set_int_max_str_digits(10_000_000)
except AttributeError:
    pass
from fractions import Fraction

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "code"))
os.chdir(REPO)
import mw_candidate as M
GP = "/usr/bin/gp"


def quartic_strings(m, n):
    U, V, W, D = M.fiber_data(m, n)
    a4P, a2P, c0P = V * V, 4 * U * U - 2 * V * V, V * V
    a4Q, a2Q, c0Q = W * W, 2 * D, W * W
    pP = f"({a4P}*x^4{a2P:+d}*x^2+{c0P})"
    pQ = f"({a4Q}*x^4{a2Q:+d}*x^2+{c0Q})"
    return U, V, W, D, pP, pQ


def gp_both(pP, pQ, B, timeout):
    """One GP run: enumerate both quartics. Returns (ptsP, ptsQ, cpu_s, err).
    ptsX = list of (t_str, w_str). cpu_s = child CPU seconds for the GP call."""
    script = (f"pP={pP};pQ={pQ};ptsP=hyperellratpoints(pP,{B});"
              f"ptsQ=hyperellratpoints(pQ,{B});"
              f'print("NP ",#ptsP);'
              f'for(i=1,#ptsP, print("PP ",ptsP[i][1]," ",ptsP[i][2]));'
              f'print("NQ ",#ptsQ);'
              f'for(i=1,#ptsQ, print("QQ ",ptsQ[i][1]," ",ptsQ[i][2]));')
    f = tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False)
    f.write("default(parisizemax, 4*2^30);\n" + script + "\nquit;\n")
    f.close()
    u0 = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    s0 = resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
    t0 = time.time()
    try:
        r = subprocess.run([GP, "-q", "-f", f.name], capture_output=True,
                           text=True, timeout=timeout)
    finally:
        os.unlink(f.name)
    u1 = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    s1 = resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
    cpu_s = round((u1 - u0) + (s1 - s0), 3)  # utime+stime delta, this GP call
    if "error" in r.stderr.lower():
        return None, None, round(time.time() - t0, 2), r.stderr[:300]
    ptsP = re.findall(r"^PP (\S+) (\S+)$", r.stdout, re.M)
    ptsQ = re.findall(r"^QQ (\S+) (\S+)$", r.stdout, re.M)
    mP = re.search(r"^NP (\d+)$", r.stdout, re.M)
    mQ = re.search(r"^NQ (\d+)$", r.stdout, re.M)
    nP = int(mP.group(1)) if mP else len(ptsP)
    nQ = int(mQ.group(1)) if mQ else len(ptsQ)
    if len(ptsP) != nP or len(ptsQ) != nQ:
        return None, None, round(time.time() - t0, 2), \
            f"point count mismatch: parsed PP={len(ptsP)}/{nP} QQ={len(ptsQ)}/{nQ}"
    return ptsP, ptsQ, round(time.time() - t0, 2), ""


def _side(pts, tcheck, U, V, W, D):
    """Exact-substitution side set. Returns (set_of_t, max_h, n_bad).
    tcheck(t) must equal w^2 for every point to pass."""
    S = set(); bad = 0; maxh = 0
    for ts, ws in pts:
        t = M.parse_pt(ts); w = M.parse_pt(ws)
        val = tcheck(t)
        if w * w != val:
            bad += 1
            continue
        hh = max(t.numerator, t.denominator)
        if hh > maxh:
            maxh = hh
        S.add(t)
    return S, maxh, bad


def _orbit_ab(t):
    """Canonical coprime (a,b) with a>b>0 for t and its orbit +-t,+-1/t."""
    tt = abs(t)
    if tt > 1:
        tt = 1 / tt
    return (tt.denominator, tt.numerator)


def sweep_fiber(m, n, B, timeout=180):
    U, V, W, D, pP, pQ = quartic_strings(m, n)
    t0 = time.time()
    ptsP, ptsQ, cpu_s, err = gp_both(pP, pQ, B, timeout)
    rec = {"m": m, "n": n, "B": B, "wall_s": round(time.time() - t0, 2),
           "cpu_s": cpu_s, "status": "ok"}
    if ptsP is None:
        rec.update(status="error", note=f"GP error/mismatch: {err}",
                   nP=0, nQ=0, n_inter=0, n_sp_only=0, n_sq_only=0,
                   max_h_P=0, max_h_Q=0)
        return rec
    SP, maxhP, badP = _side(ptsP, lambda t: M.P_of_t(U, V, t), U, V, W, D)
    SQ, maxhQ, badQ = _side(ptsQ, lambda t: M.Q_of_t(D, W, t), U, V, W, D)
    if badP or badQ:
        rec.update(status="error",
                   note=f"exact-substitution self-check FAILED: "
                        f"{badP} P-points, {badQ} Q-points off quartic",
                   nP=len(SP), nQ=len(SQ), n_inter=0,
                   n_sp_only=0, n_sq_only=0, max_h_P=maxhP, max_h_Q=maxhQ)
        return rec
    DEGEN = {Fraction(0), Fraction(1), Fraction(-1)}
    inter = (SP & SQ) - DEGEN
    sp_only = {_orbit_ab(t) for t in (SP - SQ) - DEGEN}
    sq_only = {_orbit_ab(t) for t in (SQ - SP) - DEGEN}
    rec.update(nP=len(SP), nQ=len(SQ), n_inter=len(inter),
               n_sp_only=len(sp_only), n_sq_only=len(sq_only),
               max_h_P=maxhP, max_h_Q=maxhQ)
    if inter:
        rec["inter_t"] = sorted((str(t),) for t in inter)
        rec["hits"] = []
        for t in sorted(inter, key=lambda x: (abs(x) > 1, abs(x))):
            try:
                v = M.verify_witness(t, m, n)
            except Exception as ex:   # verification crash: preserve, flag
                v = {"valid": False, "reason": f"verify_witness raised: {ex}"}
            v.update({"m": m, "n": n, "t": str(t), "B": B,
                      "producer": "ratpoints_sweep",
                      "engine": "hyperellratpoints C_P x C_Q",
                      "pP": pP, "pQ": pQ, "wall_s": rec["wall_s"],
                      "cpu_s": cpu_s})
            rec["hits"].append(v)
        rec["status"] = "CANDIDATE"
    rec["sp_only_ab"] = sorted(sp_only)
    rec["sq_only_ab"] = sorted(sq_only)
    return rec


def main():
    shard_id = sys.argv[1]
    shard_file = sys.argv[2]
    B = int(sys.argv[3])
    out_dir = sys.argv[4] if len(sys.argv) > 4 else os.path.join(REPO, "data", "ratpoints")
    timeout = int(sys.argv[5]) if len(sys.argv) > 5 else 180
    os.makedirs(out_dir, exist_ok=True)
    res_path = os.path.join(out_dir, f"shard{shard_id}_results.jsonl")
    HITS = os.path.join(out_dir, "HITS.jsonl")
    done = set()
    if os.path.exists(res_path):
        for line in open(res_path):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("status") == "ok":
                done.add((r["m"], r["n"]))
    fibers = []
    for line in open(shard_file):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m, n = (int(x) for x in line.split()[:2])
        fibers.append((m, n))
    print(f"[shard{shard_id}] B={B} fibers={len(fibers)} skip={len(done)} "
          f"timeout={timeout}s", flush=True)
    with open(res_path, "a") as res:
        for i, (m, n) in enumerate(fibers):
            if (m, n) in done:
                continue
            try:
                rec = sweep_fiber(m, n, B, timeout=timeout)
            except Exception as ex:
                rec = {"m": m, "n": n, "B": B, "status": "error",
                       "note": f"uncaught: {type(ex).__name__}: {ex}",
                       "wall_s": 0, "cpu_s": 0}
            if rec["status"] == "CANDIDATE":
                with open(HITS, "a") as h:
                    for v in rec["hits"]:
                        h.write(json.dumps(v) + "\n")
                print(f"*** CANDIDATE EMERGENCY shard={shard_id} ({m},{n}) "
                      f"inter_t={rec['inter_t']} -> {HITS} ***", flush=True)
            res.write(json.dumps(rec) + "\n")
            res.flush()
            print(f"[shard{shard_id}] ({m},{n}) {rec['status']} "
                  f"nP={rec.get('nP')} nQ={rec.get('nQ')} "
                  f"inter={rec.get('n_inter')} sp_only={rec.get('n_sp_only')} "
                  f"maxh=({rec.get('max_h_P')},{rec.get('max_h_Q')}) "
                  f"wall={rec['wall_s']}s cpu={rec['cpu_s']}s "
                  f"({i+1}/{len(fibers)})", flush=True)
    print(f"[shard{shard_id}] DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
