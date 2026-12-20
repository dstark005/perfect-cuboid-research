\\ Exact local discriminant checks on known zero-edge parameters.
\\ Each input is [Re(alpha), Im(alpha), Re(beta), Im(beta)].
\\ The conditional height inequality is not used in these calculations.

check_lift(input) = {
  my(nf = nfinit(x^2 + 1), i = Mod(x, x^2 + 1));
  my(alpha = input[1] + i * input[2], beta = input[3] + i * input[4]);
  my(t = alpha / beta, f = 2 * t * (1 - t^4));
  my(F = 2 * alpha * beta * (beta^4 - alpha^4), A, faces);
  if(!issquare(norm(f), &A) || !issquare(norm(F), &faces),
    error("inputs must have square norms"));
  my(odd_support = List(), fac = idealfactor(nf, F));
  for(j = 1, matsize(fac)[1],
    my(p = fac[j, 1][1]);
    if(p != 2 && fac[j, 2] % 2, listput(odd_support, p));
  );
  my(lambda = prod(j = 1, #Set(odd_support), Set(odd_support)[j]));
  my(odd_face_primes = select(p -> p != 2, factor(faces)[, 1]));
  my(face_radical = prod(j = 1, #odd_face_primes, odd_face_primes[j]));

  \\ The polynomial contains both conjugate radicands. Adjoining a root
  \\ over Q(i) and then sqrt(A) yields the entire joint field.
  my(polynomial = x^8 - trace(f) * x^4 + A^2);
  my(factors = factor(polynomial)[, 1], minimal = factors[1]);
  my(field = polcompositum(x^2 + 1, minimal)[1]);
  my(rootA);
  if(!issquare(A, &rootA), field = polcompositum(field, x^2 - A)[1]);
  my(degree = poldegree(field), discriminant = abs(nfdisc(field)));
  my(discriminant_factors = factor(discriminant));
  if(degree > 16 || discriminant^4 > (2^20 * lambda * face_radical^2)^degree,
    error("joint field exceeded its degree or root-discriminant budget"));
  for(j = 1, matsize(discriminant_factors)[1],
    my(p = discriminant_factors[j, 1], val = discriminant_factors[j, 2]);
    if(p != 2,
      if(faces % p || 4 * val > if(lambda % p, 2, 3) * degree,
        error("odd-prime discriminant exceeded its budget"));
    );
  );
  print("input=", input, " degree=", degree, " lambda=", lambda,
    " face_product=", faces, " abs_discriminant=", discriminant,
    " disc_factors=", discriminant_factors);
}

check_lift([1, 0, 2, 0]);
check_lift([1, 0, 7, 0]);
check_lift([2, 1, 2, -1]);
check_lift([3, 2, 3, -2]);
