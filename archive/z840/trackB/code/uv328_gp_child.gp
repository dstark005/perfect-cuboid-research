/* uv328_gp_child.gp — pure-PARI/GP port of uv328_bigstack_child.py (NO Sage).
   The Sage child OOM'd at ~22GB because its PARI stack was never grown past the
   8MB default and `ellL1`/lseries overflowed it. Root cause found in 0025:
   this GP build takes the stack via the FUNCTION `allocatemem(bytes)`;
   `default(allocatemem, ..)` is REJECTED ("unknown default") and `getallocmem()`
   does not exist. With a real stack, `ellL1` is CPU-bound (RSS ~100MB), not
   memory-bound.

   Driver substitutes __M__ / __N__ / __OUT__ and pipes to `gp -q`.
   Emits ONE line to __OUT__ between RES and DONE:
     RES <nz> <w> <h> <na> <comp> <elim> <t_ellL1_s>
   nz: 1 = L(E,1) != 0  (rank exactly 0, by BSD / Kolyvagin)
       0 = L(E,1) == 0  (rank >= 1)  OR  w == -1 (rank odd => L(E,1)=0, skip)
       -1 = computation failed
   h/na/comp/elim: -1 when nz != 1 (lift count only run when nz==1, exactly as
   in the Sage child). comp = (na + 2*lsq == 8); elim = (h==8 && comp).
   EXACT arithmetic for the lift count (native hyperellratpoints). The ONLY
   floating computation is `ellL1` (realprecision 50) — and that nonzero test IS
   the BSD rank-0 certificate that gates the elimination.
   NOTE: `sem` (squarefree-conductor indicator) is NOT computed here — the
   conductor functions (ellcond/ellconduct/ellconductor) are unavailable in this
   GP build; the driver emits sem = -1 (diagnostic-only column, unused by elim).
*/
out = "__OUT__";
lvg = "__LVAL__";                     /* audit log for the raw L(E,1) value */
allocatemem(8*1073741824);          /* 8 GB PARI stack — FUNCTION, not default */
/* realprecision 30, NOT 50: the nz test only separates rank-0 (raw L(E,1) ~ O(1),
   measured 5.45/3.03) from rank>=1 (L(E,1)=0, numeric residual ~1e-30 at p=30).
   A 1e-20 threshold sits safely between for any p>20, and LOWER precision makes
   the VANISHING rank>=1 case converge FASTER (it is the slow case — a rank-2
   fiber at rp50 took 2575s on WSL and >3600s on the Z840, timing out; the
   rank-0 case is ~1550s at either precision). 30 digits is the safe minimum. */
default(realprecision, 30);

/* lift weighting (single-line, valid in this build): u=±2 -> 1; else u^2-4 a
   nonnegative square -> 2; else 0.  Matches uv328_bigstack_child.lift(). */
f(u) = if(u==2||u==-2, 1, if(u*u-4>=0 && issquare(u*u-4), 2, 0));

/* genus-3 affine lift count, bound 100000 (same as Sage child).  Function body
   may span lines; the multi-line-`if` quirk is only for TOP-LEVEL control flow. */
do_lift() = {
  local(qu, raw, na, h, i, lead, lsq, comp, elim);
  qu=(V2*V2*x^2 + 4*(U2*U2-V2*V2))*(W2*W2*x^2 - 4*V2*V2);
  raw=hyperellratpoints(qu, 100000);
  na=#raw;
  h=0;
  for(i=1,#raw, h+=f(raw[i][1]));
  lead=pollead(qu); lsq=(lead>0 && issquare(lead));
  if(lsq, h+=4);
  comp=(na + 2*lsq == 8);
  elim=(h==8 && comp);
  [h, na, comp, elim];
};

/* L(E,1) at the current realprecision + wall time.  Slow (CPU-bound). */
do_L() = {
  local(t0, lv);
  t0=gettime();
  lv=ellL1(E);
  [lv, (gettime()-t0)/1000.];
};

m=__M__; n=__N__;
U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n;
A1=V2*V2; B1=4*(U2*U2-V2*V2); A2=W2*W2; B2=-4*V2*V2;
poly=(A1*A2)*x^4+(A1*B2+A2*B1)*x^2+(B1*B2);
E=ellinit(ellfromeqn(y^2-poly));
w=ellrootno(E);

nz=-1; h=-1; na=-1; comp=-1; elim=-1; tll1=0; R=NULL;
if(w==-1, nz=0);                       /* w=-1 => rank odd => L(E,1)=0, no ellL1 */
if(w!=-1, R=do_L());                   /* w=+1 => rank even => compute L(E,1)    */
if(R!=NULL, nz=(abs(R[1])>1e-20));     /* nonzero => rank 0 (BSD/Kolyvagin)      */
if(R!=NULL, tll1=R[2]);
if(R!=NULL, write(lvg, "LVAL ", Str(m), " ", Str(n), " ", Str(w), " ", Str(R[1]), " ", Str(nz), "\n"));
L=NULL;
if(nz==1, L=do_lift());
if(nz==1, h=L[1]);
if(nz==1, na=L[2]);
if(nz==1, comp=L[3]);
if(nz==1, elim=L[4]);

write(out, "RES ", Str(nz), " ", Str(w), " ", Str(h), " ", Str(na), " ", Str(comp), " ", Str(elim), " ", Str(tll1), "\n");
write(out, "DONE\n");
quit;
