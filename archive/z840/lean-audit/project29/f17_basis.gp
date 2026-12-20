B=bnfinit(x^4-2*x^2+17); t=Mod(x,B.pol); i=(1-t^2)/4; pi=1+i; u=(1-t)*i/2;A=6*i*t+10*i+6;C=(2*i+4)*t-2*i+9;P=idealprimedec(B,2)[1]; P17=select(p->p.e==2,idealprimedec(B,17))[1];
U=[i,u,pi,t];mask(k)=prod(l=1,4,U[l]^bittest(k,l-1));
liftu(j)=sum(k=0,4,pi^k*(bittest(j,2*k)+bittest(j,2*k+1)*u));
sq(P,v)=nfislocalpower(B,P,v,2);
span(V)=vector(2^#V,j,prod(l=1,#V,V[l]^bittest(j-1,l-1)));
{
for(r=0,1,
 my(a=if(r,-2*A,A),b=if(r,A^2-4*C,C),D=[b],w);
 for(e=0,6,for(n=1,800,if(n%4==0,next);w=pi^e*liftu(n);if(sq(P,w*(w^2+a*w+b))&&!sum(l=1,2^#D,sq(P,w*span(D)[l])),D=concat(D,[w]);print(r," e=",e," n=",n," w ",w);if(#D==2+2*r,break(2)))));
 print("masks ",select(k->sum(j=1,2^#D,sq(P,mask(k)*span(D)[j]))&& (sq(P17,mask(k)) || sq(P17,mask(k)*b)),[0..15]));
)
}
n=norm(Mod(y^2+A*y+C,x^4-2*x^2+17));
