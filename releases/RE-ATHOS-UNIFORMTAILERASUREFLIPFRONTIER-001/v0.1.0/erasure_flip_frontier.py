"""Exact pairwise separation for marked erasures and localized bit flips."""
import itertools
import json
import sys


def _box(rows, width):
    if not isinstance(rows,(list,tuple)) or not 1<=len(rows)<=64:
        raise ValueError("a budget requires 1 to 64 vectors")
    if any(not isinstance(r,(list,tuple)) or len(r)!=len(width) or
           any(type(x) is not int or not 0<=x<=w for x,w in zip(r,width))
           for r in rows):
        raise ValueError("invalid budget vector")
    return _maximal(map(tuple,rows))


def _le(a,b):
    return all(x<=y for x,y in zip(a,b))


def _maximal(rows):
    u=set(rows)
    return sorted(x for x in u if not any(x!=y and _le(x,y) for y in u))


def frontier(width, erasures, flips):
    if not isinstance(width,(list,tuple)) or not 1<=len(width)<=3 or any(type(w) is not int or not 0<=w<=8 for w in width):
        raise ValueError("use one to three classes with widths from 0 to 8")
    e=_box(erasures,width)
    f=_box(flips,width)
    sums={tuple(min(w,x+y+z) for w,x,y,z in zip(width,a,b,c))
          for a,b,c in itertools.product(e,f,f)}
    bad=_maximal(sums)
    good=set()
    for d in itertools.product(*(range(w+1) for w in width)):
        if any(_le(d,x) for x in bad):continue
        if all(not d[i] or any(_le(tuple(x-(i==j) for j,x in enumerate(d)),b) for b in bad)
               for i in range(len(width))):
            good.add(d)
    return {"width":list(width),"max_confusable":[list(x) for x in bad],"min_separated":[list(x) for x in sorted(good)]}


def main():
    if len(sys.argv)!=2:raise SystemExit("usage: python erasure_flip_frontier.py EXAMPLE.json")
    try:
        with open(sys.argv[1],"rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("input is larger than 64 KiB")
        x=json.loads(raw)
        if not isinstance(x,dict) or set(x)!={"profiles"} or not isinstance(x["profiles"],list) or not 1<=len(x["profiles"])<=20:
            raise ValueError("one to twenty profiles required")
        out={}
        for n in x["profiles"]:
            if set(n)!={"name","width","erasures","flips"} or type(n["name"]) is not str or n["name"] in out:
                raise ValueError("invalid or duplicate profile")
            out[n["name"]]=frontier(n["width"],n["erasures"],n["flips"])
        print(json.dumps(out,sort_keys=True))
    except (ValueError,TypeError,OSError) as e:raise SystemExit(str(e))

if __name__=="__main__":main()
