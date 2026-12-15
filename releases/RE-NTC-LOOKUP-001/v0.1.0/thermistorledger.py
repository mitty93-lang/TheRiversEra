"""Review resistance readings against a strictly monotone NTC reference table."""
from decimal import Decimal as D, InvalidOperation, localcontext
import json,sys

def num(v):
    if type(v) not in (str,int) or len(str(v))>32:raise ValueError('expected bounded decimal or integer')
    d=D(v)
    if not d.is_finite() or abs(d)>10**12 or (d and d.adjusted() < -12):raise ValueError('numeric value outside supported bounds')
    return d

def review(doc):
    if not isinstance(doc,dict) or set(doc)!={'anchors','resistance_ohms'}:raise ValueError('expected anchors and resistance_ohms')
    a,q=doc['anchors'],doc['resistance_ohms']
    if not isinstance(a,list) or not 2<=len(a)<=100 or not isinstance(q,list) or len(q)>2000:
        raise ValueError('expected 2 to 100 anchors and at most 2000 readings')
    if any(not isinstance(z,list) or len(z)!=2 for z in a):raise ValueError('anchors need temperature C and resistance ohms')
    rows=[tuple(map(num,z)) for z in a]
    if any(r<=0 or t<=D('-273.15') or t>1000 for t,r in rows) or any(t>=s or r<=p for (t,r),(s,p) in zip(rows,rows[1:])):
        raise ValueError('temperatures must increase and positive NTC resistances must decrease')
    out=[]
    k=D('273.15')
    with localcontext() as ctx:
        ctx.prec=42
        for x in q:
            r=num(x)
            if r<=0:raise ValueError('reading resistance must be positive')
            if r>rows[0][1] or r<rows[-1][1]:
                out.append({'status':'outside','temperature_c':None})
                continue
            for (t,h),(s,l) in zip(rows,rows[1:]):
                if l<=r<=h:
                    if r==h or r==l:
                        y=t if r==h else s
                        status='anchor'
                    else:
                        f=(r/h).ln()/(l/h).ln()
                        y=1/((1-f)/(t+k)+f/(s+k))-k
                        status='interpolated'
                    out.append({'status':status,'temperature_c':str(y.quantize(D('0.000001')))})
                    break
    return {'readings':out}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: thermistorledger.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(300001)
        if len(r)>300000:raise ValueError('input too large')
        print(json.dumps(review(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,InvalidOperation,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
