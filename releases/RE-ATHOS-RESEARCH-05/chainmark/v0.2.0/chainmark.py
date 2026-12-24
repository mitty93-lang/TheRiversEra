"""Exact finite-horizon probabilities for a classroom Markov chain."""
import argparse,json,re,sys
from fractions import Fraction as F
from pathlib import Path
FORM=re.compile(r"(?:0|[1-9][0-9]{0,7})(?:/[1-9][0-9]{0,7})?")

def distribution(row,n):
    if type(row) is not list or len(row)!=n or any(type(x) is not str or not FORM.fullmatch(x) for x in row):
        raise ValueError("use nonnegative textual fractions such as 2/3")
    vals=[F(x) for x in row]
    if sum(vals)!=1:
        raise ValueError("every distribution row must sum to one")
    return vals

def solve(x):
    if type(x) is not dict or set(x)!={"states","start","transition","steps"}:
        raise ValueError("expected states, start, transition and steps")
    names=x["states"]
    if type(names) is not list or not 1<=len(names)<=12 or any(type(a) is not str or not a.strip() or len(a)>40 for a in names) or len(set(names))!=len(names):
        raise ValueError("expected 1–12 distinct short state names")
    n=len(names)
    steps=x["steps"]
    if type(steps) is not int or not 0<=steps<=30:
        raise ValueError("step limit is 0 through 30")
    p=distribution(x["start"],n)
    q=x["transition"]
    if type(q) is not list or len(q)!=n:
        raise ValueError("transition needs one row per state")
    rows=[distribution(row,n) for row in q]
    path=[]
    for t in range(steps+1):
        path.append([str(v) for v in p])
        if t < steps:
            p=[sum((p[i]*rows[i][j] for i in range(n)),F(0)) for j in range(n)]
    return {"states":names,"rows_by_step":path}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input",type=Path)
    a=ap.parse_args()
    try:
        with a.input.open("rb") as f:
            b=f.read(32769)
        if len(b)>32768:
            raise ValueError("input too large")
        print(json.dumps(solve(json.loads(b)),indent=2))
    except (OSError,ValueError,RecursionError) as e:
        print(str(e),file=sys.stderr)
        return 2
    return 0
if __name__=="__main__":sys.exit(main())
