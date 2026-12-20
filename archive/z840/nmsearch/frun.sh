#!/usr/bin/env bash
SHI=${1:-100}; W=${2:-20}; OUT=${3:-$HOME/nmsearch/frank}
mkdir -p "$OUT"; cd "$HOME/nmsearch"
STEP=$(( (SHI + W - 1) / W ))
for i in $(seq 0 $((W-1))); do
  LO=$(( 3 + i*STEP )); [ $((LO % 2)) -eq 0 ] && LO=$((LO+1))
  HH=$(( 3 + (i+1)*STEP - 1 )); [ $HH -gt $SHI ] && HH=$SHI
  [ $LO -gt $SHI ] && break
  printf 'f=fileopen("%s/f_%d.txt","w");forstep(s=%d,%d,2,forstep(r=1,s-1,2,if(gcd(r,s)==1,A=s^2+r^2;C=s^2-r^2;B=r*s;E=ellfromeqn(y^2-(A^2*B^2*x^4+C^4*x^2-4*C^4));E=ellinit(E);E=ellminimalmodel(E);v=ellrank(E);t=elltors(E)[1];filewrite(f,Str(r," ",s," ",v[1]," ",v[2]," ",t)))));fileclose(f);quit\n' "$OUT" "$i" "$LO" "$HH" > "$OUT/w_$i.gp"
  nohup nice -n 10 /usr/bin/gp -q -f "$OUT/w_$i.gp" > "$OUT/log_$i.txt" 2>&1 &
done
echo "launched F_q rank/torsion sweep s<=$SHI"
