B=bnfinit(x^4-2*x^2+17); t=Mod(x,B.pol); i=(1-t^2)/4; pi=1+i; u=B.fu[1]; print("unit ",u);print("unit norm relative ",lift(u*subst(lift(u),x,-t)));
A=6*i*t+10*i+6;C=(2*i+4)*t-2*i+9;P=idealprimedec(B,2)[1]; S=idealprimedec(B,17);P17=select(p->p.e==2,S)[1];print("vals C ",idealval(B,C,P17)," ",idealval(B,C,P),"  A ",idealval(B,A,P), " D ",idealval(B,A^2-4*C,P));print("at0 ",nfislocalpower(B,P,C,2)," at1 ", nfislocalpower(B,P,1+A+C,2));print("unit masks ",vector(4,j,[j-1,nfislocalpower(B,P,i^bittest(j-1,0)*u^bittest(j-1,1),2)]));
print("tord at 17 ",idealval(B,t,P17));
U=[i,u,pi,t];mask(k)=prod(l=1,4,U[l]^bittest(k,l-1));
liftu(j)=sum(k=0,4,pi^k*(bittest(j,2*k)+bittest(j,2*k+1)*u));
print("u residue ",idealval(B,1+u,P)," C masks ",select(k->nfislocalpower(B,P,C*mask(k),2),[0..3]));
sq(P,v)=nfislocalpower(B,P,v,2);
acc(P,D,z)=if(!sum(j=1,#D,sq(P,z*D[j])),listput(D,z));D;
{
for(r=0,1,
 my(a=if(r,-2*A,A),b=if(r,A^2-4*C,C),D=List([1]),m=List([1]),g,d,w);
 D=acc(P,D,b);m=acc(P17,m,b);
 for(e=-2,7,
  for(n=1,180,if(n%4==0,next);g=pi^e*liftu(n);if(sq(P,g*(g^2+a*g+b)),D=acc(P,D,g)));
  for(n=1,16,g=t^e*n;if(sq(P17,g*(g^2+a*g+b)),m=acc(P17,m,g)))
 );
 my(ll=#D);for(j=1,ll,for(l=j+1,ll,D=acc(P,D,D[j]*D[l])));
 print("r ",r, " loc imgs ",#D," ",#m);
 print("possible masks ",select(k->sum(j=1,#D,sq(P,mask(k)*D[j]))&&sum(j=1,#m,sq(P17,mask(k)*m[j])),[0..15]));
)
}
E=ellinit([0,A,0,C,0]);Y=(t^3+t^2-5*t-13)/4;G=[1,Y];print(ellisoncurve(E,G));
W=ellmul(E,G,45);P3=idealprimedec(B,3)[1];print("vX ",idealval(B,W[1],P3));r=-W[1]/W[2];r/=3^idealval(B,r,P3);
red(h)=lift(Polrev(vector(4,n,lift(Mod(polcoef(lift(h),n-1),3)))));
print("r ",red(r)," r² ",red(r*r)," 2Yr ",red(2*Y*r)," C ",red(C)," at2 ",red(4+2*A+C));
print("c40 ",red(C^40)," ratio40 ",red((4+2*A+C)^40));
print("v(A+2C) ",idealval(B,A+2*C,P)," v(A+2) ",idealval(B,A+2,P)," G(1,1) ",idealval(B,1+A+C,P));
print("at primes",apply(z->[z.e,z.f,idealval(B,C,z),idealval(B,A,z)],S));
