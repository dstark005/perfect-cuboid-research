"""Check the public Lean exports used in the finiteness note.

Requires Python 3.10+, zstd and the con-leche and nanoda_bin executables
from Lean 4.36.0 on PATH. Run outside a source directory with a cache on
a disk with at least 5 GiB free. No theorem sources are compiled here.
"""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from shutil import copyfileobj
from subprocess import run
from urllib.request import urlopen
import json
import tempfile

MIT = "https://math.mit.edu/~drew/vojta/"
REVISION = "d8a83e95f2784780115951f4e26343f0de305676"
RAW = f"https://raw.githubusercontent.com/openai/math/{REVISION}/lean/"
TARGET = "OAI.NumberTheory.Vojta.strong_bombieri_lang"
INTERFACE = "03c54718f7ad5247f78a469b6d5a79346bc9f889d21427e86c32ffe1a0df5ab1"
EXPORTS = {
    "solution": ("TruncatedVojta.solution",
                 "5e2302052e74f7b7ec920746f8953c1704b81e0d7768ae00e7c165c0ad4df240"),
    "challenge": ("TruncatedVojta.challenge",
                  "80060a987509d3abff1a3583b7c50cda88012b8ebdff2a4f139848dfb80254b3"),
    "effective": ("EffectiveVojta.solution",
                  "9f840976159e2ae089ce6363f721b4b7e8baae1444e264986b6b27713f68c758"),
}


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def check_interface():
    for base in (MIT + "logs/", RAW + "ComparatorChallenges/"):
        with urlopen(base + "TruncatedVojta.lean", timeout=90) as r:
            if sha256(r.read()).hexdigest() != INTERFACE:
                raise ValueError("Unexpected statement file from " + base)
    print("Statement files match the pinned SHA-256.", flush=True)


def prepare(cache, name):
    source, expected = EXPORTS[name]
    path = cache / (name + ".ndjson")
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            packed = Path(tmp) / "export.zst"
            with urlopen(MIT + "exports/" + source + ".ndjson.zst", timeout=180) as src:
                with packed.open("wb") as out:
                    copyfileobj(src, out, 2**20)
            tmpout = Path(tmp) / "export.ndjson"
            run(["zstd", "-dq", str(packed), "-o", str(tmpout)], check=True)
            if digest(tmpout) != expected:
                raise ValueError("Download checksum mismatch for " + name)
            tmpout.rename(path)
    if digest(path) != expected:
        raise ValueError("Cache checksum mismatch for " + str(path))
    print(name, expected, flush=True)
    return path


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--hash-only", action="store_true")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("jobs must be positive")
    cache = args.cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    check_interface()
    paths = {name: prepare(cache, name) for name in EXPORTS}
    if args.hash_only:
        return
    # MIT's comparator checks the challenge/solution correspondence.
    # Only proof exports, never the placeholder challenges, go to the checkers.
    for name in ("solution", "effective"):
        run(["con-leche", "--verified", f"--jobs={args.jobs}", str(paths[name])], check=True)
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        pp = Path(tmp) / "theorem.txt"
        pp.touch()
        config = {
            "export_file_path": str(paths["solution"]),
            "permitted_axioms": ["propext", "Classical.choice", "Quot.sound"],
            "unpermitted_axiom_hard_error": True,
            "nat_extension": True, "string_extension": True,
            "num_threads": args.jobs, "print_success_message": True,
            "pp_declars": [TARGET], "pp_output_path": str(pp),
        }
        config_path = Path(tmp) / "nanoda.json"
        config_path.write_text(json.dumps(config), encoding="utf-8")
        run(["nanoda_bin", str(config_path)], check=True)
        statement = pp.read_text(encoding="utf-8")
        if TARGET not in statement or "Set.Finite" not in statement:
            raise ValueError("Expected finiteness theorem absent")
        print(statement)


if __name__ == "__main__":
    main()

