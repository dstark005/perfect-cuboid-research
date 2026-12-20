# Learning exact arithmetic constructions

## Decision

The existing 16-hour search is collecting reproducible receipts, counters,
and a few exact diagnostic examples. It is not preserving the candidate-level
data needed for a defensible new learning experiment. A separate bounded CPU
collector now addresses that gap. It does not alter the original search or
claim that a neural network can already predict a perfect cuboid.

The proposed learning task is **constructing nonclassical exact Euler bricks
by completing shared Gaussian factor assignments**. An Euler brick has all
three face diagonals integral. Its body diagonal still needs a separate exact
square test. Those three-face solutions provide genuine positive auxiliary
examples; there are no positive perfect-cuboid examples to train on.

The intended network is a proposal/ranking model, not a replacement for
integer arithmetic. Its output would be a third allocation word given two
compatible words and a factored cofactor. Any proposed completion must pass
the exact equations. Learned patterns could also suggest short arithmetic
rules for subsequent proof; prediction accuracy alone proves no such rule.

## What the old run actually retains

At the read-only 18:50 UTC checkpoint on September 14, the original run had
completed 5,300 cofactors and 318,359,759,200 quadratics. It counted 11,239,880
rational slope representations and 10,722,960 integer rotation-norm lifts;
all counted integer-norm lifts were degenerate. It retained only the first
three rational roots and first three norm lifts per cofactor.

Thus at most 15,900 rational-root records—about 0.1415% of those counted—were
retained, and they were deterministic prefixes, not representative samples.
The 516,920 remaining rational slopes were not fully classified or saved as
distinct nondegenerate physical points. Source pins and task parameters make
replay possible, but a capped prefix cannot be treated as a random dataset.

An exact audit found the same primitive Euler brick in two different
cofactor/exponent tasks. A random row split or a cofactor-only split would
therefore leak mathematical examples between training and testing. Full
evidence is in [DATA_RETENTION_AUDIT.md](DATA_RETENTION_AUDIT.md).

The earlier near-miss NN experiment is not ignored. Its network selected
computationally rich inputs, but its apparent yield advantage disappeared
when analysis cost was matched; a simple linear model also outperformed it
on fresh prediction error. The new target is an exact construction event,
not relative-closeness bits. The previous results remain a negative control,
not evidence that more NN training must help.

## Exact labels from the same point

For the EEE branch, cofactor labels satisfy

\[
U_i^2+V_i^2=m^2,
\qquad A c^2+2Bcs+C s^2=0,
\qquad c,s\in\mathbb Z,\quad c>0,\quad\gcd(c,s)=1.
\]

Set

\[
E_i=|V_i c+U_i s|,\qquad H_i=|U_i c-V_i s|.
\]

Then \(E_1^2+E_2^2=E_3^2\), while every pair satisfies
\(E_i^2+H_i^2=m^2(c^2+s^2)\). Consequently
\((H_3,E_1,E_2)\), if positive and primitively normalized, has all three
face diagonals integral. Its body root is rational if and only if
\(c^2+s^2\) is square. This is a simultaneous, same-point identity;
no independent roots on unrelated quotients are combined.

The collector stores each rational root, its exact primitive edges and face
roots, its body norm and integer square-test result, and exact membership
tags for the direct and reciprocal recognized Saunderson families. The
primary label is true if some root gives a positive Euler brick outside both
recognized families. That phrase does **not** mean globally unexcluded,
historically new, or likely to be a cuboid.

CEE and EEC configurations contain a central factor
\(\sqrt{c^2+s^2}\). Until that norm is square they generally do not have
rational physical edges. They are retained with a different type and null
primary Euler-brick targets, not mislabelled as positive or negative examples
of the EEE task.

## Why convenient training puzzles were rejected

An attractive inverse construction begins with a known Euler brick whose
body norm \(N\) is squarefree. Write its three same-norm Gaussian integers
as \(z_i=H_i+iE_i\), and form

\[
G=\gcd_{\mathbb Z[i]}(z_1z_2,z_1z_3,z_2z_3),
\qquad M=\gcd_{\mathbb Z[i]}(N,G).
\]

At each split prime, \(M\) chooses the Gaussian orientation appearing in
at least two of the three inputs. Therefore \(\operatorname{Norm}(M)=N\).
The labels \(\beta_i=z_iM\) have norm \(N^2\), satisfy the primitive
support rule, and recover the brick under rotation \(\overline M\).
This can manufacture exact positive examples without a cubic search.

The audit then found the trap: the two supplied labels already recover
\(M=\gcd_{\mathbb Z[i]}(m,\beta_1,\beta_2)\) in this special protocol.
Dividing by \(M\), followed by two integer square tests, reconstructs its
missing label. A NN that excels on only these manufactured puzzles would
be learning a slower substitute for a short exact algorithm.

The collector therefore uses direct enumerative blocks, not this inverse
protocol as its primary training distribution. The inverse and its shortcut
are retained as mathematical controls and mandatory model-free baselines.
This is a concrete falsification of a tempting experimental design, not
an argument that learning can never help.

## Retention and feature separation

Every rational-root configuration is retained, including both roots when
present, degenerate lifts, and known-family lifts. Common failures use
stratified deterministic sampling:

