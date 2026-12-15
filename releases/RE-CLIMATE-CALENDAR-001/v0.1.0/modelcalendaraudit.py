"""Decode exported whole-day CF coordinates for three fixed-length model calendars."""
from collections import Counter
import json,re,sys

COMMON=(31,28,31,30,31,30,31,31,30,31,30,31)
MONTHS={'360_day':(30,)*12,'noleap':COMMON,'365_day':COMMON,
        'all_leap':(31,29,*COMMON[2:]),'366_day':(31,29,*COMMON[2:])}

def audit(doc):
    if not isinstance(doc,dict) or set(doc)!={'calendar','units','offsets'}:
        raise ValueError('expected calendar, units and offsets')
    cal,units,v=doc['calendar'],doc['units'],doc['offsets']
    if not isinstance(cal,str) or cal not in MONTHS:raise ValueError('unsupported model calendar')
    if not isinstance(units,str):raise ValueError('invalid units')
    m=re.fullmatch(r'days since ([0-9]{4})-([0-9]{2})-([0-9]{2})(?:[ T]00:00(?::00)?)?',units)
    if not m:raise ValueError('use days since YYYY-MM-DD at midnight without timezone')
    a,b,c=map(int,m.groups());months=MONTHS[cal];year=sum(months)
    if not 1<=a<=9999 or not 1<=b<=12 or not 1<=c<=months[b-1]:
        raise ValueError('origin date invalid for declared calendar')
    if not isinstance(v,list) or not 1<=len(v)<=10000 or any(type(n) is not int or abs(n)>4000000 for n in v):
        raise ValueError('expected 1 to 10000 whole day offsets')
    origin=(a-1)*year+sum(months[:b-1])+c-1
    def date(n):
        y,d=divmod(origin+n,year)
        if not 0<=y<=9998:raise ValueError('decoded year outside 1 to 9999')
        b=0
        while d>=months[b]:d-=months[b];b+=1
        return f'{y+1:04d}-{b+1:02d}-{d+1:02d}'
    counts=Counter(v); offsets=sorted(counts)
    gaps=[{'start':date(p+1),'end':date(q-1),'days':q-p-1} for p,q in zip(offsets,offsets[1:]) if q>p+1]
    return {'calendar':cal,'dates':[date(n) for n in v],'gap_ranges':gaps,
            'duplicate_offsets':[n for n in offsets if counts[n]>1]}

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: modelcalendaraudit.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(300001)
        if len(r)>300000:raise ValueError('file too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
