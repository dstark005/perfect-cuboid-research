\read code/classify_unresolved.gp
default(parisize, "200M");
F = open("data/classify_input.txt", "r");
while(1) {
  my(line = F.read);
  if(line == "", break);
  my(V = strtovec(line, " "));
  scan_u(V[1], V[2]);
}
close(F);
quit();
