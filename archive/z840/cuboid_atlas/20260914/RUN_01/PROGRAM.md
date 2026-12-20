# Cuboid learning lab: data, scoreboard, neural net and program evolution

2026-09-14. Dashboard: <http://192.0.2.1:8803>. Nothing here claims a perfect cuboid, a new
search bound, or a proof. It is a program to find out whether machine guidance can make the
exact search dramatically more efficient, measured honestly.

## 1. The question: how can a model guess something it has never seen?

It can't recall a perfect cuboid, since none has ever been seen. Every ML-driven mathematical
discovery so far has worked another way:

- **Generate and verify.** The model proposes; an exact checker decides. FunSearch (cap sets),
  AlphaEvolve (kissing numbers, matrix multiplication), Wagner 2021 (graph counterexamples) and
  PatternBoost (a 30-year-old conjecture) all found objects that were not in their training data,
  because proposals were scored by an exact evaluator and the best ones were fed back.
- **Composition.** A perfect cuboid needs 7 whole-number lengths. Objects with 6 of 7 are
  plentiful, and they come in different kinds depending on which length fails: Euler bricks, face
  cuboids, edge cuboids and imaginary edge cuboids. A model can learn what makes each missing
  length work. A perfect cuboid is exactly a candidate where the brick condition and the face
  condition hold at the same time.
- **Guidance, not an oracle.** The model only orders the exact search. It never rejects anything
  on its own authority, and a candidate counts only after exact integer verification.

Failure modes to avoid (all seen before, in this project or the literature):
- Rewarding "closeness in bits". Divisor complexity inflates it (earlier NN, F84/F85).
- Leakage through duplicate families.
- Scoring on already-known territory.
- Verifier exploits (AlphaEvolve found floating-point loopholes).

## 2. One exact enumeration gives every relaxation at once

For an integer edge x, the partners are P_x = {y : x²+y² is a square}, built from the divisors
of x². For every pair y<z in P_x:

| Test | Object |
|---|---|
| y² + z² square | Euler brick (x, y, z) |
| x² + y² + z² square | face cuboid with apex x |
| x² + z² − y² square | edge cuboid (x, y, √(z²−y²)) |
| x² + y² − z² = ±square | imaginary edge cuboid |
| brick and face together, or edge with z²−y² square | **perfect cuboid** (alert) |

`atlas.c` does this with exact 128-bit integers (x < 2³²). Validation:
- **Brute force:** matches exactly for x < 1500, covering every hit, every per-x count, and every
  sampled row with its exact gap values.
- **Large x:** an independent sympy/Python big-integer check passed on 45 edges, including ones
  near 2³² and ones with up to 1093 partners.
- **Rathbun:** matches Rathbun's Integer Cuboid Table exactly for every object with an edge ≤ 10⁶
  (608 bricks, 477 face, 389 edge, 245 imaginary edge). Per-edge counts also agree for all 4,194
  edges with objects below 3·10⁶.

## 3. Runs

**Run 1: constraint atlas (Z840, 84 threads, running).**
- **Scope:** every x < 2³², every partner pair tested exactly.
- **Outputs:**
  - all primitive objects of all four kinds, with the divisor split that produced each
  - seeded uniform negatives (2⁻²⁴) and hard negatives (pairs that pass the residue prefilter but
    fail the square test, 2⁻¹⁶), both with exact square gaps
  - per-edge population rows (every edge with an object, plus a 2⁻⁸ sample) and an exact
    per-task histogram
  - hash-pinned receipts
- **Estimate:** about 11 hours.
- **Purpose:** training data at pair level, hard negatives, and an independent audit of Rathbun's
  table below 2³².

**Scoreboard: ground truth to 2·10¹¹ without any new enumeration.** Rathbun's table is complete
for smallest side ≤ 2·10¹¹, so it contains every object through every edge x ≤ 2·10¹¹. That
makes exact recall measurable 50× beyond the training range.
- **Test band:** [10¹¹, 2·10¹¹]. Only objects whose smallest side lies in the band count, because
  in a future search anything smaller is already known.
- **Cost:** one exact pair test per pair. Untested pairs are represented by weighted samples.
- **Pessimistic ties:** among equal scores, negatives come first.
- **Training range:** edges < 2³².
- **Model selection:** only on [2³¹, 2³²).

