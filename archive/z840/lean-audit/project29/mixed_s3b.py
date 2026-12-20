exec(open("mixed_s3.py").read().split('for t in [K(1)')[0])
for x in [1,-3]:
 c=x*(x*x-a)
 for B in [-a*c*c,4*a*c*c]:
  print('check',x, B, B.valuation(K.ideal(pi)), B.valuation(K.ideal(w)))
  for d in D:
   if all(v(B)<0 or v(d)>0 for v in K.real_embeddings()) and poss(B,d,w):
    print('d',d,'pi pass',poss(B,d,pi))
    if not poss(B,d,pi):
     e=(B.valuation(K.ideal(pi))-2*d.valuation(K.ideal(pi)))//4
     for j in range(e-1,e+2):
      vals=set()
      for rr in product((0,1),repeat=5):
       r=1+sum(pi**(i+1)*k for i,k in enumerate(rr))
       m=d*(r*pi**j)**4+B/d;vals.add(m.valuation(K.ideal(pi)))
      print(j,vals)
