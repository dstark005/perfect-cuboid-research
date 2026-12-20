"""Replay the rational abc export. Uses the same checker as replay_cutoff.py.

See https://math.mit.edu/~drew/alpoge-anon-claude/project-11/
for target, challenge comparison and uncompressed solution hash.
"""
from argparse import ArgumentParser
from pathlib import Path
import replay_cutoff as runner


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--jobs", type=int, default=12)
    args = ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    name = "AbcInequalityRationals"
    runner.NAMES[name] = ["w072955.w765667"]
    runner.TARGETS[name] = (
        "11",
        "3272d992967acfe7799c9d401e6b77ae1fe6ff5dc43827cfd61ddfb9d7e8f1af",
        "ff171433d3f76546656ddf368168fb4e3dfb924f64850b4b9a9d4ae53bb7b24d",
    )
    runner.replay(runner.prepare(args.cache, name), name, args.jobs)


if __name__ == "__main__":
    main()
