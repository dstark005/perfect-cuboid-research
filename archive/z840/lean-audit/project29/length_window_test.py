import cuboid_length_lattice as c
from inspect import getsource
source=getsource(c.balanced).replace("algorithm='fpLLL:wrapper',","algorithm='fpLLL:fast',fp='fp',").replace('k%10==0','k%1==0')
exec(source,c.__dict__)
c.full(5,23,2)
