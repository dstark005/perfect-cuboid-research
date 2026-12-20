# Compute the RIGOROUS height-difference bounds B = max |hhat(P) - (1/2)h_x(P)|
# (Sage's height_difference_bound uses Cremona-Prickett-Siksek / Silverman).
# With these, the C63/C64 admissible-(k,j) band stops being heuristic:
#   a common t forces  | hhat_P k^2 - hhat_Q j^2 |  <=  B_P + B_Q + (map terms).
import sys, json
out=[]
for (m,n) in [(32,7),(35,22),(22,1),(43,10),(61,14)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    EP=EllipticCurve([0,4*U^2+4*V^2,0,16*U^2*V^2,0])
    EQ=EllipticCurve([0,4*U^2+4*W^2,0,16*U^2*W^2,0])
    try:
        bP=EP.height_difference_bound(); bQ=EQ.height_difference_bound()
        out.append({"m":m,"n":n,"B_P":float(bP),"B_Q":float(bQ),"sum":float(bP+bQ)})
        print("(%d,%d) B_P=%.4f B_Q=%.4f  sum=%.4f"%(m,n,bP,bQ,bP+bQ))
    except Exception as e:
        print("(%d,%d) FAILED %s: %s"%(m,n,type(e).__name__,str(e)[:90]))
print("JSON "+json.dumps(out))
