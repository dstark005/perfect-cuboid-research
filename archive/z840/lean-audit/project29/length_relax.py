from inspect import getsource
import cuboid_length_lattice as c
source=getsource(c.balanced).replace("algorithm='fpLLL:wrapper',","algorithm='fpLLL:fast',fp='fp',").replace('k%10==0','k%10==0 or k>375').replace('+31)//32','+3)//4').replace('delta=0.78,eta=0.501','delta=0.78 if k<5 else 0.6,eta=0.52')
exec(source,c.__dict__)
c.full(5,23,2)
