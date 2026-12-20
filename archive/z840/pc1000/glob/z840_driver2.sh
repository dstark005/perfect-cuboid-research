#!/bin/bash
# Second Z840 sweep driver: the 402 unsettled (both E_ab factors of positive rank), never-swept fibres with n <= 64; no per-row timeout.
cd ~/pc1000/glob
mkdir -p bnd_out2
cat > run_bnd_z840_u.sh <<'INNER'
#!/bin/bash
cd ~/pc1000/glob
f=bnd_out2/$(echo "$1" | tr "/" "_").out
[ -s "$f" ] && grep -q BOUNDARY "$f" && exit 0
nice -n 5 python3 al_mu4h.py --boundary "$1" > "$f" 2>&1
echo "done $1 $(grep -c FLAG "$f") flags"
INNER
chmod +x run_bnd_z840_u.sh
nohup bash -c 'cat unsettled_unlisted_n64.txt | xargs -P 30 -I{} ./run_bnd_z840_u.sh {} > bnd_z840_u_driver.log 2>&1' > /dev/null 2>&1 &
sleep 3
echo "driver2 launched: workers $(pgrep -f 'al_mu4h.py --boundary' | wc -l) total; rows $(wc -l < unsettled_unlisted_n64.txt); load $(cut -d' ' -f1 /proc/loadavg)"
