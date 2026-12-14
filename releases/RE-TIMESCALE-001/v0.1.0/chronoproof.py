import argparse,bisect,hashlib,json,re,sys
from datetime import datetime,timedelta,timezone
from pathlib import Path
EPOCH=datetime(1900,1,1,tzinfo=timezone.utc)
NS=1000000000
STAMP=re.compile(r'(\d{4}-\d\d-\d\d)T(\d\d):(\d\d):(\d\d)(?:\.(\d{1,9}))?Z')

def seconds(t):
    d=t-EPOCH
    return d.days*86400+d.seconds

class Table:
    def __init__(self,raw):
        self.hash=hashlib.sha256(raw).hexdigest()
        entries=[]; expires=[]
        lines=raw.decode('ascii').splitlines()
        signature=[line[2:].strip().replace(' ','').replace('\t','').lower() for line in lines if line.startswith('#h')]
        material=''.join(''.join(line[2:].split()) if line.startswith(('#@','#$')) else ''.join(line.partition('#')[0].split()) for line in lines)
        if signature!=[hashlib.sha1(material.encode('ascii')).hexdigest()]:
            raise ValueError('table NIST checksum is absent or invalid')
        for line in lines:
            if line.startswith('#@'):
                expires.append(int(line[2:].split()[0]))
            elif (data:=line.partition('#')[0].strip()):
                t,o=map(int,data.split())
                if t%86400: raise ValueError('table effective time is not UTC midnight')
                if entries and (t<=entries[-1][0] or o-entries[-1][1]!=1):
                    raise ValueError('table is not strictly increasing with positive unit leap seconds')
                entries.append((t,o))
        if not entries or entries[0]!=(2272060800,10) or len(expires)!=1 or expires[0]<=entries[-1][0]:
            raise ValueError('missing NIST start or valid expiration')
        self.epochs,self.offsets=map(tuple,zip(*entries))
        self.expiration=expires[0]
    def convert(self,label):
        match=STAMP.fullmatch(label)
        if match is None: raise ValueError(f'expected UTC label YYYY-MM-DDTHH:MM:SS[.fraction]Z: {label}')
        day,hh,mm,ss,frac=match.groups()
        if int(ss)>60 or (ss=='60' and (hh,mm)!=('23','59')):
            raise ValueError(f'invalid leap second label: {label}')
        dt=datetime.fromisoformat(f'{day}T{hh}:{mm}:{59 if ss=="60" else ss}+00:00')
        ntp=seconds(dt)
        if not self.epochs[0]<=ntp<self.expiration:
            raise ValueError(f'UTC label outside table validity: {label}')
        i=bisect.bisect_right(self.epochs,ntp)-1
        if ss=='60':
            if i+1>=len(self.epochs) or self.epochs[i+1]!=ntp+1:
                raise ValueError(f'no positive leap second on date: {label}')
            ntp+=1
        offset=self.offsets[i]
        f=(frac or '').ljust(9,'0')
        tai_seconds=ntp+offset
        tai=(EPOCH+timedelta(seconds=tai_seconds)).strftime('%Y-%m-%dT%H:%M:%S')
        return {'utc':label,'tai':tai+(('.'+f) if frac else '')+' TAI','tai_minus_utc_seconds':offset,'tai_ns_since_proleptic_1900_tai':str(tai_seconds*NS+int(f))}
    def audit(self,labels):
        records=[self.convert(v) for v in labels]
        intervals=[str(int(b['tai_ns_since_proleptic_1900_tai'])-int(a['tai_ns_since_proleptic_1900_tai'])) for a,b in zip(records,records[1:])]
        return dict(table_sha256=self.hash,expires_utc=(EPOCH+timedelta(seconds=self.expiration)).isoformat(),records=records,adjacent_elapsed_ns=intervals)

def main():
    p=argparse.ArgumentParser(description='Convert historical UTC label sequences to TAI and retain elapsed time across NIST positive leap seconds.')
    p.add_argument('table',type=Path)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--utc',nargs='+');g.add_argument('--file',type=Path,help='one UTC label per line')
    a=p.parse_args()
    try:
        labels=a.utc if a.utc else [s.strip() for s in a.file.read_text(encoding='ascii').splitlines() if s.strip()]
        if not labels:raise ValueError('supply at least one UTC label')
        print(json.dumps(Table(a.table.read_bytes()).audit(labels),indent=2))
    except (ValueError,OverflowError,OSError) as e: print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__': raise SystemExit(main())
