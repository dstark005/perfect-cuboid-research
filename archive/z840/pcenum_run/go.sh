#!/bin/bash
cd $HOME/pcenum_run
nohup nice -n 19 ./pcenum 100000000 100 --threads 10 > pcenum_A1e8.out 2> pcenum_A1e8.err &
echo started $!
