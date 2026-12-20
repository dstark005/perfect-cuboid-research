\\ rank sieve for E_q : y^2 = x(x-(s^2-r^2)^2)(x-(s^2+r^2)^2),  q=r/s odd coprime, r<s
\\ usage: gp -q -f ranksieve.gp   with SLO,SHI,OUT set via environment (read below)
SLO=eval(getenv("SLO")); SHI=eval(getenv("SHI")); OUT=getenv("OUT");
f=fileopen(OUT,"w");
for(s=SLO,SHI, if(s%2==0,next);
 for(r=1,s-1, if(r%2==0,next); if(gcd(r,s)!=1,next);
  m=s^2-r^2; n=s^2+r^2;
  E=ellinit([0,-(m^2+n^2),0,m^2*n^2,0]);
  v=ellrank(E);
  filewrite(f,Str(r," ",s," ",v[1]," ",v[2]));
 );
);
fileclose(f);
quit
