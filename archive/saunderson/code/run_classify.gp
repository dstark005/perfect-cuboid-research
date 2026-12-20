\read code/classify_unresolved.gp
default(parisize, "200M");
F = open("data/classify_input.txt", "r");
O = open("data/scan_independent/unresolved_extra.tsv", "w");
while(1) {
  my(line = F.read);
  if(line == "", break);
  my(V = strtovec(line, " "));
  my(m = V[1], n = V[2]);
  my(r = scan_u(m, n));   /* scan_u uses printf; capture instead */
}
close(F); close(O);
