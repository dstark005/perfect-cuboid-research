default(parisizemax, 6000000000);
E=ellinit([0, -674254, 0, -64642404002500, 43585399468301635000]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
