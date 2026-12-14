"""Offline calendar week arithmetic. Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
from datetime import date,timedelta
import json
import re

def first_monday(y):
    jan4=date(y,1,4)
    return jan4-timedelta(days=jan4.weekday())

def to_week(d):
    if not 1600<=d.year<=9900: raise ValueError("calendar years 1600 through 9900 supported")
    y=d.year
    if d<first_monday(y): y-=1
    elif d>=first_monday(y+1): y+=1
    w,k=divmod((d-first_monday(y)).days,7)
    return y,w+1,k+1

def from_week(y,w,k):
    if not 1599<=y<=9901 or not 1<=w<=53 or not 1<=k<=7: raise ValueError("invalid week components")
    x=first_monday(y)+timedelta(days=7*(w-1)+k-1)
    if x>=first_monday(y+1) or not 1600<=x.year<=9900: raise ValueError("week does not exist or calendar date outside range")
    return x

def convert(s):
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",s):
        x=date.fromisoformat(s); y,w,k=to_week(x)
    elif re.fullmatch(r"[0-9]{4}-W[0-9]{2}-[1-7]",s):
        y,w,k=int(s[:4]),int(s[6:8]),int(s[9]); x=from_week(y,w,k)
    else: raise ValueError("expected YYYY-MM-DD or YYYY-Www-d")
    return {"calendar_date":x.isoformat(),"week_date":f"{y:04d}-W{w:02d}-{k}"}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("date",nargs="+")
    a=p.parse_args()
    try:
        if len(a.date)>1000: raise ValueError("at most 1000 dates")
        print(json.dumps([convert(s) for s in a.date],indent=2))
    except ValueError as e: p.error(str(e))
if __name__=="__main__": main()
