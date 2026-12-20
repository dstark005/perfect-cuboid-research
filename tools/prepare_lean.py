"""Prepare the flat working directory used by the historical check scripts."""
import shutil
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
dest = Path(sys.argv[1]).resolve()
dest.mkdir(parents=True, exist_ok=False)
sources = [*root.glob('*.lean'), root / 'lean-toolchain', root / 'lakefile.toml',
           root / 'lake-manifest.json', *(root / 'research').iterdir()]
for path in sources:
    if path.is_file():
        target = dest / path.name
        if target.exists():
            raise FileExistsError(target)
        shutil.copyfile(path, target)
print(dest)
