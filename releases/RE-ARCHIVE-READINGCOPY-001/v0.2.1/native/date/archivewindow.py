"""Audit date-only Level 0 EDTF metadata without inventing date precision."""
from datetime import date
from calendar import monthrange
import json,re,sys

def date_bounds(s):
    m=re.fullmatch(r'([0-9]{4})(?:-([0-9]{2})(?:-([0-9]{2}))?)?',s)
    if not m:raise ValueError('use a positive four-digit year with optional month and day')
    a,b,c=m.groups();y=int(a)
    if c:
        d=date(y,int(b),int(c));return d,d,'day'
    if b:
        n=int(b);d=date(y,n,1);return d,date(y,n,monthrange(y,n)[1]),'month'
    return date(y,1,1),date(y,12,31),'year'

def audit(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=4000 or any(not isinstance(s,str) or len(s)>21 for s in rows):
        raise ValueError('expected a JSON array of 1 to 4000 date expressions')
    result=[]
    for s in rows:
        parts=s.split('/')
        if len(parts)==1:
            a,b,precision=date_bounds(s)
            lower,upper=(a,b); certain=[str(a),str(b)] if a==b else None
            p=[precision]
        elif len(parts)==2:
            a,b,p0=date_bounds(parts[0]); c,d,p1=date_bounds(parts[1])
            if a>d:raise ValueError('interval endpoints cannot be in chronological order')
            lower,upper=a,d
            certain=[str(b),str(c)] if b<=c else None
            p=[p0,p1]
        else:raise ValueError('an interval requires exactly two closed endpoints')
        result.append({'input':s,'precision':p,'possible':[str(lower),str(upper)],'guaranteed':certain})
    return {'records':result}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: archivewindow.py date-list.json')
        with open(sys.argv[1],'rb') as f:r=f.read(250001)
        if len(r)>250000:raise ValueError('file too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
