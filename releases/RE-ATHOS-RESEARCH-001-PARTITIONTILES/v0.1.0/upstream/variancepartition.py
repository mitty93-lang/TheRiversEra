"""Decompose observed one-way variation using exact rational arithmetic."""
from fractions import Fraction as F
import json,re,sys

def n(v):
    if type(v) is int and abs(v)<10**32:return F(v)
    if isinstance(v,str) and len(v)<=36 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',v):return F(v)
    raise ValueError('expected exact bounded integer or quoted rational measurement')

def audit(doc):
    if not isinstance(doc,dict) or not 2<=len(doc)<=100 or any(not k or len(k)>80 or not isinstance(v,list) or not v for k,v in doc.items()):
        raise ValueError('expected 2 to 100 nonempty named groups')
    size=sum(map(len,doc.values()))
    if size>10000:raise ValueError('at most 10000 observations')
    rows={k:list(map(n,v)) for k,v in doc.items()}
    center=sum(sum(v) for v in rows.values())/size
    between=within=F(0);group={}
    for k,v in rows.items():
        mean=sum(v)/len(v)
        within+=sum((x-mean)**2 for x in v)
        between+=len(v)*(mean-center)**2
        group[k]={'count':len(v),'mean':str(mean)}
    total=between+within
    return {'groups':group,'grand_mean':str(center), 'ss_total':str(total),
            'ss_between':str(between),'ss_within':str(within),
            'between_share':str(between/total) if total else None,
            'df_between':len(rows)-1,'df_within':size-len(rows)}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: variancepartition.py groups.json')
        with open(sys.argv[1],'rb') as f:r=f.read(300001)
        if len(r)>300000:raise ValueError('file too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
