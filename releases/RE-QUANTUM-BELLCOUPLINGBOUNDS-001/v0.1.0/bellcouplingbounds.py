"""Sharp two-link Pauli fidelity given only exact error marginals."""
from fractions import Fraction as F
from pathlib import Path
from collections import deque
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bellflag import LABELS,q

def offdiag(a,b):
    # Exact maximum flow with zero diagonal; reverse edges permit rerouting.
    cap=[[F(0)]*10 for _ in range(10)]
    for i in range(4):
        cap[8][i]=a[i];cap[4+i][9]=b[i]
        for j in range(4):
            if i!=j:cap[i][4+j]=F(1)
    while True:
        prev={8:None}; queue=deque([8])
        while queue and 9 not in prev:
            i=queue.popleft()
            for j,k in enumerate(cap[i]):
                if k>0 and j not in prev:prev[j]=i;queue.append(j)
        if 9 not in prev:break
        arcs=[];j=9
        while j!=8:
            i=prev[j];arcs.append((i,j));j=i
        q=min(cap[i][j] for i,j in arcs)
        for i,j in arcs:cap[i][j]-=q;cap[j][i]+=q
    if any(cap[8]):raise ArithmeticError("incomplete transport")
    return [[cap[j+4][i] for j in range(4)] for i in range(4)]

def solve(s):
    def p(k):
        row=s[k]
        if set(row)-set(LABELS):raise ValueError("unknown Pauli")
        z=[q(row.get(k,0)) for k in LABELS]
        if sum(z)!=1:raise ValueError("each marginal sums to one")
        return z
    a,b=p("left"),p("right")
    lows=[max(0,x+y-1) for x,y in zip(a,b)]
    highs=[min(x,y) for x,y in zip(a,b)]
    def witness(d):
        x=offdiag([v-w for v,w in zip(a,d)],[v-w for v,w in zip(b,d)])
        for i in range(4):x[i][i]=d[i]
        if list(map(sum,x))!=a or list(map(sum,zip(*x)))!=b:raise ArithmeticError("bad witness")
        return [list(map(str,row)) for row in x]
    lo,hi=sum(lows),sum(highs)
    return {"pauli_order":LABELS,"identity_interval":list(map(str,(lo,hi))),
            "mean_fidelity_interval":[str((1+2*x)/3) for x in (lo,hi)],
            "independent_identity":str(sum(x*y for x,y in zip(a,b))),
            "minimum_witness":witness(lows),"maximum_witness":witness(highs)}
if __name__=="__main__":
    try:
        if len(sys.argv)!=2:raise ValueError("supply JSON path")
        with Path(sys.argv[1]).open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("input too large")
        print(json.dumps(solve(json.loads(b)),indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,OSError) as e:
        print(e,file=sys.stderr);raise SystemExit(2)
