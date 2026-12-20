/* Reduce an effective bound for fully balanced Gaussian allocations on a
   finite prime set. The default is the five-prime size-inequality example.
   Run with gp -q research/fixed_support_lattice.gp </dev/null, or assign
   cuboid_primes in GP before reading the file. Set cuboid_exceptions to
   the indices of primes forming one synchronized exceptional group. */

check(condition, message) = if(!condition, error(message));

sqrt_minus_one(p,k) = {
  my(r = lift(sqrt(Mod(-1,p))), m = p);
  for(j=1,k-1,
    r += m * lift(Mod(-(r^2+1)/m,p) / Mod(2*r,p));
    m *= p
  );
  check(r^2 % m == m-1, "square root of -1");
  Mod(r,m);
};

split_prime(q) = {
  forstep(a=1,sqrtint(q),2,
    if(issquare(q-a^2,&b), return([a,b]))
  );
  error("split prime expected");
};

minimum_gram_schmidt_square(basis) = {
  my(n = matsize(basis)[2], orthogonal = vector(n), squares = vector(n));
  for(j=1,n,
    my(v = basis[,j]);
    for(i=1,j-1, v -= (v~ * orthogonal[i] / squares[i]) * orthogonal[i]);
    orthogonal[j] = v;
    squares[j] = v~ * v
  );
  vecmin(squares);
};

/* A necessary congruence at p is sum(c_q*b_q) = 0 modulo p^(k-1).
   The vector b is nonzero and its components are bounded by twice the
   current whole-prime-power exponent bound. */
rotation_lattice(p,k,splits,scales) = {
  my(n = #splits, m = p^k, ii = sqrt_minus_one(p,k));
  my(generator = Mod(1+p,m), order = p^(k-1));
  my(residues = vector(n,j,((splits[j][1]+ii*splits[j][2])/(splits[j][1]-ii*splits[j][2]))^(p-1)));
  my(coeffs = vector(n,j,znlog(residues[j],generator,order)));
  check(generator^order == 1 && generator^(order/p) != 1, "order of log base");
  for(j=1,n, check(type(coeffs[j]) == "t_INT" && generator^coeffs[j] == residues[j], "rotation log"));
  my(g = gcd(concat(coeffs,[order])));
  my(modulus = order/g, reduced = coeffs/g);
  if(modulus == 1, return(matdiagonal(scales)));
  my(perm = vecsort(vector(n,j,gcd(reduced[j],modulus)),,1));
  my(c = vecextract(reduced,perm), basis = matid(n));
  check(gcd(c[1],modulus) == 1, "local pivot");
  basis[1,1] = modulus;
  for(j=2,n, basis[1,j] = lift(Mod(-c[j],modulus)/Mod(c[1],modulus)));
  check(c*basis % modulus == vector(n), "congruence lattice");
  check(abs(matdet(basis)) == modulus, "index of kernel");
  basis = matdiagonal(vecextract(scales,perm))*basis;
  my(U = qflll(basis));
  check(abs(matdet(U)) == 1, "unimodular basis reduction");
  basis*U;
};

local_precision(p,splits,bounds) = {
  my(n = #splits, k = 2, volume = prod(j=1,#bounds,4*bounds[j]+1));
  my(common = lcm(2*bounds), scales = vector(n,j,common/(2*bounds[j])));
  while(p^k < volume, k++);
  while(minimum_gram_schmidt_square(rotation_lattice(p,k,splits,scales)) <= n*common^2, k++);
  while(k > 2 && minimum_gram_schmidt_square(rotation_lattice(p,k-1,splits,scales)) > n*common^2, k--);
  k;
};

precision_at_index(primes,bounds,i) = {
  if(bounds[i] == 0, return(1));
  my(active = select(j -> j != i && bounds[j] > 0, [1..#primes]));
  if(#active == 0, return(1));
  local_precision(primes[i],apply(split_prime,vecextract(primes,active)),vecextract(bounds,active));
};

yu_constant(primes) = {
  my(n = #primes - 1, P = vecmax(primes));
  19*(1600*(n+1))^(n+1)*P*(6+logint(2*n,2))*(1+logint(P,2))^n;
};

initial_exponent_bound(primes,exceptional) = {
  my(C = yu_constant(primes), multiplier = 2);
  if(exceptional,
    C = 2*C*(#primes-1)*(1+logint(vecmax(primes),2))+2;
    multiplier = 1
  );
  my(bound = (3*C)^2);
  while(1,
    my(refined = C * (1+logint(8*bound,2))\multiplier);
    if(refined >= bound, return(bound));
    bound = refined
  );
};

exception_cap(primes,bounds,exceptions,i) = {
  my(log_content_bound = sum(j=1,#primes,
    if(setsearch(exceptions,j),0,bounds[j]*(1+logint(primes[j],2)))));
  if(log_content_bound < 4096,
    my(content = prod(j=1,#primes,if(setsearch(exceptions,j),1,primes[j]^bounds[j])));
    return(logint(6*content^4,primes[i]))
  );
  (3+4*log_content_bound)\logint(primes[i],2);
};

verify_lattice(primes,exceptions) = {
  check(#primes >= 2 && #Set(primes) == #primes, "distinct prime support");
  for(i=1,#primes, check(primes[i] % 4 == 1 && isprime(primes[i]), "split prime support"));
  for(j=1,#exceptions, check(1 <= exceptions[j] && exceptions[j] <= #primes, "valid exception index"));
  exceptions = Set(exceptions);
  my(bound = initial_exponent_bound(primes,#exceptions), bounds = vector(#primes,i,bound));
  print("Allowed primes: ", primes);
  if(#exceptions, print("Synchronized exceptional primes: ", vecextract(primes,exceptions)));
  print("Initial effective exponent bound: ", bound);
  while(vecmax(bounds) > 0,
    my(precisions = vector(#primes,i,if(setsearch(exceptions,i),0,precision_at_index(primes,bounds,i))));
    my(refined = vector(#primes,i,if(setsearch(exceptions,i),bounds[i],min(bounds[i],(precisions[i]-1)\2))));
    for(j=1,#exceptions,
      my(i=exceptions[j]);
      refined[i] = min(refined[i],exception_cap(primes,refined,exceptions,i))
    );
    print("Local precisions: ", precisions, ", exponent bounds: ", refined);
    if(refined == bounds, break);
    bounds = refined
  );
  print("Final effective exponent bounds: ", bounds);
};

if(type(cuboid_primes) != "t_VEC", cuboid_primes = [5,13,17,29,37]);
if(type(cuboid_exceptional) != "t_INT", cuboid_exceptional = 0);
if(type(cuboid_exceptions) != "t_VEC", cuboid_exceptions = if(cuboid_exceptional,[cuboid_exceptional],[]));
iferr(verify_lattice(cuboid_primes,cuboid_exceptions), E, print(E); quit(1));
