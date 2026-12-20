/* A certificate for the Gaussian elliptic curve used for 3:2 and 5:1.
   Run gp -fq cuboid_cyclic_descent.gp. No reliance on an analytic rank. */
check(b,m)=if(!b,error(m));
F=(x^3-11*x^2+7*x+3)^2+(10*x^2-4*x+2)^2;
check(polisirreducible(F),"absolute polynomial");
B=bnfinit(F);check(bnfcertify(B)&&B.no==1&&B.tu[1]==4,"class and units");
alfa=Mod(x,F);ii=-(alfa^3-11*alfa^2+7*alfa+3)/(10*alfa^2-4*alfa+2);
check(ii^2==-1,"embedded Gaussian generator");
pi=1+ii; J=Mod(y,y^2+1); f=x^3+(-11+10*J)*x^2+(7-4*J)*x+3+2*J;
check(alfa^3+(-11+10*ii)*alfa^2+(7-4*ii)*alfa+3+2*ii==0,"relative equation");
check(poldisc(f)==-4096*(3+2*J)^2,"relative polynomial discriminant");
print("absolute discriminant ",B.disc," class number ",B.no," roots of unity ",B.tu[1]);
Q2=idealprimedec(B,2);Q13=idealprimedec(B,13);
check(#Q2==1&&Q2[1].e==2&&Q2[1].f==3&&#Q13==2,"prime decomposition");
check(vecsort(apply(v->v.f,Q13))==[1,3],"degrees at 13");
P=Q2[1];check(idealval(B,pi,P)==1,"uniformizer");
print("e,f at 2 ",apply(v->[v.e,v.f],Q2)," at 13 ",apply(v->[v.e,v.f],Q13));
U=concat([B.tu[2]],B.fu);
check(#U==3,"unit rank");
rep(n)=sum(j=0,8,bittest(n,j)*pi^j);
check(vecmax(vector(32,n,idealval(B,rep(n-1)-alfa,P)))==4,"max valuation");
classes=List();
{
for(b=0,7,
 my(u=prod(j=1,3,U[j]^bittest(b,j-1)),n=polresultant(f,lift(u),x),ok=0,tries=0);
 if(n!=1&&n!=-1,next);
 for(r=0,5,
    my(d=if(r==5,0,pi^(2*r)));
    forstep(j=if(r==0,0,1),511,if(r==0,1,2),
        my(h=rep(j)-d*alfa);
        tries++;check(h!=0&&idealval(B,h,P)<=4,"representative");
        if(nfislocalpower(B,P,h*u,2),ok=1;break(2))
    )
 );
 print("norm-square unit mask ",b," local hit ",ok," tests ",tries);
 if(ok,listput(classes,b),check(tries==1792,"local coverage"))
)
}
check(#classes==2,"local image bound");print("surviving unit classes ",Vec(classes));
E=ellinit([0,-11+10*J,0,7-4*J,3+2*J]);G=[1-2*J,8];
check(ellisoncurve(E,G)&&ellisoncurve(E,[1,2+2*J]),"points");
W=ellmul(E,G,45);r=lift(-W[1]/(7*W[2]));
check(valuation(norm(W[1]),7)==-4,"depth");
check(Mod(polcoef(r,0),7)==4&&Mod(polcoef(r,1),7)==4,"direction");
print("45G normalized direction at 7 = 4+4i, norm valuation of X = ",valuation(norm(W[1]),7));
check(apply(a->kronecker(subst(F,x,a),7),[0,1,2,4])==[-1,1,-1,-1],"rational squares mod 7");
check(2*(2+2*J)*(4+4*J)==32*J,"tangent");
print("norm residues for 0,1,2,4 = ",apply(a->lift(Mod(subst(F,x,a),7)),[0,1,2,4]));
print("Gaussian descent checks passed");
