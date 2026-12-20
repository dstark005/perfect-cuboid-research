from inspect import getsource
import cuboid_length_lattice as c
source=getsource(c.balanced).replace("algorithm='fpLLL:wrapper',","algorithm='fpLLL:heuristic',fp='rr',prec=144,").replace("unused,U=window","print('k, range',k,cut, min([max(w.nbits() for w in row) for row in window.rows()]), max([max(w.nbits() for w in row) for row in window.rows()]),flush=True)\n        unused,U=window").replace('T=U*T','print("U max",max(abs(v) for v in U.list()).nbits(),flush=True)\n        T=U*T').replace('k%10==0','k%1==0').replace('+31)//32','+15)//16')
exec(source,c.__dict__)
c.full(5,23,2)
