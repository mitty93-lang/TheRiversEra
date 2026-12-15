"""Recombine saved non-overlapping sound-level intervals without treating gaps as silence."""
from decimal import Decimal as D, InvalidOperation, localcontext
import json, sys
from fractions import Fraction as F

def audit(doc):
    if not isinstance(doc,dict) or set(doc)!={'end_seconds','intervals'}:raise ValueError('expected end_seconds and intervals')
    end,rows=doc['end_seconds'],doc['intervals']
    if type(end) is not int or not 0<end<=10**9 or not isinstance(rows,list) or not 1<=len(rows)<=2000:
        raise ValueError('invalid duration or interval list')
    records=[]
    for r in rows:
        if not isinstance(r,list) or len(r)!=4:raise ValueError('expected start, stop, level, weighting')
        s,e,l,w=r
        if type(s) is not int or type(e) is not int or not 0<=s<e<=end or type(l) not in (str,int) or len(str(l))>24 or w not in ('A','C','Z'):
            raise ValueError('invalid interval')
        l=D(l)
        if not l.is_finite() or not -100<=l<=250:raise ValueError('invalid acoustic level')
        records.append((s,e,l,w))
    if len({r[3] for r in records})!=1:raise ValueError('weighting must be consistent')
    records.sort()
    previous=0; gaps=[]; covered=0
    with localcontext() as ctx:
        ctx.prec=44
        energy=D(0)
        for s,e,l,w in records:
            if s<previous:raise ValueError('overlapping intervals')
            if s>previous:gaps.append([previous,s])
            energy+=D(e-s)*(D(10)**(l/10))
            covered+=e-s
            previous=e
        if previous<end:gaps.append([previous,end])
        leq=(10*(energy/covered).log10()).quantize(D('0.000001'))
    return {'observed_leq_db':str(leq),'weighting':records[0][3],
         'covered_seconds':covered,'coverage_fraction':str(F(covered,end)),
         'unobserved_ranges':gaps,'full_period_leq_db':None if gaps else str(leq)}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: acousticledger.py case.json')
        with open(sys.argv[1],'rb') as f:data=f.read(1048577)
        if len(data)>1048576:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(data)),sort_keys=True))
    except (OSError,ValueError,InvalidOperation,RecursionError) as e:
        print(e,file=sys.stderr)
        return 2
    return 0
if __name__=='__main__':sys.exit(main())
