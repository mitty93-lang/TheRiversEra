"""Independent standard CSV writer and literal line-map oracle."""
import csv,io,re
def csv_bytes(rows):
    f=io.StringIO(newline="");w=csv.writer(f,quoting=csv.QUOTE_ALL,lineterminator="\r\n");w.writerows(rows);return f.getvalue().encode("utf-8")
def spans(rows):
    s=1;out=[]
    for i,r in enumerate(rows,1):
        n=sum(len(re.findall(r"\r\n|\r|\n",x)) for x in r);out.append({"record":i,"start_line":s,"end_line":s+n});s+=n+1
    return out
