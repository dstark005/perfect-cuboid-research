check(condition, message) = if(!condition, error(message));

f1=x+2;f2=x^4+8*x^3-64*x-128;f=f1*f2;
B = [bnfinit(f1), bnfinit(f2)];
kummer_roots = [Mod(x,f1), Mod(x,f2)];
torsion = [Mod(f2,f1), Mod(-f1,f2)];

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

S = [2,3];
local_places = vector(#S,j,vector(2,i,idealprimedec(B[i],S[j])));
global_classes(i) = {
  my(places = concat(vector(#S,j,local_places[j][i])));
  my(generators = concat(concat([-1],B[i].fu),bnfsunit(B[i],places)[1]));
  my(classes = [Mod(1,B[i].pol)]);
  for(j=1,#generators,
    my(g = Mod(lift(generators[j]), B[i].pol));
    classes = concat(classes, apply(c -> c*g, classes))
  );
  classes;
};

doit()={
 my(cls=vector(2,i,global_classes(i)), cand=List());
 for(i=1,#cls[1], for(j=1,#cls[2], if(issquare(norm(cls[1][i])*norm(cls[2][j])),listput(cand,[cls[1][i],cls[2][j]]))));
 cand=Vec(cand); print("start ",#cand);
 for(j=1,3, my(p=[0,2,3][j],places=if(j==1,[[],[]],local_places[j-1]),g=local_group(p,places,[]));
 print("p=",p," torsion ",#g);
 for(i=-50,50,if(subst(f,x,i)&&local_square(subst(f,x,i),p),my(v=include_local_class(g,[i-kummer_roots[1],i-kummer_roots[2]],p,places));if(#v>#g,print("add ",i," ",#v);g=v)));
 cand=select(c->in_local_group(c,g,p,places),cand);print("remain ",#cand));
 print(cand)
};
doit()
