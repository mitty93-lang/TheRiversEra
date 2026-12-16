"""Certify a common parameter under multiple exact shortfall caps."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubicorbit import controls,cut,integer,q,solve as risk

def solve(case):
    depth=integer(case["depth"],0,9)
    lo,hi=map(q,case["interval"])
    models=case["models"]
    if not isinstance(models,dict) or not 2<=len(models)<=4:
        raise ValueError("provide two to four named models")
    names=sorted(models)
    expressions={}
    vectors=[]
    for name in names:
        spec=models[name]
        limit=q(spec["risk_limit"])
        if not 0<=limit<=1: raise ValueError("risk cap outside [0,1]")
        coeffs=list(map(F,risk(dict(spec,interval=case["interval"],depth=0))["risk_polynomial"]))
        expressions[name]={"risk_polynomial":list(map(str,coeffs)),"risk_limit":str(limit)}
        coeffs[0]-=limit
        coeffs.extend([F(0)]*(4-len(coeffs)))
        vectors.append(controls(coeffs,lo,hi))
    cells=[]
    widths={s:F(0) for s in ("within_all","excluded","unresolved")}
    def visit(a,b,vs,left):
        witness=[]
        if all(max(v)<=0 for v in vs):
            status="within_all"
        else:
            status="unresolved"
            singles=[(names[i],) for i,v in enumerate(vs) if min(v)>0]
            pairs=[(names[i],names[j]) for i,j in combinations(range(len(vs)),2)
                   if min(x+y for x,y in zip(vs[i],vs[j]))>0]
            if singles or pairs:
                status="excluded"; witness=list((singles or pairs)[0])
            elif left and a<b:
                ls,rs=zip(*(cut(v) for v in vs))
                mid=(a+b)/2
                visit(a,mid,ls,left-1); visit(mid,b,rs,left-1)
                return
        widths[status]+=b-a
        cells.append({"interval":[str(a),str(b)],"status":status,
                      "positive_sum_witness":witness,
                      "excess_enclosures":{name:[str(min(v)),str(max(v))] for name,v in zip(names,vs)}})
    visit(lo,hi,vectors,depth)
    if sum(widths.values())!=hi-lo: raise ArithmeticError("partition coverage mismatch")
    safe=widths["within_all"]
    return {"models":expressions,"partition":cells,
            "length_enclosure":[str(safe),str(safe+widths["unresolved"])],
            "unresolved_length":str(widths["unresolved"])}

def main():
    try:
        if len(sys.argv)!=2: raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f: raw=f.read(65537)
        if len(raw)>65536: raise ValueError("input too large")
        print(json.dumps(solve(json.loads(raw)),indent=2,sort_keys=True))
        return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(f"orbitjointwindow: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
