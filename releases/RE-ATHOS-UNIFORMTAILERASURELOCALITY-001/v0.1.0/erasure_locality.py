"""Exact protected status-code frontier when the possible erasure is localized."""
import itertools as it
import argparse
import json

def frontier(states, max_ordinary, max_protected):
    if type(states) is not int or not 2<=states<=4 or type(max_ordinary) is not int or not 0<=max_ordinary<=6 or type(max_protected) is not int or not 0<=max_protected<=3:
        raise ValueError("expected 2–4 statuses, 0–6 ordinary bits, 0–3 protected bits")
    out={}
    for mode in ('none','ordinary','protected','either'):
        fo=mode in ('ordinary','either')
        fp=mode in ('protected','either')
        def ok(do,dp):
            return (dp>0 or do>=3+fo) and (not fp or dp!=1 or do>=3)
        witnesses={}
        for p in range(max_protected+1):
            for o in range(max_ordinary+1):
                if any(x<=p and y<=o for x,y in witnesses):
                    continue
                types=range(1<<(states-1))
                for a,b in it.product(it.combinations_with_replacement(types,o),it.combinations_with_replacement(types,p)):
                    code=(0,)+tuple(sum(((x>>j)&1)<<k for k,x in enumerate(a+b)) for j in range(states-1))
                    if all(ok(((u^v)&((1<<o)-1)).bit_count(),((u^v)>>o).bit_count()) for u,v in it.combinations(code,2)):
                        witnesses[p,o]=[format(x,f'0{p+o}b') for x in code]
                        break
        out[mode]=[dict(protected=p,ordinary=o,words=w) for (p,o),w in witnesses.items()]
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    args=parser.parse_args()
    with open(args.input,encoding='utf-8') as stream:
        print(json.dumps(frontier(**json.load(stream)),indent=2,sort_keys=True))
