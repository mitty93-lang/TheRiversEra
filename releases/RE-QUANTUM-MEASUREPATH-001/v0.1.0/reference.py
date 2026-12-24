"""Independent state-vector oracle; standard complex floating point, no main-engine matrix calls."""
import math
from fractions import Fraction
from itertools import product
S=math.sqrt(.5)
STATES={"0":[1,0],"1":[0,1],"+":[S,S],"-":[S,-S],"+i":[S,1j*S],"-i":[S,-1j*S]}
BELL={"phi+":[S,0,0,S],"phi-":[S,0,0,-S],"psi+":[0,S,S,0],"psi-":[0,S,-S,0]}
def preparations(rows,n):
    for r in rows:
        if "bell" in r:v=BELL[r["bell"]]
        else:
            v=[1]
            for q in r["product"]:v=[a*b for a in v for b in STATES[q]]
        yield float(Fraction(r["weight"])),v
def pauli(v,word):
    n=len(word);out=[0j]*len(v)
    for idx,a in enumerate(v):
        j=idx;phase=1
        for q,P in enumerate(word):
            b=(idx>>(n-1-q))&1
            if P in "XY":j^=1<<(n-1-q)
            if P=="Y":phase*=1j if b==0 else -1j
            if P=="Z":phase*=1 if b==0 else -1
        out[j]+=phase*a
    return out
def gate(v,op,n):
    g=op["gate"]
    if g in "IXYZ" and len(g)==1:
        word=["I"]*n;word[op["qubit"]]=g;return pauli(v,"".join(word))
    out=[0j]*len(v)
    if g=="CNOT":
        for i,a in enumerate(v):
            b=i>>(n-1-op["control"])&1;j=i^(1<<(n-1-op["target"])) if b else i;out[j]+=a
    elif g=="S":
        for i,a in enumerate(v):out[i]=a*(1j if i>>(n-1-op["qubit"])&1 else 1)
    elif g=="H":
        mask=1<<(n-1-op["qubit"])
        for i,a in enumerate(v):
            b=bool(i&mask);out[i&~mask]+=a*S;out[i|mask]+=a*S*(-1 if b else 1)
    return out
def report(v,plan):
    n=v["qubits"];dim=1<<n;labels=[o["label"] for o in plan["operations"] if "measure" in o];out={}
    for outcome in product((1,-1),repeat=len(labels)):
        records=dict(zip(labels,outcome));rho=[[0j]*dim for _ in range(dim)];mass=0.
        for w,a in preparations(v["preparation"],n):
            for op in plan["operations"]:
                if "measure" in op:
                    b=pauli(a,op["measure"]);sign=records[op["label"]];a=[(x+sign*y)/2 for x,y in zip(a,b)]
                else:a=gate(a,op,n)
            mass+=w*sum(abs(x)**2 for x in a)
            for i in range(dim):
                for j in range(dim):rho[i][j]+=w*a[i]*a[j].conjugate()
        out[outcome]=(mass,rho)
    return out
