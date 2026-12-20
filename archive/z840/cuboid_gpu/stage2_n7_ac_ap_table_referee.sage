"""Independent structural/sample referee for the n=7 GPU a_p tables.

Run under Sage 10.6 on the Z840 after ``n7_ac_lprime.py`` finishes::

    sage stage2_n7_ac_ap_table_referee.sage \
        n7_ac_lprime/fixups.txt n7_ac_lprime/ap_0.bin \
        n7_ac_lprime/ap_1.bin n7_ac_lprime/ap_2.bin

The coefficient assembler itself proves prime-table completeness by refusing
any n whose residual unfactored part is not one.  This independent referee
checks ordering/ranges, every PARI fixup, and deterministic samples of all
unflagged GPU traces against Sage/PARI.
"""

import os
import struct
import sys
import numpy as np

proof.all(True)

if len(sys.argv) != 5:
    raise SystemExit("usage: sage SCRIPT fixups table0 table1 table2")

fix_path = sys.argv[1]
table_paths = sys.argv[2:]
record_size = 16

E_gpu = EllipticCurve(QQ, [
    0, -1117845040511472, 0, 51183604635406409365117341696, 0
])
E_target = EllipticCurve(QQ, [
    1, -1, 1,
    -151674868995847281025453427,
    187320889993213577593893523673546463426,
])
assert E_gpu.conductor() == E_target.conductor() == 1413121046013613755
assert E_gpu.is_isogenous(E_target) and E_gpu.isogeny_degree(E_target) == 2
assert E_gpu.root_number() == -1 and E_gpu.torsion_order() == 4

fixups = {}
for line in open(fix_path):
    if not line.strip():
        continue
    p, ap = map(ZZ, line.split())
    assert p not in fixups or fixups[p] == ap
    fixups[p] = ap
assert {ZZ(p) for p in [2,3,5,7,13,17,71,97,4703]} <= set(fixups)

total = 0
flagged = set()
sampled = []
endpoints = []
previous_table_last = 0

for path in table_paths:
    size = os.path.getsize(path)
    assert size % record_size == 0
    count = size // record_size
    assert count > 0
    stride = max(1, count // 500)
    dtype = np.dtype([("p", "<u8"), ("ap", "<i4"), ("flag", "<i4")])
    rows = np.memmap(path, mode="r", dtype=dtype)
    assert len(rows) == count
    first, last = int(rows[0]["p"]), int(rows[-1]["p"])

    # Chunked vector checks avoid a 4.3e8-iteration Python loop.  Primality is
    # sampled below; exhaustive prime enumeration is independently forced by
    # the coefficient assembler's rem[n]==1 assertion.
    chunk = 10_000_000
    previous = 0
    for start in range(0, count, chunk):
        part = rows[start:min(start+chunk, count)]
        primes = np.asarray(part["p"])
        assert int(primes[0]) > previous
        assert not np.any(primes[1:] <= primes[:-1])
        previous = int(primes[-1])
        mask = np.asarray(part["flag"]) != 0
        flagged.update(ZZ(p) for p in primes[mask].tolist())

    indices = sorted(set(list(range(0, count, stride)) + [count-1]))
    for i in indices:
        p, ap, flag = (int(rows[i][name]) for name in ("p", "ap", "flag"))
        assert is_prime(p)
        if not flag:
            sampled.append((ZZ(p), ZZ(ap)))
    del rows
    assert first > previous_table_last
    previous_table_last = last
    endpoints.append((path, count, first, last))
    total += count

assert flagged <= set(fixups)
for p, ap in fixups.items():
    assert E_gpu.ap(p) == ap
for p, ap in sampled:
    assert E_gpu.ap(p) == ap

print("SAGE_VERSION", version())
print("TABLE_ENDPOINTS", endpoints)
print("TOTAL_PRIME_RECORDS", total)
print("FLAGGED_AND_EXACTLY_FIXED", len(flagged))
print("UNFLAGGED_EXACT_SAMPLES", len(sampled))
print("ISOGENY_TO_TARGET_DEGREE", E_gpu.isogeny_degree(E_target))
print("N7_AC_AP_TABLE_REFEREE PASS")
