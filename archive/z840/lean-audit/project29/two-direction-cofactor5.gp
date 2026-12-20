sq = [25,-7+24*I,-7-24*I];
eqns=Map();
add_equation(L,C) = {
  my(A=L*conj(C), N=norm(L));
  my(poly=N*(1+x^2)^2+2*real(A)*(x^4-6*x^2+1)-8*imag(A)*x*(1-x^2));
  mapput(eqns,poly,[L,C]);
};
for(i=1,#sq,for(j=1,#sq,if(i!=j,for(k=1,#sq,add_equation(sq[i]+sq[j],-sq[k]);add_equation(sq[i]-sq[j],sq[k])))));
st=List();
for(i=1,#Vec(eqns),poly=Vec(eqns)[i];J=ellinit(ellfromeqn(y^2-poly));rk=ellrank(J);pts=hyperellratpoints(poly,1000);inf=if(poldegree(poly)%2,1,2*issquare(pollead(poly)));listput(st,[mapget(eqns,poly),rk[1],rk[2],elltors(J)[1],#pts,inf]));
print(#st);
print(Vec(st));
for(i=1,#Vec(eqns),poly=Vec(eqns)[i];G=(1+x^2)*poly;print([mapget(eqns,poly),factor(G),#hyperellratpoints(G,10000)]));
