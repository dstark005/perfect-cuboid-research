import json
out=[]
for (m,n) in [(32,7),(35,22),(22,1),(43,10),(61,14),(44,17),(59,22)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    r={"m":m,"n":n}
    for lab,co in (("P",[0,4*U^2+4*V^2,0,16*U^2*V^2,0]),("Q",[0,4*U^2+4*W^2,0,16*U^2*W^2,0])):
        E=EllipticCurve(co); Em=E.minimal_model()
        r["sil_"+lab]=float(E.silverman_height_bound())
        try: r["cps_"+lab]=float(Em.CPS_height_bound())
        except Exception: r["cps_"+lab]=None
    out.append(r)
    print("(%d,%d) SIL P=%.2f Q=%.2f sum=%.2f | CPS(min) P=%s Q=%s"%(
        m,n,r["sil_P"],r["sil_Q"],r["sil_P"]+r["sil_Q"],
        ("%.2f"%r["cps_P"]) if r["cps_P"] is not None else "-",
        ("%.2f"%r["cps_Q"]) if r["cps_Q"] is not None else "-"))
print("JSON "+json.dumps(out))
