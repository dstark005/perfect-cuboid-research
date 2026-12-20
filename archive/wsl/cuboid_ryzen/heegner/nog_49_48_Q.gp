default(parisizemax, 6000000000);
E=ellinit([0, -44236414, 0, -1960191503402500, 86711842863795398635000]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
