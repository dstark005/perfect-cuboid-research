"""Replay the two solution exports cited via Sarsam's Appendix A.

Run with Python 3.10+, zstd and Lean 4.36.0's nanoda_bin on PATH. Allow 8 GiB
of cache space. The two checks concern external theorems only.
"""
from argparse import ArgumentParser
import json
from hashlib import sha256
from pathlib import Path
from subprocess import run
from urllib.request import urlopen
from tempfile import TemporaryDirectory
from shutil import copyfileobj

MIT = "https://math.mit.edu/~drew/alpoge-anon-claude/"
NAMES = {"VojtaConjecture": ["w946862.w765667"],
         "EffectiveMordell": ["w739354.w765667", "w739354.row"]}
# Project, statement digest from Appendix A, uncompressed solution digest from MIT.
TARGETS = {
    "VojtaConjecture": ("06",
        "85338fc1fa5666d25dfffaa21159c13a87d9a3db852a3f4a45e1ea6f7d69fcfd",
        "4ba8fa4e44211345d22cad873fa0b2ec4328d834f0dd2a9702a03e646c8c1eeb"),
    "EffectiveMordell": ("03",
        "ce2d991133cb7bb241af7d03752acc94153e3a9bbf44dcb7d242ba00b6bf226a",
        "10f4be2798eb12a1939f9d185bce245487640894b0983c4562c213988fe0444a"),
}


def check(path, expected):
    digest = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    print(path.name, expected, flush=True)


def prepare(cache, target):
    project, interface, proof = TARGETS[target]
    stem = f"project-{project}/"
    with urlopen(MIT + stem + "logs/" + target + ".lean", timeout=90) as src:
        if sha256(src.read()).hexdigest() != interface:
            raise ValueError("Statement mismatch for " + target)
    print(target + ".lean", interface, flush=True)
    path = cache / (target + "Proved.solution.ndjson")
    if path.exists():
        check(path, proof)
        return path
    with TemporaryDirectory(dir=cache) as tmp:
        packed = Path(tmp) / "export.zst"
        with urlopen(MIT + "exports/" + stem + path.name + ".zst", timeout=300) as src:
            with packed.open("wb") as dest:
                copyfileobj(src, dest, 2**20)
        unpacked = Path(tmp) / path.name
        run(["zstd", "-dq", str(packed), "-o", str(unpacked)], check=True)
        check(unpacked, proof)
        unpacked.rename(path)
    return path


def replay(path, target, jobs):
    with TemporaryDirectory(dir=path.parent) as tmp:
        pp = Path(tmp) / "statement.txt"
        pp.touch()
        config = {
            "export_file_path": str(path.resolve()),
            "permitted_axioms": ["propext", "Classical.choice", "Quot.sound"],
            "unpermitted_axiom_hard_error": True,
            "nat_extension": True, "string_extension": True,
            "num_threads": jobs, "print_success_message": True,
            "pp_declars": NAMES[target], "pp_output_path": str(pp.resolve()),
        }
        cfg = Path(tmp) / "config.json"
        cfg.write_text(json.dumps(config), encoding="utf-8")
        run(["nanoda_bin", str(cfg)], check=True)
        statement = pp.read_text(encoding="utf-8")
        if not all(n in statement for n in NAMES[target]):
            raise ValueError("Missing expected theorem for " + target)
        print(statement, flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--target", choices=TARGETS)
    parser.add_argument("--hash-only", action="store_true")
    parser.add_argument("--con-leche", action="store_true",
                        help="Use con-leche instead. Bundled v4.36.0 runs out of fuel on Vojta.")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("jobs must be positive")
    args.cache.mkdir(parents=True, exist_ok=True)
    for target in ([args.target] if args.target else TARGETS):
        export = prepare(args.cache, target)
        if args.hash_only:
            continue
        if args.con_leche:
            run(["con-leche", "--verified", f"--jobs={args.jobs}", str(export)], check=True)
        else:
            replay(export, target, args.jobs)
