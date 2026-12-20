from inspect import getsource
import cuboid_length_lattice as c
exec(getsource(c.full).replace('X**257+3*T','1+T**257').replace('x**257+3*x-3','1+(x-1)**257'),c.__dict__)
c.balanced=lambda b,perm,Q:b.LLL(delta=.78,eta=.501,algorithm='fpLLL:wrapper')
A,cols=c.full(5,23,2)
print('short rows',[(int(z),col) for z,col in zip(A,cols) if z])
