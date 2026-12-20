#!/usr/bin/env bash
SHI=${1:-120}; W=${2:-36}; OUT=${3:-$HOME/nmsearch/rank}
mkdir -p "$OUT"; cd "$HOME/nmsearch"
STEP=$(( (SHI + W - 1) / W ))
for i in $(seq 0 $((W-1))); do
  LO=$(( 3 + i*STEP )); [ $((LO % 2)) -eq 0 ] && LO=$((LO+1))
  HH=$(( 3 + (i+1)*STEP - 1 )); [ $HH -gt $SHI ] && HH=$SHI
  [ $LO -gt $SHI ] && break
  printf 'f=fileopen("%s/r_%d.txt","w");forstep(s=%d,%d,2,forstep(r=1,s-1,2,if(gcd(r,s)==1,m=s^2-r^2;n=s^2+r^2;E=ellinit([0,-(m^2+n^2),0,m^2*n^2,0]);v=ellrank(E);filewrite(f,Str(r," ",s," ",v[1]," ",v[2])))));fileclose(f);quit\n' "$OUT" "$i" "$LO" "$HH" > "$OUT/w_$i.gp"
  nohup nice -n 5 /usr/bin/gp -q -f "$OUT/w_$i.gp" > "$OUT/log_$i.txt" 2>&1 &
done
echo "launched, s<=$SHI"
