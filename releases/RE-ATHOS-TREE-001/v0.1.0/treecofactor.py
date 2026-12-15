"""Compute exact weighted spanning-tree sums for abstract graph examples."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

def det(a):
    n=len(a)
    if not n:
        return 1
    sign,past=1,1
    for j in range(n-1):
        pivot=next((i for i in range(j,n) if a[i][j]),None)
        if pivot is None:
            return 0
        if pivot!=j:
            a[j],a[pivot]=a[pivot],a[j]
            sign=-sign
        p=a[j][j]
        for i in range(j+1,n):
            for k in range(j+1,n):
                a[i][k],r=divmod(p*a[i][k]-a[i][j]*a[j][k],past)
                if r:
                    raise ArithmeticError('fraction-free elimination invariant')
            a[i][j]=0
        past=p
    return sign*a[-1][-1]

def matrix_tree(n,edges,root,skip=None):
    a=[[0]*n for _ in range(n)]
    for k,(u,v,w) in enumerate(edges):
        if k!=skip:
            a[u][u]+=w
            a[v][v]+=w
            a[u][v]-=w
            a[v][u]-=w
    return det([[v for k,v in enumerate(row) if k!=root] for j,row in enumerate(a) if j!=root])

def report(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'vertices','edges','root','edge_queries'}:
        raise ValueError('expected vertices, edges, root, edge_queries')
    n,edges,r,queries=(cfg[k] for k in ('vertices','edges','root','edge_queries'))
    if type(n) is not int or not 1<=n<=40 or type(r) is not int or not 0<=r<n:
        raise ValueError('vertex count or cofactor root outside allowed range')
    if not isinstance(edges,list) or len(edges)>780:
        raise ValueError('expected at most 780 weighted edges')
    seen=set()
    for edge in edges:
        if not isinstance(edge,list) or len(edge)!=3 or any(type(i) is not int for i in edge):
            raise ValueError('edge must be [vertex, vertex, positive integer weight]')
        u,v,w=edge
        if not (0<=u<n and 0<=v<n and u!=v and 1<=w<=10**6):
            raise ValueError('edge endpoint or weight outside allowed range')
        pair=tuple(sorted((u,v)))
        if pair in seen:
            raise ValueError('duplicate undirected edge')
        seen.add(pair)
    if not isinstance(queries,list) or len(queries)>32 or any(type(k) is not int or not 0<=k<len(edges) for k in queries):
        raise ValueError('expected up to 32 zero-based edge indices')
    total=matrix_tree(n,edges,r)
    results=[]
    for i in queries:
        includes=total-matrix_tree(n,edges,r,skip=i)
        results.append(dict(index=i,weight_sum_containing_edge=includes,
                            weighted_fraction=str(Fraction(includes,total)) if total else None))
    return dict(vertices=n,cofactor_root=r,tree_weight_sum=total,edge_queries=results)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        with a.input.open('rb') as f:
            raw=f.read(64001)
        if len(raw)>64000:
            raise ValueError('input exceeds 64,000 bytes')
        data=report(json.loads(raw))
    except (OSError,ValueError,RecursionError) as exc:
        p.exit(2,f'treecofactor: {exc}\n')
    print(json.dumps(data,indent=2))

if __name__=='__main__':
    main()
