default(parisizemax, 6000000000);
E=ellinit([0, -72929918, 0, -7127077123192324, 519777150174092087549432]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
