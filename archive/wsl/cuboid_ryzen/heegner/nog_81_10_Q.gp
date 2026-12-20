default(parisizemax, 6000000000);
E=ellinit([0, 78240242, 0, -7874404602816964, -616095321730313145065288]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
