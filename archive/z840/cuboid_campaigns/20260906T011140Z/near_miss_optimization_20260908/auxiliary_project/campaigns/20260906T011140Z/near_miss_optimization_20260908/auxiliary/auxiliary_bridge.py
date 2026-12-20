"""Optional necessary filter; unknown outcomes always retain original verification."""
import ctypes
import hashlib
from fractions import Fraction
from math import gcd,lcm
from pathlib import Path

_function=None
_strip=0
_bound=0
_bits=65536


def configure(library=None,strip=False,bound=0,max_bits=65536):
    global _function,_strip,_bound,_bits
    if bound!=0 and not 3<=bound<=131:raise ValueError('auxiliary prime bound')
    if not 16<=max_bits<=1000000:raise ValueError('auxiliary bit capacity')
    _function=None;_strip=int(bool(strip));_bound=int(bound);_bits=max_bits
    if not strip and not bound:return {'enabled':False}
    if library is None:raise ValueError('enabled auxiliary filter needs an explicit library')
    library=Path(library).resolve()
    module=ctypes.CDLL(str(library))
    call=module.cuboid_aux_screen
    call.argtypes=[ctypes.c_int,ctypes.POINTER(ctypes.c_char_p),ctypes.c_uint,ctypes.c_uint,ctypes.c_size_t]
    call.restype=ctypes.c_int
    _function=call
    return dict(enabled=True,library=str(library),library_sha256=hashlib.sha256(library.read_bytes()).hexdigest(),
                strip=bool(strip),prime_bound=bound,max_bits=max_bits,
                bridge_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def screen_body_if_enabled(a,b,z,c,r,s):
    if _function is None:return None
    try:
        known=list(map(Fraction,(a,b,z,c,r,s)))
        if min(known)<=0:return None
        denominator=lcm(*(v.denominator for v in known))
        values=[int(v*denominator) for v in known]
        content=gcd(*values);values=[v//content for v in values]
        if max(v.bit_length() for v in values)>_bits:return None
        encoded=[str(v).encode('ascii') for v in values]
        result=_function(0,(ctypes.c_char_p*6)(*encoded),_strip,_bound,_bits)
        if result==1:return False  # Proven necessary-condition rejection only.
        return None                # PASS/INVALID/INCOMPLETE all use exact verifier.
    except (ArithmeticError,ValueError,OverflowError,MemoryError):
        return None
