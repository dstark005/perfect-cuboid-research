"""Read-only inventory of the two original archives, excluding installed dependencies."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import os
import re
from sys import argv

base = Path.home()
roots = list(base.glob("cuboid_*"))
if argv[1:] == ["wsl"]:
    roots += [base/x for x in ["perfect_cuboid_1000","pc1000","cnsieve","ugsieve"]]
elif argv[1:] == ["z840"]:
    roots += [base/x for x in ["pc1000","trackF","trackB","kroute","kroute_out","nmsearch",
        "witness","cnsieve","qc_out","QC_bielliptic","twocover-descent","pcenum_run"]]
else:
    raise SystemExit("Use wsl or z840 on the corresponding host.")
extensions = set("md txt gp py sage cpp cu c tex rst lean m h hpp ipynb sh yaml yml".split())
pattern = re.compile(rb"\b(?:thm|theorem|lemma|proposition)[\s_.*:=\-]{0,8}([DF])(?:[0-9]*)(?:\b|_)", re.I)
tracks = re.compile(rb"\btrack[\s_.*:=\-]{0,8}([DF])(?:\b|_)", re.I)
exclude = {"venv",".git","__pycache__","node_modules",".venv","site-packages"}
seen, count = set(), Counter()
matches = set()
print("Archive",argv[1],"under",base)
print("Root | nondependency files | scanned source/text files <=3MB | source manifest SHA256")
for root in sorted(roots):
    if not root.is_dir():
        continue
    manifest = sha256()
    files = sources = 0
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(name for name in ds if name not in exclude)
        files += len(fs)
        for name in sorted(fs):
            if name.rsplit(".",1)[-1].lower() not in extensions:
                continue
            path = Path(d)/name
            if path.is_symlink() or not path.is_file() or path.stat().st_size>3000000:
                continue
            data = path.read_bytes()
            sources += 1
            key = sha256(data).digest()
            manifest.update(str(path.relative_to(root)).encode()+b"\0"+key)
            if key in seen:
                continue
            seen.add(key)
            for label, regex in [("theorem",pattern), ("track",tracks)]:
                for letter in set(m.upper().decode() for m in regex.findall(data)):
                    matches.add((label,letter,str(path.relative_to(base))))
                    count[label+letter] += 1
    print(root.name,files,sources,manifest.hexdigest())
print("Unique source/text hashes",len(seen),"matching documents",dict(count))
for label, letter, name in sorted(matches)[:60]:
    print(label,letter,name)
