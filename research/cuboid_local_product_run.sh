#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
lake build CuboidLocalProduct > local_product_build.log 2>&1
grep -q 'Build completed successfully' local_product_build.log
for lemma in product_rule order_formula stable_error normalize_at scalar_product root_product two_reductions leading_bound tame_trace orbit_charge branch_bounds schedules contacts parameters proposals; do
  grep -Eq "Cuboid.LocalProduct.$lemma.*(depends on axioms|does not depend on any axioms)" local_product_build.log
done
if grep -Eq 'Cuboid.LocalProduct.*sorryAx|^(warning|error): CuboidLocalProduct' local_product_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum CuboidLocalProduct.lean CuboidJetCount.lean CuboidFlag.lean CuboidCommonForm.lean CuboidTangent.lean CuboidEleven.lean CuboidWittBound.lean cuboid_local_product{.py,_run.sh} lakefile.toml
  if test -f ../vojta383.pdf; then sha256sum ../vojta383.pdf; fi
  grep -E 'Cuboid\.LocalProduct\.|Build completed successfully' local_product_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_local_product.py
} 2>&1 | tee cuboid_local_product_receipt.txt
grep -q 'all local product controls passed' cuboid_local_product_receipt.txt
