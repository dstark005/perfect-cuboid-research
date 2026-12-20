twist_library_only = 1;
read("gaussian_twist_ranks.gp");

gaussian_square_root(z) = {
  my(a = real(z), b = imag(z), radius, u);
  if(b == 0,
    if(issquare(a, &u), return([u]));
    if(issquare(-a, &u), return([I*u]));
    return([]);
  );
  if(!issquare(a^2 + b^2, &radius) || !issquare((radius + a)/2, &u), return([]));
  [u + I*b/(2*u)];
}

elliptic_half(E, P, n) = {
  if(P == [0], return([[0]]));
  my(x = P[1], y = P[2], a = gaussian_square_root(x));
  my(b = gaussian_square_root(x - n), c = gaussian_square_root(x + n));
  if(!#a || !#b || !#c, return([]));
  a = a[1]; b = b[1]; c = c[1];
  if(a*b*c != -y, a = -a);
  my(s = a*b + a*c + b*c, Q = [x + s, -y - (a + b + c)*s]);
  if(!ellisoncurve(E, Q) || ellmul(E, Q, 2) != P, error("invalid computed half ", [n, P, Q]));
  [Q];
}

binary_sums(E, generators) = {
  my(points = [[0]]);
  for(j = 1, #generators,
    my(translates = apply(P -> elladd(E, P, generators[j]), points));
    points = concat(points, translates);
  );
  points;
}

point_classes(P, n) = {
  if(P == [0], return([1, 1]));
  my(x = P[1]);
  [if(x == 0, 1, x), if(x == -n, 2, x + n)];
}

same_class(a, b) = #gaussian_square_root(a/b) != 0;

has_pair(classes, target) = {
  for(j = 1, #classes,
    if(same_class(target[1], classes[j][1]) && same_class(target[2], classes[j][2]), return(1));
  );
  0;
}

kummer_image(n) = {
  my(E = ellinit([-n^2, 0]), bounds = ellrank(E, 1));
  if(bounds[2] != #bounds[4] || !#torsion_four_certificate(n), return([]));
  my(basis = if(#bounds[4], ellsaturation(E, bounds[4], 3), []));
  my(imag_basis = apply(P -> [-P[1], I*P[2]], basis));
  my(gens = concat(concat(basis, imag_basis), [[0, 0], [n, 0]]));
  my(reps = binary_sums(E, gens), generators = List(gens), classes = [[1, 1]]);
  for(j = 1, #reps,
    my(half = elliptic_half(E, reps[j], n));
    if(#half, listput(generators, half[1]));
  );
  for(j = 1, #generators,
    my(value = point_classes(generators[j], n));
    if(!has_pair(classes, value),
      classes = concat(classes, apply(pair -> [value[1]*pair[1], value[2]*pair[2]], classes));
    );
  );
  if(#classes != 2^(2*#basis + 2), error("unexpected Kummer image size ", [n, #classes]));
  classes;
}

\\ Put n12 = 2^(1-eta)*m1*m2, n13 = 2^eta*m1*m3, n23 = m2*m3.
\\ The first component must match m2, m3, and 2*m3 respectively.
\\ For the second components, the ratios to their known constants give
\\ the classes of 1-t, t-i, and (1-t)(t-i). Test that compatibility.
profile_kummer_state(images, m1, m2, m3, eta) = {
  my(n12 = 2^(1-eta)*m1*m2, n13 = 2^eta*m1*m3, n23 = m2*m3);
  my(image12 = mapget(images, n12));
  my(image13 = mapget(images, n13));
  my(image23 = mapget(images, n23));
  my(first = select(pair -> same_class(pair[1], m2), image12));
  my(second = select(pair -> same_class(pair[1], m3), image13));
  my(third = select(pair -> same_class(pair[1], 2*m3), image23));
  if((#image12 && !#first) || (#image13 && !#second) || (#image23 && !#third), return(-1));
  if(!#image12 || !#image13 || !#image23, return(0));
  for(j = 1, #first,
    my(B = first[j][2]/n12);
    for(k = 1, #second,
      my(U = second[k][2]/(I*n13*m3), expected = n23*(I-1)*U*B);
      for(l = 1, #third, if(same_class(expected, third[l][2]), return(1)));
    );
  );
  -2;
}

emit_kummer_profile_receipt(queries) = {
  my(images = Map(), profile, state);
  for(j = 1, #queries,
    my(m1 = queries[j][1], m2 = queries[j][2], m3 = queries[j][3], eta = queries[j][4]);
    my(curves = [2^(1-eta)*m1*m2, 2^eta*m1*m3, m2*m3]);
    for(k = 1, #curves,
      my(n = curves[k]);
      if(!mapisdefined(images, n), mapput(images, n, kummer_image(n)));
    );
  );
  for(j = 1, #queries,
    profile = queries[j];
    state = profile_kummer_state(images, profile[1], profile[2], profile[3], profile[4]);
    print(profile[1], ",", profile[2], ",", profile[3], ",", profile[4], ",", state);
  );
}
