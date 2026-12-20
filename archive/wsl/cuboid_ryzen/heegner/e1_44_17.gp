default(parisizemax, 6000000000);
E=ellinit([0, -93529981249520, 0, -700104715783325573759926272, 34001914845812695052726396432148483538944]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
