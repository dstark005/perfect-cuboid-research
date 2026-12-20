from cuboid_cosine_sieve import *
from cuboid_cosine_halves import divisors_sf,bad
r={int(t.split()[0]):int(t.split()[1]) for t in open('cuboid_cosine_ranks.txt').readlines()[1:]}
def possibles(ms):
 o,l,h=ms
 if o%8 not in (1,7):return
 x=gcd(l,h);y=gcd(o,h);z=gcd(o,l)
 for u,v,w in product(*[[i for i in divisors_sf(j) if all(p%4==1 for p,e in factors(i))] for j in (x,y,z)]):
  if u*v%8!=1 or u*w%8 not in (1,5) or (not l%2 and u*w%8!=1):continue
  gs=[x//u,y//v,z//w]
  # On an ordered row i, d_{ij}=[u_j gcd(i,j) epsilon_ij]
  data=[(o,2*v*w,v*gs[2],w*gs[1]),(l,u*w,u*gs[2],w*gs[0]),(h,u*v,u*gs[1],2*v*gs[0])]
  if not all(sf(a*b)==m and bad(m,-1,m*d) and any(bad(m,a,k) for k in divisors_sf(2*m)) for m,d,a,b in data):continue
  if not all(all(chi(2*a,p)==1 and chi(2*b,p)==1 and chi(d,p)==1 for p,e in factors(c)) for (m,d,a,b),c in zip(data,(u,v,w))):continue
  yield (u,v,w),gs,data
def loop():
 for i,j in combinations(sorted(k for k,v in r.items() if v>=2 and k%2),2):
  h=2*i*j//(gcd(i,j)**2)
  if r.get(h,0)<2:continue
  for ms in [(i,j,h),(j,i,h),(i,h,j),(j,h,i)]:
   for z in possibles(ms):yield ms,z
if __name__=='__main__':
 L=list(loop())
 print(len(L));print(*L[:8],sep='\n')
