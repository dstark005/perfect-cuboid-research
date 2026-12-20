\\ Verify rank-zero congruent-number exclusions without assuming BSD.
\\ A rank upper bound of zero over Q gives rank zero over Q(i), since the
\\ quadratic twist by -1 of y^2 = x^3 - n^2*x is the same curve over Q.
\\ Good split primes have residue field F_p. For each torsion prime
\\ use only reductions of different residue characteristic.
\\ We only report certificates whose torsion upper bound is exactly four.

torsion_bound(reductions) = {
  my(bound = 0);
  for(i = 1, #reductions, bound = gcd(bound, reductions[i][2]));
  for(i = 1, #reductions,
    my(p = reductions[i][1], exponent = +oo);
    for(j = 1, #reductions,
      if(j != i, exponent = min(exponent, valuation(reductions[j][2], p)));
    );
    bound *= p^(exponent - valuation(bound, p));
  );
  bound;
}

torsion_four_certificate(n) = {
  my(E = ellinit([-n^2, 0]), reductions = List());
  forprime(p = 5, 109,
    if(p % 4 != 1 || n % p == 0, next);
    my(order = ellcard(E, p));
    listput(reductions, [p, order]);
    if(#reductions >= 2 && torsion_bound(reductions) == 4, return(Vec(reductions)));
  );
  [];
}

rank_zero_certificate(n) = {
  if(ellrank(ellinit([-n^2, 0]))[2] != 0, return([]));
  torsion_four_certificate(n);
}

emit_twist_rank_receipt(max_twist) = {
  my(tested = 0, odd_exclusions = List(), even_exclusions = List(), both_exclusions = List());
  forstep(m = 3, max_twist, 2,
    if(!issquarefree(m), next);
    tested++;
    my(odd_certificate = rank_zero_certificate(m));
    my(even_certificate = rank_zero_certificate(2*m));
    if(#odd_certificate, listput(odd_exclusions, m));
    if(#even_certificate, listput(even_exclusions, m));
    if(#odd_certificate && #even_certificate, listput(both_exclusions, m));
  );
  print("largest odd squarefree parameter tested: ", max_twist - 1);
  print("odd squarefree parameters tested, excluding 1: ", tested);
  print("odd rank-zero and torsion-four certificates: ", #odd_exclusions);
  print("doubled rank-zero and torsion-four certificates: ", #even_exclusions);
  print("certificates for both parities: ", #both_exclusions);
  print("odd exclusions: ", Vec(odd_exclusions));
  print("doubled exclusions (before multiplying by 2): ", Vec(even_exclusions));
  print("both exclusions: ", Vec(both_exclusions));
  for(i = 1, #both_exclusions,
    my(m = both_exclusions[i]);
    print("torsion certificate ", m, ": ", rank_zero_certificate(m), " and ", rank_zero_certificate(2*m));
  );
}

if(twist_library_only != 1, emit_twist_rank_receipt(1000));
