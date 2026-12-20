default(parisizemax, 6000000000);
E=ellinit([0, 31150786, 0, -1180750480202500, -36781305528185314165000]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
