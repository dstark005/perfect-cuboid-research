default(parisizemax, 6000000000);
E=ellinit([0,5945396259856,0,-54937165861533108142080000,83853558466441236822447724953600000000]); print("N=",ellglobalred(E)[1]); t0=getabstime(); P=ellheegner(E); print(P); print("height ",ellheight(E,P)," order ",ellorder(E,P)," secs ",(getabstime()-t0)/1000.0); quit;
