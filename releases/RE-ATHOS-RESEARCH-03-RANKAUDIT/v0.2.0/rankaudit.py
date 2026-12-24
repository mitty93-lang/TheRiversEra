"""Calculate Spearman rank agreement with tied observations held at average rank."""
import argparse
from decimal import Decimal,localcontext
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import sys

def num(x):
    if not isinstance(x,str) or not re.fullmatch(r"-?[0-9]{1,16}(?:\.[0-9]{1,12})?",x):
        raise ValueError("expected bounded decimal")
    return Fraction(x)
def unique(items):
    out={}
    for k,v in items:
        if k in out:raise ValueError("duplicate key")
        out[k]=v
    return out
def ranks(xs):
    ordered=sorted(range(len(xs)),key=xs.__getitem__)
    rank2=[0]*len(xs);n=len(xs);groups=tied=0
    a=0
    while a<n:
        b=a+1
        while b<n and xs[ordered[a]]==xs[ordered[b]]:b+=1
        for q in ordered[a:b]:rank2[q]=a+b+1
        if b-a>1:groups+=1;tied+=b-a
        a=b
    return rank2,{"groups":groups,"observations":tied}
def result(data):
    if not isinstance(data,dict) or set(data)!={"pairs"} or not isinstance(data["pairs"],list) or not 2<=len(data["pairs"])<=10000:
        raise ValueError("expected 2–10,000 pairs")
    x=[];y=[]
    for p in data['pairs']:
        if not isinstance(p,list) or len(p)!=2:raise ValueError("expected pairs of values")
        a,b=map(num,p);x.append(a);y.append(b)
    rx,xt=ranks(x);ry,yt=ranks(y)
    mean2=len(x)+1
    sx=sum((a-mean2)**2 for a in rx);sy=sum((b-mean2)**2 for b in ry)
    if not sx or not sy:raise ValueError("constant rankings have undefined correlation")
    dot=sum((a-mean2)*(b-mean2) for a,b in zip(rx,ry))
    with localcontext() as ctx:
        ctx.prec=25
        rho=str(Decimal(dot)/Decimal(sx*sy).sqrt())
    return dict(schema="athos.rank-audit.v1",pairs=len(x),ties=dict(first=xt,second=yt),
                doubled_rank_dot=dot,doubled_rank_norms_squared=[sx,sy],
                spearman_rho=rho,rho_squared_exact=str(Fraction(dot**2,sx*sy)))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input",type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read((2<<20)+1)
        if len(raw)>2<<20:raise ValueError("input exceeds 2 MiB")
        r=result(json.loads(raw.decode('utf-8'),object_pairs_hook=unique))
        r['input_sha256']=hashlib.sha256(raw).hexdigest()
    except (OSError,ValueError,RecursionError) as e:
        print(f"Cannot compare ranks: {e}",file=sys.stderr);return 2
    print(json.dumps(r,indent=2,sort_keys=True))
    return 0
if __name__=='__main__':sys.exit(main())
