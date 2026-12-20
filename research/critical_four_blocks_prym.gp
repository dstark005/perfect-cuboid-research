/* Exact upper bound for the Mordell-Weil rank of the Prym Jacobian.
   Run with gp -q research/critical_four_blocks_prym.gp </dev/null. */

check(condition, message) = if(!condition, error(message));

Q1 = [1,0,0;0,4,0;0,0,0];
Q2 = [0,0,0;0,-1,0;0,0,1];
Q3 = [-1,0,1;0,-4,0;1,0,0];
sextic = -matdet(Q1 + 2*t*Q2 + t^2*Q3);
f1 = x^2 + x - 4;
f2 = x^3 - 4*x + 4;
f = f1*f2;

/* The factors are irreducible and give the two number fields in the
   odd-degree Kummer algebra. Certification removes the GRH assumption. */
B = [bnfinit(f1), bnfinit(f2)];
kummer_roots = [Mod(x,f1), Mod(x,f2)];
torsion = [Mod(f2,f1), Mod(f1,f2)];

multiply_pair(a,b) = vector(2,i,a[i]*b[i]);

same_local_class(a,b,p,places) = {
  my(c = vector(2,i,a[i]/b[i]));
  for(i=1,2,
    if(p == 0,
      if(vecmin(nfeltsign(B[i],c[i])) < 0, return(0)),
      for(j=1,#places[i], if(!nfislocalpower(B[i],places[i][j],c[i],2), return(0)))
    )
  );
  1;
};

in_local_group(a, group, p, places) = {
  for(i=1,#group, if(same_local_class(a,group[i],p,places), return(1)));
  0;
};

include_local_class(group, a, p, places) = {
  if(in_local_group(a,group,p,places), return(group));
  concat(group, apply(g -> multiply_pair(g,a), group));
};

local_square(a,p) = {
  if(p == 0, return(a > 0));
  my(v = valuation(a,p), u = a/p^v);
  if(v % 2, return(0));
  if(p == 2, lift(Mod(u,8)) == 1, kronecker(lift(Mod(u,p)),p) == 1);
};

local_group(p, places, abscissas) = {
  my(group = include_local_class([[1,1]],torsion,p,places));
  for(i=1,#abscissas,
    my(a = abscissas[i], y2 = subst(f,x,a));
    check(y2 && local_square(y2,p), "certified local point");
    group = include_local_class(group,[a-kummer_roots[1],a-kummer_roots[2]],p,places)
  );
  group;
};

S = [2,11,17];
local_places = vector(#S,j,vector(2,i,idealprimedec(B[i],S[j])));
global_classes(i) = {
  my(places = concat(vector(#S,j,local_places[j][i])));
  my(generators = concat([-1,B[i].fu[1]],bnfsunit(B[i],places)[1]));
  my(classes = [Mod(1,B[i].pol)]);
  for(j=1,#generators,
    my(g = Mod(lift(generators[j]), B[i].pol));
    classes = concat(classes, apply(c -> c*g, classes))
  );
  classes;
};

verify_prym() = {
  check(4*(-x/2)^6*subst(sextic,t,-2/x) == f, "Prym model substitution");
  check(poldisc(f) == -47872, "bad primes");
  check(factor(f)[,1] == [f1,f2]~, "factorization of the Kummer algebra");
  for(i=1,2, check(bnfcertify(B[i]) && B[i].no == 1, "certified class number one"));

  /* Only square classes of S-units can be in the image of J(Q)/2J(Q).
     Keep the square-norm classes and test the four local Kummer images. */
  my(classes = vector(2,i,global_classes(i)), candidates = List());
  for(i=1,#classes[1], for(j=1,#classes[2],
    my(a = classes[1][i], b = classes[2][j]);
    if(issquare(norm(a)*norm(b)), listput(candidates,[a,b]))
  ));
  print("Square-norm S-unit classes: ", #candidates);

  /* J(R)/2 has order 2. Over Q_p the number of irreducible factors is 3,
     so J(Q_p)[2] has order 4. At p=2 multiply by 2^genus = 4. Finding this
     many distinct classes certifies the whole local image. */
  my(abscissas = [[],[-37,-33,-24],[-46],[-48,-47]], expected = [2,16,4,4]);
  for(j=1,4,
    my(p = if(j == 1,0,S[j-1]), places = if(j == 1,[[],[]],local_places[j-1]));
    if(j > 1, check(#places[1] + #places[2] == 3, "three local factors"));
    my(group = local_group(p,places,abscissas[j]));
    check(#group == expected[j], "full local Kummer image");
    candidates = select(c -> in_local_group(c,group,p,places),Vec(candidates));
    print("Place ", p, ", local image ", #group, ", surviving classes ", #candidates)
  );
  check(#candidates == 2, "two surviving classes");
  print("Survivors: ", candidates);

  /* Prime-to-p rational torsion injects on reduction at the good prime p. */
  my(orders = vector(3,i,subst(hyperellcharpoly(Mod(1,[3,5,7][i])*f),x,1)));
  check(orders == [10,16,36], "orders at good primes");
  print("Orders of the reduced Jacobians at 3, 5 and 7: ", orders);
  print("Rank zero and rational Jacobian of order two.");
};

iferr(verify_prym(), E, print(E); quit(1));
