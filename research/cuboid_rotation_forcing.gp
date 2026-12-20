\\ PARI controls for the new rational-half criterion. Neither is a cuboid.
checkhalf(t,P,expected) = {
  my(d=1+4*t^2, E=ellinit([0,-1-d,0,d,0]), T=elltors(E), r=ellrank(E));
  if(!ellisoncurve(E,P) || ellorder(E,P)!=0, error("row point"));
  if(!issquare(P[1]) || issquare(P[1]-1), error("row classes"));
  if(r[1]!=1 || r[2]!=1 || T[1]!=expected, error("rank or torsion"));
  if(expected==8,
     my(H=T[3][1]);
     if(ellmul(E,H,2)!=[d,0] || issquare(H[1]),error("half")));
  print("t=",t," row=",P," rank bounds=",[r[1],r[2]]," torsion=",T);
}
checkhalf(15/16,[16,105/2],8);
checkhalf(12/25,[49/25,168/625],4);
