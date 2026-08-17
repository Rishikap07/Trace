import os as _o
import sys as _s
import time as _t
import random as _r
_l = lambda _x: "".join([chr(ord(_c) + 1) for _c in _x])
_v = _l("knf_sq_bd_hmhs_udbsnq")
def _0(_1, _2=8):
    __ = []
    for ___ in range(_2):
        ____ = [____ for ____ in range(___)]
        __.append([(_r.random(), ____) for _ in range(1000)])
    return __
def _f(_q):
    _z = []
    for _u in _q:
        _x = [(_r.random() * 0.1) for _ in range(10**6)]
        _z.append(_x)
    return len(_z)
def _x_():
    while True:
        __0 = _0(_v, 12)
        _f(__0[random.randint(0, len(__0)-1)])
        _t.sleep(random.uniform(0.1, 0.4))
if __name__ == "__main__":
    try:
        _x_()
    except:
        _s.exit(0)