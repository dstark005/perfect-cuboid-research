# h2 QC batch stopped 2026-09-01 (user-ordered)

## Why
3 d 07 h on 16-20 cores; 16 of 45 targets attempted; **0 pipelines reached a COMPLETE verdict**.
Every one died at the same step: `AssertionError: E1: no non-torsion point found` (also seen
2026-08-31 03:35, 10:55, 20:08 and 2026-09-01 01:30 — pre-existing, not caused by the stop).
This is the wall recorded as C185: E1 generators of the all-ranks-one fibers have canonical heights
h-hat ~ 57-976, far beyond any point search; only Heegner-type construction can produce them.

## NOTHING WAS DELETED
Kept in /home/researcher/kroute_out (7.5 GB): 156 cylinder certificates, 686 json artifacts, all logs.
The cylinder certificates remain valid and will NOT need recomputing if the generator problem is
later solved — the QC step is the only thing that failed.
Last completed certification: (62,17) q=4133, 8,852,806 accepted cylinders, 0 uncertified, ORD=10,
source hash 7ca0a6a26b860ffa.

## RESUME POINT
Target file: /home/researcher/kroute/h2_targets_batch1.txt (45 targets).
Attempted (have a pipe log): 34_11 35_2 42_13 43_10 44_37 47_10 51_32 52_9 57_14 59_22 60_49
61_14 62_13 62_17 62_53(in flight, LOST).
Remaining, from target 16 onward: 63 8, 64 17, 65 6, 67 12, 69 8, 71 8, 72 29, 72 41, 72 43,
73 4, 76 29, 79 12, 80 1, 81 10, 82 19, 83 26, 83 54, 86 19, 86 53, 87 50, 88 17, 88 49, 89 14,
89 20, 91 12, 94 85, 95 12, 98 9, 98 41, 100 63.

## BEFORE RESTARTING
Run `code/kroute/genheight_map.py` (laptop repo) FIRST and order targets by BSD-predicted
generator height, so the batch only attempts fibers whose E1 generator is actually findable.
Its documented purpose is exactly this. Restarting the list in plain order will reproduce the same
0-verdict outcome.
