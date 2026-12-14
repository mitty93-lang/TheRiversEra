import argparse,csv,hashlib,io,json,re,sys
from pathlib import Path
from decimal import Decimal as D
SPECS={'surface-reflectance':(D('.0000275'),D('-.2'),'1'),'surface-temperature':(D('.00341802'),D('149.0'),'K')}
def audit(raw):
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    if next(reader,[])!=['sample','product','dn']:raise ValueError('expected sample,product,dn')
    records=[];seen=set();nfill=0
    for line,row in enumerate(reader,2):
        if len(row)!=3:raise ValueError(f'wrong field count at line {line}')
        name,prod,val=row
        if not name or name in seen or prod not in SPECS or not re.fullmatch(r'[0-9]{1,5}',val) or int(val)>65535:
            raise ValueError(f'invalid or duplicate sample at line {line}')
        seen.add(name);v=int(val);factor,offset,unit=SPECS[prod]
        nfill+=int(v==0)
        q=None if v==0 else str(v*factor+offset)
        records.append(dict(sample=name,product=prod,dn=v,status='fill' if q is None else 'scaled',value=q,unit=unit))
    if not records: raise ValueError('no pixel samples')
    return dict(source_sha256=hashlib.sha256(raw).hexdigest(),fill_samples=nfill,records=records)
def main():
    p=argparse.ArgumentParser(description='Scale saved Landsat Collection 2 Level-2 pixel samples without confusing fill and physical data.')
    p.add_argument('csv',type=Path);a=p.parse_args()
    try:print(json.dumps(audit(a.csv.read_bytes()),indent=2))
    except (OSError,ValueError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
