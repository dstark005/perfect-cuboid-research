\\ analytic rank of E12/E13/E23 factors with 45..52-bit conductors at unsettled fibres (Kolyvagin: L(E,1) != 0 => rank 0 => rank-0 quotient kill after the torsion check)
default(parisizemax, 16000000000);
{
L = readstr("anrank_big3_sh1.txt");
for(i = 1, #L, my(v = strsplit(L[i], " "), s = v[1], fac = v[2], t = eval(s), a = (1-t^2)/(1+t^2), b = 2*t/(1+t^2), u = a*b, E, r, Om);
  E = if(fac == "E12", ellinit(ellfromeqn(('l^2-1)*(1+2*u*'l) - 'y^2)), if(fac == "E13", ellinit(ellfromeqn(('l^2-1)*'l*('l+2*u) - 'y^2)), ellinit(ellfromeqn((1+2*u*'l)*'l*('l+2*u) - 'y^2))));
  E = ellminimalmodel(E);
  print("t=", s, " ", fac, " N bits ", #binary(ellglobalred(E)[1]), " root number ", ellrootno(E), " start"); 
  r = ellanalyticrank(E, 1e-6); Om = E.omega[1] * if(E.disc > 0, 2, 1);
  print("t=", s, " ", fac, " analytic rank ", r[1], " L^(r)(1)/r!=", r[2], " L(1)/Omega~", bestappr(r[2]/Om, 10000), if(r[1] == 0, " ANRANK0", "")));
print("DONE");
}
\q
