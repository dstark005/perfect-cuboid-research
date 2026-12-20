#!/usr/bin/env python3
"""Resumable parallel driver for the joint (M,h) boundary sweep (al_mu4h.py --boundary) over a list of fibres.

Usage: run_boundary_sweep.py --list FILE [FILE ...] --out DIR [--jobs N] [--timeout S] [--skip-dirs DIR,DIR]
Each fibre is written to <out>/<m>_<n>.out only when its process exits 0, so a killed run resumes cleanly and a
partial file is never mistaken for a result. Accepts both "m/n" and "m n" list formats.
"""
import argparse,os,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor

HERE=os.path.dirname(os.path.abspath(__file__))

def key(t):return t.replace('/','_').replace(' ','_')
def frac(t):return t.replace(' ','/')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--list',nargs='+',required=True);ap.add_argument('--out',required=True)
    ap.add_argument('--jobs',type=int,default=48);ap.add_argument('--timeout',type=int,default=10800)
    ap.add_argument('--skip-dirs',default='')
    a=ap.parse_args()
    os.makedirs(a.out,exist_ok=True)
    done=set()
    for d in [a.out]+[x for x in a.skip_dirs.split(',') if x]:
        if os.path.isdir(d):
            done|={f[:-4] for f in os.listdir(d) if f.endswith('.out') and os.path.getsize(os.path.join(d,f))>0}
    todo=[]
    for p in a.list:
        for line in open(p):
            t=line.strip()
            if not t or t.startswith('#'):continue
            if key(t) not in done and key(t) not in {key(x) for x in todo}:todo.append(t)
    print('fibres already done %d | to run %d | jobs %d'%(len(done),len(todo),a.jobs),flush=True)
    t0=time.time();state={'n':0,'fail':0}
    def one(t):
        f=os.path.join(a.out,key(t)+'.out')
        try:
            r=subprocess.run([sys.executable,os.path.join(HERE,'al_mu4h.py'),'--boundary',frac(t)],
                             capture_output=True,text=True,timeout=a.timeout)
            ok=r.returncode==0 and 'JOINT RESULT' in r.stdout
            open(f+('.tmp' if not ok else ''),'w').write(r.stdout+('\n[stderr]\n'+r.stderr if r.stderr else ''))
            if not ok:
                state['fail']+=1
                with open(os.path.join(a.out,'failures.txt'),'a') as fh:fh.write('%s rc=%s\n'%(t,r.returncode))
        except subprocess.TimeoutExpired:
            state['fail']+=1
            with open(os.path.join(a.out,'failures.txt'),'a') as fh:fh.write('%s TIMEOUT\n'%t)
        state['n']+=1
        if state['n']%10==0:
            el=time.time()-t0
            print('%d/%d done, %d failed, %.1f min elapsed, %.1f min projected'%(
                state['n'],len(todo),state['fail'],el/60,el/60*len(todo)/max(state['n'],1)),flush=True)
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:list(ex.map(one,todo))
    print('FINISHED %d fibres, %d failures, %.1f min'%(len(todo),state['fail'],(time.time()-t0)/60),flush=True)

if __name__=='__main__':main()
