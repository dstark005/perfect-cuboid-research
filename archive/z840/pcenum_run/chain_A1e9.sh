#!/bin/bash
cd ~/pcenum_run
# wait for the U=200 job (pid 3148340) to finish, then run A=1e9 for the 2040 directions with u<=100.
# RAM: spf + Gaussian tables ~ 3 x 4 x 1.42e9 B = 17 GB -- fine on the Z840 (188 GB), NOT on workstation.
while [ -d /proc/3148340 ]; do sleep 60; done
nohup nice -n 10 ./pcenum 1000000000 100 --threads 40 > pcenum_A1e9_U100.out 2> pcenum_A1e9_U100.err &
echo "started A=1e9 U=100 pid $! at $(date -u)" >> chain.log
