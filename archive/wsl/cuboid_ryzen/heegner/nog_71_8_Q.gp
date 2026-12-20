default(parisizemax, 6000000000);
E=ellinit([0, 46960066, 0, -2716708096202500, -127576791500403749365000]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
