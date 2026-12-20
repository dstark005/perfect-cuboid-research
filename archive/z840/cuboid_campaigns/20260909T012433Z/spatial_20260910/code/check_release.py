#!/usr/bin/env python3
"""Check the installed research source and immutable scientific inputs."""
import hashlib
import json
from pathlib import Path
import sys

manifest = Path(sys.argv[1]).resolve()
release = json.loads(manifest.read_text())
for item in release['files']:
    path = Path(item['path'])
    if not path.is_absolute():
        path = manifest.parent / path
    if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
        raise SystemExit('Spatial research release check failed: ' + str(path))
print('Spatial research release pins verified', flush=True)
