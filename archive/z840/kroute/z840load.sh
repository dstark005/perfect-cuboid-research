#!/bin/bash
uptime | sed "s/.*average: //"; echo "gp procs: $(pgrep -xc gp)  python findgen: $(pgrep -fc "python h2_findgen.py")"; free -g | sed -n 2p
