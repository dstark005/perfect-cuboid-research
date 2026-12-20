#!/bin/bash
# workstation Zen 5: untimed PARI ellheegner attempt on (44,17) E1 (N=1.4e13, predicted hhat ~90 Sage-normalized); memory-capped via ulimit
mkdir -p ~/cuboid_ryzen/heegner; cd ~/cuboid_ryzen/heegner
cat > e1_44_17.gp <<'GP'
default(parisizemax, 6000000000);
E=ellinit([0, -93529981249520, 0, -700104715783325573759926272, 34001914845812695052726396432148483538944]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
GP
(ulimit -v 9000000; nohup nice -n 5 gp -q -s 500000000 -f e1_44_17.gp > e1_44_17.log 2>&1 &)
sleep 3; pgrep -fc "gp -q -s 500000000"; head -c 300 e1_44_17.log
