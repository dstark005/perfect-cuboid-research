\\ For m=p/q, scaling the x coordinate by q^4 gives an integral model.
\\ Only rank upper bound zero is counted as a certified exclusion.

face_curve(p, q) = {
  my(A = (p^2 - q^2)^2, B = (p^2 + q^2)^2);
  ellinit([0, -A-B, 0, A*B, 0]);
};

reciprocal_curve(p, q) = {
  my(A = (p^2 - q^2)^2, B = (p^2 + q^2)^2, L = q^4);
  my(F = A*B, G = A*L, H = B*L);
  ellinit([0, -F-G-H, 0, F*G+F*H+G*H, -F*G*H]);
};

only_small_torsion_doubles(E, threshold) = {
  my(torsion = elltors(E), order = torsion[2], gens = torsion[3]);
  for(i=0,order[1]-1,
    my(P = ellmul(E,gens[1],2*i));
    for(j=0,if(#order > 1,order[2]-1,0),
      my(Q = if(#order > 1,elladd(E,P,ellmul(E,gens[2],2*j)),P));
      if(#Q == 2 && Q[1] > threshold, return(0));
    );
  );
  1;
};

check_progression() = {
  my(E = face_curve(2, 1), rank = ellrank(E), T = elltors(E));
  if(rank[2] != 0 || T[1] != 8, error("arithmetic progression verification failed"));
  my(P = [5,20], Q = [0,0]);
  my(points = Set(concat(vector(4, i, ellmul(E, P, i-1)),
                         vector(4, i, elladd(E, Q, ellmul(E, P, i-1))))));
  if(#points != 8 || vecsearch(points,[0]) == 0, error("torsion enumeration incomplete"));
  for(i=1,#points, if(#points[i] == 2 && 0 < points[i][1] && points[i][1] < 1,
    error("unexpected point in interval")));
  print("m=2 rank_bounds=",rank[1..2]," rational_points=", points);
};

scan_face_ratios(limit) = {
  my(total=0, main_excluded=0, reciprocal_excluded=0, positive=0, unresolved=0);
  for(q=1,limit,
    for(p=q+1,(5*q-1)\2,
      if(gcd(p,q) != 1 || p^2 >= 2*p*q+q^2, next);
      total++;
      my(E = ellminimalmodel(face_curve(p,q)), rank = ellrank(E));
      if(rank[2] == 0,
        main_excluded++;
        print("excluded_m=",p/q," quotient=main conductor=",ellglobalred(E)[1]," rank_bounds=",rank[1..2]);
      ,
        my(R = reciprocal_curve(p,q), other_rank=ellrank(ellminimalmodel(R)));
        if(other_rank[2] == 0 && only_small_torsion_doubles(R,(p^4-q^4)^2),
          reciprocal_excluded++;
          print("excluded_m=",p/q," quotient=reciprocal conductor=",ellglobalred(R)[1],
                " rank_bounds=",other_rank[1..2]," torsion_order=",elltors(R)[1]);
        ,
          if(rank[1] > 0, positive++, unresolved++);
        );
      );
    );
  );
  print("denominator_limit=",limit," total=",total," main_excluded=",main_excluded,
        " reciprocal_excluded=",reciprocal_excluded,
        " surviving_main_positive=",positive," surviving_main_unresolved=",unresolved);
};

check_euler_brick() = {
  my(v=[1008,1100,1155,1492,1533,1595], s=v[4..6], S=vecsum(s));
  if(v[1]^2+v[2]^2 != v[4]^2 || v[1]^2+v[3]^2 != v[5]^2 || v[2]^2+v[3]^2 != v[6]^2,
    error("invalid Euler brick"));
  if(issquare(v[1]^2+v[2]^2+v[3]^2), error("unexpected square body"));
  my(slopes=vector(3, i, S/s[i]-1), bounds=vector(3,i,
    ellrank(ellminimalmodel(face_curve(numerator(slopes[i]),denominator(slopes[i]))))[1..2]));
  if(vecmin(vector(3,i,bounds[i][1])) < 1, error("point count changed"));
  print("Euler_brick=",v," main_ratios=",slopes," main_rank_bounds=",bounds);
};

audit()={
for(i=1,6,
 my(m=[782/373,31/746,147/73,103/1533,55/29,41/1595][i],p=numerator(m),q=denominator(m),E=face_curve(p,q),R=reciprocal_curve(p,q));
 print(m," main=",ellrank(ellminimalmodel(E))[1..2]," reciprocal=",ellrank(ellminimalmodel(R))[1..2]," reciprocal torsion=",elltors(R)[1]," small doubles=",only_small_torsion_doubles(R,(p^4-q^4)^2))
)}
audit();
