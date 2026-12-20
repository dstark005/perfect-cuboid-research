for (m,n) in [(32,7)]:
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    EP=EllipticCurve([0,4*U^2+4*V^2,0,16*U^2*V^2,0])
    print("EP =",EP)
    for meth in ["silverman_height_bound","CPS_height_bound"]:
        try:
            v=getattr(EP,meth)()
            print("  %s -> %s"%(meth,v))
        except Exception as e:
            print("  %s FAILED %s: %s"%(meth,type(e).__name__,str(e)[:150]))
