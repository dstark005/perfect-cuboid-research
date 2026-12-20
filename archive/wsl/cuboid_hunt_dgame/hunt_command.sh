#!/usr/bin/env bash
D=/home/researcher/cuboid_hunt_dgame
cd $D && ulimit -v 4000000 && exec python3 -B hunt_loop.py --base $D/hunt_far_dgame --band far_dgame --lo 9007199254740992 --hi 1000000000000000000 --cpus 1,9 --mode 4 --binary $D/hunt256 --seeds $D/data/hunt_seeds.json --rathbun-keys $D/data/rathbun_keys.json --hours 24 --W 3 --budget 300000000 --champion $D/CHAMPION.json --arms random:0.05,smooth:0.10,seedpattern:0.15,mutate:0.25,evolved:0.45 --seed 291 >> $D/hunt_far_dgame/hunt.log 2>&1
