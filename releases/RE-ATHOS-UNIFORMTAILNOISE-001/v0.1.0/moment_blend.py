"""Sharp risk bounds under calibrated first and second raw moments."""
from fractions import Fraction as F
from itertools import combinations
import json,sys
from uniform_excess import solve as forward

def weights(cols, rhs):
    """Solve up to three independent columns in the three-row system."""
    n=len(cols)
    a=[list(row)+[v] for row,v in zip(zip(*cols),rhs)]
    for j in range(n):
        k=next((i for i in range(j,3) if a[i][j]),None)
        if k is None:return None
        a[j],a[k]=a[k],a[j]
        x=a[j][j]
        a[j]=[v/x for v in a[j]]
        for i in range(3):
            if i!=j:
                x=a[i][j]
                a[i]=[v-x*w for v,w in zip(a[i],a[j])]
    if any(r[-1] for r in a[n:]):return None
    return [r[-1] for r in a[:n]]

def solve(profiles,mean,second_moment,threshold):
    if not 1<=len(profiles)<=16:raise ValueError("invalid profile count")
    g=[[(F(a),F(b)) for a,b in s] for s in profiles]
    if any(not 1<=len(s)<=6 or any(a>=b for a,b in s) for s in g):raise ValueError("invalid supports")
    m,q,t=map(F,(mean,second_moment,threshold))
    cols=[]
    for s in g:
        u=sum((a+b)/2 for a,b in s)
        cols.append((F(1),u,u*u+sum((b-a)**2/12 for a,b in s)))
    v=[]
    for n in range(1,min(3,len(g))+1):
        for i in combinations(range(len(g)),n):
            w=weights([cols[j] for j in i],(F(1),m,q))
            if w is not None and all(x>0 for x in w):v.append(tuple(zip(i,w)))
    if not v:return dict(feasible=False)
    risks=[forward(s,t) for s in g]
    r=[(F(z["probability_above"]),F(z["expected_excess"])) for z in risks]
    p=[(sum(r[j][0]*x for j,x in a),sum(r[j][1]*x for j,x in a),a) for a in v]
    def best(k):
        h=[(b if k==0 else e if k==1 else e/b,a) for b,e,a in p if k!=2 or b]
        if not h:return None
        y,a=max(h)
        return dict(value=str(y),mixture=[dict(profile=j,weight=str(x)) for j,x in a])
    return dict(feasible=True,vertex_count=len(v),probability=best(0),expected_excess=best(1),conditional_excess=best(2))

if __name__=="__main__":
    try:
        with open(sys.argv[1],encoding="utf-8") as f:d=json.loads(f.read(32769))
        if set(d)!={"profiles","mean","second_moment","threshold"}:raise ValueError("unexpected fields")
        print(json.dumps(solve(**d),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError,ZeroDivisionError) as e:raise SystemExit(str(e))
