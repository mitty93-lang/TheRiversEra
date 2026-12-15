"""Exact probability mass of a sum of finite independent integer quantities."""
from collections import defaultdict
from fractions import Fraction as F
import json,re,sys

def probability(x):
    if type(x) is int and x in (0,1): return F(x)
    if isinstance(x,str) and len(x)<=24 and re.fullmatch(r'[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x):
        p=F(x)
        if 0<=p<=1:return p
    raise ValueError('probabilities must be exact numbers from 0 to 1')

def compute(doc):
    if not isinstance(doc,dict) or set(doc)!={'independent_terms','threshold'}:
        raise ValueError('expected independent_terms and threshold')
    groups,threshold=doc['independent_terms'],doc['threshold']
    if not isinstance(groups,list) or not 1<=len(groups)<=20 or type(threshold) is not int or abs(threshold)>10**10:
        raise ValueError('expected 1 to 20 terms and an integer threshold')
    dist={0:F(1)}
    work=0
    for rows in groups:
        if not isinstance(rows,list) or not 1<=len(rows)<=100:
            raise ValueError('each term requires 1 to 100 support rows')
        term={}
        for row in rows:
            if not isinstance(row,list) or len(row)!=2:
                raise ValueError('expected an outcome and its probability')
            x,p=row
            if type(x) is not int or abs(x)>10**8 or x in term:
                raise ValueError('duplicate or invalid integer outcome')
            term[x]=probability(p)
        if sum(term.values())!=1:
            raise ValueError('each term probability must sum exactly to one')
        term={k:p for k,p in term.items() if p}
        work+=len(dist)*len(term)
        if work>100000:
            raise ValueError('convolution exceeds supported pair budget')
        nxt=defaultdict(F)
        for x,p in dist.items():
            for y,q in term.items():nxt[x+y]+=p*q
        dist=nxt
    mean=sum(x*p for x,p in dist.items())
    return {'pmf':[[x,str(p)] for x,p in sorted(dist.items())],
            'threshold':threshold,'probability_at_least':str(sum(p for x,p in dist.items() if x>=threshold)),
            'mean':str(mean),'variance':str(sum((x-mean)**2*p for x,p in dist.items()))}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: massconvolution.py case.json')
        with open(sys.argv[1],'rb') as f:d=f.read(262145)
        if len(d)>262144:raise ValueError('input too large')
        print(json.dumps(compute(json.loads(d)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
