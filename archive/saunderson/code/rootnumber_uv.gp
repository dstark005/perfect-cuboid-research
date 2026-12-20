/* rootnumber_uv.gp — compute w(E_uV) and the conductor for each (m,n).
   Reads lines "m n" from the file named in argv[1]. Prints "m n w cond".
   E_uV quartic:  y^2 = (V2^2 x^2 + 4(U2^2 - V2^2)) (W2^2 x^2 - 4 V2^2),
   U2=m^2-n^2, V2=2mn, W2=m^2+n^2.  x,y are the default GP symbols.
   ellrootnumber(E) = [w, cond]; w is the global root number (+1/-1, isogeny
   invariant).  Rigorous fact: w=-1  =>  L(E,1)=0  =>  the L-ratio / rank-0
   method can NEVER eliminate that fiber.  Light computation (conductor +
   local factors, NO L-ratio), small stack, safe while the 6GB worker runs. */
default(parisize, "1000000000")   /* 1GB */
{
  A = getargs();
  if(#A < 2, print("usage: gp rootnumber_uv.gp <inputfile>"); quit(1));
  F = A[2];
  line = readline(F);
  while(line != "",
    v = Strtovec(line);
    m = v[1]; n = v[2];
    U2 = m^2 - n^2; V2 = 2*m*n; W2 = m^2 + n^2;
    f = (V2^2 * x^2 + 4*(U2^2 - V2^2)) * (W2^2 * x^2 - 4*V2^2);
    E = ellinit(ellfromeqn(y^2 - f));
    rn = ellrootnumber(E);
    wr = real(rn[1]);
    w  = if(abs(wr - 1) < 1e-6, 1, if(abs(wr + 1) < 1e-6, -1, wr));
    print(m, " ", n, " ", w, " ", rn[2]);
    line = readline(F);
  )
}
