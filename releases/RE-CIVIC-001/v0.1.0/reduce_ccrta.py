"""Derive the small Route 95 fixture from the identified CCRTA ZIP."""
import argparse,csv,hashlib,io,zipfile
from pathlib import Path

SHA="92935f9742c813bcebea5b85e637a2d4963143011641c86f6637e27f8056fdb3"

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source");p.add_argument("output");a=p.parse_args()
    if Path(a.source).stat().st_size!=10830046: p.error("expected exact source ZIP size")
    if hashlib.sha256(Path(a.source).read_bytes()).hexdigest()!=SHA: p.error("wrong source ZIP digest")
    with zipfile.ZipFile(a.source) as z:
        def records(n):
            with z.open(n) as f:
                r=csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig",newline=""))
                return r.fieldnames,list(r)
        def subset(n,f):
            cols,rows=records(n)
            s=io.StringIO(newline="");w=csv.DictWriter(s,cols,lineterminator="\n")
            w.writeheader();w.writerows(x for x in rows if f(x));return s.getvalue()
        _,tr=records("trips.txt")
        ids={r["trip_id"] for r in tr if r["route_id"]=="95" and r["service_id"]=="13_1"}
        endpoints={"0:1406","0:1111"}
        content={"calendar.txt":subset("calendar.txt",lambda r:False),
           "calendar_dates.txt":subset("calendar_dates.txt",lambda r:r["service_id"]=="13_1" and r["date"]=="20260824"),
           "routes.txt":subset("routes.txt",lambda r:r["route_id"]=="95"),
           "trips.txt":subset("trips.txt",lambda r:r["trip_id"] in ids),
           "stops.txt":subset("stops.txt",lambda r:r["stop_id"] in endpoints),
           "stop_times.txt":subset("stop_times.txt",lambda r:r["trip_id"] in ids and r["stop_id"] in endpoints),
           "agency.txt":z.read("agency.txt")}
    with zipfile.ZipFile(a.output,"w") as out:
        for n,v in sorted(content.items()):
            i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED
            out.writestr(i,v)
if __name__=="__main__": main()
