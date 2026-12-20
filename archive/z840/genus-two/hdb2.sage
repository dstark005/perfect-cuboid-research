# RIGOROUS height-difference bounds. Sage provides two:
#   CPS_height_bound()        - Cremona-Prickett-Siksek: hhat >= h/2 - B  (lower)
#   silverman_height_bound()  - Silverman: |hhat - h/2| <= B  (two-sided)
# The two-sided Silverman bound is what upgrades the C63/C64 band to a theorem.
import json
out=[]
for (m,n) in [(32,7),(35,22),(22,1),(43,10),(61,14)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    EP=EllipticCurve([0,4*U^2+4*V^2,0,16*U^2*V^2,0])
    EQ=EllipticCurve([0,4*U^2+4*W^2,0,16*U^2*W^2,0])
    r={"m":m,"n":n}
    for lab,E in (("P",EP),("Q",EQ)):
        try: r["sil_"+lab]=float(E.silverman_height_bound())
        except Exception as e: r["sil_"+lab]=None
        try: r["cps_"+lab]=float(E.CPS_height_bound())
        except Exception as e: r["cps_"+lab]=None
    out.append(r)
    print("(%d,%d) silverman P=%.3f Q=%.3f | CPS P=%.3f Q=%.3f | SUM_sil=%.3f"%(
        m,n,r["sil_P"],r["sil_Q"],r["cps_P"],r["cps_Q"],r["sil_P"]+r["sil_Q"]))
print("JSON "+json.dumps(out))
