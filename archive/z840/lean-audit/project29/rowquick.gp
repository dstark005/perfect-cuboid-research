row(A,B)={my(x=A^2,d=B^2,f=d-x,U=[0,d-x,0,-x*d,0],V=[0,f-x,0,-x*f,0],W=[0,x^2+d^2,0,x^2*d^2,0]);print(A,"/",B,"   ",apply(T->ellrank(ellinit(T))[1..2],[U,V,W]));}
row(3,5);row(4,5);row(360,481);row(336,3145);row(73920,157441);
