\\ Run with gp -fq cuboid_archive_rank.gp. These are cross-checks.
control(E,rankbound,torder) = {
  my(r=ellrank(E),T=elltors(E));
  if(r[1]!=rankbound || r[2]!=rankbound || T[1]!=torder,error("control failed"));
  print("  rank ",r[1..2]," torsion ",T[2],"  model ",E[1..5]);
}
fiber(m,n,expected) = {
  my(u=(m^2-n^2)^2,v=(2*m*n)^2,w=(m^2+n^2)^2);
  my(k=[(v*(x-1)^2+4*u*x)*(w*(x-1)^2+4*u*x),
        (v*x^2+4*(u-v))*(w*x^2-4*v),(v*x^2+4*u)*(w*x^2+4*u)]);
  my(t=[2,8,4]);
  print("Fiber ",[m,n]," in PQ, plus, minus order");
  for(j=1,3,control(ellinit(ellfromeqn(y^2-k[j])),expected[j],t[j]));
}
fiber(2,1,[1,0,0]);
fiber(4,1,[1,1,0]);
fiber(5,2,[2,1,1]);
fixed(a,b) = {
  my(E=ellinit([0,a,0,b,0]));
  control(E,0,8);
  if(ellcard(E,5)!=8 || ellcard(E,7)!=8,error("reduction count"));
  print("  reduction orders at 5,7 are 8,8. Affine list ",ellratpoints(E,100));
}
fixed(-7,12);
fixed(10,9);
E3=ellinit([0,-5,0,4,0]);
control(E3,0,4);
if(ellcard(E3,5)!=8 || ellcard(E3,7)!=8,error("third reduction count"));
print("  reduction orders at 5,7 are 8,8. Affine list ",ellratpoints(E3,100));
print("All rank controls passed.");
