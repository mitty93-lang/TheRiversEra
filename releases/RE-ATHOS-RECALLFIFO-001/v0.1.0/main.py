# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
if __name__ == '__main__':
    import sys
    print('Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY',file=sys.stderr)
def solve(data):
    from functools import lru_cache
    from math import inf
    if type(data)!=dict or set(data)!={'rows','labels','gaps','service','reads','recalls','slots'}:raise ValueError()
    rows,y,gaps,cost,cap,r=(data[k] for k in ('rows','labels','gaps','service','reads','recalls'))
    if type(cost)!=list or not 1<=len(cost)<=6:raise ValueError()
    n=len(cost)
    slots=data['slots']
    if type(slots)!=int or not 0<=slots<=n:raise ValueError()
    if type(rows)!=list or not 1<=len(rows)<=64 or type(y)!=list or len(y)!=len(rows):raise ValueError()
    if any(type(s)!=str or len(s)!=n or set(s)-set('01') for s in rows):raise ValueError()
    if any(type(v)!=int or not 0<=v<=63 for v in y):raise ValueError()
    if type(gaps)!=list or not 1<=len(gaps)<=16:raise ValueError()
    for vector in gaps+[cost]:
        if type(vector)!=list or len(vector)!=n or any(type(v)!=int or not 0<=v<=1000000 for v in vector):raise ValueError()
    if type(cap)!=int or type(r)!=int or not 0<=r<=cap<=n:raise ValueError()
    elapsed={(j,i):max(sum(g[j:i]) for g in gaps) for i in range(n+1) for j in range(i)}
    @lru_cache(None)
    def visit(ids,i,stored,budget,left):
        if len({y[a] for a in ids})==1:return 0
        if not budget:return inf
        def ask(j,cursor,remaining,quota):
            groups=[tuple(a for a in ids if rows[a][j]==bit) for bit in '01']
            if not all(groups) and j==i:return inf
            return max(visit(group,cursor,remaining,budget-1,quota) for group in groups if group)
        best=inf
        if i<n:
            best=ask(i,i+1,stored,left)
            if best:
                best=min(best,visit(ids,i+1,stored,budget,left))
                if left and len(stored)<slots:
                    best=min(best,visit(ids,i+1,stored+((i,0),),budget,left))
        if left:
            for j,delay in stored[:1]:
                age=elapsed[j,i]+delay+cost[j]
                if age>=best:continue
                rest=tuple((a,t+cost[j]) for a,t in stored if a!=j)
                best=min(best,max(age,ask(j,i,rest,left-1)))
        return best
    age=visit(tuple(range(len(y))),0,(),cap,r)
    return dict(lifetime=None if age==inf else age)

def unique(pairs):
    if len(dict(pairs))!=len(pairs):
        raise ValueError
    return dict(pairs)

if __name__=='__main__':
    import json
    try:
        raw=sys.stdin.buffer.read(8388609)
        if len(raw)>8388608:
            raise ValueError
        print(json.dumps(solve(json.loads(raw.decode('utf8'),object_pairs_hook=unique))))
    except (ValueError,RecursionError):
        print('Invalid input. See README.md for allowed values.',file=sys.stderr)
        sys.exit(2)
