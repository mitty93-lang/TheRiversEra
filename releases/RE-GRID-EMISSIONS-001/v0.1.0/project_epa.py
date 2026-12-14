"""Optional conversion of official EPA 2023 XLSX subregion worksheet to exact text fields."""
import argparse,csv,sys
from pathlib import Path
from gridcarbon import HEADER
def main():
    from openpyxl import load_workbook
    p=argparse.ArgumentParser();p.add_argument('workbook',type=Path);a=p.parse_args()
    with a.workbook.open('rb') as source:
        w=load_workbook(source,read_only=True,data_only=True)
        try:
            rows=w['SRL23'].values;next(rows)
            names=next(rows);columns=[names.index(i) for i in ('YEAR','SUBRGN','SRNGENAN','SRCO2AN','SRCO2RTA')]
            out=csv.writer(sys.stdout,lineterminator='\n');out.writerow(HEADER)
            for row in rows:
                values=[row[i] for i in columns]
                if all(i is None for i in values): continue
                if any(i is None for i in values):raise ValueError('unexpected missing EPA source field')
                out.writerow(values)
        finally:w.close()
if __name__=='__main__':main()
