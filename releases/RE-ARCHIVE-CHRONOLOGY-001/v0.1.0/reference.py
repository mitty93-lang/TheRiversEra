"""Independent day enumeration from calendar fields, not interval relations."""
from datetime import date,timedelta
def days(text):
    y=int(text[:4]);start=date(y,1,1);end=date(y,12,31);out=[]
    for i in range((end-start).days+1):
        d=start+timedelta(days=i)
        if d.isoformat().startswith(text):out.append(d)
    return out
def outcomes(a,b):
    return {"before" if x<y else "after" if x>y else "same" for x in a for y in b}
