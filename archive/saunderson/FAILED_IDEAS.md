# FAILED_IDEAS — dead ends and why (so we don't repeat them)

## F1 (tooling) Using the `sage` CLI runner
`…/envs/sage/bin/sage script.py` is broken in this conda-forge build.
Use `…/envs/sage/bin/python script.py` instead. (Discovered attempt 0001 setup.)

## F2 (tooling) PARI `return [a,b,c]` in a function body
PARI gives a parse error on a bare `return [ ... ]`. Fix: `my(V=[...]); return(V)`.
Bites every time a GP function returns a list.

## F3 (math-tool) `#elltors(E)[2]` as the torsion order
`elltors(E)` returns `[order, [genorders...], [gens...]]`. `#elltors(E)[2]` is the
number of generators, NOT the order. Use `elltors(E)[1]`. Using the generator
count silently understates torsion (e.g. a C8 group has 2 generators but order 8).

## F4 (math) Expecting the 968 unresolved fibers to yield to the *same*
`ellrank`+L-ratio method
By construction the reference already applied `ellrank` and, where it was
ambiguous, the exact L-ratio. None of the 968 resolved. So re-running the identical
pipeline cannot eliminate any of them. A new fiber must come from a *different*
exact rank-0 method (full MW, 3-descent, isogeny descent, or genus-3
torsion-intersection), or from a property of the genus-3 curve beyond the rank-0
quotients. (This is the whole point of Track B.)

## F5 (resource) Spending hours on the exact L-ratio of (53,22)
(53,22) is the reference's own hardest fiber (t_elapsed 3468 s); the exact
modular-symbol L-ratio overflows a PARI stack even at 2 GB here. Do NOT burn a
whole attempt on it before cheaper methods are exhausted on the 328 [0,2] fibers.
It is corroborated (numerical L(E,1)≠0 to 100 digits, root number +1, tors 8) —
see `data/scan_independent/hard5322_NOTE.md`.

## F6 (tooling) `\read` inside a PARI `-q` script
`\read file` is mangled when the script is fed non-interactively (the `\` is
eaten, giving "error opening input file `eadfile'"). Fix: concatenate the helper
file and the driver into one `.gp` file, or `cat helper.gp driver.gp > one.gp`.
