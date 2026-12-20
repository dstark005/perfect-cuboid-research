#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
/usr/bin/time -o split_count_time.txt -f 'build wall=%es user=%Us sys=%Ss rss=%M KiB' lake build CuboidSplitCount > split_count_build.log 2>&1
grep -q 'Build completed successfully' split_count_build.log
test "$(grep -c 'Cuboid.SplitCount.*axioms' split_count_build.log)" = 9
if grep -E 'Cuboid.(SplitCount|NaturalLifts).*sorryAx|^(warning|error): Cuboid(SplitCount|NaturalLifts)' split_count_build.log; then exit 1; fi
{
  date -u
  hostname
  lean --version
  python --version
  python -c "import sage.all as S; print(S.version())"
  sha256sum lakefile.toml CuboidSplitCount.lean cuboid_split_count{.py,_run.sh}
  sha256sum -c <(grep '^[a-f0-9]\{64\}  ' cuboid_natural_lifts_receipt.txt | grep -E '  CuboidNaturalLifts\.lean$|  cuboid_natural_lifts\.py$')
  cat split_count_time.txt
  grep -E 'Cuboid\.SplitCount\.|Cuboid\.NaturalLifts\.budgets|Build completed successfully' split_count_build.log
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u cuboid_split_count.py
} 2>&1 | tee cuboid_split_count_receipt.txt
grep -q 'all split curve checks passed' cuboid_split_count_receipt.txt
