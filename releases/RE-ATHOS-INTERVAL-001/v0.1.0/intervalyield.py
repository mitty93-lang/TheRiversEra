"""Maximize fixed task value on one shared resource, with half-open time windows."""
from bisect import bisect_right
import json, sys

def plan(rows):
    if not isinstance(rows,list) or len(rows)>2000:
        raise ValueError('expected at most 2000 jobs')
    jobs=[]
    ids=set()
    for row in rows:
        if not isinstance(row,list) or len(row)!=4:
            raise ValueError('expected [id,start,end,value]')
        k,s,e,v=row
        if not isinstance(k,str) or not 1<=len(k)<=80 or k in ids or any(type(x)!=int or abs(x)>10**12 for x in (s,e,v)) or s>=e or v<0:
            raise ValueError('invalid job, duplicate label or reversed interval')
        ids.add(k)
        jobs.append((e,s,k,v))
    jobs.sort()
    end=[j[0] for j in jobs]
    best=[0]
    choices=[]
    for i,(e,s,k,v) in enumerate(jobs):
        prev=bisect_right(end,s,0,i)
        take=best[prev]+v>best[-1]
        best.append(best[prev]+v if take else best[-1])
        choices.append((take,prev,k))
    selected=[]
    i=len(jobs)
    while i:
        take,prev,k=choices[i-1]
        if take: selected.append(k);i=prev
        else:i-=1
    return {'selected':selected[::-1],'value':best[-1]}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: intervalyield.py jobs.json')
        with open(sys.argv[1],'rb') as f:r=f.read(262145)
        if len(r)>262144:raise ValueError('input too large')
        print(json.dumps(plan(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr)
        return 2
    return 0

if __name__=='__main__':sys.exit(main())
