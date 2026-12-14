import argparse, csv, sys
from datetime import date
from pathlib import Path
from fluxchron import FIELDS

def main():
    p=argparse.ArgumentParser(description='Extract geomagnetic-only CSV from GFZ daily combined text; do not redistribute its solar columns.')
    p.add_argument('source',type=Path);p.add_argument('start',type=date.fromisoformat);p.add_argument('end',type=date.fromisoformat)
    a=p.parse_args()
    if a.start>a.end: p.error('start must not follow end')
    w=csv.writer(sys.stdout,lineterminator='\n');w.writerow(FIELDS)
    with a.source.open(encoding='utf-8') as f:
        for n,line in enumerate(f,1):
            if not line.strip() or line.startswith('#'): continue
            cols=line.split()
            if len(cols)!=28: p.error(f'bad source width on line {n}')
            d=date(*(int(x) for x in cols[:3]))
            if a.start<=d<=a.end: w.writerow([d,*cols[7:24],cols[-1]])
if __name__=='__main__': main()
