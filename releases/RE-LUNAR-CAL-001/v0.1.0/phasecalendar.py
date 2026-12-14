import argparse,json,re,sys
from datetime import datetime,timezone
from pathlib import Path
ORDER=['New Moon','First Quarter','Full Moon','Last Quarter']
def events(raw):
    obj=json.loads(raw)
    if not isinstance(obj,dict) or obj.get('error') or type(obj.get('year'))!=int or not isinstance(obj.get('phasedata'),list):
        raise ValueError('not a complete annual USNO export')
    out=[]
    for r in obj['phasedata']:
        if not isinstance(r,dict) or any(type(r.get(k))!=int for k in ('year','month','day')):raise ValueError('invalid date')
        p,t=r.get('phase'),r.get('time')
        if p not in ORDER or not isinstance(t,str) or not re.fullmatch(r'[0-9]{2}:[0-9]{2}',t):raise ValueError('invalid phase or time')
        h,m=map(int,t.split(':'));d=datetime(r['year'],r['month'],r['day'],h,m,tzinfo=timezone.utc)
        if d.year!=obj['year'] or (out and (d<=out[-1][0] or ORDER.index(p)!=(ORDER.index(out[-1][1])+1)%4)):raise ValueError('out of sequence')
        out.append((d,p))
    if not 48<=len(out)<=51:raise ValueError('incomplete annual cycle')
    return out
def calendar(raw):
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Synthicsoft Labs LLC//PhaseCalendar//EN']
    for d,p in events(raw):
        s=d.strftime('%Y%m%dT%H%M%SZ')
        lines+=['BEGIN:VEVENT','UID:usno-phase-'+s+'@phasecalendar.local','DTSTAMP:20261214T000000Z','DTSTART:'+s,'SUMMARY:'+p+' (USNO Universal Time)','TRANSP:TRANSPARENT','END:VEVENT']
    return ('\r\n'.join(lines+['END:VCALENDAR'])+'\r\n').encode('ascii')
def main():
    p=argparse.ArgumentParser();p.add_argument('json',type=Path);a=p.parse_args()
    try:sys.stdout.buffer.write(calendar(a.json.read_bytes()))
    except (ValueError,OSError) as exc:print(exc,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
