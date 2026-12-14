import argparse,csv,hashlib,io,json,re,sys
from datetime import datetime,date
from decimal import Decimal,InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET

def scalar(x):
    if x is None or x.strip().upper() in ('','N/A','NA','NULL'): return None
    d=Decimal(x)
    if not d.is_finite() or not -100<=d<=100: raise ValueError('invalid percentage')
    return d
def tenor(s):
    m=re.fullmatch(r'(\d+)\s*(MO|YR)',s.strip(),re.I)
    if m:return int(m[1])*(12 if m[2].upper()=='YR' else 1)
    m=re.fullmatch(r'BC_(\d+)(MONTH|YEAR)',s)
    if m:return int(m[1])*(12 if m[2]=='YEAR' else 1)
def collect(raw,kind,start,end):
    result={}; catalog=set()
    def consume(d,values):
        if start<=d<=end:
            if d in result: raise ValueError(f'duplicate date {d}')
            result[d]=values
    if kind=='csv':
        r=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
        names=r.fieldnames or []; dk=next((n for n in names if n.strip()=='Date'),None)
        fields={n:tenor(n) for n in names if tenor(n)}
        if not dk or not fields or len(set(fields.values()))!=len(fields): raise ValueError('invalid CSV columns')
        catalog.update(fields.values())
        for row in r:
            if set(row)!=set(names) or None in row.values(): raise ValueError('invalid CSV width')
            stamp=row[dk].strip()
            d=datetime.strptime(stamp,'%m/%d/%y' if len(stamp.split('/')[-1])==2 else '%m/%d/%Y').date()
            if start<=d<=end: consume(d,{v:scalar(row[n]) for n,v in fields.items()})
    else:
        payload=raw.decode('utf-8-sig')
        if '<!doctype' in payload.lower() or '<!entity' in payload.lower(): raise ValueError('DTD and entity declarations are not supported')
        root=ET.fromstring(payload)
        for item in root.findall('.//{*}properties'):
            tags={}; day=None
            for node in item:
                name=node.tag.split('}')[-1]
                if name=='NEW_DATE': day=date.fromisoformat((node.text or '')[:10])
                field=tenor(name)
                if field is not None:
                    if field in tags:raise ValueError('duplicate XML tenor')
                    tags[field]=node.text
            if day is None or not tags: raise ValueError('invalid Treasury XML property row')
            catalog.update(tags)
            if start<=day<=end: consume(day,{k:scalar(v) for k,v in tags.items()})
        if not catalog:raise ValueError('no Treasury XML properties')
    return result,catalog
def compare(cr,xr,start,end):
    if start>end: raise ValueError('start follows end')
    c,cm=collect(cr,'csv',start,end);x,xm=collect(xr,'xml',start,end)
    shared=sorted(cm&xm)
    if not shared:raise ValueError('no common tenor fields')
    mismatches=[]; nulls=[]; numeric=both_null=0
    for d in sorted(c.keys()&x.keys()):
        for m in shared:
            a,b=c[d].get(m),x[d].get(m)
            if a is None and b is None: both_null+=1
            elif a is None or b is None: nulls.append(dict(date=str(d),months=m,missing='csv' if a is None else 'xml'))
            else:
                numeric+=1
                if a!=b:mismatches.append(dict(date=str(d),months=m,csv=str(a),xml=str(b),delta_bp=str((a-b)*100)))
    return dict(csv_sha256=hashlib.sha256(cr).hexdigest(),xml_sha256=hashlib.sha256(xr).hexdigest(),start=str(start),end=str(end),
        aligned_dates=len(c.keys()&x.keys()),only_csv=sorted(map(str,c.keys()-x.keys())),only_xml=sorted(map(str,x.keys()-c.keys())),
        shared_tenors_months=shared,csv_only_tenors=sorted(cm-xm),xml_only_tenors=sorted(xm-cm),compared_numeric=numeric,
        both_null=both_null,one_null=nulls,numeric_mismatches=mismatches)
def main():
    p=argparse.ArgumentParser(description='Compare saved Treasury nominal par yield CSV/XML exports for overlapping historical dates.')
    p.add_argument('csv',type=Path);p.add_argument('xml',type=Path)
    p.add_argument('start',type=date.fromisoformat);p.add_argument('end',type=date.fromisoformat)
    a=p.parse_args()
    try: print(json.dumps(compare(a.csv.read_bytes(),a.xml.read_bytes(),a.start,a.end),indent=2))
    except (ValueError,InvalidOperation,OSError,ET.ParseError) as e: print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
