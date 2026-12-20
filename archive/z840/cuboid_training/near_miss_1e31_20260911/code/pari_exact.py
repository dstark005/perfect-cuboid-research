"""Lazy per-thread PARI/GP process: proven factors/primality, explicit wall limits.

No random probable-prime result is accepted. factorint supplies a decomposition;
isprime proves every terminal factor, and Python reconstructs the exact input.
The fixed GP program receives only validated Python integers and sequence IDs.
"""
import atexit
import json
import math
import os
import selectors
import subprocess
import threading
from multiprocessing.util import Finalize
import time

GP_EXECUTABLE='/usr/bin/gp'
DOMAIN_EXCLUSIVE=1<<106
FACTOR_WALL_LIMIT_SECONDS=60.0
_MAX_OUTPUT_BYTES=1<<20
_LOCAL=threading.local()
_SESSIONS=[]
_PROGRAM='''default(nbthreads,1);
pcfactor(n,k)={my(f,r,t);gettime();f=factorint(n);r=vector(matsize(f)[1],i,isprime(f[i,1]));t=gettime();print("PCPARI_FACTOR ",[k,n,Vec(f[,1]),Vec(f[,2]),r,t]);};
pcprime(n,k)={my(r,t);gettime();r=isprime(n);t=gettime();print("PCPARI_PRIME ",[k,n,r,t]);};
print("PCPARI_READY");
'''


class PariFailure(RuntimeError):pass


class _Session:
    def __init__(self):
        self.pid=os.getpid();self.counter=0;self.buffer=b'';self.proc=None;self.selector=None
        try:
            self.proc=subprocess.Popen([GP_EXECUTABLE,'-fq','-s','64M'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,bufsize=0,start_new_session=False)
            self.selector=selectors.DefaultSelector();self.selector.register(self.proc.stdout,selectors.EVENT_READ)
            self.proc.stdin.write(_PROGRAM.encode('ascii'));self.proc.stdin.flush()
            if self.line(time.monotonic()+10)!=b'PCPARI_READY':raise PariFailure('Unexpected GP startup response')
        except BaseException:self.close();raise
        _SESSIONS.append(self)
        self.finalizer=Finalize(self,self.close,exitpriority=20)

    def close(self):
        # A forked child must never signal the original parent's GP session.
        if os.getpid()!=self.pid:return
        if self.proc is not None:
            if self.proc.poll() is None:
                self.proc.terminate()
                try:self.proc.wait(timeout=1)
                except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait(timeout=1)
            for pipe in (self.proc.stdin,self.proc.stdout):
                if pipe is not None:pipe.close()
        if self.selector is not None:self.selector.close()

    def line(self,deadline):
        while b'\n' not in self.buffer:
            left=deadline-time.monotonic()
            if left<=0:raise PariFailure('PARI wall-time budget exhausted')
            if not self.selector.select(left):raise PariFailure('PARI wall-time budget exhausted')
            part=os.read(self.proc.stdout.fileno(),65536)
            if not part:raise PariFailure('PARI terminated before a complete response')
            self.buffer+=part
            if len(self.buffer)>_MAX_OUTPUT_BYTES:raise PariFailure('Oversized PARI response')
        line,self.buffer=self.buffer.split(b'\n',1)
        return line.strip()

    def request(self,kind,n,timeout):
        if type(n)is not int or not 2<=n<DOMAIN_EXCLUSIVE:raise ValueError('PARI requires integer2<=n<2^106')
        if not isinstance(timeout,(int,float)) or isinstance(timeout,bool) or not math.isfinite(timeout) or timeout<=0:
            raise ValueError('Positive finite PARI wall budget required')
        self.counter+=1;serial=self.counter
        command=f'iferr(pc{kind}({n},{serial}),pcerr,print("PCPARI_ERROR ",{serial}));\n'
        deadline=time.monotonic()+min(timeout,FACTOR_WALL_LIMIT_SECONDS)
        try:
            self.proc.stdin.write(command.encode('ascii'));self.proc.stdin.flush();line=self.line(deadline)
            prefix=('PCPARI_'+kind.upper()+' ').encode('ascii')
            if not line.startswith(prefix):raise PariFailure('PARI reported an error or unexpected protocol output')
            value=json.loads(line[len(prefix):])
            if not isinstance(value,list) or value[:2]!=[serial,n]:raise PariFailure('PARI response identity mismatch')
            return value
        except BaseException:self.close();raise


def _get():
    session=getattr(_LOCAL,'session',None)
    if session is None or session.pid!=os.getpid() or session.proc.poll() is not None:
        session=_Session();_LOCAL.session=session
    return session


def _validate_factor_response(value,n):
    if len(value)!=6:raise PariFailure('Malformed factor response')
    _,actual,primes,exponents,proofs,cpu_ms=value
    if actual!=n or not all(isinstance(v,list) for v in (primes,exponents,proofs)):
        raise PariFailure('Malformed factor vectors')
    if not primes or len(primes)!=len(exponents) or len(primes)!=len(proofs):raise PariFailure('Factor vector lengths disagree')
    if primes!=sorted(set(primes)) or any(type(p)is not int or not 2<=p<=n for p in primes):raise PariFailure('Invalid terminal factors')
    if any(type(e)is not int or not 1<=e<=106 for e in exponents):raise PariFailure('Invalid factor exponent')
    if any(type(v)is not int or v!=1 for v in proofs):raise PariFailure('Terminal factor lacks a PARI primality proof')
    if type(cpu_ms)is not int or cpu_ms<0:raise PariFailure('Invalid PARI CPU time')
    if math.prod(p**e for p,e in zip(primes,exponents))!=n:raise PariFailure('Exact factor product mismatch')
    return dict(zip(primes,exponents)),cpu_ms/1000


def factor(n,timeout=FACTOR_WALL_LIMIT_SECONDS):
    return _validate_factor_response(_get().request('factor',n,timeout),n)


def is_prime(n,timeout=FACTOR_WALL_LIMIT_SECONDS):
    value=_get().request('prime',n,timeout)
    if len(value)!=4 or type(value[2])is not int or value[2] not in (0,1) or type(value[3])is not int or value[3]<0:
        raise PariFailure('Invalid proven-primality response')
    return bool(value[2]),value[3]/1000


def close_sessions():
    for session in _SESSIONS:
        try:session.close()
        except Exception:pass
    _SESSIONS.clear()


atexit.register(close_sessions)
