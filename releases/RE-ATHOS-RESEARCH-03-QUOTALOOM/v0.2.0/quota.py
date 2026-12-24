"""Allocate a fixed number of whole units proportionally and reproducibly."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

def pairs(seq):
    out={}
    for k,v in seq:
        if k in out: raise ValueError("duplicate input key")
        out[k]=v
    return out

def apportion(data):
    if not isinstance(data,dict) or set(data)!={"units","weights"}:raise ValueError("expected units and weights")
    n,w=data["units"],data["weights"]
    if type(n) is not int or not 0<=n<=10**12 or not isinstance(w,dict) or not 1<=len(w)<=10000:raise ValueError("allocation size out of range")
    if any(not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}",k) or type(v) is not int or not 0<=v<=10**12 for k,v in w.items()):
        raise ValueError("invalid ID or weight")
    denominator=sum(w.values())
    if denominator==0:raise ValueError("at least one positive weight required")
    parts={k:divmod(n*w[k],denominator) for k in sorted(w)}
    spare=n-sum(q for q,r in parts.values())
    order=sorted(parts,key=lambda k:(-parts[k][1],k))
    bonus=set(order[:spare])
    rows=[dict(id=k,weight=w[k],quota_exact=str(Fraction(n*w[k],denominator)),floor=q,extra=int(k in bonus),units=q+int(k in bonus))
          for k,(q,r) in parts.items()]
    return dict(schema="athos.quota-loom.v1",units=n,total_weight=denominator,tie_rule="lexicographic_id",remainder_award_order=order[:spare],rows=rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scenario",type=Path)
    a=p.parse_args()
    try:
        with a.scenario.open("rb") as f: raw=f.read((2<<20)+1)
        if len(raw)>2<<20:raise ValueError("input exceeds 2 MiB")
        o=apportion(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as exc:
        print(f"Allocation rejected: {exc}",file=sys.stderr);return 2
    print(json.dumps(o,indent=2))
    return 0
if __name__=="__main__": sys.exit(main())
