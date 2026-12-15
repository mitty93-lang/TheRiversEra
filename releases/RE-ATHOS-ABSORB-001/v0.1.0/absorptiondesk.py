"""Solve exact time and outcome statistics for a finite absorbing Markov chain."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import re

def probability(z):
    if type(z) is int and z in (0,1): return F(z)
    if isinstance(z,str) and len(z)<=30 and re.fullmatch(r'[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',z):
        p=F(z)
        if 0<=p<=1:return p
    raise ValueError('probabilities must be integers or quoted exact values in [0,1]')

def solve(a, right):
    m=[list(x)+list(y) for x,y in zip(a,right)]
    n=len(a)
    for i in range(n):
        j=next((q for q in range(i,n) if m[q][i]),None)
        if j is None:raise ValueError('transient system is singular')
        m[i],m[j]=m[j],m[i]
        pivot=m[i][i]
        m[i]=[x/pivot for x in m[i]]
        for j in range(n):
            if j==i:continue
            k=m[j][i]
            if k:m[j]=[x-k*y for x,y in zip(m[j],m[i])]
    return [row[n:] for row in m]

def summarize(doc):
    if not isinstance(doc,dict) or set(doc)!={'states','transitions'}:
        raise ValueError('expected states and transitions')
    names,rows=doc['states'],doc['transitions']
    if not isinstance(names,list) or not 1<=len(names)<=30 or any(not isinstance(x,str) or not x.strip() or len(x)>80 for x in names):
        raise ValueError('expected 1 to 30 nonempty state labels')
    n=len(names)
    if len(set(names))!=n or not isinstance(rows,list) or len(rows)!=n or any(not isinstance(r,list) or len(r)!=n for r in rows):
        raise ValueError('state labels must be unique and transitions square')
    p=[list(map(probability,r)) for r in rows]
    if any(sum(r)!=1 for r in p):raise ValueError('each transition row must sum exactly to one')
    end=[i for i in range(n) if p[i][i]==1]
    reached=set(end)
    while True:
        next_set=reached|{i for i in range(n) if any(p[i][j] for j in reached)}
        if next_set==reached:break
        reached=next_set
    if len(reached)!=n:
        raise ValueError('states unable to reach an absorbing outcome: '+', '.join(names[i] for i in range(n) if i not in reached))
    transient=[i for i in range(n) if i not in end]
    a=[[F(i==j)-p[i][j] for j in transient] for i in transient]
    out=solve(a,[[F(1)]+[p[i][j] for j in end] for i in transient])
    second=solve(a,[[2*r[0]-1] for r in out])
    stats={}
    for i in end:
        stats[names[i]]={'mean_steps':'0','variance_steps':'0',
                        'outcome_probabilities':{names[j]:str(int(i==j)) for j in end}}
    for i,r,s in zip(transient,out,second):
        stats[names[i]]={'mean_steps':str(r[0]),'variance_steps':str(s[0]-r[0]*r[0]),
                        'outcome_probabilities':{names[j]:str(v) for j,v in zip(end,r[1:])}}
    return {'outcomes':[names[i] for i in end],'from_state':stats}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',type=Path)
    a=p.parse_args()
    try:
        with a.case.open('rb') as f:
            raw=f.read(65537)
        if len(raw)>65536:raise ValueError('input exceeds 65536 bytes')
        output=summarize(json.loads(raw))
    except (OSError,ValueError,RecursionError) as e:
        p.exit(2,f'absorptiondesk: {e}\n')
    print(json.dumps(output,sort_keys=True,indent=2))

if __name__=='__main__':main()
