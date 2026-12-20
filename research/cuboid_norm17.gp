/* The quartic field, two isogeny images and the local line at 3.
   Run gp -fq cuboid_norm17.gp < /dev/null. */
check(b,m)=if(!b,error(m));
F=x^4-2*x^2+17; check(polisirreducible(F),"field polynomial");
B=bnfinit(F);check(bnfcertify(B)&&B.no==1&&B.disc==272,"unconditional class group");
t=Mod(x,F); i=(1-t^2)/4; pi=1+i; u=(1-t)*i/2;
check(i^2==-1 && B.tu[1]==4 && #B.fu==1,"units");
check(abs(bnfisunit(B,u)[1])==1,"fundamental unit");
A=6*i*t+10*i+6; C=(2*i+4)*t-2*i+9; D=A^2-4*C;
P=idealprimedec(B,2)[1]; S=select(p->p.e==2,idealprimedec(B,17))[1]; R=idealprimedec(B,3)[1];
check(P.e==2 && P.f==2 && S.e==2 && S.f==1 && R.f==4,"local fields");
check(norm(pi)==4&&idealval(B,pi,P)==1&&norm(t)==17&&idealval(B,t,S)==1,"uniformizers");
check(norm(C)==17&&idealval(B,C,S)==1&&norm(D)==2^16*17&&idealval(B,D,P)==8&&idealval(B,D,S)==1,"support");
check(idealval(B,A,P)==2&&idealval(B,A+2*C,P)==4&&idealval(B,1+A+C,P)==4,"dyadic comparison");
print("disc ",B.disc," class ",B.no," roots of unity ",B.tu[1]," unit free index ",abs(bnfisunit(B,u)[1]));
print("prime (e,f) at 2, ramified 17, inert 3 ",apply(q->[q.e,q.f],[P,S,R]));
U=[i,u,pi,t];mask(k)=prod(l=1,4,U[l]^bittest(k,l-1));
sq(q,v)=nfislocalpower(B,q,v,2);
check(select(k->sq(P,mask(k)),[0..3])==[0],"unit at 2");
check(select(k->sq(P,C*mask(k)),[0..3])==[],"ramified class at 2");
print("unit masks locally square at 2 [0], after multiplying by C []");
span(V)=vector(2^#V,j,prod(l=1,#V,V[l]^bittest(j-1,l-1)));
test(q,V,g)=sum(j=1,#V,sq(q,g*V[j]));
W0=[(-t^2+2*t+1)/2];
W1=[(-t^2-7)/2,(-t^3+t^2+9*t-33)/4,(-t^3+t^2+t-9)/2];
{
for(r=0,1,
 my(a=if(r,-2*A,A),b=if(r,D,C),L=if(r,W1,W0),V=span(concat([b],L)),w,good);
 for(j=1,#L,w=L[j];check(w*(w^2+a*w+b)!=0&&sq(P,w*(w^2+a*w+b)),"local point"));
 check(test(P,V,1)==1 && !sq(S,b),"local independence");
 good=select(k->test(P,V,mask(k)) && test(S,[1,b],mask(k)),[0..15]);
 check(good==if(r,[0,1,8,9],[0,8]),"global images");
 print("side ",r," independent local classes with products at 2 ",#V," at 17 ",2," admissible global masks ",good)
)
}
E=ellinit([0,A,0,C,0]); Y=(t^3+t^2-5*t-13)/4;G=[1,Y];
check(ellisoncurve(E,G)&&Y^2==1+A+C,"global point");
W=ellmul(E,G,45);check(idealval(B,W[1],R)==-2,"kernel depth");
r=-W[1]/(3*W[2]);
red(h)=Polrev(vector(4,n,lift(Mod(polcoef(lift(h),n-1),3))));
check(red(C^40)==2,"C nonsquare mod 3");
check(red(r)==2*x^2+2*x+2 && red(r^2)==2*x^3+2*x^2+2*x+2,"pole direction");
check(red(2*Y*r)==2*x^3+2*x^2+x+1,"finite direction");
print("at inert 3: C^40 = ",red(C^40)," z(45G)/3 = ",red(r)," square = ",red(r^2)," tangent = ",red(2*Y*r));
print("quartic descent certificate passed");
