"""Check the all-degree abc export used at the Gaussian point.
Run with zstd and Lean 4.36.0 nanoda_bin on PATH. Uses replay_cutoff.py.
The export and statement are pinned separately. Their comparison is MIT's.
"""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfileobj
from subprocess import run
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import replay_cutoff as runner

PROJECT = "02-sharp-mordell-faltings-bmy/"
NAME = "AbcInequalityRelative"
EXPORT = NAME + "ProvedB.solution.ndjson"
SOURCE = "1f5db0c4b60c98dcf3234e2df9cbca36893712fb734c7824cb16da05e023b185"
PROOF = "70c71263e83d469882fc3a808d77fce90bc85d1aa380342df7e013045f2d4fd8"


def prepare(cache):
    cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=cache) as temp:
        for filename, url, digest, packed in [
            (NAME + ".lean", "projects/" + PROJECT + "logs/" + NAME + ".lean", SOURCE, False),
            (EXPORT, "exports/" + PROJECT + EXPORT + ".zst", PROOF, True),
        ]:
            path = cache / filename
            if path.exists():
                runner.check(path, digest)
                continue
            tmpfile = Path(temp) / filename
            download = Path(temp) / "solution.zst" if packed else tmpfile
            with urlopen(runner.MIT + url, timeout=300) as stream, download.open("wb") as out:
                copyfileobj(stream, out, 2**20)
            if packed:
                run(["zstd", "-dq", str(download), "-o", str(tmpfile)], check=True)
            runner.check(tmpfile, digest)
            tmpfile.rename(path)
    return cache / EXPORT


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--jobs", type=int, default=12)
    args = ap.parse_args()
    if args.jobs < 1:
        ap.error("jobs must be positive")
    runner.NAMES[NAME] = ["AbcInequalityRelativeProofB.theoremProved"]
    runner.replay(prepare(args.cache), NAME, args.jobs)
