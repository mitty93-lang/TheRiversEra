"""Exact classroom linear algebra: row certificates, constraints, and compatible systems."""
import argparse,json,re,hashlib
from fractions import Fraction as F
from pathlib import Path
from matrixlab import reduced
AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def value(s):
    if type(s) not in (int,str) or len(str(s))>32 or not re.fullmatch(r"[+-]?\d+(?:/\d+|\.\d+)?",str(s)):raise ValueError("use bounded integers, decimal strings, or rational strings")
    return F(s)
def parse(a):
    if type(a)is not list or not 1<=len(a)<=16 or type(a[0])is not list or not 1<=len(a[0])<=16 or any(type(row)is not list or len(row)!=len(a[0]) for row in a):raise ValueError("expected 1–16 by 1–16 rectangular matrix")
    return [[value(x) for x in row] for row in a]
def smat(a):return [list(map(str,r)) for r in a]
def mul(a,b):return [[sum((x*y for x,y in zip(r,c)),F(0)) for c in zip(*b)] for r in a]
def identity(n):return [[F(i==j) for j in range(n)] for i in range(n)]
def elimination(a):
    m,n=len(a),len(a[0]);r=[row[:] for row in a];e=identity(m);p=0;piv=[];ops=[];factor=F(1)
    for c in range(n):
        u=next((i for i in range(p,m) if r[i][c]),None)
        if u is None:continue
        if u!=p:
            r[u],r[p]=r[p],r[u];e[u],e[p]=e[p],e[u];factor=-factor;ops.append({"swap":[p,u]})
        v=r[p][c];factor*=v
        r[p]=[x/v for x in r[p]];e[p]=[x/v for x in e[p]];ops.append({"scale":p,"factor":str(1/v)})
        for i in range(m):
            if i!=p and r[i][c]:
                v=-r[i][c];r[i]=[x+v*y for x,y in zip(r[i],r[p])];e[i]=[x+v*y for x,y in zip(e[i],e[p])];ops.append({"add_to":i,"from":p,"factor":str(v)})
        piv.append(c);p+=1
        if p==m:break
    if mul(e,a)!=r:raise ArithmeticError("row certificate failure")
    return r,e,piv,ops,factor
def solve(obj):
    if type(obj)is not dict or set(obj)-{"matrix","rhs"} or "matrix" not in obj:raise ValueError("matrix and optional rhs required")
    a=parse(obj["matrix"]);m,n=len(a),len(a[0]);r,e,piv,ops,factor=elimination(a)
    legacy=reduced(obj["matrix"])
    if legacy["reduced_row_echelon"]!=smat(r) or legacy["pivot_columns_zero_based"]!=piv:raise ArithmeticError("legacy RREF mismatch")
    rank=len(piv);left=e[rank:]
    if any(v for row in mul(left,a) for v in row):raise ArithmeticError("left dependency mismatch")
    out={"schema":"athos.matrixrelations.workbook.v2","credit":AUTHOR,"matrix":smat(a),"rank":rank,"nullity":n-rank,"left_nullity":m-rank,"rref":smat(r),"row_transform":smat(e),"row_operations":ops,"pivot_columns":piv,"free_columns":legacy["free_columns_zero_based"],"nullspace":legacy["basis"],"left_nullspace":smat(left),"column_basis":smat([[row[c] for c in piv] for row in a]),"row_basis":smat(r[:rank]),"determinant":None,"inverse":None,"systems":[]}
    if m==n:
        out["determinant"]=str(factor if rank==n else 0)
        if rank==n:
            if mul(a,e)!=identity(n) or mul(e,a)!=identity(n):raise ArithmeticError("inverse certificate")
            out["inverse"]=smat(e)
    if "rhs" in obj:
        rhs=parse(obj["rhs"])
        if len(rhs)!=m:raise ValueError("rhs row count mismatch")
        rhs_cols=list(zip(*rhs));tr=mul(e,rhs)
        for j,b in enumerate(rhs_cols):
            witnesses=[i for i in range(rank,m) if tr[i][j]]
            if witnesses:
                i=witnesses[0];out["systems"].append({"column":j,"status":"inconsistent","left_witness":list(map(str,e[i])),"witness_dot_rhs":str(tr[i][j])});continue
            x=[F(0)]*n
            for i,c in enumerate(piv):x[c]=tr[i][j]
            if [sum((a0*x0 for a0,x0 in zip(row,x)),F(0)) for row in a]!=list(b):raise ArithmeticError("particular solution mismatch")
            out["systems"].append({"column":j,"status":"unique" if rank==n else "affine","particular":list(map(str,x)),"homogeneous_basis":legacy["basis"]})
    return out
def nodup(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate JSON key")
        d[k]=v
    return d
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("worksheet",type=Path);a=p.parse_args()
    try:
        with a.worksheet.open("rb") as f:b=f.read(32769)
        if len(b)>32768:raise ValueError("input size limit")
        r=solve(json.loads(b,object_pairs_hook=nodup));r["input_sha256"]=hashlib.sha256(b).hexdigest();print(json.dumps(r,sort_keys=True,indent=2));return 0
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
