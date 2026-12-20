\\ Ranks of E_ab and E_ba at every flagged sweep row (rank-0 factor theorem, C379/C380): a row with rank 0 on either factor is settled (boundary-only).
default(parisize, 2000000000); default(parisizemax, 6000000000);
{
my(L = readstr("/home/researcher/perfect_cuboid_1000/data/breakthrough/glob/bnd_layer/flagged_rows_all.txt"), n0 = 0, nset = 0);
foreach(L, s, if(#s == 0, next);
  my(t = eval(s), a = (1-t^2)/(1+t^2), b = 2*t/(1+t^2), E1, E2, R1, R2, settled);
  E1 = ellinit([0, -(a^2 - b^2), 0, -a^2*b^2, 0]); E2 = ellinit([0, (a^2 - b^2), 0, -a^2*b^2, 0]);
  R1 = ellrank(E1, 2); R2 = ellrank(E2, 2);
  settled = (R1[2] == 0) || (R2[2] == 0);
  if(settled, nset++);
  print("t=", s, " E_ab ", R1[1], "..", R1[2], " (s=", R1[3], ") E_ba ", R2[1], "..", R2[2], " (s=", R2[3], ") ", if(settled, "SETTLED (rank-0 factor)", "both positive/undetermined")));
print("DONE settled ", nset);
}
\q
