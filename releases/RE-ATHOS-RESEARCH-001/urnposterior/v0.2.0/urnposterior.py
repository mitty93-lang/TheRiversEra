"""Track exact posterior urn probabilities for draws with replacement."""
from argparse import ArgumentParser
from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys


def key(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,48}",x):
        raise ValueError("invalid urn or color ID")
    return x


def solve(data):
    urns=data["urns"]
    colors=data["observations"]
    if not isinstance(urns,list) or not 1<=len(urns)<=20:
        raise ValueError("provide 1–20 urns")
    if not isinstance(colors,list) or len(colors)>50:
        raise ValueError("at most 50 observations")
    counts={}
    weights={}
    sizes={}
    for u in urns:
        k=key(u["id"])
        prior=u["prior"]
        c=u["contents"]
        if k in counts or type(prior) not in (int,str) or len(str(prior))>24:
            raise ValueError("duplicate urn or invalid prior")
        prior=F(prior)
        if not 0<=prior<=1 or prior.denominator>10000:
            raise ValueError("prior out of range")
        if not isinstance(c,dict) or not 1<=len(c)<=20:
            raise ValueError("invalid contents")
        counts[k]={key(color):n for color,n in c.items()}
        if any(type(n) is not int or not 0<=n<=1000 for n in c.values()) or not sum(c.values()):
            raise ValueError("invalid or empty urn")
        weights[k]=prior
        sizes[k]=sum(c.values())
    if sum(weights.values())!=1:
        raise ValueError("priors must sum to one exactly")
    steps=[]
    for i,color in enumerate(colors,1):
        color=key(color)
        joint={k:weights[k]*F(c.get(color,0),sizes[k]) for k,c in counts.items()}
        evidence=sum(joint.values())
        if not evidence:
            return dict(status="hold",reason="impossible_observation",step=i)
        weights={k:f/evidence for k,f in joint.items()}
        steps.append(dict(step=i,color=color,evidence_probability=str(evidence),
                          posterior={k:str(f) for k,f in sorted(weights.items())}))
    return dict(status="ready",steps=steps,posterior={k:str(f) for k,f in sorted(weights.items())})


def unique(pairs):
    obj={}
    for k,v in pairs:
        if k in obj: raise ValueError("duplicate JSON key")
        obj[k]=v
    return obj


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("experiment",type=Path)
    a=parser.parse_args()
    try:
        with a.experiment.open("rb") as f: raw=f.read(100001)
        if len(raw)>100000: raise ValueError("input exceeds 100 kB")
        result=solve(json.loads(raw,object_pairs_hook=unique))
    except (OSError,ValueError,TypeError,KeyError,ZeroDivisionError,RecursionError) as exc:
        print(f"Input error: {exc}",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return int(result["status"]=="hold")


if __name__=="__main__":
    sys.exit(main())
