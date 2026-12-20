default(parisizemax, 6000000000);
E=ellinit([0, -26078638, 0, -681603540421444, 17775291990169205513272]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
