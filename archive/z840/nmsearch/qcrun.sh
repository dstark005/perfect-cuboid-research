#!/usr/bin/env bash
W=${1:-24}; OUT=${2:-$HOME/nmsearch/qc}
mkdir -p "$OUT"; cd "$HOME/nmsearch"
N=$(wc -l < rk2list.txt); STEP=$(( (N + W - 1) / W ))
for i in $(seq 0 $((W-1))); do
  A=$(( i*STEP + 1 )); B=$(( (i+1)*STEP ))
  [ $A -gt $N ] && break
  sed -n "${A},${B}p" rk2list.txt > "$OUT/in_$i.txt"
  { echo 'f=fileopen("'"$OUT"'/o_'"$i"'.txt","w");'
    while read r s; do
      n=$(( 2*r*s )); d=$(( r*r + s*s ))
      echo "r=$r;s=$s;A=s^2+r^2;C=s^2-r^2;B=r*s;EF=ellinit(ellfromeqn(y^2-(A^2*B^2*x^4+C^4*x^2-4*C^4)));EF=ellminimalmodel(EF);vF=ellrank(EF);g=gcd($n,$d);nn=$n/g;dd=$d/g;A2=dd^2+nn^2;C2=dd^2-nn^2;EP=ellinit([0,-(C2^2+A2^2),0,C2^2*A2^2,0]);vP=ellrank(EP);filewrite(f,Str(r,\" \",s,\" \",vF[1],\" \",vF[2],\" \",vP[1],\" \",vP[2]));"
    done < "$OUT/in_$i.txt"
    echo 'fileclose(f);quit'; } > "$OUT/w_$i.gp"
  nohup nice -n 10 /usr/bin/gp -q -f "$OUT/w_$i.gp" > "$OUT/log_$i.txt" 2>&1 &
done
echo "launched QC-criterion sweep over the rank>=2 moduli"
