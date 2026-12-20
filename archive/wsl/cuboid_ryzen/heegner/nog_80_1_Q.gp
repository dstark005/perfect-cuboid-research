default(parisizemax, 6000000000);
E=ellinit([0, 81843202, 0, -6715081687142404, -549583786967296573337608]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
