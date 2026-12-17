"""Exact multi-status codebook installation frontier under localized faults."""
from functools import lru_cache
from itertools import product
import json
import sys


def _vectors(v,k):
    if not isinstance(v,(list,tuple)) or not 1<=len(v)<=24:
        raise ValueError("budget menu: 1 to 24 vectors")
    if any(not isinstance(x,(list,tuple)) or len(x)!=k or any(type(y) is not int or not 0<=y<=8 for y in x) for x in v):
        raise ValueError("invalid localized budget vector")
    return sorted(set(map(tuple,v)))


def _one(width, E, F, statuses):
    N=sum(width)
    if 1<<N < statuses:return None
    # Pair result from UniformTailErasureFlipFrontier. Translation by XOR
    # leaves all distances and the legality of each disturbance unchanged.
    bad={tuple(min(w,e+f+g) for w,e,f,g in zip(width,a,b,c)) for a,b,c in product(E,F,F)}
    shift=0;masks=[]
    for w in width:
        masks.append(((1<<w)-1)<<shift);shift+=w
    sep=0
    for v in range(1,1<<N):
        d=tuple((v&m).bit_count() for m in masks)
        if not any(all(x<=y for x,y in zip(d,b)) for b in bad):sep|=1<<v
    @lru_cache(None)
    def edges(v):
        out=0;x=sep
        while x:
            bit=x&-x;x-=bit
            out|=1<<(v^(bit.bit_length()-1))
        return out
    @lru_cache(None)
    def extend(candidates,left):
        if left==0:return ()
        while candidates.bit_count()>=left:
            bit=candidates&-candidates;candidates-=bit
            v=bit.bit_length()-1
            rest=extend(candidates&edges(v),left-1)
            if rest is not None:return (v,*rest)
        return None
    tail=extend(sep,statuses-1)
    if tail is None:return None
    def text(v):
        bits=''.join(str((v>>i)&1) for i in range(N))
        out=[];j=0
        for w in width:out.append(bits[j:j+w]);j+=w
        return '|'.join(out)
    return [text(v) for v in (0,*tail)]


def solve(width_menu, erasures, flips, statuses):
    if type(statuses) is not int or not 2<=statuses<=6:raise ValueError("status count: 2 to 6")
    if not isinstance(width_menu,(list,tuple)) or not 1<=len(width_menu)<=64:
        raise ValueError("width menu: 1 to 64 compositions")
    k=len(width_menu[0]) if isinstance(width_menu[0],(list,tuple)) else 0
    if not 1<=k<=3 or any(not isinstance(x,(list,tuple)) or len(x)!=k or any(type(w) is not int or not 0<=w<=8 for w in x) or sum(x)>10 for x in width_menu):
        raise ValueError("use one to three classes and no more than ten total bits")
    E=_vectors(erasures,k);F=_vectors(flips,k)
    out=[];infeasible=[]
    for w in sorted(set(map(tuple,width_menu)),key=lambda z:(sum(z),z)):
        if any(all(a<=b for a,b in zip(z["width"],w)) for z in out):continue
        c=_one(w,E,F,statuses)
        if c is None:infeasible.append(list(w))
        else:out.append({"width":list(w),"codebook":c})
    return {"statuses":statuses,"frontier":sorted(out,key=lambda z:z["width"]),"checked_infeasible_widths":sorted(infeasible)}


def main():
    if len(sys.argv)!=2:raise SystemExit("usage: python joint_fault_codebook.py EXAMPLE.json")
    try:
        with open(sys.argv[1],"rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("input too large")
        d=json.loads(b)
        if not isinstance(d,dict) or set(d)!={"profiles"} or not isinstance(d["profiles"],list) or not 1<=len(d["profiles"])<=12:
            raise ValueError("expected named profiles")
        out={}
        for p in d["profiles"]:
            if not isinstance(p,dict) or set(p)!={"name","width_menu","erasures","flips","statuses"} or type(p["name"]) is not str or p["name"] in out:
                raise ValueError("invalid or duplicate profile")
            out[p["name"]]=solve(**{k:v for k,v in p.items() if k!='name'})
        print(json.dumps(out,sort_keys=True))
    except (ValueError,TypeError,OSError) as e:raise SystemExit(str(e))

if __name__=="__main__":main()
