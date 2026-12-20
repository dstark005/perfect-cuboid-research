f=(x^3-11*x^2+7*x+3)^2+(10*x^2-4*x+2)^2;B=bnfinit(f);P=idealprimedec(B,2)[1];t=Mod(x,f);i=-(t^3-11*t^2+7*t+3)/(10*t^2-4*t+2);pi=1+i;U=concat([B.tu[2]],B.fu);
for(k=1,8,print([k,vecmax(vector(2^k,j,idealval(B,sum(l=0,k-1,bittest(j-1,l)*pi^l)-t,P)))]));
L=List();for(k=1,8,if(k%2,next);listput(L,pi^k));listput(L,1);listput(L,0);
{
for(b=0,7,
 a=prod(j=1,3,U[j]^bittest(b,j-1));ok=0;
 for(l=1,#L,for(j=if(l==5,0,1),2^9-1,
  if(l!=5&&j%2==0,next);
  h=sum(k=0,8,bittest(j,k)*pi^k)-L[l]*t;
  if(nfislocalpower(B,P,h*a,2),ok=1;print([b,l,j]);break(2))
 ));
 if(!ok,print("excluded ",b))
)}
