"""Audit saved GTFS stop times without wrapping service-day hours at midnight."""
import csv,io,json,re,sys

def seconds(s):
    m=re.fullmatch(r'([0-9]{1,3}):([0-5][0-9]):([0-5][0-9])',s)
    if not m:raise ValueError('invalid service-day time')
    h,m,s=map(int,m.groups())
    return 3600*h+60*m+s

def audit(text):
    data=csv.reader(io.StringIO(text,newline=''),strict=True)
    head=next(data,None);need=('trip_id','stop_sequence','arrival_time','departure_time')
    if not head or len(head)!=len(set(head)) or not set(need)<=set(head):raise ValueError('missing or duplicate stop_times columns')
    idx=[head.index(k) for k in need]
    trips={}
    for row in data:
        if len(row)!=len(head):raise ValueError('incorrect field count')
        trip,raw,arrival,departure=(row[i] for i in idx)
        if not trip or len(trip)>128 or not re.fullmatch(r'[0-9]{1,9}',raw):raise ValueError('invalid trip or sequence')
        seq=int(raw)
        stops=trips.setdefault(trip,{})
        if seq in stops:raise ValueError('duplicate stop sequence within trip')
        stops[seq]=(seconds(arrival) if arrival else None,seconds(departure) if departure else None)
    if not trips:raise ValueError('no stop records')
    out={}
    for trip,rows in sorted(trips.items()):
        previous=None;events=[];issues=[]
        for seq,(a,d) in sorted(rows.items()):
            events.append({'sequence':seq,'arrival_seconds':a,'departure_seconds':d})
            if a is None or d is None:issues.append({'sequence':seq,'type':'missing_time'})
            if a is not None and d is not None and d<a:issues.append({'sequence':seq,'type':'departure_before_arrival'})
            if previous is not None and any(t is not None and t<previous for t in (a,d)):
                issues.append({'sequence':seq,'type':'service_time_reversal'})
            known=[t for t in (previous,a,d) if t is not None]
            previous=max(known) if known else None
        out[trip]={'stops':events,'findings':issues}
    return {'trips':out,'findings':sum(len(t['findings']) for t in out.values())}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: overnightstops.py stop_times.txt')
        with open(sys.argv[1],'rb') as f:r=f.read(2000001)
        if len(r)>2000000:raise ValueError('file too large')
        v=audit(r.decode('utf-8-sig'))
        print(json.dumps(v,sort_keys=True))
        return 1 if v['findings'] else 0
    except (OSError,ValueError,csv.Error) as e:
        print(e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
