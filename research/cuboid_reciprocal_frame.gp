\\ A failed center with infinitely many symmetric pairs. No cuboid is assumed.
check_center() = {
  my(a=25/24,A=4*a^2+2,E=ellinit([0,A,0,1,0]),P=[2/3,35/18]);
  my(Q,w,z,u,v,x,y);
  if(!ellisoncurve(E,P) || ellorder(E,P)!=0, error("infinite order"));
  if(!issquare(numerator(4*a)) || issquare(1+a^2),error("center"));
  print("center ",a,"  1+a^2 = ",1+a^2,"  point ",P,"  order infinite");
  print("torsion ",elltors(E),"  rank bounds ",ellrank(E)[1..2]);
  for(i=1,12,
    Q=ellmul(E,P,i); w=Q[1]; z=Q[2];
    u=(z+2*a*w)/(w+1); v=(z-2*a*w)/(w+1);
    x=(u-1/u)/2; y=(1/v-v)/2;
    if(!issquare(1+x^2)||!issquare(1+y^2)||x+y!=2*a,error("pair"));
    if(i<=3,print(i,"P gives ",[x,y])));
  print("12 multiples checked");
}
check_center();
