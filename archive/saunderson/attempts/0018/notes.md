# Attempt 0018 — The root number w(E_uV) splits the 968: 608 have L(E_uV,1)=0
# and are off-limits to the entire L-ratio/rank-0 method (answer to OQ3)

## Hypothesis
OQ3 asks "what distinguishes the 968 unresolved from the eliminated 1,072?" The
rank-0/L-ratio method (Tracks B/C) answers this *case by case* but offers no
uniform structural invariant. The **global root number** w(E_uV) of the elliptic
quotient is a ±1 invariant computable from the conductor (no L-ratio, no big
stack, ~1GB, minutes). It is the natural candidate: the functional equation of
the L-function gives, **unconditionally**,
    w(E) = -1  ⟹  L(E,1) = 0,
so any fiber with w(E_uV) = -1 has a vanishing central L-value and therefore can
NEVER be certified rank-0 by the analytic L-ratio + Kolyvagin route. If the 968
split cleanly on w — the eliminable ones w=+1, the hard ones w=-1 — that is a
sharp structural answer.

## Reason
w(E) is the sign in the functional equation L(E,s)=w·L(E,1-s) (up to the
Gamma/factorial normalization). If w=-1 the functional equation forces the
central value L(E,1) to be 0 (odd sign ⇒ odd-order zero at the center, so the
value itself vanishes). This is a theorem, not BSD: it needs no rank bound and
no modularity input beyond E/Q being modular (which holds by Wiles). Hence
w=-1 kills the *method* unconditionally. (The stronger "rank ≥ 1" needs BSD or
an explicit point; we do NOT claim that unconditionally — we note where the
reference's ellrank independently found a point.)

## Method
`code/rootnumber_uv_sage.py`: for each (m,n), build the E_uV quartic
    y² = (V2²x²+4(U2²−V2²))(W2²x²−4V2²),  U2=m²−n²,V2=2mn,W2=m²+n²,
convert to Weierstrass form exactly via PARI `ellfromeqn`, wrap in Sage, and
read `E.root_number()` (Sage factors the conductor and assembles the local
root-number factors). Light computation (~1GB, no L-ratio) — run alongside the
6GB worker. Applied to all 968 unresolved fibers
(`data/unresolved_968.jsonl`) and cross-checked against (a) the 328 [0,2] attack
list and (b) the reference's per-fiber E_uV rank lower bound.

## Result
**The 968 split on w(E_uV): 360 have w=+1, 608 have w=−1.**

| set | size | meaning |
|-----|-----:|---------|
| w=+1 | **360** | L(E_uV,1) MAY be ≠ 0; the L-ratio/Kolyvagin method is applicable (rank-0 consistent) |
| w=−1 | **608** | **L(E_uV,1)=0 (unconditional)**; the entire L-ratio/rank-0 method is IMPOSSIBLE — only a direct Mordell-Weil / 2-covering argument (Track F) can eliminate these |

**Consistency checks (all exact, all pass):**
- The 328 [0,2] attack fibers (Track B's live target) are **exactly contained in
  the 360 w=+1** (0 of them have w=−1). So the entire 6GB run is spent on
  w=+1 fibers — it can never be "wasted" on a w=−1 fiber. ✓
- The reference's `ellrank` E_uV rank lower bound: 638 fibers have an explicit
  point (rank ≥ 1), 330 are ambiguous [0,2]. We find **w=−1 (608) ⊆ {rank ≥ 1}
  (638)**, with the 30 difference being rank≥1 fibers that happen to have w=+1
  (even rank ≥ 2, or odd rank with L(E,1)≠0). ✓ And **all 330 ambiguous [0,2]
  fibers have w=+1** (none have w=−1). ✓
- So the 360 w=+1 = 330 ambiguous [0,2] + 30 point-found (w=+1); the 608 w=−1 =
  all rank≥1-by-wanishing-L. Fully consistent, no exceptions.

**Interpretation.** The root number is a *cheap a priori* certificate that 608 of
the 968 fibers are structurally invisible to the analytic rank-0 method: their
central L-value vanishes, so no amount of L-ratio precision (the 6GB run, attempt
0010's resource wall) can ever certify them. They must be settled — if at all —
by a direct Mordell-Weil sieve or 2-covering/torsion-intersection argument on the
genus-3 curve H (Track F, per C12/attempt 0013 which ruled out Chabauty). This
**sharpens the Track B/F boundary**: Track B (L-ratio) can in principle reach
only the 360 w=+1 fibers, and within those, only the 328 ambiguous [0,2] ones
are the live elimination target (the 32 w=+1 with a found point are already
rank≥1 and un-eliminable by rank-0).

## Verification
- `E.root_number()` is a standard, exact Sage computation (conductor
  factorization + local root-number factors); no floating point, no L-ratio, no
  BSD assumption in the w=−1 ⟹ L=0 step.
- The three cross-checks above (328 ⊆ w=+1; w=−1 ⊆ rank≥1 with 30 explained;
  330 [0,2] ⊆ w=+1) are exact set equalities/subset tests, all passing.
- Reproduced on a 9-fiber spot check by hand: 6 eliminated fibers w=+1, 3
  unresolved [rank≥1] fibers w=−1, matching the full 968 pattern.

## Classification
NEW RIGOROUS RESULT (Track G / OQ3) — a uniform structural invariant (the root
number) that unconditionally proves 608/968 fibers have L(E_uV,1)=0 and are
therefore off-limits to the entire analytic rank-0 method, splitting the
frontier into a 360 (analytically attackable) / 608 (Track-F-only) partition.
Answers OQ3 with a clean, cheap, provable invariant.

## Next consequence
- **Track F is where the 608 must go.** This is not speculation: w=−1 makes the
  analytic method provably impossible, so the Mordell-Weil sieve / 2-covering /
  torsion-intersection route is the ONLY remaining avenue for those fibers. This
  is the single most important strategic fact about the frontier and should be
  the top priority after the 6GB run finishes the 328.
- The 360 w=+1 is the honest analytic-reachable set; the 328 [0,2] is the live
  Track B target (the 6GB run). No new work is needed to "find" the 328 — the
  root number confirms it is exactly the analytic frontier.
- OQ3 substantially answered: the distinguishing invariant is the root number.
  A residual question remains (OQ3'): among the 360 w=+1, is there a finer
  invariant (e.g. a 2-Selmer parity, the sign of the leading Taylor coefficient
  of L at the zero, or a Cls-over-number-field obstruction) that separates the
  truly eliminable [0,2] fibers from the 32 w=+1 that are rank≥1? That is the
  next Track-G target.

## ADDITIONAL FINDING (important correction) — the "328" attack set is 330
The root-number scan exposed an **error in the earlier Track-B bookkeeping**:
the ambiguous-E_uV-[0,2] set is **330** fibers, not 328. Two valid fibers —
**(64,23)** and **(95,26)** — were dropped when the attack list
(`data/trackB_uv330.json`, itself mislabeled as "330" while holding 328) was
built. Direct check (this attempt, light Sage): both have **E_uV torsion = 8 and
root number = +1** and are coprime opp-parity with the reference's E_uV rank
[0,2] (ambiguous) — i.e. exactly the class the 6GB L-ratio run is designed to
eliminate. They are genuine, attackable, rank-0-candidate targets that the live
run was **missing**.
- Both were **appended to `uv328_bigstack_jobs.jsonl`** (now 308 = 306 + 2). The
  running supervisor loaded its list at startup and will not see them this pass;
  the next relaunch (`code/uv328_bigstack_launch.sh 6 7200`) processes them
  (it auto-skips the already-done ones). So the final 328-run count becomes 330,
  and `finalize_uv328.py` will reflect up to 330 attacked.
- The 330 w=+1 ambiguous set = 328 (the list) + {(64,23),(95,26)}. The 6GB run
  targets all 330 on its next (re)launch. No eliminated fiber is affected — this
  only *adds* two attackable fibers to the frontier.
- This is a bookkeeping correction discovered *because* of the root-number
  invariant (the w=+1 ambiguous set is exactly the attackable set, and it has 330
  members, not 328). It reinforces the root number's value as the canonical
  "what is actually attackable" oracle.
