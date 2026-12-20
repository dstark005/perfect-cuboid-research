#!/bin/bash
grep -qx "$1" ~/pc1000/glob/settled_rows.txt && { echo "skip settled $1"; exit 0; }
cd ~/pc1000/glob
f=bnd_out/$(echo "$1" | tr "/" "_").out
[ -s "$f" ] && grep -q BOUNDARY "$f" && exit 0
nice -n 5 python3 al_mu4h.py --boundary "$1" > "$f" 2>&1
echo "done $1 $(grep -c FLAG $f) flags"
