#!/bin/bash
cd ~/dc20260911
mkdir -p work
nohup ./bin/dcscan "3,5,7,11,43,53,109,409,13,17,19,23,29" --threads 44 --top 24 --tag r13_matson_nested > work/r13_matson.json 2> work/r13_matson.err &
echo started $!