- Hard negatives: the nonnegative discriminant passes the existing square
  residue tests but is not a square; retention rate 1/64.
- Easy negatives: earlier exact rejection or a rootless exceptional case;
  retention rate 1/1024.
- Rational-root configurations: retention rate 1.

Each task has a recorded randomly drawn seed. Separate low-bit offsets give
the specified marginal inclusion rates; the fixed-seed collection is fully
replayable. Actual population and retained counts are stored separately for
every branch/stratum. Inverse inclusion weights do not remove equivalence
leakage or make this a representative sample of all cuboids.

Each row includes the exact prime powers, Gaussian generators, three
allocation vectors, support masks, same-point labels, quadratic coefficients,
root witnesses, and rejection/geometry outcomes. The dataset has strict
field separation:

| Role | Fields |
|---|---|
| Predictor inputs | Prime/exponent and Gaussian-generator context; first two allocations; candidate third allocation; known branch and support masks |
| Oracle outcomes | Discriminant, roots, primitive edges, family verdicts, body norm and exact square-test result |
| Split metadata | Cofactor, shared input pair, relative Gaussian family, and canonical primitive-brick identifiers |
| Sampling metadata | Stratum, inclusion rate, inverse inclusion weight, and complete-block population counts |

The target allocation is an action to score. A generative model conditions
only on the context and proposes that action. Oracle outcomes, record IDs,
collection order, sampling strata and family verdicts must not become model
inputs. `export_features.py` independently reconstructs allocations and writes
a portable, explicitly separated feature dataset and schema.

## Collection domain and resource policy

The new manifest contains 3,580 data blocks drawn from the first sixteen
primes congruent to one modulo four, from 5 through 149:

- All 560 three-prime supports, with all exponents one and then two:
  1,120 blocks.
- All 1,820 four-prime supports with exponents one.
- An outcome-independent hash selection of 128 four-prime supports with
  exponents two, for exponent-stress data.
- An outcome-independent hash selection of 512 five-prime supports with
  exponents one, for prime-support stress data.

The collector uses 16 distinct physical CPU cores across both Z840 sockets,
has a two-hour arithmetic limit and a 16-GiB storage cap, and starts only
after the original search's deadline has passed and its service has stopped.
A candidate or error in the original run holds the new job for review.
No GPU is required for this exact-arithmetic collection. Later neural
training can use a GPU once a valid learning/evaluation population exists.

Some collection territory is deliberately already known: labelled historical
examples and exact negative controls are useful learning data. This run gets
**zero new cuboid-coverage credit**. It is not a replacement for the original
large-cofactor search and makes no new size-frontier claim.

Each complete block publishes a compressed exact record shard and manifest
with hashes and population counts. Interrupted, capped or corrupt blocks are
quarantined rather than silently labelled failures. A genuine seven-integer
hit still triggers independent verification of the original four square
identities, regardless of its intended data role.

## Evaluation gate before any neural search deployment

The complete protocol is [DATA_LEARNING_PROTOCOL.md](DATA_LEARNING_PROTOCOL.md).
Train/validation/test assignment must separate cofactors and then purge
shared primitive bricks, relative rotation families and input-query groups.
If the surviving test lacks enough independent positive families, the
experiment does not qualify for an advantage claim. Randomly splitting
millions of correlated representations is not a substitute.

The evaluation metric is distinct held-out exact auxiliary constructions
per total computational budget, including features, inference, duplicates
and exact checks. Required baselines include the existing masked arithmetic
kernel, cheap exact residue tests, simple structural/cost ordering, and the
Gaussian-gcd inverse shortcut where its hypotheses apply. High accuracy on
mostly negative rows, or improved near-miss bits, is not sufficient.

A successful test would justify a separately controlled proposal or priority
experiment. It would not establish a probability of finding a cuboid.
A learned exclusion becomes a mathematical exclusion only after a separate
proof with full hypotheses and parameter coverage. Exact candidate verification
always remains outside the model.

There is precedent for machine learning helping mathematicians identify
relations that subsequently receive mathematical interpretation and proof,
and for model-generated programs being selected by an exact evaluator.
Those results motivate the proposer–verifier separation, not a claim that
this cuboid task will succeed. See [Davies et al., 2021](https://www.nature.com/articles/s41586-021-04086-x)
and [Romera-Paredes et al., published 2023/2024](https://www.nature.com/articles/s41586-023-06924-6).

## Evidence and current status

The small mathematical probes found genuine nonclassical positive controls,
including (140,480,693), (4900,17157,23760), (240,252,275), and (85,132,720).
All have three exact face squares and nonsquare body norms. Across six probe
cofactors, 73 primitive bricks reappeared in more than one cofactor, directly
demonstrating the need for the grouping controls.

Arithmetic and retention audits are in `MATH_TARGET_AUDIT.md`,
`MATH_TARGET_PROBE.json`, `DATA_RETENTION_AUDIT.json`, and the collector's
independent certificates. Deployment times, live dashboard, data counters
and final source pins are recorded separately in `RUN_RECORD.md` after
validation. This document does not claim a model has been trained or an
unlaunched job is already running.
