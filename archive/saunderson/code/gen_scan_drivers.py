#!/usr/bin/env python3
"""Generate PARI driver files for the parallel full scan of all 2040 fibers.

Each driver contains the shared scan functions plus its assigned subset of
(m,n) pairs, so the GP processes are fully independent.
"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "fiber_scan.gp")

def fibers(M=100):
    return [(m, n) for m in range(2, M + 1)
            for n in range(1, m)
            if math.gcd(m, n) == 1 and ((m - n) & 1) == 1]

def main(M=100, nshards=16, outdir=HERE):
    pairs = fibers(M)
    print(f"total pairs: {len(pairs)}")
    chunks = [pairs[i::nshards] for i in range(nshards)]
    lib = open(LIB).read()
    for i, ch in enumerate(chunks):
        lines = ["default(parisize, \"40M\")"]
        lines.append(lib)
        for (m, n) in ch:
            lines.append(f"scan_one({m},{n})")
        lines.append("quit")
        p = os.path.join(outdir, f"_scan_shard_{i:02d}.gp")
        open(p, "w").write("\n".join(lines) + "\n")
    print(f"wrote {nshards} drivers with {len(chunks[0])} pairs each")

if __name__ == "__main__":
    main()