**Neural net (V100 #3, running).** A residual MLP over pair allocation features, with separate
heads for each object type, weighted sampling, and early stopping on the validation band.

**AlphaEvolve-style program search (Qwen 27B Q8 on V100 #1–2, starting).**
- **Proposals:** the local LLM writes `priority(F)` numpy functions.
- **Evaluation:** each is scored exactly on the validation band.
- **Fitness:** mean over budgets of √(recall_bricks × recall_faces), which aims directly at the
  brick-and-face coincidence.
- **Population:** island populations with migration.
- **Sandbox:** generated code passes an AST check and runs in a forked subprocess with a timeout.
- **Reporting:** champions are scored on the untouched test band for reporting only. Evolved rules
  are readable, so a winning rule may point at real arithmetic structure.

## 4. First results (fixed band 10¹¹–2·10¹¹, objects new at that scale; 26,505 objects)

**Edge level:** which x to examine.
- Most-partners-first gives 22× lift at the first 0.1% of work.
- A boosted-tree model on factorization features does no better.
- An oracle would reach 100% within 0.1%.
- The edge's factorization alone carries little signal. This matches the earlier NN finding.

**Pair level:** which pairs to test. Numbers come from the larger test sample (6.2M weighted
negatives, a different seed from the first sample). Fraction of new objects found versus fraction
of all ~3.6·10¹⁵ pair tests in the band:

| Strategy (trained only on x < 2³²) | 0.01% | 0.1% | 1% | 10% |
|---|---|---|---|---|
| random | 0.01% | 0.1% | 1% | 10% |
| exact primitive filter, then random | 0.03% | 0.5% | 5.4% | 53% |
| exact primitive filter, then closest sizes (best exact rule) | 0.95% | 7.4% | 38% | 99.6% |
| gradient boosting on pair allocation features | **31.8%** | **52.2%** | **85.4%** | **99.97%** |
| same, Euler bricks only | 57.1% | 76.9% | 93.2% | 99.99% |
| same, face cuboids only | 11.0% | 34.4% | 77.6% | 99.9% |
| best exact rule, face cuboids only | 0.42% | 4.0% | 29.6% | 99.6% |

At the extreme top (0.001% of tests) the estimate still moves between samples: 24.5% on the first
sample, 17.1% on the larger one. Figures are quoted from 0.01% onward.

Fitness (mean over 0.01%, 0.1%, 1% of √(recall bricks × recall faces)):

| | Validation band [2³¹,2³²) | Test band [10¹¹,2·10¹¹] |
|---|---|---|
| random | 0.004 | 0.004 |
| best exact rule | 0.119 | 0.091 |
| boosted trees (trained x < 2³¹) | 0.411 | 0.321 |

So a model trained below 4.3·10⁹ generalizes to 10¹¹–2·10¹¹. Euler bricks are highly predictable
from how the two partner divisors split x's primes. Face cuboids are harder, but still about 8×
better than the best exact rule at 0.1% of tests and 2.6× better at 1%.

**Caveats.**
- These are 6-of-7 objects. Nothing yet shows that the brick-and-face coincidence is learnable;
  that is what the brick×face fitness and the NN's type heads aim at.
- Known congruence facts about Euler bricks (divisibility by 3, 4, 5, 11, 16) are probably part of
  what the model exploits. That is real structure, but not new mathematics.
- Test positives are ground truth from Rathbun's table, which claims completeness. The atlas run
  independently re-verifies it for edges below 2³².


**Neural net (V100) result.** A residual MLP with best validation fitness 0.552 (boosted trees reach 0.411), ranked by float64
logits, scored on the larger test sample:

| | 0.1% of tests | 1% of tests |
|---|---|---|
| NN, all types | 45.2% | 88.3% |
| boosted trees, all types | 52.2% | 85.4% |
| NN, Euler bricks | 72.8% | 95.9% |
| boosted trees, Euler bricks | 76.9% | 93.2% |
| NN, face cuboids | 18.8% | 78.7% |
| boosted trees, face cuboids | 34.4% | 77.6% |

**Verdict:** for now the NN performs about the same as boosted trees. Both are far above the best exact rule.

**Evaluation variance.** At budgets ≤ 0.01% the recall curves move in steps. One sampled negative can stand in for more than
10¹¹ pairs, so these numbers are noisy for every method. Next fix: stratify the test negatives by model score, sampling densely
among high-priority pairs, before claiming small-budget differences.

**Operations.**
- Run 1 has a 14 h deadline, and its ETA is about 15 h. If it ends as STOPPED_DEADLINE, set a new `deadline_epoch` in
  `RUN_01/RUN.json` and relaunch the same controller command; completed tasks are kept.
- Evolution runs for 12 h (`cuboid-evolve-20260914`). The LLM server is `cuboid-evolve-llm-20260914`. Stop both afterwards to free
  V100 #1 and #2.

## 5. Next steps (in order)

1. Done: the larger test sample confirmed the ranking from 0.01% of tests onward.
2. Train on the atlas pair data once bands complete. Add hard negatives. Compare the NN, the
   evolved programs and boosted trees on the same scoreboard.
3. **PatternBoost loop:** a transformer over prime-allocation tokens generates candidate
   (x, divisor-split) pairs at scales beyond known bounds, exact local search checks them, and the
   transformer retrains on the best finds. This needs `atlas256` (256-bit arithmetic) for x > 2³²,
   and a deployment region beyond smallest side 2·10¹¹ and odd edge 6.49·10¹³.
4. Keep the verifier exact. Any perfect-cuboid alert is audited with independent integer checks
   before anything else happens.
